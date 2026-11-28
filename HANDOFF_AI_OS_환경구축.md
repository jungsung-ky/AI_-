# AI_OS 데스크탑 환경구축 인계 (2026-11-22)

이전 채팅에서 확인한 사실만 적었다. 표기: [확인됨] 명령 결과·파일로 확인 / [추정 n%] / [미확인] / 판독 안함 = 열어 보지 않음.

## 1. C:\AI_OS 현재 구조 [확인됨: 2026-11-20 목록]
- `bin\aios.py`: CEO 명령 → 부사장(hq) 업무 분해(JSON) → 역할별 실행 → 최종 보고 → `projects\<이름>\facts.jsonl` 기록. 명령: new / ceo / worker [--once] / fact / search
- `config\roles.json`: Ollama `http://127.0.0.1:11434/api/generate`
  - hq(부사장) qwen3.8:27b-q4_K_M / analyst(임원) gemma4:26b-a4b-it-qat / critic(부장)·quick(사원) qwen3.5:9b / extract(노동 담당) gemma4:12b-it-q4_K_M
- `chat\`: Open WebUI(venv), `start_chat.bat`, 데이터 `chat\data`
- `inbox\`, `inbox_done\`, `logs\aios.log`, `projects\test\facts.jsonl`, `start_worker.bat`

## 2. 해결한 것
- **Open WebUI 접속 거부**: 서버는 127.0.0.1(IPv4)에만 열리는데 브라우저가 `localhost`를 ::1(IPv6)로 먼저 시도. `chat\start_chat.bat` 9번째 줄을 `start "" http://127.0.0.1:8080`으로 수정함 [확인됨]. 이후 8080 응답 200 확인.

## 3. 미완료 항목 (우선순위 순)
1. ~~inbox BOM 문제~~ **완료 2026-11-22 22:50** [확인됨]: aios.py 16·119·149줄 `utf-8` → `utf-8-sig`. 백업 `bin\aios.py.bak_20261122`. 문법 검사 통과, selftest_001.txt 첫 줄 인식 False→True. (원래 내용:) `inbox_done\selftest_001.txt` 첫 바이트가 EF BB BF(UTF-8 BOM). `process_inbox()`가 `encoding="utf-8"`로 읽어 첫 줄이 `\ufeffPROJECT:`가 되고 SKIP됨. 수정안: aios.py의 `read_text(encoding="utf-8")` → `"utf-8-sig"` (inbox 읽기, ceo 명령 파일 읽기). **사용자 승인 후 수정**.
2. ~~ceo test~~ **완료 2026-11-22 22:59** [확인됨]: inbox\selftest_002.txt → worker --once 265초, 로그 OK, `projects\test\reports\20261122_225529_CEO.md` 생성, 답 "AI_OS 큐 정상" (뒤에 "[미확인] 0%" 표기가 붙음: 프롬프트가 표기를 강제해서, 사소함). Open WebUI도 같은 날 22:53 켜서 200 확인. (원래 내용:) `projects\test\outputs`, `reports` 없음. BOM 수정 후 실행.
3. ~~워커 자동 시작 바로가기 없음~~ **완료 2026-11-24 06:20** [확인됨]: 시작프로그램에 `AI_OS_worker.lnk` 등록(대상 `pythonw.exe "C:\AI_OS\bin\aios.py" worker`, 작업 폴더 `C:\AI_OS`, 창 없음). 워커 실행 확인: PID 5360, `logs\aios.log` 06:12 `worker start`. 고장났던 시작프로그램 `start_worker.bat`(`%~dp0`로 bin을 못 찾음)은 `start_worker.bat.broken_20261124`로 이름만 바꿈. 바탕화면 `start_worker.bat.lnk`가 가리키던 없는 파일 `C:\AI_OS\start_worker.bat`을 06:20에 새로 만듦(수동 실행용, 창 보임). (원래 내용:) 시작프로그램에 `Ollama.lnk`, `AG_Control_Bridge.lnk`만 있음.
4. Open WebUI 기본 모델 고정(제안만 함, 미실행).

## 4. 성능·자원 [확인됨: 2026-11-20 측정]
- RAM 31.1GB 중 여유 0.8~1.6GB. 최대 사용: llama-server 18.4GB(qwen3.8 27B), Antigravity 23개 프로세스 3.1GB(관련 MCP·sidecar 41개), claude 14개 2.7GB
- qwen3.8 27B는 VRAM 13.5GB 사용. 응답이 매우 느림 → 일상용은 qwen3.5:9b 권장 [추정 85%]
- Antigravity 스킬 195개, 커스터마이징 토큰 예산 156% 초과(44개 제외됨) → 불필요 플러그인 끄기 제안(미실행)

## 5. 확인된 사실 (오해 방지)
- Claude 모델은 로컬 실행 불가 [확인됨]
- Antigravity의 GPT-OSS 120B는 Google 서버 할당량 모델("Claude and GPT models" 한도). 로컬 Ollama에 연결 불가 [확인됨: 설정 화면]
- gpt-oss-120b 공식 권장은 80GB GPU 1장. 소비자 GPU 최대 32GB [확인됨: Hugging Face 모델 카드]
- Windows Ollama AMD 공식 지원은 RX 7000 시리즈만. RX 6800 이하는 Vulkan 경로 [확인됨: docs.ollama.com/gpu]
- 1,000만 원 장비 투자는 보류 권고 (`C:\AI_OS\reports\AI 테스터 검증과 수입 경로.md`)

## 6. 계정·권한 [확인됨]
- 로컬 계정: dayily(표준), game(표준), jsksniper(관리자), Administrator(비활성)
- FC 27 실행 오류(2026-11-21 17:24~): 게임 업데이트(17:07) → 안티치트 설치 파일 갱신(17:23) → EA Javelin 안티치트 오류 5회 → EA 앱 멈춤. game 계정이 표준이라 안티치트 재설치에 관리자 권한 필요 [추정 55%]. 해결안: EA 앱 바로가기에 "관리자 권한으로 실행" 체크(사용자가 직접). 결과 미확인.

## 7. 다른 자료 위치 (폴더 이름만 확인, 내용 판독 안함)
> **2026-11-22 23:30 바탕화면 정리로 아래 경로 대부분이 바뀜.** 최신 옛→새 경로 표: `Desktop\01_폰·보안·증거자료\위치변경_안내.md`. 이동 기록(되돌리기용): `Desktop\_정리대기_삭제검토_20261122\Claude_바탕화면정리_20261122\정리기록.txt`. 바탕화면에 남은 것: 해킹 의심자료 모음(사용 중), 보안문서보관함(접근 거부), 증거봉인_..._204341·아이폰에어 북미e-sim 프로비저닝·건강 기록(다른 Claude 세션 작업 폴더), AG_Control·AI_HQ·로컬AI(경로 직접 사용).
보안·기기 관련:
- `Desktop\보안문서보관함`, `Desktop\해킹 의심자료 모음`, `Desktop\증거봉인_완료_20261121_*`(4개)
- 아이폰: `Desktop\아이폰 분석로그17e`, `아이폰17e 로그.11-16`, `17e첫번째 진단로그 및아이핀두개여부`, `아이폰 17e 긴급재설정 성공한 로그 및 녹화 영상`, `아이폰에어 첫번째진단로그`, `아이폰에어 로그10.30`, `아이폰에어 로그퍼일11.05일`, `아이폰 에어로그.11-16`, `아이폰 이상증상`
- 갤럭시: `Desktop\갤럭시 힙덤프트럭`
- 인증·통신사: `LG유플러스 번호 인증내역 PASS앱 인증서 등`, `10.29_KCT해지_증거모음`, `사이렌에서 인증된 내역들...`, `인포캡인증내역`, `개인정보포털 전체 인증내역...`
- AI 작업: `C:\AI_HQ`, `C:\AI_Workspace`, `C:\AI_Forensic_SSD_Workspace`, `Desktop\AI_HQ`, `Desktop\로컬AI`, `Desktop\AG_Control`(bridge.py가 pythonw로 상시 실행, 시작프로그램 등록)
- **공유기 자료**: 폴더 이름에서 찾지 못함 [미확인]
- **제외**: eSIM 관련 폴더(`북미 e-sim`, `아이폰에어 북미e-sim 프로비저닝.2026.11.21`)는 처음 지시에 따라 건드리지 않음. 건강 폴더는 이 프로젝트 범위 밖.

## 8. 2026-11-22 밤 추가 (이 채팅에서 한 일)
- **CEO 명령창 만듦** [확인됨: 파일 생성·py_compile]: `bin\ceo_window.py`, `start_ceo.bat`. 명령을 `inbox`에 넣고 aios 워커가 처리. 버튼 동작 시험은 안 함 [미확인].
- **깜빡임 버그 수정** [확인됨]: `worker_running()`이 15초마다 PowerShell 창을 띄움 → `creationflags=0x08000000` 추가. 명령창 프로세스(9212)는 종료함. 명령창은 다시 켜지 않음.
- **숨김 실행 파일** [확인됨: 생성만, 실행 안 함]: `start_all_hidden.vbs` (챗봇+워커를 창 없이, 중복 실행 방지). 사용자 지시: 챗봇·에이전트는 항상 백그라운드/트레이로, 화면에 안 보이게. 트레이 아이콘은 미구현.
- **Claude↔Antigravity 연결 조사** [확인됨]: `claude` CLI 없음(PATH 조회). Antigravity 설정에 Claude 계정 항목 없음(`~/.gemini`에 google_accounts.json만). 연결 방식은 공유판(`세션공유판.md`) 또는 MCP(설정 위치 미확인). API 키 방식은 사용자가 키를 직접 넣어야 함.
- **보안 주의** [확인됨: 코드 판독]: `Desktop\AG_Control\bridge.py`(pythonw 상시 실행)가 `cmd.txt`로 클릭·입력·PowerShell 실행을 받음. 사용자에게 끄기를 권고함(내가 끄지 않음).
- **로컬 AI CEO 앱 초안**(1~5단계, UI 3단 구성, 사용자 지침 칸) 합의: 승인 팝업 없는 자동 실행, 단 비밀번호·결제·보안설정 자동 입력 기능은 만들지 않음. DeepSeek는 모델만 Ollama로 받는 방식(약 9GB, 사용자 승인 대기). 제작은 사용자가 "아직 하지 마"라고 함.
