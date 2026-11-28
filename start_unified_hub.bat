@echo off
title AI_OS Unified Hub Launcher
echo [1/4] Ollama (RX 6800 Vulkan) 시작 중...
start "Ollama Vulkan Server" /min cmd /c "C:\AI_OS\start_ollama_vulkan.bat"
timeout /t 3 /nobreak >nul

echo [2/4] Roampal 장기기억 서버 시작 중...
start "Roampal Memory" /min "C:\AI_OS\roampal_venv\Scripts\roampal.exe" start

echo [3/4] Open WebUI (http://127.0.0.1:8080) 시작 중...
start "Open WebUI" /min cmd /c "cd /d C:\AI_OS\chat && call start_chat.bat"

echo [4/4] Cherry Studio 실행 중...
start "" "C:\Users\dayily\AppData\Local\Programs\Cherry Studio\Cherry Studio.exe"
echo 완료! 모든 로컬 허브가 시작되었습니다.
timeout /t 3 /nobreak >nul
