# [04_ai_automation] 로컬 AI 개인비서·다중 에이전트 협업 — 핵심 기억 카드 (≤40줄)
> 자동 갱신: 2026-11-28 18:17:30 | 설명: AI_OS, Antigravity, Claude, Gemini, Aside 연동, 토큰 절감 기억 아키텍처 및 자동화 스크립트

## 1. 절대 지시·금지 원문 (요약 없음)
- `[D3]` (2026-11-28) "니가 묻지말고 자동으로 여기 채팅내용 기억하면서 넘겨. 새 채팅창 전환까지 자동으로"
- `[D2]` (2026-11-28) "이 목적은 1. 기억 ai, 2. 개인 맞춤형 프롬프트엔지니어링 ai 개발에 있어. 이를 구현하기 위해 우선 중구 난방인 이 pc 작업환경부터 고쳐. 누가 하면 좋을지 생각해봐? gpt 혹은 codex로 전환해서 할지 계획 짜서 이 pc 제어할 준비만 우선해."
- `[D1]` (2026-11-24) "어떤 일을 할때 마다. 기존 대화를 읽느라 토큰 낭비하면 안돼. 통합 기억 db에서 또 세분화 해서 프로젝트나 주제별로 나눠서 저장하는 구조로 만들어 mcp 서버 말고"

## 2. 확정 결론 (새 증거 없이 번복 금지)
- `[C6]` **2026-11-28 외부 AI 결론 저장 및 작업환경 정리 담당**: Antigravity 통합안(Cherry Studio/Roampal/Open WebUI 개조), GPT 보고서 v1.0(프롬프트AI+기억AI, Dria mem-agent 포크, LongMemEval/A-B-C-D 평가), GPT 온보딩 브리프를 원문 저장. MCP 기반 제안은 지시 D1('mcp 서버 말고')과 충돌해 미채택·재확인 대상. 작업환경 정리 실행은 Claude Code(guard_delete 훅·intent_log 적용), Codex는 단계별 read-only 감사, 한도 시 checkpoint로 Codex 인계. 오케스트레이터 5곳 분산(aios/orchestrate/command_center/바탕화면 sync bridge/AG_Control bridge 예약작업) 확인, git 미설치. [확인됨/사실] | 근거: C:\AI_OS\research_notes\2026-11-28_외부AI결론\00_요약_및_대조.md, C:\AI_OS\CLEANUP_PLAN_2026-11-28.md
- `[C5]` **AI_HQ 자율 오케스트레이션 마스터 플랜 v2**: Gemini 앱 설계서와 3개 동시 작업(3-Lane) 실환경을 반영해 과설계(AppContainer/5단계 FENCE/상시 MCP 데몬)를 걷어내고 [3-Lane 슬롯·경로 리스 격리 + RX 6800 Vulkan 2모델(qwen3.5:9b+bge-m3) 상주 고정(PARALLEL=1) + FTS5 0.002초 우선 검색 & 단일 memory_ssot.db(WAL) + 0-토큰 verify.py/quota_guard.py + 고위험 한정 codex read-only 1회 감사] 구조로 v3.0 개정 및 Google 문서 새 탭(t.5y5jg8tr67om) 동기화 완료 [확인됨/사실] | 근거: C:\Users\dayily\Desktop\AI_HQ\AI_HQ_MASTER_PLAN_v2.md, https://docs.google.com/document/d/1INOFCh1tTpT2acasjjH3zRh-Z87WZ19iFNhdgQafHwk/edit?tab=t.5y5jg8tr67om
- `[C3]` **가져오기 화면 직접 확인 및 사용자 정정**: 사용자는 가져오기를 한 적 없다고 명확히 말함. 2026-11-25 약 04:23 KST 원격 GUI로 데스크톱 설정-가져오기 직접 확인: 가져오기 동기화 유지 켜짐, 모든 카테고리, Claude Code 2026-11-25 03:28 가져오기 기록 총42개(지침3 스킬3 훅2 세션34), 훅2 검토필요. 기능을 시작한 주체와 최초 동기화 활성화 경위는 미확인. 화면을 열어 확인만 했으며 토글이나 가져오기 실행버튼을 누르지 않음. [확인됨/사실] | 근거: 사용자 2026-11-25 04:20 발언, 원격 데스크톱 설정-가져오기 화면 직접 판독
- `[C2]` **신규 OpenAI 계정 로그인 직후 Codex에서 Claude 대화가 표시된 경로**: 2026-11-25 03:28 KST Codex의 외부 에이전트 가져오기가 실행되어 현재 Windows 프로필의 .claude/projects JSONL 34개가 로컬 Codex 채팅 34개로 생성됨. Codex 앱 목록과 가져오기 원장의 스레드 ID가 일치하며 별도로 조회한 ChatGPT 기록에는 해당 항목이 없었음. 가져오기를 시작한 UI 동작은 미확인. 앱 설정의 Import에서 가져오기 기록과 자동 업데이트를 볼 수 있음. [확인됨/사실] | 근거: 로컬 .codex/external_agent_session_imports.json, state_5.sqlite, logs_2.sqlite의 externalAgentConfig/import, Codex·ChatGPT 기록 목록, https://developers.openai.com/codex/import
- `[C1]` **AI 기억 저장소 및 역할 분업 아키텍처**: WD_BLACK SN850X 2TB SSD의 C:\AI_OS\memory\domains 아래 주제별 독립 shard.db + card.md로 물리 분리하고 MCP 서버 없이 직독·bge-m3 검색 사용. 웹 자동화는 Aside, 로컬/포렌식 실행은 Antigravity, 심층 반론은 Claude로 분담 [확인됨/사실] | 근거: C:\AI_OS\memory\00_ROUTER.json 및 mem.py

## 3. 검증된 해결책·PC 상태 사전 (중복 조사 금지)
- `[F7]` **긴 채팅 누적 및 중복 재조사로 인한 토큰 낭비와 Kilo 모델 컨텍스트 길이 초과 오류** → 원인: 대화 턴 수 증가에 따른 컨텍스트 윈도우 과부하 및 불필요한 반복 작업 발생 → 해결: 대화 길이 제한 (15~20턴) 자동 핸드오프 도입 및 중복 재조사 차단 기능 적용
- `[F6]` **미사 녹음 전사 작업 시 특정 구간 누락 발생** → 원인: beam_size=1 설정으로 인한 청크 분할 방식의 한계 → 해결: beam_size=1 테스트 완료 후 전체 누락 없는 전사 실행 및 문제 구간 처리
- `[F5]` **Cherry Studio 대신 kilo 사용 요청 및 Cherry Studio 실행 오류 해결** → 원인: 사용자 선호도 변경에 따른 도구 전환 필요 및 Cherry Studio.exe 누락 문제 발생 → 해결: Cherry Studio 재설치 완료 후 현재 구성 유지, kilo 전환 시점 대기
- `[F4]` **파일 업로드 및 요약 제공 완료, 작업 계획 문서화 완료** → 원인: 로컬 AI 개인비서 환경에서의 작업 흐름 정리 및 상태 업데이트 필요 → 해결: 작업 준비 완료 및 향후 계획 문서를 자동화 스크립트나 기억 아키텍처에 저장
- `[F3]` **V3.0 AI_OS 스택 확정 및 긴 채팅창 자동 전환** → 원인: Cherry Studio/Open WebUI 폐기, Kilo Desktop(ChatGPT+qwen3.5:9b) 메인 및 VS Code Claude Code(jetaimejsk@proton.me) 연동 완료 → 해결: 핵심 내용을 mem.py에 저장 후 AG_Control로 Antigravity + New Conversation 클릭 및 mem.py ask 자동 인계
- `[F2]` **PowerShell에서 aside guide가 출력 없이 종료됨** → 원인: Get-Command aside -All 확인 결과 데스크톱 GUI Aside.exe가 CLI보다 PATH에서 먼저 선택됨 → 해결: Aside CLI의 전체 경로를 사용해 guide 및 repl 실행
- `[F1]` **로컬 AI 에이전트(sync_agent, bridge, aios, ollama) 및 앱 백그라운드 상주로 인한 메모리 점유** → 원인: while True 무한 루프 상주 및 Ollama 기본 5분 모델 상주, 스토어/브라우저 백그라운드 실행 허용 → 해결: ollama_ondemand.py 도입(작업 시에만 기동 후 keep_alive=0 언로드 및 ollama.exe 즉시 종료), sync_agent/aios 1회 실행 후 즉시 종료, bridge.py 로그온 트리거 제거 및 15초 유휴 시 자동 종료, 브라우저/스토어 앱 백그라운드 상주 비활성화
