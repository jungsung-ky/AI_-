#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Kilo Desktop + Ollama Vulkan 온디맨드 런처 (C:\AI_OS\bin\launch_kilo_workspace.py)
- RX 6800 Vulkan + 32K 컨텍스트 환경으로 Ollama(127.0.0.1:11434)를 준비한 뒤 Kilo Desktop을 실행하고 즉시 종료한다.
"""

import os
import subprocess
import time
import urllib.request

OLLAMA_TAGS = "http://127.0.0.1:11434/api/tags"
OLLAMA_EXE = r"C:\Users\dayily\AppData\Local\Programs\Ollama\ollama.exe"
KILO_EXE = r"C:\Users\dayily\AppData\Local\KiloDesktop\kilo-desktop.exe"


def is_ollama_up() -> bool:
    try:
        with urllib.request.urlopen(OLLAMA_TAGS, timeout=0.6) as resp:
            return resp.status == 200
    except Exception:
        return False


def ensure_ollama_vulkan():
    if is_ollama_up() or not os.path.exists(OLLAMA_EXE):
        return
    env = os.environ.copy()
    env.update(
        {
            "OLLAMA_VULKAN": "1",
            "OLLAMA_HOST": "127.0.0.1:11434",
            "OLLAMA_CONTEXT_LENGTH": "32768",
            "OLLAMA_FLASH_ATTENTION": "1",
            "OLLAMA_NUM_PARALLEL": "1",
            "OLLAMA_MAX_LOADED_MODELS": "2",
            "OLLAMA_KEEP_ALIVE": "5m",
            "OLLAMA_ORIGINS": "*",
        }
    )
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000) | getattr(
        subprocess, "DETACHED_PROCESS", 0x00000008
    )
    subprocess.Popen(
        [OLLAMA_EXE, "serve"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env=env,
        creationflags=flags,
    )
    deadline = time.monotonic() + 8.0
    while time.monotonic() < deadline:
        if is_ollama_up():
            break
        time.sleep(0.25)


def main():
    ensure_ollama_vulkan()
    if os.path.exists(KILO_EXE):
        subprocess.Popen([KILO_EXE], cwd=r"C:\AI_OS")


if __name__ == "__main__":
    main()
