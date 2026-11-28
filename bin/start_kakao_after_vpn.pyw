#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
부팅 시 Proton VPN(Advanced Kill Switch 포함) 터널이 열려 인터넷 통신이 가능해진 직후
카카오톡을 자동 실행(-bystartup)하고, 실행 즉시 자기 자신은 종료(메모리 0MB)하는 런처.
"""

import os
import socket
import subprocess
import sys
import time

KAKAO_CANDIDATES = [
    os.path.expandvars(r"%LOCALAPPDATA%\Programs\Kakao\KakaoTalk\bin\KakaoTalkUI.exe"),
    os.path.expandvars(r"%LOCALAPPDATA%\Programs\Kakao\KakaoTalk\bin\KakaoTalk.exe"),
    r"C:\Program Files (x86)\Kakao\KakaoTalk\KakaoTalk.exe",
]


def has_internet_connection() -> bool:
    for host, port in (("1.1.1.1", 443), ("8.8.8.8", 443)):
        try:
            with socket.create_connection((host, port), timeout=1.5):
                return True
        except OSError:
            continue
    return False


def is_proton_wireguard_up() -> bool:
    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
    try:
        res = subprocess.run(
            ["sc", "query", "ProtonVPN WireGuard"],
            capture_output=True,
            text=True,
            creationflags=creationflags,
            timeout=3,
        )
        return "RUNNING" in (res.stdout or "")
    except Exception:
        return False


def main():
    kakao_exe = next((p for p in KAKAO_CANDIDATES if os.path.exists(p)), "")
    if not kakao_exe:
        sys.exit(0)

    # 부팅 직후 Proton VPN이 먼저 기동되어 WireGuard 터널을 맺고 인터넷이 열릴 때까지 최대 60초 대기
    # (처음 4초는 Proton VPN 서비스/킬스위치 초기화 대기)
    time.sleep(4.0)
    deadline = time.monotonic() + 60.0
    while time.monotonic() < deadline:
        if is_proton_wireguard_up() and has_internet_connection():
            time.sleep(1.5)  # DNS 및 라우팅 테이블 안정화 여유
            break
        # 만약 사용자가 킬스위치를 껐고 일반 인터넷이 이미 15초 이상 열려 있다면 통과
        if (deadline - time.monotonic()) < 45.0 and has_internet_connection():
            break
        time.sleep(1.0)

    subprocess.Popen([kakao_exe, "-bystartup"], close_fds=True)
    sys.exit(0)


if __name__ == "__main__":
    main()
