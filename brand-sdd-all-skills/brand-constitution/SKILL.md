---
name: brand-constitution
description: 브랜드 개발 워크플로우 4단계(Brand SDD, 승인 게이트). 미션·비전·핵심 가치·브랜드 성격(아키타입)·포지셔닝·금기·이름/로고 제약을 담은 브랜드 원칙(constitution)을 작성하고 사용자 승인을 받아 brand/03-constitution.md로 확정한다. /brand-constitution 명령으로 호출하거나 브랜드 미션·비전·가치·핵심 원칙 정리를 요청하면 사용할 것.
---

# /brand-constitution — 브랜드 개발 4/9단계

**필요한 선행 파일**: brand/01-discover.md, brand/02-research.md, brand/state.md

## 이 단계에서 할 일 (`/brand-constitution`) ✅ 승인 게이트

1. `brand/01-discover.md`, `brand/02-research.md`, `brand/state.md`를 읽는다. research가 없으면 `/brand-research`를 먼저 안내한다.
2. `references/03-constitution.md`를 읽고 작성 항목과 게이트 절차를 따른다.
3. `assets/templates/constitution.md` 구조로 `brand/03-constitution.md`를 작성한다(승인 상태는 pending).
4. 대화창에 요약(한 문장 정의, 핵심 가치, 성격, 금기)을 보여주고 **확정 / 수정 / 방향 재검토** 중 선택하게 한다.
5. 확정 응답을 받으면 파일의 승인 상태와 `state.md`를 `approved`로 갱신한다. 수정 요청이면 이 파일만 고치고 다시 확인받는다. 승인 전에는 다음 단계를 안내하지 않는다.

**다음 명령 안내(승인 후)**: `/brand-name`

---

## 공통 규약 (모든 brand-* 스킬 공통)

이 스킬은 Speckit처럼 **단계별 독립 명령**으로 구성된 브랜드 개발 워크플로우의 한 단계다. 명령은 하이픈 방식이다(`/brand-discover` → `/brand-clarify` → `/brand-research` → `/brand-constitution` → `/brand-name` → `/brand-story` → `/brand-identity` → `/brand-logo` → `/brand-compile`). 사용자가 `/brand.name`처럼 점으로 입력해도 같은 명령으로 취급하되, 안내할 때는 항상 하이픈으로 쓴다. 보조 명령: `/brand-sdd`(전체 안내·현황).

**원칙**
1. 명세가 먼저, 산출물은 나중이다. 단계 결과는 파일로 저장하고, 다음 단계는 그 파일을 읽고 시작한다. 이렇게 해야 단계마다 대화가 끊겨도 이름·스토리·로고가 일관된다.
2. **이 명령은 자기 단계만 수행하고 멈춘다.** 다음 단계를 자동으로 이어서 실행하지 않고, 마지막에 다음 명령을 안내한다. 사용자가 단계 사이에서 방향을 바꿀 수 있게 하기 위해서다.
3. 승인 게이트(constitution, name, logo)에서는 사용자의 확정 없이 `approved`로 기록하지 않는다.
4. 질문은 아껴서 한다(한 번에 최대 3~5개, 선택지+자유 입력). 이미 알려진 정보는 묻지 않는다. 선택 UI 도구가 있으면 쓰고, 없으면 번호 선택지로 묻는다.
5. 웹 검색으로 확인한 내용은 출처와 함께, 확인하지 못한 내용은 `[가정]`/`[미확인]`으로 표시한다. 검색 결과를 길게 인용하지 않고 요약한다.
6. 상표·도메인 검색은 "사전 스크리닝"이다. 등록 가능성이나 도메인 가용성을 단정하지 않는다.
7. 사용자의 언어로 대화한다. 로고 이미지 프롬프트만 항상 영문이다.
8. 특정 유명 브랜드를 직접 모방하는 표현은 쓰지 않는다. 스타일 키워드로 풀어쓴다.

**작업 폴더와 상태 파일**
- 작업 폴더: `/mnt/user-data/outputs/brand/` (없으면 만든다).
- 파일 구성: `state.md`, `01-discover.md`, `02-research.md`, `03-constitution.md`, `04-name.md`, `05-story.md`, `06-identity.md`, `07-logo.md`(+`07-logo-sketch-*.svg`), `brand-book.md`.
- `state.md`에는 모드(빠른/정밀), 단계별 상태(pending/done/approved), 확정 결정(이름·슬로건·HEX·로고 안), `[가정]` 목록, 변경 이력이 있다. 단계를 마칠 때마다 갱신한다.
- 새 대화에서 이어가는 경우 이전 파일이 컨테이너에 없을 수 있다. 먼저 `brand/` 폴더와 `/mnt/user-data/uploads/`에서 선행 파일을 찾고, 없으면 사용자에게 `brand/` 파일을 첨부해 달라고 요청한다.

**선행 파일 확인**
단계를 시작하기 전에 필요한 선행 파일을 읽는다. 선행 파일이 없거나 승인이 필요한 단계가 미승인이면, 어떤 명령을 먼저 실행해야 하는지 알려 준다. 사용자가 그래도 진행하길 원하면 부족한 정보를 `[가정]`으로 채우고 진행하되, 파일 상단에 그 사실을 적는다.

**모드**
`/brand-discover`에서 정한 모드를 `state.md`에서 읽는다. 빠른 모드는 질문과 조사를 최소화하고 가정을 명시하며, 정밀 모드는 질문·조사·확인을 충분히 한다.

**단계 종료 시 루틴**
1. 단계 파일 저장 → 2. 대화창에는 핵심 요약만 표시(전체 파일을 붙여넣지 않음)하고 파일 경로 안내 → 3. `state.md` 갱신 → 4. 다음 명령 안내(게이트 단계면 확정/수정/재생성 선택 요청).
