# [01_forensic_phone] 스마트폰·통신사·eSIM 포렌식 — 핵심 기억 카드 (≤40줄)
> 자동 갱신: 2026-11-28 07:42:30 | 설명: 아이폰 Air/17e/13mini, 갤럭시 S23FE, LG U+/KT/티플러스 eSIM, sysdiagnose, 봉인 증거 및 사건기록

## 1. 절대 지시·금지 원문 (요약 없음)
- `[D1]` (2026-11-24) "원본 증거 파일 수정·삭제는 절대 금지하며, 대용량 .gz는 forensic_kit.py로만 조회한다."

## 2. 확정 결론 (새 증거 없이 번복 금지)
- `[C6]` **Air 17e eSIM 이동 원본 재검증 2026-11-28**: Air 11/18 11:18:54 및 11/25 12:02:56에 450-05 RegisteredRoaming을 원문 확인했고 11/22 07:38:44 부트스트랩 해제 후 07:38:52 홈망 전환을 실시간 로그와 sysdiagnose로 교차대조했다. D03 ZTAG1의 ZKIND0+2 합계508989바이트는 사용량 통계이며 첫 행과 마지막 행 간6분16.657초를 연속패킷전송시간으로 확정할 수 없다. 17e 11/25 슬롯2 LG450/06을 관측했다. EID중복과 타인SMS수신은 미확인. [확인됨/사실] | 근거: 분석도구/live/20261128_eSIM_이동원본_재검증/정밀검토_보고서.md 및 verified_source_manifest.json
- `[C5]` **iOS 로그에서 eSIM 부트스트랩과 launchd 구분**: bootstrap_look_up과 bootstrap_check_in은 launchd 서비스 포트 조회·등록이다. eSIM 부트스트랩은 구체적인 프로필 라벨·IsBootstrap 값과 망 등록 상태를 확인한다. 키워드만 뽑는 수집기는 no bootstrap profile의 부정을 놓칠 수 있으므로 원문 해당 줄을 대조한다. [확인됨/사실] | 근거: Apple https://developer.apple.com/documentation/endpointsecurity/es_event_bootstrap_check_in_t https://developer.apple.com/documentation/endpointsecurity/es_event_bootstrap_look_up_t 및 역검증 원문 로그 대조
- `[C4]` **Apple 계정 잠금과 나의 찾기 복구 경로**: Apple 계정 보안상 비활성화는 암호 재설정, 잠김 또는 비활성 상태에 접근 요청 버튼이 있으면 접근 요청을 사용한다. 계정 접근 요청 거부 시 구입 증명으로 기기 활성화 잠금 지원을 요청할 수 있다. 도난당한 기기 보호가 켜진 동안에는 나의 찾기를 끌 수 있다거나 초기화로 활성화 잠금이 풀린다고 안내하지 않는다. [확인됨/사실] | 근거: Apple 공식 https://support.apple.com/ko-kr/102640 https://support.apple.com/ko-kr/127518 https://support.apple.com/ko-kr/120340
- `[C3]` **Android 셀룰러 망 등록과 일반 인터넷 접근 검증**: 5G NSA/LTE 표시, 모뎀 데이터 연결, Android 기본 네트워크의 실제 일반 인터넷 도달은 각각 검증한다. 기본 망의 INTERNET과 VALIDATED를 함께 확인하고 NetworkMonitor의 HTTP·HTTPS 결과와 대조한다. IMS/MMS 연결은 기본 망과 분리해 본다. 인터페이스 바이트 증가는 앱의 연결 성공을 입증하지 않는다. [확인됨/사실] | 근거: Android 공식 NetworkCapabilities https://developer.android.com/reference/android/net/NetworkCapabilities 및 5G NSA https://source.android.com/docs/core/connect/5g-nsa
- `[C2]` **동일 진단의 기기 오분류 방지**: 진단 원본은 USB 대상 모델과 SHA-256을 대조한다. 11/25 03:23:34의 Air·17e 표기 사본은 동일 파일이다. [확인됨/사실] | 근거: 사건기록/인계_최신.md 2026-11-25 07:14 계정 사건 교차 검증
- `[C1]` **Air 북미 부트스트랩 및 정상 개통**: 2026-11-22 07:38 북미 부트스트랩(Bootstrap_ATT_US) 해제 후 LG U+ eSIM(…0133) 등록되어 Air 정상 개통 및 SHA-256 기준선 봉인 완료 [확인됨/사실] | 근거: 20261122_0741_Air_개통직후_sysdiagnose / SHA256_BASELINE_20261122_0753.txt

## 3. 검증된 해결책·PC 상태 사전 (중복 조사 금지)
- (등록된 항목 없음)
