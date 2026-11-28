#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
On-Demand Ollama Lifecycle Helper (C:\\AI_OS\\bin\\ollama_ondemand.py)
- 명령 실행 중에만 Ollama 서버를 기동하고, 작업이 끝나면 모델을 VRAM/RAM에서 즉시 내리고(keep_alive=0)
  유휴 상태인 ollama 프로세스를 종료하여 평시 메모리 점유를 0MB로 유지한다.
"""

import atexit
import json
import os
import subprocess
import time
import urllib.request

OLLAMA_BASE = "http://127.0.0.1:11434"
OLLAMA_EXE_CANDIDATES = [
    os.path.expandvars(r"%LOCALAPPDATA%\Programs\Ollama\ollama.exe"),
    r"C:\Program Files\Ollama\ollama.exe",
]

_STATE = {"registered": False, "used": False, "started_by_me": False}


def is_ollama_up(timeout: float = 0.6) -> bool:
    try:
        req = urllib.request.Request(f"{OLLAMA_BASE}/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status == 200
    except Exception:
        return False


def find_ollama_exe() -> str:
    for p in OLLAMA_EXE_CANDIDATES:
        if os.path.exists(p):
            return p
    return ""


def ensure_ollama_for_task(wait_sec: float = 8.0) -> bool:
    """명령 수행 직전에만 호출: 이미 외부 상시 서버가 떠 있으면 건드리지 않고, 꺼져 있을 때만 임시 기동한다."""
    _STATE["used"] = True
    if is_ollama_up():
        return True

    if not _STATE["registered"]:
        atexit.register(shutdown_ollama_after_task)
        _STATE["registered"] = True

    exe = find_ollama_exe()
    if not exe:
        return False

    env = os.environ.copy()
    env["OLLAMA_VULKAN"] = "1"
    env["OLLAMA_KEEP_ALIVE"] = "5m"
    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
    try:
        subprocess.Popen(
            [exe, "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            env=env,
            creationflags=creationflags,
        )
        _STATE["started_by_me"] = True
    except Exception:
        return False

    deadline = time.monotonic() + wait_sec
    while time.monotonic() < deadline:
        if is_ollama_up(timeout=0.5):
            return True
        time.sleep(0.25)
    return is_ollama_up(timeout=0.5)


def unload_all_models():
    """현재 메모리에 올라간 모든 Ollama 모델을 keep_alive=0으로 즉시 해제한다."""
    try:
        req = urllib.request.Request(f"{OLLAMA_BASE}/api/ps", method="GET")
        with urllib.request.urlopen(req, timeout=1.5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for m in data.get("models", []):
            name = m.get("name") or m.get("model")
            if not name:
                continue
            body = json.dumps({"model": name, "keep_alive": 0}).encode("utf-8")
            ureq = urllib.request.Request(
                f"{OLLAMA_BASE}/api/generate",
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                urllib.request.urlopen(ureq, timeout=2.0).close()
            except Exception:
                pass
    except Exception:
        pass


def is_kilo_running() -> bool:
    """Kilo Desktop이 현재 실행 중인지 확인한다."""
    try:
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        res = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq kilo-desktop.exe", "/NH"],
            capture_output=True,
            text=True,
            creationflags=creationflags,
            timeout=3,
        )
        return "kilo-desktop.exe" in (res.stdout or "").lower()
    except Exception:
        return False


def shutdown_ollama_after_task():
    """내가 임시로 띄웠던 경우에만 정리. Kilo Desktop이 실행 중이면 유지하고, 아니면 즉시 종료(D4 준수)."""
    if not _STATE["used"] or not _STATE.get("started_by_me"):
        return
    unload_all_models()
    if not is_kilo_running():
        try:
            creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
            subprocess.run(
                ["taskkill", "/F", "/IM", "ollama.exe", "/T"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=creationflags,
                timeout=5,
            )
        except Exception:
            pass
    _STATE["started_by_me"] = False
