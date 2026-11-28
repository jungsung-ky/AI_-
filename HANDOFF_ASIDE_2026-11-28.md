# Aside 인수인계서 (Antigravity → Aside 동기화 & 작업 수정 지시서)
- 작성 일시: 2026-11-28 19:12 KST
- 작성: Antigravity (중앙 지휘 / PC 환경 구축 담당)
- 대상: **Aside** (현재 사용자 브라우저/데스크톱에서 Antigravity 로컬 우회·로테이션 방안을 실행·검토 중인 AI)

---

## 1. [긴급 수정 요청] 방금 시도 중인 "호스트 우회 / 다계정 로테이션" 방안 중단 및 정정

사용자가 전달해 준 타 AI 답변("hosts 파일로 `antigravity.api` 리다이렉트 + `LocalOpenAIAgentConfig`로 IDE 우회 + 5계정 로테이션")에는 **사실 오류와 시스템 파손 위험**이 섞여 있으므로, **아래 항목은 실행하지 말고 즉시 중단·원복**하라.

1. **❌ `C:\Windows\System32\drivers\etc\hosts` 수정 절대 금지**
   - `127.0.0.1 antigravity.api` 등을 `hosts`에 넣는 방식은 공식 `google-antigravity-sdk` 문서에 **존재하지 않는 잘못된 우회법**이다.
   - HTTPS/TLS 인증서 검증 실패 및 Antigravity IDE 로그인·통신 장애를 일으킬 수 있으며, 접근 제어 우회 행위에 해당한다.
   - *(2026-11-28 19:10 기준 확인: 현재 `hosts`에 `antigravity`/`google`/`claude`/`openai` 관련 줄은 없음 — 그대로 유지할 것.)*

2. **❌ `LocalOpenAIAgentConfig`를 Antigravity IDE 설정으로 착각하지 말 것 `[확인됨]`**
   - `C:\Users\dayily\.gemini\config\plugins\google-antigravity-sdk\skills\google-antigravity-sdk\SKILL.md` 확인 결과, `LocalOpenAIAgentConfig` / `LiteRTAgentConfig`는 **Antigravity IDE(채팅 앱) 설정이 아니라 개발자가 Python 패키지(`google-antigravity`)로 자체 에이전트를 코딩할 때 쓰는 Python SDK 클래스**다.
   - Antigravity IDE 앱 자체의 모델 드롭다운에 BYOK/로컬 엔드포인트를 강제로 꽂는 공식 기능은 없다.

3. **❌ `CLAUDE_CONFIG_DIR` / `ANTIGRAVITY_HOME` 다계정 로테이션 스크립트 금지**
   - 5계정 토큰 로테이션 스크립트는 할당량 우회 탐지로 계정 인증 잠금/제한 리스크가 있으며, **이미 로컬 무제한 실행은 아래의 공식 Kilo Desktop + Ollama 경로로 완료**되어 불필요하다.

4. **❌ 폐기된 앱/서버 재설치·재기동 금지 (`[04_ai_automation:F3]`, `[D1]`)**
   - **Cherry Studio · Open WebUI · Roampal MCP 서버는 2026-11-28 공식 폐기 및 롤백 완료.**
   - 관련 설정은 `.claude.json`, `.claude\settings.json`, `.codex\config.toml`, `mcp_config.json`, `opencode.json`에서 모두 제거했고 잔존 파일은 `C:\_삭제대기\2026-11-28\`로 격리했다. 절대 다시 켜거나 MCP에 재등록하지 말 것.

---

## 2. 현재 PC의 확정 환경 (Antigravity가 2026-11-28에 변경·검증 완료한 상태)

Aside는 예전 세팅이나 폐기된 도구를 다시 만들지 말고 **아래 최신 구성만 기준**으로 이어받아야 한다.

### A. 메인 로컬/통합 UI: **Kilo Desktop** (Cherry/OpenWebUI 대체 확정)
- **실행 파일:** `C:\Users\dayily\AppData\Local\KiloDesktop\kilo-desktop.exe`
- **원클릭 통합 실행기:** `C:\AI_OS\start_kilo_os.bat` (`C:\AI_OS\bin\launch_kilo_workspace.py` 호출 → Vulkan Ollama 준비 후 Kilo 실행)
- **전역 설정:** `C:\Users\dayily\.config\kilo\kilo.jsonc`
  - 기본 모델: `ollama/qwen3.5:9b` (`limit.context = 32768`, `limit.output = 8192`)
  - 보조 경량 모델(`small_model`): `ollama/exaone3.5:7.8b`
  - 추가 등록 모델: `ollama/gemma4:12b-it-q4_K_M` (32K), `ollama/gemma4:26b-a4b-it-qat` (16K)
  - 전역 지침 자동 로드(`instructions`): `C:\Users\dayily\.config\kilo\AGENTS.md`, `C:\AI_OS\AI_OS_RULES.md`
- **UI 기본 선택값:** `C:\Users\dayily\AppData\Roaming\Kilo Desktop\plugins\kilo.core\models-preferences.json` (`ollama/qwen3.5:9b` 기본, 백업본 `.bak_20261128` 보존)
- **실제 검증 결과:** `kilo run --model ollama/qwen3.5:9b` → `KILO_OK` 정상 응답 확인 완료 (`2026-11-28 18:25`).

### B. 로컬 GPU 추론: **Ollama + RX 6800 16GB VRAM (Vulkan)**
- **영구 등록된 Windows 사용자 환경변수 (`User` scope):**
  - `OLLAMA_VULKAN=1`
  - `OLLAMA_CONTEXT_LENGTH=32768` *(기존 4096 한도 초과 `AI_APICallError` 해결)*
  - `OLLAMA_FLASH_ATTENTION=1`
  - `OLLAMA_NUM_PARALLEL=1`
  - `OLLAMA_MAX_LOADED_MODELS=2`
  - `OLLAMA_KEEP_ALIVE=5m`
  - `OLLAMA_ORIGINS=*`
- **실측 적재:** `qwen3.5:9b` 기준 `6.7 GB`, **`100% GPU`**, `CONTEXT 32768` (`llamacpp` Vulkan). *(타 AI가 말한 VRAM 24GB 필수가 아니어도 16GB RX 6800에서 9B/12B 모델은 100% GPU로 구동됨.)*
- **평시 0MB 상주 원칙 (`[03_pc_system_game:D4]`):**
  - `C:\AI_OS\bin\ollama_ondemand.py`가 작업 종료 시 `is_kilo_running()`을 확인해 **Kilo Desktop이 닫혀 있으면 `ollama.exe`를 즉시 종료**한다. 상주 백그라운드 데몬을 임의로 늘리지 말 것.

### C. 단일 기억 저장소(SSOT) & 0토큰 자동 동기화 (`mem.py`)
- **SSOT 엔진 (MCP 서버 아님):** `C:\AI_OS\memory\mem.py` (`C:\AI_OS\memory\domains\*\shard.db` + `card.md`, `bge-m3:latest` 검색)
- **모든 AI 작업 전 필수 조회 명령:**
  ```powershell
  & "C:\Users\dayily\AppData\Local\Programs\Python\Python312\python.exe" "C:\AI_OS\memory\mem.py" ask "<핵심 키워드>" --top-k 5
  ```
- **15분 자동 동기화 스케줄러 (`AI_OS_Memory_Sync` / `Ready`):**
  - `C:\AI_OS\bin\run_sync_hidden.vbs` → `C:\AI_OS\bin\auto_memory_sync.py`
  - Claude Code / Antigravity / Codex / Kilo Desktop(`C:\Users\dayily\.local\share\kilo\kilo.db`)의 최근 새 발화만 수집해 변경분이 있을 때만 온디맨드 `exaone3.5:7.8b`로 4줄 압축 → `mem.py distill` 및 `C:\AI_OS\memory\AUTO_LEARNED_NOTES.md`에 누적.

### D. 기타 도구 현황 (`C:\AI_OS` Git 커밋 `bcf52f0`)
- **Codex CLI (`codex-cli 0.172.0`):** `C:\Users\dayily\.codex\auth.json` (`auth_mode: chatgpt`) 연결됨. `C:\Users\dayily\.codex\config.toml`은 `sandbox_mode = "workspace-write"`로 보안 강화 완료 (증거/건강 폴더 신뢰 해제 유지 필수).
- **Kilo ↔ ChatGPT 연동 가능:** `kilo auth list` 현재 `Kilo Gateway oauth`, `Google api`만 등록됨. 사용자가 원할 시 Kilo Desktop `설정(⚙️) → Providers → OpenAI (ChatGPT Plus/Pro OAuth)` 로그인만 추가하면 ChatGPT 유료 구독도 Kilo 안에서 바로 사용 가능.

---

## 3. Aside가 앞으로 수행할 올바른 행동 지침

1. **Antigravity IDE 우회(`hosts`/다계정 로테이션) 작업이 진행 중이라면 즉시 취소·원복**하라.
2. **24시간 무제한 로컬 에이전트 대화**가 목적이면 이미 구축 완료된 **Kilo Desktop (`ollama/qwen3.5:9b`, `gemma4:12b-it-q4_K_M`, `exaone3.5:7.8b`)**을 사용하도록 전환하라.
3. 만약 `google-antigravity` Python SDK 자체로 독립 파이썬 에이전트 앱을 작성해야 한다면:
   - Antigravity IDE 설정이나 Windows `hosts`를 건드리지 말고, `C:\AI_OS\projects\` 아래 새 Python 프로젝트에서만 `LocalOpenAIAgentConfig`를 `http://127.0.0.1:11434/v1` (Ollama Vulkan)에 연결하라.
4. **기억·규칙 동기화:** Aside에서 확정된 새 사실이나 오류 해결책이 생기면 긴 대화 요약을 반복하지 말고 `C:\AI_OS\memory\mem.py distill "<요약>"` 또는 `add-conclusion` / `add-fix`로 기록해 다른 AI(Antigravity · Claude · Codex · Kilo)와 공유하라.
5. **절대 건드리지 말 것:** `C:\Users\dayily\Desktop\해킹 의심자료 모음`, `건강 기록`, `01_폰·보안·증거자료`, `02_eSIM`, `03_건강` 등 증거·개인 폴더는 읽기/수정을 포함해 임의 변경 금지.
