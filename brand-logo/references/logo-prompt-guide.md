# 로고 이미지 프롬프트 가이드

## 목차
1. 공통 원칙
2. 도구별 포맷
3. 요소별 어휘집
4. 변형(수정) 문구
5. 점검 체크리스트

## 1. 공통 원칙
- 이미지 AI는 사진 같은 일러스트를 만들기 쉽다. 로고는 단순하고 확대·축소가 가능해야 하므로 `flat vector`, `minimal`, `simple shapes`, `no gradients`, `no mockup`을 기본으로 넣는다.
- 모티프는 1~2개로 제한한다. 모티프를 많이 넣을수록 복잡해진다.
- 브랜드명 텍스트는 정확히 렌더링되지 않는 경우가 많다(한글은 특히). 심볼만 생성하고 텍스트는 별도로 얹는 것을 기본으로 하고, 텍스트 포함 버전은 보조로만 제공한다. 텍스트를 포함할 때는 영문 로마자 표기를 따옴표로 정확히 쓰고 짧은 이름일수록 성공률이 높다고 안내한다.
- 색은 이름 + HEX를 같이 쓴다. HEX는 도구에 따라 정확히 반영되지 않을 수 있으니 이름도 병기한다.
- 특정 브랜드·아티스트 이름은 넣지 않는다.

## 2. 도구별 포맷

### Midjourney
한 줄 서술형 + 뒤에 파라미터.
```
minimalist logo symbol of a pine-leaf shaped candle flame, monoline stroke, deep forest green #2F4F3E and warm cream #F4EBD9, calm natural mood, flat vector, centered, solid white background --no gradient, photo, mockup, 3d, text --ar 1:1 --style raw --v 7
```
- `--no`로 제외 요소를 지정, `--ar 1:1`(로고 기본), `--style raw`로 장식 줄이기. 버전 파라미터는 사용 시점의 최신 버전을 사용자에게 확인하도록 안내한다.

### DALL·E / ChatGPT 이미지 / Gemini 등 대화형
자연어 문장으로 명확하게, 부정 표현도 문장 안에 넣는다.
```
Create a minimalist logo symbol for a handmade forest-scented candle brand. A single candle flame shaped like a pine leaf, drawn with a consistent monoline stroke and soft organic curves. Colors: deep forest green (#2F4F3E) and warm cream (#F4EBD9). Flat vector style on a plain white background, centered, with generous margin. No gradients, no shadows, no 3D, no mockup, no text.
```

### Stable Diffusion / Flux 계열
프롬프트와 네거티브 프롬프트를 분리한다.
```
Prompt: minimalist logo, pine leaf shaped candle flame, monoline, deep forest green and warm cream, flat vector, simple shapes, centered, white background
Negative: photorealistic, gradient, shadow, 3d, mockup, text, watermark, complex details, blurry, low contrast
```
권장: 정사각형(1024x1024), 필요 시 로고용 LoRA 사용 여부는 사용자 환경에 맡긴다.

### 공통 출력 형식
컨셉 안마다 다음을 제공한다: 
1. Midjourney 프롬프트 2. 대화형(ChatGPT/DALL·E 등) 프롬프트 3. SD/Flux 프롬프트 + 네거티브

## 3. 요소별 어휘집
- 유형: `symbol logo`, `wordmark`, `combination mark`, `emblem`, `lettermark`, `monogram`
- 선: `monoline`, `uniform stroke`, `bold solid shapes`, `thin elegant lines`
- 형태: `geometric`, `organic curves`, `rounded corners`, `sharp angles`, `symmetrical`, `negative space`
- 스타일: `minimal`, `flat vector`, `line art`, `badge style`, `hand-drawn feel`(과하면 복잡해지니 주의)
- 무드: `warm`, `calm`, `playful`, `refined`, `trustworthy`, `earthy`, `modern`

## 4. 변형(수정) 문구
| 의도 | 추가 문구 |
|---|---|
| 더 단순하게 | `simpler, fewer details, reduce to essential shapes` |
| 더 굵게 | `bolder strokes, heavier weight` |
| 더 따뜻하게 | `warmer palette, softer rounded forms` |
| 더 기하학적 | `more geometric, constructed from circles and straight lines` |
| 더 고급스럽게 | `refined, elegant proportions, thin precise lines` |
| 단색 버전 | `single color, solid black on white, no tints` |
| 앱 아이콘용 | `app icon, rounded square, symbol fills 60% of the area` |
| 네거티브 스페이스 | `use negative space to form [secondary shape]` |

## 5. 점검 체크리스트
- [ ] 영문인가
- [ ] 모티프가 1~2개로 단순한가
- [ ] 이름+HEX 색상이 들어갔는가
- [ ] flat vector / no gradients / no mockup 등 제약 포함
- [ ] 특정 브랜드·아티스트 이름 없음
- [ ] 텍스트 처리 방침(심볼 중심) 명시
- [ ] 도구별 3종 + 네거티브 + 변형 문구 제공
