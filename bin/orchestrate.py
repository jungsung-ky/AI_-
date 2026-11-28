#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
AI_OS Unified Orchestrator (C:\AI_OS\bin\orchestrate.py)
- 1단계: 2TB SSD 주제별 분할 기억 저장소(mem.py)에서 관련 기억 5줄 자동 인출 (토큰 0)
- 2단계: 선택한 AI 계층(local | claude | codex | gemini | aside)에 최소 문맥만 붙여 위임 실행
- 3단계: --save 옵션 시 결과 요약을 로컬 AI(qwen3.5:9b)가 자동으로 해당 주제 방에 증류 저장
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.request

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

from ollama_ondemand import ensure_ollama_for_task, shutdown_ollama_after_task

PY_EXE = r"C:\Users\dayily\AppData\Local\Programs\Python\Python312\python.exe"
MEM_SCRIPT = r"C:\AI_OS\memory\mem.py"
SYNC_SEND = r"C:\Users\dayily\Desktop\AI_HQ\sync\send_to_ai.py"
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
NPM_BIN = r"C:\Users\dayily\AppData\Local\Microsoft\WinGet\Packages\OpenJS.NodeJS.LTS_Microsoft.Winget.Source_8wekyb3d8bbwe\node-v24.20.0-win-x64"


def recall_context(query: str, domain: str = None) -> str:
    cmd = [PY_EXE, MEM_SCRIPT, "ask", query, "--top-k", "5"]
    if domain:
        cmd.extend(["--domain", domain])
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    return res.stdout.strip()


def find_cli(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    for ext in (".cmd", ".ps1", ".exe"):
        cand = os.path.join(NPM_BIN, name + ext)
        if os.path.exists(cand):
            return cand
    return ""


def run_local(prompt: str, model: str = "qwen3.5:9b") -> str:
    ensure_ollama_for_task()
    payload = json.dumps({
        "model": model,
        "prompt": prompt,
        "stream": False,
        "think": False,
        "keep_alive": 0,
        "options": {"temperature": 0.2, "num_predict": 512},
    }).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode("utf-8")).get("response", "").strip()
    finally:
        shutdown_ollama_after_task()


def run_cli_agent(target: str, full_prompt: str) -> str:
    cli_path = find_cli(target)
    if not cli_path:
        return f"ERR: '{target}' CLI를 찾을 수 없습니다."

    if target == "claude":
        cmd = [cli_path, "-p", full_prompt]
    elif target == "codex":
        cmd = [cli_path, "exec", full_prompt]
    elif target == "gemini":
        cmd = [cli_path, "-p", full_prompt]
    else:
        return f"ERR: 지원하지 않는 CLI: {target}"

    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", cwd=r"C:\AI_OS")
    out = (res.stdout or "").strip()
    err = (res.stderr or "").strip()
    if res.returncode != 0 and not out:
        return f"[CLI 안내/오류 ({target}, code={res.returncode})]:\n{err}"
    return out if out else err


def main():
    p = argparse.ArgumentParser(description="AI_OS 2-Track Unified Orchestrator")
    p.add_argument("--to", required=True, choices=["local", "claude", "codex", "gemini", "aside", "kilo"], help="위임할 대상 AI")
    p.add_argument("--query", required=True, help="수행할 질문/지시")
    p.add_argument("--domain", default=None, help="특정 기억 방 강제 지정(선택)")
    p.add_argument("--local-model", default="gemma4:26b-a4b-it-qat", help="local 선택 시 사용할 Ollama 모델")
    p.add_argument("--save", action="store_true", help="실행 결과를 mem.py에 자동 증류 저장")
    args = p.parse_args()

    mem_ctx = recall_context(args.query, args.domain)
    composed = (
        "아래 [AI_OS 로컬 기억 브리프]를 전제로 중복 조사 없이 한국어로 간결하고 정확하게 수행하라.\n\n"
        f"{mem_ctx}\n\n"
        f"[이번 작업 지시]:\n{args.query}"
    )

    print(mem_ctx)
    print(f"\n>>> [{args.to.upper()}] 계층으로 작업 전달 중...")

    if args.to == "local":
        ans = run_local(composed, args.local_model)
    elif args.to == "kilo":
        kilo_exe = r"C:\ProgramData\dayily\KiloDesktop\app-1.0.0\resources\kilo\windows-x64-baseline\bin\kilo.exe"
        res = subprocess.run([kilo_exe, "run", composed], capture_output=True, text=True, encoding="utf-8", errors="replace")
        ans = (res.stdout or "").strip() or (res.stderr or "").strip()
    elif args.to == "aside":
        res = subprocess.run(
            [PY_EXE, SYNC_SEND, "--from", "ai_os", "--to", "aside", "--msg", composed],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        ans = res.stdout.strip()
    else:
        ans = run_cli_agent(args.to, composed)

    print(f"\n=== [{args.to.upper()} 응답 결과] ===\n{ans}")

    if args.save and ans and not ans.startswith("ERR:") and not ans.startswith("[CLI 안내/오류"):
        subprocess.run([PY_EXE, MEM_SCRIPT, "distill", f"질문: {args.query}\n결과: {ans[:800]}"], check=False)


if __name__ == "__main__":
    main()
