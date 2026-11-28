# AI_OS 통합 지휘 규칙서 (AI_OS_RULES.md) — v3.0 풀스택 표준 (Kilo 메인)
> 적용 대상: **Kilo Desktop (메인 UI: ChatGPT 구독 + Ollama `qwen3.5:9b`) · ChatGPT Work · Claude 데스크탑/Code · Antigravity (`GEMINI.md`) · Aside**
> 유일한 장기기억(SSOT): `C:\AI_OS\memory\mem.py` (`WD_BLACK SN850X 2TB NVMe SSD` 주제별 물리 분할 DB)
> *(Open WebUI · Cherry Studio는 2026-11-28부로 공식 폐기/제외됨)*

---

## 1. 하드웨어 기준선 및 최적 로컬 모델 배정 `[확인됨/사실]`
- **사양**: `AMD Ryzen 5 7600 (6C)` / `32GB RAM` / `AMD Radeon RX 6800 (16GB VRAM)` / `WD_BLACK SN850X 2TB SSD`
- **로컬 Ollama (`http://127.0.0.1:11434`) 상시 역할**:
  1. **임베딩/검색**: `bge-m3:latest` (VRAM ~1.2GB, 0.1초 벡터 검색)
  2. **사서(압축·분류·태깅·Aside 기본 웹보조)**: `qwen3.5:9b` (VRAM ~6.5GB, 한국어 고속, 클라우드 토큰 0)
  3. **로컬 심층 추론**: `gemma4:26b-a4b-it-qat` (MoE 26B/활성 4B, 16GB VRAM 내 초고속 구동) 또는 `qwen3.8:27b-q4_K_M`

---

## 2. 기억 단일화(SSOT) 및 토큰 절약 절대 규칙
1. **클라우드 자체 메모리 의존 금지**: Claude·ChatGPT·Gemini 각자의 클라우드 메모리에 의존하면 기억이 4조각으로 찢어지므로, 모든 확정 사실·금지사항·해결책은 반드시 **`C:\AI_OS\memory\mem.py`**에만 기록한다.
2. **작업 시작 전 선(先)조회 의무 (중복 조사 원천 차단)**:
   - 과거 대화를 길게 읽거나 무작정 폴더 탐색을 시작하지 말고, 반드시 먼저 아래 명령으로 **해당 주제 방(`domains\<주제>`)의 핵심 기억 5줄만** 가져온다:
     ```powershell
     & "C:\Users\dayily\AppData\Local\Programs\Python\Python312\python.exe" "C:\AI_OS\memory\mem.py" ask "작업 핵심 키워드"
     ```
3. **작업 종료 시 증류 저장 의무**:
   - 사용자 금지·범위 지시 → `mem.py add-directive --domain <방> --quote "<원문 그대로>"` (요약 금지)
   - 확정 결론 → `mem.py add-conclusion --domain <방> --topic "<주제>" --statement "<결론>" --evidence "<근거>"` (기존 결론 변경 시 `--supersedes <ID>` 필수)
   - 오류 해결책 → `mem.py add-fix` 또는 `mem.py distill "<증상·원인·해결 요약>"` (로컬 AI가 자동 분류)
4. **단기 세션 회전**: 한 채팅창이 10~15턴을 넘어가면 누적 문맥 토큰이 급증하므로, 핵심만 `mem.py`에 저장한 뒤 새 대화(`+ New Conversation` / 새 터미널 세션)로 전환한다.

---

## 3. 쿼터(5시간/주간 제한) 방어용 작업별 라우팅 표

| 작업 유형 | 1순위 담당 | 2순위(쿼터 소진·교차검증 시) | 호출/실행 수단 |
|---|---|---|---|
| 기억 검색 · 대화 요약 · 프라이빗 문서 분류 | **로컬 AI** (`qwen3.5:9b` + `bge-m3`) | 로컬 `gemma4:26b-a4b-it-qat` | `python C:\AI_OS\memory\mem.py` (토큰 0) |
| 로컬 파일 조작 · 포렌식 스크립트 · 시스템 구축 | **Antigravity 데스크탑** 또는 **Claude Code** | 서로 즉시 바통 터치 (`mem.py` 공유) | 로컬 앱 또는 `python C:\AI_OS\bin\orchestrate.py` |
| 아키텍처 난제 · 치명적 버그 제2의견(감사관) | **ChatGPT (`codex` CLI)** | **Claude (`claude` CLI)** | `orchestrate.py --to codex --query "..."` |
| 대용량(1M+) 코드·로그 분석 · 멀티모달 리서치 | **Gemini / Antigravity (`gemini` CLI)** | 로컬 `forensic_kit.py` 선추출 후 전달 | `orchestrate.py --to gemini --query "..."` |
| 로그인된 웹 서비스 조작 · 일상 웹 자동화 | **Aside 브라우저** (기본: 로컬 Ollama) | 난이도 높을 때만 Aside 내 Claude/ChatGPT OAuth 전환 | Aside 직접 명령 또는 `orchestrate.py --to aside` |

---

## 4. 불변 안전 경계 (모든 에이전트 공통)
- 스마트폰·포렌식 원본 증거 수정·이동·삭제 절대 금지.
- 10GB 이상 폴더·설치된 게임 삭제 시 반드시 대상·남길 항목 표 제시 후 `C:\_삭제대기\날짜\` 이동 먼저 수행 (영구 삭제는 사용자 확정 후에만).
- 비밀번호·인증번호·결제 승인·Windows 보안(UAC) 설정 변경은 에이전트가 우회하지 않고 사용자가 직접 승인한다.
