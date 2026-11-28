@echo off
title AI_OS Ollama Server (RX 6800 Vulkan)
set OLLAMA_VULKAN=1
set OLLAMA_HOST=127.0.0.1:11434
set OLLAMA_ORIGINS=*
set OLLAMA_KEEP_ALIVE=10m
set OLLAMA_CONTEXT_LENGTH=16384
set OLLAMA_NUM_PARALLEL=1
set OLLAMA_MAX_LOADED_MODELS=2
"C:\Users\dayily\AppData\Local\Programs\Ollama\ollama.exe" serve
pause
