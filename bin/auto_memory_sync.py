#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
AI_OS <-> Roampal 0-Token Auto Memory Sync (C:\AI_OS\bin\auto_memory_sync.py)
1. C:\AI_OS\memory\domains\*\shard.db의 전체 확정 결론·지시·해결사전을
   하나의 스냅샷(ROAMPAL_ALL_DOMAINS_SNAPSHOT.md)으로 내보내고 변경 시 Roampal에 자동 적재.
2. 최근 갱신된 Claude Code / Antigravity / Codex 대화 로그의 새 사용자·AI 발화만 읽어
   로컬 Ollama(exaone3.5:7.8b)가 핵심 결론·지시를 3줄로 압축해
   mem.py와 Roampal 스냅샷에 자동 누적 (클라우드 토큰 0원).
"""

import glob
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import urllib.request
from datetime import datetime

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

MEMORY_DIR = r"C:\AI_OS\memory"
DOMAINS_DIR = os.path.join(MEMORY_DIR, "domains")
SNAPSHOT_PATH = os.path.join(MEMORY_DIR, "ROAMPAL_ALL_DOMAINS_SNAPSHOT.md")
STATE_PATH = os.path.join(MEMORY_DIR, "auto_sync_state.json")
LEARNED_LOG = os.path.join(MEMORY_DIR, "AUTO_LEARNED_NOTES.md")
ROAMPAL_EXE = r"C:\AI_OS\roampal_venv\Scripts\roampal.exe"
OLLAMA_GEN = "http://127.0.0.1:11434/api/generate"
FAST_MODEL = "exaone3.5:7.8b"


def load_state() -> dict:
    if os.path.exists(STATE_PATH):
        try:
            with open(STATE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"snapshot_hash": "", "learned_hash": "", "processed_files": {}}


def save_state(state: dict):
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def export_all_shards_to_snapshot() -> bool:
    lines = [
        "# AI_OS 전체 기억 통합 스냅샷 (자동 생성)",
        f"생성 시각: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
    ]
    if not os.path.exists(DOMAINS_DIR):
        return False

    for dom in sorted(os.listdir(DOMAINS_DIR)):
        ddir = os.path.join(DOMAINS_DIR, dom)
        db_path = os.path.join(ddir, "shard.db")
        if not os.path.exists(db_path):
            continue
        lines.append(f"## 도메인: {dom}")
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()

        dirs = cur.execute(
            "SELECT id, verbatim_quote, created_at FROM directives WHERE active=1 ORDER BY id DESC LIMIT 30"
        ).fetchall()
        if dirs:
            lines.append("### 필수 지시 원문")
            for r_id, quote, ts in dirs:
                lines.append(f"- [D{r_id}] ({ts}) {quote.strip()}")

        concs = cur.execute(
            "SELECT id, topic, statement, status_tag, evidence, created_at FROM conclusions WHERE active=1 ORDER BY id DESC LIMIT 40"
        ).fetchall()
        if concs:
            lines.append("### 확정 결론")
            for r_id, topic, stmt, tag, ev, ts in concs:
                lines.append(f"- [C{r_id}] **{topic}** ({tag}, {ts}): {stmt.strip()} | 근거: {ev.strip()}")

        fixes = cur.execute(
            "SELECT id, symptom, root_cause, verified_solution FROM fixes ORDER BY id DESC LIMIT 30"
        ).fetchall()
        if fixes:
            lines.append("### 해결 사전")
            for r_id, sym, cause, sol in fixes:
                lines.append(f"- [F{r_id}] 증상: {sym.strip()} → 원인: {cause.strip()} → 해결: {sol.strip()}")

        conn.close()
        lines.append("")

    content = "\n".join(lines)
    with open(SNAPSHOT_PATH, "w", encoding="utf-8") as f:
        f.write(content)
    return True


def ingest_if_changed(path: str, title: str, state_key: str, state: dict):
    if not os.path.exists(path) or not os.path.exists(ROAMPAL_EXE):
        return False
    h = sha256_file(path)
    if state.get(state_key) == h:
        return False
    try:
        subprocess.run(
            [ROAMPAL_EXE, "ingest", path, "--title", title],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=120,
            check=False,
        )
        state[state_key] = h
        return True
    except Exception:
        return False


def ollama_distill(raw_excerpt: str) -> str:
    prompt = (
        "아래 최근 AI 대화 발췌에서 향후 새 채팅창에서도 반드시 기억해야 할 "
        "1) 사용자 요구/금지사항, 2) 확정된 결론/설정 변경, 3) 해결된 오류만 한국어로 최대 4줄로 요약하라. "
        "없으면 'NONE'만 출력하라.\n\n"
        f"{raw_excerpt[:3500]}"
    )
    payload = json.dumps({
        "model": FAST_MODEL,
        "prompt": prompt,
        "stream": False,
        "keep_alive": "3m",
        "options": {"temperature": 0.1, "num_predict": 240},
    }).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_GEN, data=payload, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            txt = json.loads(resp.read().decode("utf-8")).get("response", "").strip()
            return "" if txt.upper().startswith("NONE") else txt
    except Exception:
        return ""


def collect_recent_snippets(state: dict) -> list:
    snippets = []
    processed = state.setdefault("processed_files", {})

    # 1. Claude Code sessions (최근 3개 파일)
    claude_files = sorted(
        glob.glob(r"C:\Users\dayily\.claude\projects\**\*.jsonl", recursive=True),
        key=os.path.getmtime,
        reverse=True,
    )[:4]
    for fp in claude_files:
        sz = os.path.getsize(fp)
        if processed.get(fp) == sz:
            continue
        buf = []
        try:
            with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    if '"api-request-blob"' in line or '"progress"' in line:
                        continue
                    try:
                        obj = json.loads(line)
                    except Exception:
                        continue
                    if obj.get("type") not in ("user", "assistant"):
                        continue
                    msg = obj.get("message", {})
                    content = msg.get("content", "")
                    if isinstance(content, str) and content.strip():
                        buf.append(f"[{msg.get('role')}]: {content.strip()[:500]}")
                    elif isinstance(content, list):
                        for c in content:
                            if isinstance(c, dict) and c.get("type") == "text":
                                t = c.get("text", "").strip()
                                if t:
                                    buf.append(f"[{msg.get('role')}]: {t[:500]}")
            if buf:
                snippets.append((fp, sz, "\n".join(buf[-8:])))
            else:
                processed[fp] = sz
        except Exception:
            pass

    # 2. Antigravity recent transcripts (최근 2개)
    ag_files = sorted(
        glob.glob(r"C:\Users\dayily\.gemini\antigravity\brain\*\.system_generated\logs\transcript.jsonl"),
        key=os.path.getmtime,
        reverse=True,
    )[:3]
    for fp in ag_files:
        sz = os.path.getsize(fp)
        if processed.get(fp) == sz:
            continue
        buf = []
        try:
            with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    try:
                        obj = json.loads(line)
                    except Exception:
                        continue
                    tp = obj.get("type", "")
                    if tp in ("USER_INPUT", "PLANNER_RESPONSE", "user_input", "planner_response"):
                        txt = str(obj.get("content") or obj.get("response") or "").strip()
                        if txt:
                            buf.append(f"[{tp}]: {txt[:500]}")
            if buf:
                snippets.append((fp, sz, "\n".join(buf[-8:])))
            else:
                processed[fp] = sz
        except Exception:
            pass

    return snippets


def main():
    state = load_state()
    export_all_shards_to_snapshot()
    snap_updated = ingest_if_changed(
        SNAPSHOT_PATH, "AI_OS_All_Domains_Snapshot", "snapshot_hash", state
    )

    snippets = collect_recent_snippets(state)
    new_notes = []
    for fp, sz, raw in snippets[:3]:
        summary = ollama_distill(raw)
        if summary:
            stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
            new_notes.append(f"### [{stamp}] 출처: {os.path.basename(fp)}\n{summary}\n")
        state["processed_files"][fp] = sz

    if new_notes:
        with open(LEARNED_LOG, "a", encoding="utf-8") as f:
            f.write("\n".join(new_notes) + "\n")
        ingest_if_changed(LEARNED_LOG, "AI_OS_Auto_Learned_Notes", "learned_hash", state)

    save_state(state)
    print(f"SYNC_OK | snapshot_updated={snap_updated} | new_notes={len(new_notes)}")


if __name__ == "__main__":
    main()
