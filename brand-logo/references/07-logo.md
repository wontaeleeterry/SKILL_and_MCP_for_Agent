# 8단계: /brand-logo ✅ 게이트

로고는 **명세(Logo Spec) → 영문 프롬프트 → (옵션) SVG 스케치** 순서로 만든다. 프롬프트부터 쓰면 브랜드와 무관한 그럴듯한 그림이 나오기 쉬워서, 앞 단계 명세에서 모티프와 제약을 뽑은 뒤 변환한다.

## 입력
`04-name.md`(이름), `05-story.md`(비주얼 모티프 후보), `06-identity.md`(HEX, 타이포 방향, 무드), `03-constitution.md`(금기), `02-research.md`(클리셰)

## 1) 로고 명세 (Logo Spec)
| 항목 | 내용 |
|---|---|
| 로고 유형 | 워드마크 / 심볼(픽토리얼·추상) / 콤비네이션 / 엠블럼 / 레터마크 중 선택과 이유 |
| 상징 모티프 | story·이름에서 뽑은 핵심 이미지 2~3개 (각각 어떤 의미를 담는지) |
| 형태 언어 | 기하학적 vs 유기적, 선 굵기(모노라인/볼드), 대칭 여부, 모서리(둥근/각진) |
| 컬러 | identity의 HEX (기본형 + 단색 버전 + 반전 버전 계획) |
| 사용 맥락 | 앱 아이콘, 간판, 패키지, 스탬프 등. 작은 크기(16~32px)에서 읽혀야 함 |
| 텍스트 처리 | 기본값은 **심볼 중심**. 워드마크가 필요하면 이미지 생성 후 텍스트는 별도로 얹는 방식을 권장 |
| 피할 것 | 경쟁사와 닮은 모티프, 과한 디테일, research의 클리셰, 금기 |

### 컨셉 2~3안
서로 확실히 다른 방향으로 만든다 (예: A 심볼 구상형 / B 추상 기하형 / C 워드마크 변형). 안마다 한 줄 컨셉, 모티프, 유형, 기대 인상을 적는다.

## 2) 영문 이미지 프롬프트
**반드시 영문으로** 작성한다. 컨셉 안마다 도구별 버전을 제공한다. 도구별 문법·파라미터는 `references/logo-prompt-guide.md`를 읽고 따른다.

기본 구조:
```
[logo type] for "[brand name romanized]", [industry/description],
featuring [symbol motif], [form language],
[color names + HEX], [mood keywords],
flat vector style, clean lines, minimal, centered,
solid white background, scalable, no gradients, no mockup
```

### 포함 규칙
- 브랜드명 로마자 표기, 모티프, 형태 언어, 색(이름+HEX), 무드 키워드
- 로고에 필요한 제약 키워드 기본 포함: `flat vector`, `minimal`, `centered`, `solid white background`, `no gradients`, `no mockup`, `no photorealism`
- 네거티브 프롬프트(Stable Diffusion/Flux 계열용)
- 변형 문구 모음: simpler / bolder / warmer / more geometric / monochrome 등
- 특정 브랜드·아티스트 이름을 넣지 않는다. 스타일 키워드로 풀어쓴다.

## 3) (옵션) SVG 스케치
사용자에게 "프롬프트와 함께 SVG 컨셉 스케치도 만들어 볼까요?"라고 제안한다. 빠른 모드에서는 기본 포함으로 제안하고, 거절하면 생략한다. 규칙과 코드 작성법은 `references/svg-sketch-guide.md`를 읽고 따른다.

스케치는 **방향 확인용 초안**이며 최종 로고가 아니라는 점을 밝힌다.

## 4) 게이트
1. 컨셉 안별 요약 + SVG 스케치(있다면) + 프롬프트를 보여준다.
2. 선택: 안 확정 / 안 수정(더 단순하게 등) / 재생성.
3. 확정 시 선택된 안의 최종 프롬프트 세트를 `07-logo.md`에 "확정본"으로 표시하고 `state.md`에 `logo: approved` 기록.

## 결과물에 자동 포함할 고지문
> 이 단계의 산출물은 로고 제작을 위한 명세·프롬프트·방향 스케치입니다. AI 생성 이미지는 저작권 보호 범위가 불확실하고 기존 로고와 유사할 수 있으므로, 상용 사용 전에 유사 로고 검색과 상표 전문가 확인을 권장합니다.

템플릿: `assets/templates/logo-spec.md`
