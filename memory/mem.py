#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI_OS Sharded Memory Engine (mem.py) — Zero-MCP, Direct NVMe SSD Shards
- 통합 입구(Router) + 프로젝트/주제별 물리 분리 SQLite DB (shard.db) + 요약 카드 (card.md)
- 로컬 Ollama bge-m3 임베딩 의미 검색 + 키워드 검색 하이브리드 (클라우드 토큰 0원)
- 지시 원문 보존(directives), 새 증거 없는 결론 번복 차단(conclusions), 중복 작업 방지 해결사전(fixes)
"""

import argparse
import json
import math
import os
import sqlite3
import sys
import urllib.request
from datetime import datetime

sys.path.insert(0, r"C:\AI_OS\bin")
try:
    from ollama_ondemand import ensure_ollama_for_task
except Exception:
    def ensure_ollama_for_task(*_a, **_kw): return False

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

MEMORY_ROOT = r"C:\AI_OS\memory"
ROUTER_PATH = os.path.join(MEMORY_ROOT, "00_ROUTER.json")
DOMAINS_DIR = os.path.join(MEMORY_ROOT, "domains")
OLLAMA_BASE = "http://127.0.0.1:11434"
EMBED_MODEL = "bge-m3:latest"
LLM_MODEL = "qwen3.5:9b"

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS directives (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    verbatim_quote TEXT NOT NULL,
    scope TEXT DEFAULT '',
    active INTEGER DEFAULT 1,
    created_at TEXT NOT NULL,
    source TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS conclusions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT NOT NULL,
    statement TEXT NOT NULL,
    status_tag TEXT NOT NULL,
    evidence TEXT NOT NULL,
    supersedes_id INTEGER DEFAULT NULL,
    active INTEGER DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS fixes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symptom TEXT NOT NULL,
    root_cause TEXT NOT NULL,
    verified_solution TEXT NOT NULL,
    target_paths TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS embeddings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_name TEXT NOT NULL,
    row_id INTEGER NOT NULL,
    text_blob TEXT NOT NULL,
    vec_json TEXT NOT NULL
);
"""


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def load_router() -> dict:
    with open(ROUTER_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_router(data: dict):
    with open(ROUTER_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_embed(text: str) -> list:
    try:
        ensure_ollama_for_task()
        payload = json.dumps({"model": EMBED_MODEL, "input": text, "keep_alive": 0}).encode("utf-8")
        req = urllib.request.Request(
            f"{OLLAMA_BASE}/api/embed",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            embs = res.get("embeddings") or []
            return embs[0] if embs else []
    except Exception:
        return []


def cosine(a: list, b: list) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def ensure_domain(domain_id: str) -> str:
    ddir = os.path.join(DOMAINS_DIR, domain_id)
    os.makedirs(ddir, exist_ok=True)
    db_path = os.path.join(ddir, "shard.db")
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA_SQL)
    conn.commit()
    conn.close()
    card_path = os.path.join(ddir, "card.md")
    if not os.path.exists(card_path):
        regenerate_card(domain_id)
    return db_path


def route_domains(query: str, explicit_domain: str = None) -> list:
    router = load_router()
    domains = router.get("domains", {})
    if explicit_domain:
        if explicit_domain in domains:
            return [explicit_domain]
        # partial match
        matches = [d for d in domains if explicit_domain.lower() in d.lower()]
        if matches:
            return matches

    q_low = query.lower()
    scored = []
    for d_id, meta in domains.items():
        score = 0
        for kw in meta.get("keywords", []):
            if kw.lower() in q_low:
                score += 3
        for token in q_low.split():
            if len(token) >= 2 and (token in meta.get("title", "").lower() or token in meta.get("description", "").lower()):
                score += 1
        if score > 0:
            scored.append((score, d_id))

    scored.sort(reverse=True)
    if scored:
        return [d for _, d in scored[:2]]
    return list(domains.keys())


def index_embedding(conn: sqlite3.Connection, table_name: str, row_id: int, text_blob: str):
    vec = get_embed(text_blob)
    if vec:
        conn.execute(
            "INSERT INTO embeddings (table_name, row_id, text_blob, vec_json) VALUES (?, ?, ?, ?)",
            (table_name, row_id, text_blob, json.dumps(vec)),
        )


def regenerate_card(domain_id: str):
    router = load_router()
    meta = router.get("domains", {}).get(domain_id, {"title": domain_id, "description": ""})
    db_path = os.path.join(DOMAINS_DIR, domain_id, "shard.db")
    conn = sqlite3.connect(db_path)
    dirs = conn.execute("SELECT id, verbatim_quote, created_at FROM directives WHERE active=1 ORDER BY id DESC LIMIT 12").fetchall()
    concs = conn.execute("SELECT id, topic, statement, status_tag, evidence, created_at FROM conclusions WHERE active=1 ORDER BY id DESC LIMIT 12").fetchall()
    fixes = conn.execute("SELECT id, symptom, root_cause, verified_solution FROM fixes ORDER BY id DESC LIMIT 12").fetchall()
    conn.close()

    lines = [
        f"# [{domain_id}] {meta.get('title', domain_id)} — 핵심 기억 카드 (≤40줄)",
        f"> 자동 갱신: {now_str()} | 설명: {meta.get('description', '')}",
        "",
        "## 1. 절대 지시·금지 원문 (요약 없음)",
    ]
    if dirs:
        for did, quote, dt in dirs:
            lines.append(f"- `[D{did}]` ({dt[:10]}) \"{quote}\"")
    else:
        lines.append("- (등록된 항목 없음)")

    lines.append("\n## 2. 확정 결론 (새 증거 없이 번복 금지)")
    if concs:
        for cid, topic, stmt, tag, ev, dt in concs:
            lines.append(f"- `[C{cid}]` **{topic}**: {stmt} {tag} | 근거: {ev}")
    else:
        lines.append("- (등록된 항목 없음)")

    lines.append("\n## 3. 검증된 해결책·PC 상태 사전 (중복 조사 금지)")
    if fixes:
        for fid, sym, cause, sol in fixes:
            lines.append(f"- `[F{fid}]` **{sym}** → 원인: {cause} → 해결: {sol}")
    else:
        lines.append("- (등록된 항목 없음)")

    card_path = os.path.join(DOMAINS_DIR, domain_id, "card.md")
    with open(card_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def cmd_init(_args):
    router = load_router()
    for d_id in router.get("domains", {}):
        ensure_domain(d_id)
        regenerate_card(d_id)
    print(f"OK: Initialized {len(router.get('domains', {}))} domain shards under {DOMAINS_DIR}")


def cmd_create_domain(args):
    router = load_router()
    kws = [k.strip() for k in args.keywords.split(",") if k.strip()]
    router["domains"][args.domain] = {
        "title": args.title,
        "description": args.desc,
        "keywords": kws,
    }
    save_router(router)
    ensure_domain(args.domain)
    print(f"OK: Created new domain shard '{args.domain}' ({args.title})")


def cmd_add_directive(args):
    db_path = ensure_domain(args.domain)
    conn = sqlite3.connect(db_path)
    cur = conn.execute(
        "INSERT INTO directives (verbatim_quote, scope, active, created_at, source) VALUES (?, ?, 1, ?, ?)",
        (args.quote, args.scope or "", now_str(), args.source or "user"),
    )
    rid = cur.lastrowid
    index_embedding(conn, "directives", rid, f"[지시/금지 원문] {args.quote} ({args.scope or ''})")
    conn.commit()
    conn.close()
    regenerate_card(args.domain)
    print(f"OK: Saved directive [D{rid}] in {args.domain}")


def cmd_add_conclusion(args):
    db_path = ensure_domain(args.domain)
    conn = sqlite3.connect(db_path)
    existing = conn.execute(
        "SELECT id, statement, evidence FROM conclusions WHERE topic=? AND active=1",
        (args.topic,),
    ).fetchone()

    if existing and not args.supersedes:
        conn.close()
        print(
            f"REJECTED [번복 차단]: '{args.topic}' 주제에 이미 활성 결론 [C{existing[0]}]이 존재합니다.\n"
            f"  기존 결론: {existing[1]} (근거: {existing[2]})\n"
            f"  결론을 변경하려면 반드시 --supersedes {existing[0]} 와 새로운 객관적 --evidence 를 제시해야 합니다."
        )
        sys.exit(2)

    if args.supersedes:
        if not args.evidence or len(args.evidence.strip()) < 5:
            conn.close()
            print("REJECTED [증거 부족]: 결론 번복 시 구체적인 새 증거(--evidence)가 필수입니다.")
            sys.exit(2)
        conn.execute("UPDATE conclusions SET active=0 WHERE id=?", (args.supersedes,))

    cur = conn.execute(
        "INSERT INTO conclusions (topic, statement, status_tag, evidence, supersedes_id, active, created_at) VALUES (?, ?, ?, ?, ?, 1, ?)",
        (args.topic, args.statement, args.tag, args.evidence, args.supersedes, now_str()),
    )
    rid = cur.lastrowid
    index_embedding(conn, "conclusions", rid, f"[결론:{args.topic}] {args.statement} | 근거: {args.evidence}")
    conn.commit()
    conn.close()
    regenerate_card(args.domain)
    print(f"OK: Saved conclusion [C{rid}] in {args.domain}")


def cmd_add_fix(args):
    db_path = ensure_domain(args.domain)
    conn = sqlite3.connect(db_path)
    cur = conn.execute(
        "INSERT INTO fixes (symptom, root_cause, verified_solution, target_paths, created_at) VALUES (?, ?, ?, ?, ?)",
        (args.symptom, args.cause, args.solution, args.paths or "", now_str()),
    )
    rid = cur.lastrowid
    index_embedding(conn, "fixes", rid, f"[해결사전] 증상: {args.symptom} | 원인: {args.cause} | 해결: {args.solution}")
    conn.commit()
    conn.close()
    regenerate_card(args.domain)
    print(f"OK: Saved verified fix [F{rid}] in {args.domain}")


def cmd_ask(args):
    target_domains = route_domains(args.query, args.domain)
    q_vec = get_embed(args.query)
    q_tokens = [t.lower() for t in args.query.split() if len(t) >= 2]

    results = []
    active_directives = []

    for d_id in target_domains:
        db_path = ensure_domain(d_id)
        conn = sqlite3.connect(db_path)
        for did, quote in conn.execute("SELECT id, verbatim_quote FROM directives WHERE active=1").fetchall():
            active_directives.append(f"[{d_id}:D{did}] \"{quote}\"")

        rows = conn.execute("SELECT table_name, row_id, text_blob, vec_json FROM embeddings").fetchall()
        for tname, rid, blob, vjson in rows:
            # Check if conclusion/directive is still active
            if tname in ("conclusions", "directives"):
                act = conn.execute(f"SELECT active FROM {tname} WHERE id=?", (rid,)).fetchone()
                if not act or act[0] == 0:
                    continue
            sem_score = cosine(q_vec, json.loads(vjson)) if q_vec else 0.0
            kw_hits = sum(1 for tok in q_tokens if tok in blob.lower())
            total_score = sem_score + (0.15 * kw_hits)
            results.append((total_score, d_id, tname, rid, blob))
        conn.close()

    results.sort(key=lambda x: x[0], reverse=True)
    top = results[: args.top_k]

    print(f"=== [조회된 주제 방]: {', '.join(target_domains)} (전체 대화 읽기 생략 · 토큰 최소 브리프) ===")
    if active_directives:
        print("[필수 준수 지시 원문]:")
        for ad in active_directives[:6]:
            print(f"  - {ad}")
    print("[관련 핵심 기억 Top 결과]:")
    if not top:
        print("  - (일치하는 기억 없음)")
    for score, d_id, tname, rid, blob in top:
        print(f"  - ({score:.2f}) [{d_id}:{tname[0].upper()}{rid}] {blob}")


def cmd_distill(args):
    """로컬 Ollama qwen3.5:9b로 작업 내용을 분석해 해당 도메인 방에 자동 분류·저장 (클라우드 토큰 0)"""
    router = load_router()
    domain_list_str = "\n".join(f"- {k}: {v['title']} ({v['description']})" for k, v in router["domains"].items())
    prompt = (
        "너는 로컬 개인 비서 기억 분류기다. 아래 작업 요약을 읽고 가장 알맞은 domain 하나와 저장할 항목을 JSON으로만 출력하라.\n"
        f"선택 가능한 domain:\n{domain_list_str}\n\n"
        "JSON 형식:\n"
        '{"domain": "도메인ID", "symptom": "증상/주제", "cause": "확인된 기술적 원인", "solution": "검증된 해결책"}\n\n'
        f"입력 내용:\n{args.text}"
    )
    ensure_ollama_for_task()
    payload = json.dumps({
        "model": LLM_MODEL,
        "prompt": prompt,
        "format": "json",
        "stream": False,
        "think": False,
        "keep_alive": 0,
        "options": {"temperature": 0.1},
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{OLLAMA_BASE}/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        raw = json.loads(resp.read().decode("utf-8")).get("response", "{}")
    parsed = json.loads(raw)
    dom = parsed.get("domain", "04_ai_automation")
    if dom not in router["domains"]:
        dom = "04_ai_automation"

    class Dummy:
        pass

    fx = Dummy()
    fx.domain = dom
    fx.symptom = parsed.get("symptom", args.text[:40])
    fx.cause = parsed.get("cause", "로컬 증류 기록")
    fx.solution = parsed.get("solution", args.text)
    fx.paths = ""
    cmd_add_fix(fx)


def main():
    p = argparse.ArgumentParser(description="AI_OS Sharded Memory CLI (Zero Cloud Token)")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init")

    p_cd = sub.add_parser("create-domain")
    p_cd.add_argument("--domain", required=True)
    p_cd.add_argument("--title", required=True)
    p_cd.add_argument("--desc", default="")
    p_cd.add_argument("--keywords", default="")

    p_dir = sub.add_parser("add-directive")
    p_dir.add_argument("--domain", required=True)
    p_dir.add_argument("--quote", required=True)
    p_dir.add_argument("--scope", default="")
    p_dir.add_argument("--source", default="user")

    p_con = sub.add_parser("add-conclusion")
    p_con.add_argument("--domain", required=True)
    p_con.add_argument("--topic", required=True)
    p_con.add_argument("--statement", required=True)
    p_con.add_argument("--tag", default="[확인됨/사실]")
    p_con.add_argument("--evidence", required=True)
    p_con.add_argument("--supersedes", type=int, default=None)

    p_fix = sub.add_parser("add-fix")
    p_fix.add_argument("--domain", required=True)
    p_fix.add_argument("--symptom", required=True)
    p_fix.add_argument("--cause", required=True)
    p_fix.add_argument("--solution", required=True)
    p_fix.add_argument("--paths", default="")

    p_ask = sub.add_parser("ask")
    p_ask.add_argument("query")
    p_ask.add_argument("--domain", default=None)
    p_ask.add_argument("--top-k", type=int, default=5)

    p_dis = sub.add_parser("distill")
    p_dis.add_argument("text")

    args = p.parse_args()
    dispatch = {
        "init": cmd_init,
        "create-domain": cmd_create_domain,
        "add-directive": cmd_add_directive,
        "add-conclusion": cmd_add_conclusion,
        "add-fix": cmd_add_fix,
        "ask": cmd_ask,
        "distill": cmd_distill,
    }
    dispatch[args.cmd](args)


if __name__ == "__main__":
    main()
