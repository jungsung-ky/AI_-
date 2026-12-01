# 새 채팅창 즉시 인계서 (2026-12-01 17:38 KST)

- **작성 출처:** 이전 채팅창(`575af1bf-0336-45f9-a8a1-13f1cc95dbca`) 종료 인계본
- **다음 채팅창 핵심 목표 (사용자 지시 원문):**
  > *"이제 한도 돌아왔으면 새로운 채팅창에서 인계하고 `agent tv`라는 곳에 ai들 대기 상태로 참여하게 할거니까 그렇게 알고만 있어"*

---

## 1. 새 채팅창에서 첫 번째로 읽을 파일 3개 (중복 조사 금지)
1. **전체 경위·오픈소스 검증·설계 아카이브:** `C:\AI_OS\AI_OS_전체흐름_및_연구기록_2026-11-28.md`
2. **GPT Codex의 Kilo Desktop 정밀 진단 보고서:** `C:\AI_OS\reports\codex_kilo_diag_20261128.md`
3. **공통 규칙 및 기억 조회:** `C:\AI_OS\AI_OS_RULES.md` 및 `python C:\AI_OS\memory\mem.py ask "agent tv kilo"`

---

## 2. 직전 세션에서 확인 완료된 핵심 기술 사항 (`[확인됨]`)
1. **`agent-tv` MCP 서버 설치 확인됨:**
   - Antigravity MCP 목록에 `# agent-tv` (`open_url`, `read_page`, `click`, `window_read`, `window_click`, `window_type`, `show_viewer`, `stop` 등)가 이미 등록되어 있음.
2. **Kilo Desktop `"Loading models..."` 원인 규명 완료 (`codex_kilo_diag_20261128.md`):**
   - `models-preferences.json`의 `recent` 배열에 8개 항목이 들어가 설치본 스키마 제한(`app.js:3959`, `recent: _.array(Pa).max(5)`)을 초과해 `Invalid state for domain object "kilo.core/models"`가 발생했었음 (`20:07` 초기화 후 `127.0.0.1:4096` 정상 복구 및 `kilo/openai/gpt-6.2-sol` Gateway 동작 확인됨).
   - 주의: 향후 `models-preferences.json` 수정 시 `recent`는 **반드시 5개 이하**로 유지할 것.
3. **현재 로컬/기억 표준 유지:**
   - **기억 SSOT:** `C:\AI_OS\memory\mem.py` (MCP 기억 서버 미사용 `D1`, 15분 스케줄러 `AI_OS_Memory_Sync` 가동).
   - **로컬 LLM:** `Ollama` (`RX 6800 16GB Vulkan`, `OLLAMA_CONTEXT_LENGTH=32768`, 평시 미실행 `D4` 원칙 준수).
   - **폐기 확정:** `Cherry Studio`, `Open WebUI`, `Roampal MCP`, `hosts` 우회, 다계정 로테이션.
