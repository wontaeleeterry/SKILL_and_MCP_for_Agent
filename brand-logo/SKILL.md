---
name: brand-logo
description: 브랜드 개발 워크플로우 8단계(Brand SDD, 승인 게이트). 확정된 이름·스토리·아이덴티티를 바탕으로 로고 명세와 컨셉 2~3안을 만들고, 이미지 생성 도구별 영문 프롬프트(Midjourney, ChatGPT/DALL·E, Stable Diffusion/Flux)와 옵션으로 SVG 컨셉 스케치를 생성해 brand/07-logo.md에 저장한다. /brand-logo 명령으로 호출하거나 로고 제작, 로고 프롬프트, 로고 컨셉, 로고 스케치를 요청하면 사용할 것.
---

# /brand-logo — 브랜드 개발 8/9단계

**필요한 선행 파일**: brand/03-constitution.md, brand/04-name.md, brand/05-story.md, brand/06-identity.md, brand/state.md

## 이 단계에서 할 일 (`/brand-logo`) ✅ 승인 게이트

1. `brand/03-constitution.md`, `04-name.md`, `05-story.md`, `06-identity.md`, `02-research.md`, `state.md`를 읽는다. identity가 없으면(컬러 HEX와 타이포 방향이 없으므로) `/brand-identity`를 먼저 안내한다.
2. `references/07-logo.md`를 읽고 절차(명세 → 컨셉 2~3안 → 영문 프롬프트 → 옵션 SVG → 게이트)를 따른다. 프롬프트는 `references/logo-prompt-guide.md`, SVG는 `references/svg-sketch-guide.md`를 읽고 따른다.
3. SVG 스케치는 옵션이다. "프롬프트와 함께 SVG 컨셉 스케치도 만들어 볼까요?"라고 제안하고(빠른 모드는 기본 포함 제안), 승낙하면 안별로 만든다. 파일은 `brand/07-logo-sketch-a.svg` 등으로 저장하고 가능한 방법(인라인 시각화 또는 present_files)으로 보여준다.
4. `assets/templates/logo-spec.md` 구조로 `brand/07-logo.md`를 작성한다. 영문 프롬프트와 고지문을 반드시 포함한다.
5. **확정 / 수정 / 재생성**을 묻는다. 스케치에서 사용자가 고른 구도는 프롬프트에 반영해 다듬은 뒤 확정본으로 표시한다.
6. 확정되면 `07-logo.md`와 `state.md`를 `approved`로 갱신한다.

**다음 명령 안내(승인 후)**: `/brand-compile`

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
