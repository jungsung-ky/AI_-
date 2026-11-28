# [03_pc_system_game] PC 시스템·보안·계정·게임 환경 — 핵심 기억 카드 (≤40줄)
> 자동 갱신: 2026-11-27 19:13:43 | 설명: 데스크탑 계정(dayily/jsksniper/game), Windows Defender 보안·캡처 설정, Steam/EA/솔로 게임 설치 및 세이브 경로

## 1. 절대 지시·금지 원문 (요약 없음)
- `[D4]` (2026-11-27) "지금 프로톤 vpn이 컴퓨터 재부팅시 연결이 자동으로 안돼. 카카오톡도 마찬가지야. 고쳐. 원래 기록 찾아서. 메모리 상주하는 에이전트는 명령실행중이고 작업중에만 백그라운드 허용하고, 작업 마치면 즉시 종료해. 그렇게 모든 프로그램 바꿔."
- `[D3]` (2026-11-26) "카톡, 프로톤 vpn은 당장 복구해 (백그라운드 정리 및 시작프로그램 제외 대상: 스팀, 게임 관련, 윈도우 필수, AMD 아드레날린, 카카오톡, Proton VPN 유지)"
- `[D2]` (2026-11-24) "god of war 는 제외야."
- `[D1]` (2026-11-24) "game 계정에 게임 설치된거 지우지 않고. daily 계정에서 바탕화면 아이콘 실행하면 이어서 그대로 할수 있게 만들어."

## 2. 확정 결론 (새 증거 없이 번복 금지)
- `[C3]` **부팅 시작프로그램 및 게임용 메모리 최적화 구성**: 부팅 자동실행은 AMD Adrenalin(StartCN/StartDVR), 카카오톡(Talk), Proton VPN만 유지하고 Aside, Claude, Ollama, AI_OS_worker, AG_Control_Bridge, EA Desktop, Notion, Gemini, Chrome/Edge 백그라운드 상주, OneDrive, Simple Sticky Notes, AppleDevices 자동실행은 비활성화함(백업: C:\AI_OS\backups\startup_20261126) [확인됨/사실] | 근거: HKCU Run, StartupApproved, AppModel SystemAppData, Startup 폴더 점검 및 가용 RAM 16.71GB -> 23.10GB 확인
- `[C2]` **검은 신화 오공 비공식 토렌트 위험성**: 검은 신화 오공은 Denuvo 적용으로 정식 일반 크랙/리팩이 없으며 MEGAZIP 등 700MB대 압축파일은 Ren'Py 위장 실제 악성코드(Wacapew)임 [확인됨/사실] | 근거: Defender Event 1116/1117 Program:Win32/Wacapew.A!ml 및 ZIP 내부 더미 패딩 판독
- `[C1]` **데스크탑 Windows 계정 및 보안 구조**: 현재 로그인 계정은 dayily(일반 표준 계정)이고 관리자 계정은 jsksniper로 분리됨. 게임을 관리자 권한으로 실행하면 jsksniper 컨텍스트로 넘어가 실행 무반응 또는 세이브 경로 꼬임 발생 [확인됨/사실] | 근거: whoami=dayily, net localgroup administrators=jsksniper

## 3. 검증된 해결책·PC 상태 사전 (중복 조사 금지)
- `[F2]` **재부팅 시 Proton VPN 서버 자동연결 안 됨 및 카카오톡 자동로그인 실패** → 원인: Proton VPN UserSettings.json의 IsAutoConnectEnabled=false로 트레이만 실행되었고, Advanced Kill Switch가 VPN 연결 전 인터넷을 차단한 상태에서 카카오톡이 먼저 기동(19:00:41)되어 로그인 통신이 차단됨 → 해결: UserSettings.json IsAutoConnectEnabled=true 적용 및 HKCU Run Talk를 start_kakao_after_vpn.pyw(WireGuard 터널·인터넷 개통 확인 후 KakaoTalkUI -bystartup 실행 뒤 즉시 종료)로 전환
- `[F1]` **게임(스파이더맨 2 등) 수동 저장 불가(Documents 쓰기 오류) 및 캡처 도구(SnippingTool) 스크린샷 자동 저장 안 됨** → 원인: Windows Defender 제어된 폴더 액세스(EnableControlledFolderAccess=1)가 Documents 및 Pictures 폴더 쓰기를 차단(Event ID 1123) → 해결: 관리자 PowerShell에서 Add-MpPreference -ControlledFolderAccessAllowedApplications 로 해당 exe 허용 등록, 게임은 일반 더블클릭으로 실행
