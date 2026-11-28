#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
AI_OS 0-Token Auto Memory Sync (C:\AI_OS\bin\auto_memory_sync.py)
- Claude Code / Antigravity / Kilo Desktop / Codex의 최근 새 대화만 읽어
  새 내용이 있을 때만 온디맨드 로컬 Ollama(exaone3.5:7.8b)로 핵심 결론·지시·해결을 압축한 뒤
  C:\AI_OS\memory\mem.py distill 및 AUTO_LEARNED_NOTES.md에 자동 누적한다.
- [04_ai_automation:D1] mem.py 단독 SSOT (MCP 서버 미사용)
- [03_pc_system_game:D4] Kilo Desktop 미실행 시 작업 완료 후 Ollama 즉시 종료 (평시 0MB)
"""

import glob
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

BIN_DIR = os.path.dirname(os.path.abspath(__file__))
if BIN_DIR not in sys.path:
    sys.path.insert(0, BIN_DIR)

from ollama_ondemand import ensure_ollama_for_task, shutdown_ollama_after_task  # noqa: E402

MEMORY_DIR = r"C:\AI_OS\memory"
MEM_PY = os.path.join(MEMORY_DIR, "mem.py")
STATE_PATH = os.path.join(MEMORY_DIR, "auto_sync_state.json")
LEARNED_LOG = os.path.join(MEMORY_DIR, "AUTO_LEARNED_NOTES.md")
KILO_DB = r"C:\Users\dayily\.local\share\kilo\kilo.db"
OLLAMA_GEN = "http://127.0.0.1:11434/api/generate"
FAST_MODEL = "exaone3.5:7.8b"


def load_state() -> dict:
    if os.path.exists(STATE_PATH):
        try:
            with open(STATE_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                data.setdefault("processed_files", {})
                data.setdefault("kilo_sessions", {})
                return data
        except Exception:
            pass
    return {"processed_files": {}, "kilo_sessions": {}}


def save_state(state: dict):
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def ollama_distill(raw_excerpt: str) -> str:
    prompt = (
        "아래 최근 AI 대화 발췌에서 향후 새 채팅창에서도 반드시 기억해야 할 "
        "1) 사용자 요구/금지사항, 2) 확정된 결론/설정 변경, 3) 해결된 오류만 한국어로 최대 4줄로 요약하라. "
        "단순 잡담·작업 로그뿐이면 'NONE'만 출력하라.\n\n"
        f"{raw_excerpt[:3500]}"
    )
    payload = json.dumps(
        {
            "model": FAST_MODEL,
            "prompt": prompt,
            "stream": False,
            "keep_alive": "2m",
            "options": {"temperature": 0.1, "num_predict": 240},
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_GEN, data=payload, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            txt = json.loads(resp.read().decode("utf-8")).get("response", "").strip()
            return "" if not txt or txt.upper().startswith("NONE") else txt
    except Exception:
        return ""


def collect_claude_snippets(processed: dict) -> list:
    snippets = []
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
                snippets.append(("file", fp, sz, "\n".join(buf[-8:])))
            else:
                processed[fp] = sz
        except Exception:
            pass
    return snippets


def collect_antigravity_snippets(processed: dict) -> list:
    snippets = []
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
                snippets.append(("file", fp, sz, "\n".join(buf[-8:])))
            else:
                processed[fp] = sz
        except Exception:
            pass
    return snippets


def collect_codex_snippets(processed: dict) -> list:
    snippets = []
    codex_files = sorted(
        glob.glob(r"C:\Users\dayily\.codex\sessions\**\*.jsonl", recursive=True),
        key=os.path.getmtime,
        reverse=True,
    )[:3]
    for fp in codex_files:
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
                    payload = obj.get("payload") or {}
                    role = payload.get("role") or obj.get("role")
                    if role in ("user", "assistant"):
                        content = payload.get("content") or obj.get("content") or ""
                        if isinstance(content, list):
                            texts = [
                                str(c.get("text", "")).strip()
                                for c in content
                                if isinstance(c, dict) and c.get("text")
                            ]
                            txt = " ".join(texts).strip()
                        else:
                            txt = str(content).strip()
                        if txt:
                            buf.append(f"[{role}]: {txt[:500]}")
            if buf:
                snippets.append(("file", fp, sz, "\n".join(buf[-8:])))
            else:
                processed[fp] = sz
        except Exception:
            pass
    return snippets


def collect_kilo_snippets(kilo_state: dict) -> list:
    snippets = []
    if not os.path.exists(KILO_DB):
        return snippets
    try:
        conn = sqlite3.connect(f"file:{KILO_DB}?mode=ro", uri=True, timeout=2.0)
        sessions = conn.execute(
            "SELECT id, time_updated, title FROM session ORDER BY time_updated DESC LIMIT 5"
        ).fetchall()
        for sid, updated_ts, title in sessions:
            if int(kilo_state.get(sid, 0)) >= int(updated_ts or 0):
                continue
            rows = conn.execute(
                """
                SELECT m.data, p.data
                FROM part p
                JOIN message m ON p.message_id = m.id
                WHERE p.session_id = ?
                ORDER BY p.time_created ASC
                """,
                (sid,),
            ).fetchall()
            buf = []
            for mdata_raw, pdata_raw in rows:
                try:
                    mdata = json.loads(mdata_raw or "{}")
                    pdata = json.loads(pdata_raw or "{}")
                except Exception:
                    continue
                if pdata.get("type") != "text":
                    continue
                txt = (pdata.get("text") or "").strip()
                if not txt:
                    continue
                role = mdata.get("role", "msg")
                buf.append(f"[{role}]: {txt[:500]}")
            if buf:
                label = f"kilo:{sid}"
                snippets.append(("kilo", sid, int(updated_ts or 0), "\n".join(buf[-8:])))
            else:
                kilo_state[sid] = int(updated_ts or 0)
        conn.close()
    except Exception:
        pass
    return snippets


def save_to_mem_py(summary: str) -> bool:
    if not os.path.exists(MEM_PY) or not summary.strip():
        return False
    try:
        res = subprocess.run(
            [sys.executable, MEM_PY, "distill", summary],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
            check=False,
        )
        return res.returncode == 0
    except Exception:
        return False


def main():
    state = load_state()
    processed = state["processed_files"]
    kilo_state = state["kilo_sessions"]

    snippets = []
    snippets.extend(collect_claude_snippets(processed))
    snippets.extend(collect_antigravity_snippets(processed))
    snippets.extend(collect_codex_snippets(processed))
    snippets.extend(collect_kilo_snippets(kilo_state))

    if not snippets:
        save_state(state)
        print("SYNC_OK | no_changes | new_notes=0")
        return

    new_notes = []
    distilled_count = 0
    try:
        if not ensure_ollama_for_task(wait_sec=10.0):
            print("SYNC_WARN | ollama_unavailable | deferred")
            return

        for kind, key, marker, raw in snippets[:4]:
            summary = ollama_distill(raw)
            if summary:
                stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
                src_name = key if kind == "kilo" else os.path.basename(key)
                new_notes.append(f"### [{stamp}] 출처: {src_name}\n{summary}\n")
                if save_to_mem_py(summary):
                    distilled_count += 1
            if kind == "kilo":
                kilo_state[key] = marker
            else:
                processed[key] = marker
    finally:
        shutdown_ollama_after_task()

    if new_notes:
        with open(LEARNED_LOG, "a", encoding="utf-8") as f:
            f.write("\n".join(new_notes) + "\n")

    save_state(state)
    print(f"SYNC_OK | snippets={len(snippets)} | new_notes={len(new_notes)} | mem_distilled={distilled_count}")


if __name__ == "__main__":
    main()
