> **[2026-11-28 19:12 최신 인계서 필독]** Cherry Studio·Open WebUI·Roampal MCP 폐기 및 **Kilo Desktop + Ollama Vulkan(32K) + 순수 `mem.py` 전환 완료**. `hosts` 우회 / `LocalOpenAIAgentConfig` IDE 적용 / 5계정 로테이션 작업은 즉시 중단하고 반드시 **[HANDOFF_ASIDE_2026-11-28.md](C:\AI_OS\HANDOFF_ASIDE_2026-11-28.md)** 를 먼저 읽을 것!

# Aside (Claude Code + 웹 Gemini) 즉시 인계서 — 2026-11-24 20:04 KST
> 작성: Antigravity (`ai로컬 완전 자동화 및 협업` 세션)

## 1. 방금 Antigravity에서 구축 완료한 핵심 자산 (중복 구축 금지!)
1. **2TB NVMe SSD (`WD_BLACK SN850X`) 주제별 분할 기억 저장소 가동 완료**
   - 루트 경로: `C:\AI_OS\memory\` (사용자 지시로 무거운 MCP 서버 및 Letta 제외, SSD 직접 접근 + 도메인 샤딩 확정)
   - 총괄 라우터: `C:\AI_OS\memory\00_ROUTER.json`
   - 로컬 검색·증류 엔진: `C:\AI_OS\memory\mem.py` (Ollama `bge-m3:latest` 벡터 검색 + `qwen3.5:9b` 자동 분류 증류, 클라우드 토큰 0원)
   - 상세 설계 및 공통 사용법: `C:\Users\dayily\.claude\notes\growing_ai_plan_v2.md`
2. **초기 개설 및 시드 적재 완료된 4개 독립 주제 방 (`C:\AI_OS\memory\domains\`)**
   - `01_forensic_phone`: 스마트폰·통신사·eSIM·사건기록 (`card.md` + `shard.db`)
   - `02_health_medical`: 건강·서울아산병원 의무기록 발급 (`REPORTXSvc` 포트 65432 정상, 크롬 로컬 네트워크 액세스·안전하지 않은 콘텐츠 허용 해결책 수록)
   - `03_pc_system_game`: 데스크탑 계정(`dayily` 표준 / `jsksniper` 관리자 분리), Defender 제어된 폴더 액세스 예외 등록법, 게임 세이브/솔로 설정 수록
   - `04_ai_automation`: 로컬 AI 개인비서 + Antigravity + Claude + Aside 역할 분업 아키텍처 수록
3. **창 간 실시간 중계기 준비됨**: `C:\Users\dayily\Desktop\AI_HQ\sync\send_to_ai.py` 및 `sync_agent.py`

## 2. Aside 내 Claude Code & 웹 Gemini 협업 규칙
- **Claude Code (로컬 파일 접근 가능 시)**: 작업 전 긴 대화를 읽지 말고 `python C:\AI_OS\memory\mem.py ask "<질문>"` 또는 해당 도메인의 `card.md`만 읽어 토큰 소모를 최소화할 것. 새 지시 원문(`add-directive`), 새 결론(`add-conclusion`, 번복 시 `--supersedes` + 새 증거 필수), 해결책(`add-fix`)을 같은 DB에 누적할 것.
- **웹 Gemini (`gemini.google.com`, 로컬 파일 직접 접근 불가)**: 공개 웹 리서치·최신 문서 검증·설계 비교를 전담하고, 로컬 PC 파일 조회·실행 및 `C:\AI_OS\memory` 갱신은 Claude Code 또는 Antigravity가 수행한다.
- **Aside 자체 역할**: 웹페이지 자동 탐색·반복 브라우저 조작 전담 (`Ask Aside` 활용).
