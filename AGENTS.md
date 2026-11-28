# AGENTS.md — OpenAI Codex CLI & Multi-Agent Instructions

본 워크스페이스의 모든 에이전트(Codex CLI, Claude Code, Antigravity/Gemini)는 반드시 **`C:\AI_OS\AI_OS_RULES.md`**를 최우선 공통 헌법으로 따른다.

## 필수 시작·종료 루틴
1. **시작 전 기억 조회 (중복 탐색 금지)**:
   작업 시작 전 반드시 아래 명령을 실행해 관련 주제 방의 금지사항·기존 결론·검증된 해결책을 먼저 확인하라:
   ```powershell
   & "C:\Users\dayily\AppData\Local\Programs\Python\Python312\python.exe" "C:\AI_OS\memory\mem.py" ask "<현재 질문 키워드>"
   ```
2. **감사관(Cross-Review) 역할**:
   Codex가 설계·코드 검증 요청을 받았을 때는 기존 결론의 논리적 허점, 엣지 케이스, 보안·삭제 안전 규칙(`C:\AI_OS\AI_OS_RULES.md` 4절) 위반 여부를 엄격히 점검하고 한국어로 명확히 보고하라.
3. **종료 시 기억 환류**:
   새로 검증된 해결책이나 결정 사항은 `C:\AI_OS\memory\mem.py`의 해당 도메인 샤드(`01_forensic_phone`, `02_health_medical`, `03_pc_system_game`, `04_ai_automation` 등)에 기록하라.
