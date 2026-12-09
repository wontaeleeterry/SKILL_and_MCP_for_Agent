---
name: brand-sdd
description: 브랜드 개발 워크플로우(Brand SDD) 전체 안내와 진행 현황 확인용. /brand-sdd 또는 /brand-status 명령으로 호출하거나, 브랜드 개발 워크플로우가 어떤 명령으로 이루어지는지, 지금 어느 단계인지, 다음에 무엇을 해야 하는지 물으면 사용할 것. 새 브랜드 만들기 시작 자체는 /brand-discover가 담당한다.
---

# /brand-sdd — Brand SDD 안내와 현황

Speckit(Spec-Driven Development)처럼 명세를 단계별로 쌓아 브랜드 이름·스토리·아이덴티티·로고 프롬프트까지 만드는 워크플로우다. 각 단계는 독립된 명령이며 순서대로 입력한다.

## 명령 순서

| 순서 | 명령 | 하는 일 | 게이트 |
|---|---|---|---|
| 1 | `/brand-discover` | 입력 분석, 모드 결정, 작업 폴더 생성 | |
| 2 | `/brand-clarify` | 핵심 질문으로 모호함 해소 | |
| 3 | `/brand-research` | 웹 검색 조사 + SWOT 분석, 전략 방향 | |
| 4 | `/brand-constitution` | 미션·가치·성격·금기 확정 | ✅ |
| 5 | `/brand-name` | 이름 후보 → 평가 → 스크리닝 → 확정 | ✅ |
| 6 | `/brand-story` | 브랜드 스토리, 비주얼 모티프 | |
| 7 | `/brand-identity` | 슬로건, 톤, 컬러(HEX), 타이포 | |
| 8 | `/brand-logo` | 로고 명세, 영문 프롬프트, SVG 스케치(옵션) | ✅ |
| 9 | `/brand-compile` | 브랜드 북 통합 | |

점 방식(`/brand.name`)으로 입력해도 같은 명령으로 취급한다.

## 이 명령이 하는 일

1. 사용자가 `/brand-sdd`를 입력하면 위 표를 보여주고, 아이디어가 있으면 `/brand-discover <아이디어 한 줄>`로 시작하라고 안내한다.
2. `/brand-status` 또는 현황 질문이면 `/mnt/user-data/outputs/brand/state.md`(없으면 `/mnt/user-data/uploads/`)를 읽어 다음을 요약한다: 모드, 단계별 상태(pending/done/approved), 확정 결정(이름·슬로건·HEX·로고 안), `[가정]` 목록, **다음에 실행할 명령**. 파일이 없으면 아직 시작 전이라고 알리고 `/brand-discover`를 안내한다.
3. 수정 요청(예: "이름을 바꾸고 싶다")이면 해당 단계 명령을 다시 실행하도록 안내하고, 영향받는 하위 단계(이름 변경 → story, identity, logo, compile)를 알려 준다.

이 스킬은 안내·현황 확인만 하며 브랜드 산출물을 직접 만들지 않는다.

## 사용 팁
- 한 대화 안에서 단계를 이어 입력하면 파일이 같은 작업 폴더에 쌓인다. 새 대화에서 이어갈 때는 이전 `brand/` 폴더의 파일을 첨부한다.
- 빠른 모드는 질문이 적고 가정이 많으며, 정밀 모드는 질문과 조사가 많다. 모드는 `/brand-discover`에서 정한다.
- 상표·도메인 검색은 사전 스크리닝이며 최종 확인은 KIPRIS, WIPO, 변리사를 통해야 한다.
