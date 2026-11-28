# AI_OS 전체 기억 통합 스냅샷 (자동 생성)
생성 시각: 2026-11-28 18:02:34

## 도메인: 01_forensic_phone
### 필수 지시 원문
- [D1] (2026-11-24 19:54:22) 원본 증거 파일 수정·삭제는 절대 금지하며, 대용량 .gz는 forensic_kit.py로만 조회한다.
### 확정 결론
- [C6] **Air 17e eSIM 이동 원본 재검증 2026-11-28** ([확인됨/사실], 2026-11-28 07:42:25): Air 11/18 11:18:54 및 11/25 12:02:56에 450-05 RegisteredRoaming을 원문 확인했고 11/22 07:38:44 부트스트랩 해제 후 07:38:52 홈망 전환을 실시간 로그와 sysdiagnose로 교차대조했다. D03 ZTAG1의 ZKIND0+2 합계508989바이트는 사용량 통계이며 첫 행과 마지막 행 간6분16.657초를 연속패킷전송시간으로 확정할 수 없다. 17e 11/25 슬롯2 LG450/06을 관측했다. EID중복과 타인SMS수신은 미확인. | 근거: 분석도구/live/20261128_eSIM_이동원본_재검증/정밀검토_보고서.md 및 verified_source_manifest.json
- [C5] **iOS 로그에서 eSIM 부트스트랩과 launchd 구분** ([확인됨/사실], 2026-11-25 11:06:02): bootstrap_look_up과 bootstrap_check_in은 launchd 서비스 포트 조회·등록이다. eSIM 부트스트랩은 구체적인 프로필 라벨·IsBootstrap 값과 망 등록 상태를 확인한다. 키워드만 뽑는 수집기는 no bootstrap profile의 부정을 놓칠 수 있으므로 원문 해당 줄을 대조한다. | 근거: Apple https://developer.apple.com/documentation/endpointsecurity/es_event_bootstrap_check_in_t https://developer.apple.com/documentation/endpointsecurity/es_event_bootstrap_look_up_t 및 역검증 원문 로그 대조
- [C4] **Apple 계정 잠금과 나의 찾기 복구 경로** ([확인됨/사실], 2026-11-25 10:09:15): Apple 계정 보안상 비활성화는 암호 재설정, 잠김 또는 비활성 상태에 접근 요청 버튼이 있으면 접근 요청을 사용한다. 계정 접근 요청 거부 시 구입 증명으로 기기 활성화 잠금 지원을 요청할 수 있다. 도난당한 기기 보호가 켜진 동안에는 나의 찾기를 끌 수 있다거나 초기화로 활성화 잠금이 풀린다고 안내하지 않는다. | 근거: Apple 공식 https://support.apple.com/ko-kr/102640 https://support.apple.com/ko-kr/127518 https://support.apple.com/ko-kr/120340
- [C3] **Android 셀룰러 망 등록과 일반 인터넷 접근 검증** ([확인됨/사실], 2026-11-25 09:25:52): 5G NSA/LTE 표시, 모뎀 데이터 연결, Android 기본 네트워크의 실제 일반 인터넷 도달은 각각 검증한다. 기본 망의 INTERNET과 VALIDATED를 함께 확인하고 NetworkMonitor의 HTTP·HTTPS 결과와 대조한다. IMS/MMS 연결은 기본 망과 분리해 본다. 인터페이스 바이트 증가는 앱의 연결 성공을 입증하지 않는다. | 근거: Android 공식 NetworkCapabilities https://developer.android.com/reference/android/net/NetworkCapabilities 및 5G NSA https://source.android.com/docs/core/connect/5g-nsa
- [C2] **동일 진단의 기기 오분류 방지** ([확인됨/사실], 2026-11-25 07:15:35): 진단 원본은 USB 대상 모델과 SHA-256을 대조한다. 11/25 03:23:34의 Air·17e 표기 사본은 동일 파일이다. | 근거: 사건기록/인계_최신.md 2026-11-25 07:14 계정 사건 교차 검증
- [C1] **Air 북미 부트스트랩 및 정상 개통** ([확인됨/사실], 2026-11-24 19:54:28): 2026-11-22 07:38 북미 부트스트랩(Bootstrap_ATT_US) 해제 후 LG U+ eSIM(…0133) 등록되어 Air 정상 개통 및 SHA-256 기준선 봉인 완료 | 근거: 20261122_0741_Air_개통직후_sysdiagnose / SHA256_BASELINE_20261122_0753.txt

## 도메인: 02_health_medical
### 해결 사전
- [F1] 증상: 서울아산병원 의무기록 발급(cmr-amc.kicacerti.co.kr)에서 ICT_REPORTX_SETUP.exe 설치 후에도 계속 미설치 화면으로 반복 이동 → 원인: REPORTXSvc(127.0.0.1:65432, Indy/9.00.10)는 정상 실행 중이나 최신 크롬이 외부 HTTPS -> 로컬 HTTP 루프백 통신을 차단함 + 해외 VPN 켜짐 주의 → 해결: Proton VPN 연결 해제 후 크롬 주소창 왼쪽 설정 -> 사이트 설정에서 [로컬 네트워크 액세스: 허용] 및 [안전하지 않은 콘텐츠: 허용] 변경 후 새로고침

## 도메인: 03_pc_system_game
### 필수 지시 원문
- [D4] (2026-11-27 19:13:36) 지금 프로톤 vpn이 컴퓨터 재부팅시 연결이 자동으로 안돼. 카카오톡도 마찬가지야. 고쳐. 원래 기록 찾아서. 메모리 상주하는 에이전트는 명령실행중이고 작업중에만 백그라운드 허용하고, 작업 마치면 즉시 종료해. 그렇게 모든 프로그램 바꿔.
- [D3] (2026-11-26 21:35:09) 카톡, 프로톤 vpn은 당장 복구해 (백그라운드 정리 및 시작프로그램 제외 대상: 스팀, 게임 관련, 윈도우 필수, AMD 아드레날린, 카카오톡, Proton VPN 유지)
- [D2] (2026-11-24 19:54:31) god of war 는 제외야.
- [D1] (2026-11-24 19:54:29) game 계정에 게임 설치된거 지우지 않고. daily 계정에서 바탕화면 아이콘 실행하면 이어서 그대로 할수 있게 만들어.
### 확정 결론
- [C3] **부팅 시작프로그램 및 게임용 메모리 최적화 구성** ([확인됨/사실], 2026-11-26 21:35:12): 부팅 자동실행은 AMD Adrenalin(StartCN/StartDVR), 카카오톡(Talk), Proton VPN만 유지하고 Aside, Claude, Ollama, AI_OS_worker, AG_Control_Bridge, EA Desktop, Notion, Gemini, Chrome/Edge 백그라운드 상주, OneDrive, Simple Sticky Notes, AppleDevices 자동실행은 비활성화함(백업: C:\AI_OS\backups\startup_20261126) | 근거: HKCU Run, StartupApproved, AppModel SystemAppData, Startup 폴더 점검 및 가용 RAM 16.71GB -> 23.10GB 확인
- [C2] **검은 신화 오공 비공식 토렌트 위험성** ([확인됨/사실], 2026-11-24 19:54:32): 검은 신화 오공은 Denuvo 적용으로 정식 일반 크랙/리팩이 없으며 MEGAZIP 등 700MB대 압축파일은 Ren'Py 위장 실제 악성코드(Wacapew)임 | 근거: Defender Event 1116/1117 Program:Win32/Wacapew.A!ml 및 ZIP 내부 더미 패딩 판독
- [C1] **데스크탑 Windows 계정 및 보안 구조** ([확인됨/사실], 2026-11-24 19:54:31): 현재 로그인 계정은 dayily(일반 표준 계정)이고 관리자 계정은 jsksniper로 분리됨. 게임을 관리자 권한으로 실행하면 jsksniper 컨텍스트로 넘어가 실행 무반응 또는 세이브 경로 꼬임 발생 | 근거: whoami=dayily, net localgroup administrators=jsksniper
### 해결 사전
- [F2] 증상: 재부팅 시 Proton VPN 서버 자동연결 안 됨 및 카카오톡 자동로그인 실패 → 원인: Proton VPN UserSettings.json의 IsAutoConnectEnabled=false로 트레이만 실행되었고, Advanced Kill Switch가 VPN 연결 전 인터넷을 차단한 상태에서 카카오톡이 먼저 기동(19:00:41)되어 로그인 통신이 차단됨 → 해결: UserSettings.json IsAutoConnectEnabled=true 적용 및 HKCU Run Talk를 start_kakao_after_vpn.pyw(WireGuard 터널·인터넷 개통 확인 후 KakaoTalkUI -bystartup 실행 뒤 즉시 종료)로 전환
- [F1] 증상: 게임(스파이더맨 2 등) 수동 저장 불가(Documents 쓰기 오류) 및 캡처 도구(SnippingTool) 스크린샷 자동 저장 안 됨 → 원인: Windows Defender 제어된 폴더 액세스(EnableControlledFolderAccess=1)가 Documents 및 Pictures 폴더 쓰기를 차단(Event ID 1123) → 해결: 관리자 PowerShell에서 Add-MpPreference -ControlledFolderAccessAllowedApplications 로 해당 exe 허용 등록, 게임은 일반 더블클릭으로 실행

## 도메인: 04_ai_automation
### 필수 지시 원문
- [D3] (2026-11-28 17:14:26) 니가 묻지말고 자동으로 여기 채팅내용 기억하면서 넘겨. 새 채팅창 전환까지 자동으로
- [D2] (2026-11-28 14:30:42) 이 목적은 1. 기억 ai, 2. 개인 맞춤형 프롬프트엔지니어링 ai 개발에 있어. 이를 구현하기 위해 우선 중구 난방인 이 pc 작업환경부터 고쳐. 누가 하면 좋을지 생각해봐? gpt 혹은 codex로 전환해서 할지 계획 짜서 이 pc 제어할 준비만 우선해.
- [D1] (2026-11-24 19:54:33) 어떤 일을 할때 마다. 기존 대화를 읽느라 토큰 낭비하면 안돼. 통합 기억 db에서 또 세분화 해서 프로젝트나 주제별로 나눠서 저장하는 구조로 만들어 mcp 서버 말고
### 확정 결론
- [C6] **2026-11-28 외부 AI 결론 저장 및 작업환경 정리 담당** ([확인됨/사실], 2026-11-28 14:30:47): Antigravity 통합안(Cherry Studio/Roampal/Open WebUI 개조), GPT 보고서 v1.0(프롬프트AI+기억AI, Dria mem-agent 포크, LongMemEval/A-B-C-D 평가), GPT 온보딩 브리프를 원문 저장. MCP 기반 제안은 지시 D1('mcp 서버 말고')과 충돌해 미채택·재확인 대상. 작업환경 정리 실행은 Claude Code(guard_delete 훅·intent_log 적용), Codex는 단계별 read-only 감사, 한도 시 checkpoint로 Codex 인계. 오케스트레이터 5곳 분산(aios/orchestrate/command_center/바탕화면 sync bridge/AG_Control bridge 예약작업) 확인, git 미설치. | 근거: C:\AI_OS\research_notes\2026-11-28_외부AI결론\00_요약_및_대조.md, C:\AI_OS\CLEANUP_PLAN_2026-11-28.md
- [C5] **AI_HQ 자율 오케스트레이션 마스터 플랜 v2** ([확인됨/사실], 2026-11-28 08:06:03): Gemini 앱 설계서와 3개 동시 작업(3-Lane) 실환경을 반영해 과설계(AppContainer/5단계 FENCE/상시 MCP 데몬)를 걷어내고 [3-Lane 슬롯·경로 리스 격리 + RX 6800 Vulkan 2모델(qwen3.5:9b+bge-m3) 상주 고정(PARALLEL=1) + FTS5 0.002초 우선 검색 & 단일 memory_ssot.db(WAL) + 0-토큰 verify.py/quota_guard.py + 고위험 한정 codex read-only 1회 감사] 구조로 v3.0 개정 및 Google 문서 새 탭(t.5y5jg8tr67om) 동기화 완료 | 근거: C:\Users\dayily\Desktop\AI_HQ\AI_HQ_MASTER_PLAN_v2.md, https://docs.google.com/document/d/1INOFCh1tTpT2acasjjH3zRh-Z87WZ19iFNhdgQafHwk/edit?tab=t.5y5jg8tr67om
- [C3] **가져오기 화면 직접 확인 및 사용자 정정** ([확인됨/사실], 2026-11-25 04:21:46): 사용자는 가져오기를 한 적 없다고 명확히 말함. 2026-11-25 약 04:23 KST 원격 GUI로 데스크톱 설정-가져오기 직접 확인: 가져오기 동기화 유지 켜짐, 모든 카테고리, Claude Code 2026-11-25 03:28 가져오기 기록 총42개(지침3 스킬3 훅2 세션34), 훅2 검토필요. 기능을 시작한 주체와 최초 동기화 활성화 경위는 미확인. 화면을 열어 확인만 했으며 토글이나 가져오기 실행버튼을 누르지 않음. | 근거: 사용자 2026-11-25 04:20 발언, 원격 데스크톱 설정-가져오기 화면 직접 판독
- [C2] **신규 OpenAI 계정 로그인 직후 Codex에서 Claude 대화가 표시된 경로** ([확인됨/사실], 2026-11-25 04:00:02): 2026-11-25 03:28 KST Codex의 외부 에이전트 가져오기가 실행되어 현재 Windows 프로필의 .claude/projects JSONL 34개가 로컬 Codex 채팅 34개로 생성됨. Codex 앱 목록과 가져오기 원장의 스레드 ID가 일치하며 별도로 조회한 ChatGPT 기록에는 해당 항목이 없었음. 가져오기를 시작한 UI 동작은 미확인. 앱 설정의 Import에서 가져오기 기록과 자동 업데이트를 볼 수 있음. | 근거: 로컬 .codex/external_agent_session_imports.json, state_5.sqlite, logs_2.sqlite의 externalAgentConfig/import, Codex·ChatGPT 기록 목록, https://developers.openai.com/codex/import
- [C1] **AI 기억 저장소 및 역할 분업 아키텍처** ([확인됨/사실], 2026-11-24 19:54:34): WD_BLACK SN850X 2TB SSD의 C:\AI_OS\memory\domains 아래 주제별 독립 shard.db + card.md로 물리 분리하고 MCP 서버 없이 직독·bge-m3 검색 사용. 웹 자동화는 Aside, 로컬/포렌식 실행은 Antigravity, 심층 반론은 Claude로 분담 | 근거: C:\AI_OS\memory\00_ROUTER.json 및 mem.py
### 해결 사전
- [F3] 증상: V3.0 AI_OS 스택 확정 및 긴 채팅창 자동 전환 → 원인: Cherry Studio/Open WebUI 폐기, Kilo Desktop(ChatGPT+qwen3.5:9b) 메인 및 VS Code Claude Code(jetaimejsk@proton.me) 연동 완료 → 해결: 핵심 내용을 mem.py에 저장 후 AG_Control로 Antigravity + New Conversation 클릭 및 mem.py ask 자동 인계
- [F2] 증상: PowerShell에서 aside guide가 출력 없이 종료됨 → 원인: Get-Command aside -All 확인 결과 데스크톱 GUI Aside.exe가 CLI보다 PATH에서 먼저 선택됨 → 해결: Aside CLI의 전체 경로를 사용해 guide 및 repl 실행
- [F1] 증상: 로컬 AI 에이전트(sync_agent, bridge, aios, ollama) 및 앱 백그라운드 상주로 인한 메모리 점유 → 원인: while True 무한 루프 상주 및 Ollama 기본 5분 모델 상주, 스토어/브라우저 백그라운드 실행 허용 → 해결: ollama_ondemand.py 도입(작업 시에만 기동 후 keep_alive=0 언로드 및 ollama.exe 즉시 종료), sync_agent/aios 1회 실행 후 즉시 종료, bridge.py 로그온 트리거 제거 및 15초 유휴 시 자동 종료, 브라우저/스토어 앱 백그라운드 상주 비활성화
