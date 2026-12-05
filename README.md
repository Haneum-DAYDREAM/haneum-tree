# 🎄 한음이 노래 트리 v2 — 『DAYDREAM』 크리스마스 실 포스터 시안 2종

**I안(아이보리 갤러리) · II안(딥그린 실사 + 새틴 리본 포스터)** 두 가지로 다시 그린 『한음이 노래 트리 꾸미기』 v2.
실사 전나무 + 크리스마스 실(Christmas Seal) 스티커 + 매거진 레이어드 타이포그래피(필기체 × 좁은 세리프)로 구성했습니다.
**전환 탭은 I · Daydream / II · Noel 두 가지만** 있고, 같은 상태(붙인 실)를 유지한 채 시안만 바뀝니다.

**GitHub 푸시·배포는 하지 않았습니다.** (로컬 `file://` 실행)

```
haneum-tree/v2/
  index.html                  ← 실행 파일 (이미지·plate 인라인, 1.1MB, 오프라인 동작)
  index.src.html              ← 편집용 소스 (이미지 자리표시자 __TREE_CREAM__ 등)
  build.py                    ← index.src.html + assets → index.html
  build_assets.py             ← 생성 원본 → 컷아웃(webp)·배경 plate·오너먼트 앵커 좌표
  shoot.py                    ← 프리뷰 PNG 생성
  check.py                    ← 레이아웃·콘솔·인터랙션 검증 (83항목)
  deploy.py                   ← GitHub Pages 배포 (index.html 루트 구조로 푸시)
  assets/
    tree_ivory_raw.jpg        이미지 생성 원본 — 아이보리 배경 위 전나무 (I안)
    tree_ribbon_raw.jpg       이미지 생성 원본 — 크림슨 배경 위 리본 전나무 (II안)
    tree_cream_cut.webp       배경 제거 트리 (알파, 하단 페더) · I안
    tree_crimson_cut.webp     배경 제거 트리 (알파, 하단 페더) · II안
    bg_cream_plate.jpg        블러 배경 플레이트
    bg_crimson_plate.jpg      블러 배경 플레이트 (II안 소프트라이트 레이어)
    meta.json                 배경색·트리 바운딩박스·오너먼트 앵커 좌표
    tree_cream_raw.jpg        (이전 버전 원본, 미사용 보관)
    tree_crimson_raw.jpg      (이전 버전 원본, 미사용 보관)
  _prev/                      이전(2026-12-05 오전) 시안 소스 백업
  preview/
    v2_concepts_2up.png       시안 2종 비교 (1736×2034)
    v2_play.png               대표 플레이 화면 (1170×2532)
    v2_postcard.png           엽서 저장 결과 (1080×1440, 시안 1)
    v2_postcard_noel.png      (보너스) 시안 2 엽서
    v2_done.png               (보너스) 9곡 완성 화면
```

> `index.html` 은 `../assets/fonts/` 를 참조합니다. 폴더째 옮기면 그대로 동작합니다.
> 소스를 고칠 때는 `index.src.html` 을 수정한 뒤 `python3 haneum-tree/v2/build.py`.

---

## 1. 시안 2종

| | 타이틀 | 구성 | 타이포 | 실(seal) 사용 |
|---|---|---|---|---|
| **I** | **`DAYDREAM : CHRISTMAS SEAL`** | 아이보리 종이 전면 · 여백미 있는 갤러리 구도. 전나무가 패널 없이 종이 위에 떠 있고 하단에 캡션 | 필기체 **`Day`**(Pinyon Script)가 좁고 긴 세리프 **`DREAM`**(Bodoni Moda, 가로 80%) 위로 겹치는 레이어드 락업 · 좌측 세로 캡션 `close your eyes · just like magic` · 하단 `welcome to my daydream` | 크림 실 스티커 9장을 트리에 붙임, 우하단 대형 실 스탬프(HANEUM 2026), 하단 모노 캡션 |
| **II** | **`NOEL DE DAYDREAM : SEAL 2026`** | 딥 크림슨 전면에 실사 전나무가 풀블리드 — 딥그린 솔잎 · 새틴 레드 리본 · 레드/골드 오너먼트 | 필기체 **`Noel de`**(Pinyon Script)와 세리프 **`DAYDREAM`**(Bodoni Moda 80%)이 트리 위로 겹침, 하단 `SEAL 2026` | 우상단·우하단 실 스탬프, 트리에 붙는 크림 실 스티커, 상단 `SEAL 2026 · SEOUL / THE 2ND EP · NINE TRACKS` |

- **UI 전체 영문** (`I · Daydream` / `II · Noel`, `THE NINE SEALS`, `PLAY ALL`, `SAVE POSTCARD`,
  `TRACK 06 · ONLY 1`, `MUSIC BOX`, `REPLAY`, `THIS YEAR'S LINE`, `SAVE PNG` 등).
  한국어는 **DAYDREAM 공식 가사 인용구에만** 그대로 남겼습니다.
- **폰트**: Instrument Serif(본문 이탤릭·엽서 캡션) · **Bodoni Moda**(좁고 긴 세리프, `scaleX(.80)`로 압축) ·
  **Pinyon Script**(필기체) · DM Mono(캡션/모노) · Pretendard(가사). 모두 `haneum-tree/assets/fonts/` 로컬 파일.
- 포스터 문구는 모두 **공식 가사/트랙에서 검증한 영어 표현**만 사용:
  `close your eyes`·`just like magic`(01 Imagine), `welcome to my daydream`(02 Daydream),
  `JANG HANEUM · THE 2ND EP`(앨범 표기), `NINE TRACKS · CHRISTMAS SEAL 2026`.

## 2. 크리스마스 실(Christmas Seal) 컨셉

- **오너먼트 = 실 스티커.** 곡을 누르면 그 곡의 실 스티커가 트리의 지정 좌표에 **눌러 붙듯(press)** 나타나고, 금빛 섬광이 한 번 퍼집니다.
  실마다 톱니 우표 테두리 + 이중 헤어라인 + 곡 모티프(별·달·왕관·번개·물방울·불꽃·깃털·랜턴·나비) + 곡 번호가 들어갑니다.
- **실 경로는 코드로 그립니다** (`sealPath(w,h,r)` → SVG `path` / canvas `Path2D` 공용). 화면·엽서·칩이 모두 같은 지오메트리.
- 포스터 모서리 실 스탬프, 엽서 실 스탬프, 하단 곡 목록의 `01~09` 실 번호까지 같은 결.

## 3. 인터랙션 (v1 계승 + 나무 위 실 직접 탭)

1. 하단 **THE NINE SEALS** 레일에서 곡 탭 → 실 스티커가 트리에 붙고, **가사 카드**가 올라오고, **오르골 멜로디**가 재생 (9초 뒤 자동으로 내려감, `REPLAY ↺`).
2. **트리에 이미 붙은 실 스티커를 직접 탭해도** 그 곡의 가사 카드 + 오르골이 다시 열립니다
   (`.seal` 은 `pointer-events:auto; cursor:pointer` 인 `<button>`, 탭 시 살짝 커지는 `tap` 펄스).
3. 9곡을 다 붙이면 `SAVE POSTCARD` 활성화. `PLAY ALL` 로 한 번에 채울 수 있습니다.
4. 엽서는 붙인 9곡이 실 스티커·하단 곡 목록으로 들어간 **1080×1440** 포스터형 PNG (`SAVE PNG`).
   (2026-12-05 요청으로 엽서 하단 `THIS YEAR'S LINE` 라벨과 가사 한 줄은 삭제 — 모달의 가사 선택 피커는 남아 있음.)

### 가사 (공식 가사 발췌, 임의 창작 없음)
`work/tracknotes/notion/t01~t09.txt` 의 공식 가사 인용 블록을 **그대로** 사용했습니다.
01 Imagine / 02 Daydream / 03 Kingdom come / 04 WANNA / 05 Hélas / 06 Only 1 / 07 Imperfect /
08 After the dream / 09 Midsummer Night — 9곡 `2ND EP [DAYDREAM]`.
엽서 하단에 `FAN-MADE TRIBUTE · LYRICS © ES NATION` 크레딧.

### 오르골 (Web Audio, v1 그대로)
곡별 다른 조성·템포·4마디 모티프(자체 작곡, 원곡 멜로디 사용 안 함), sine 파셜 5개 + 태엽 클릭 노이즈 + 짧은 플레이트 리버브.
실을 붙칠 때 짧은 글래스 핑(E7·A7)이 함께 울립니다.

## 4. 이미지 파이프라인

1. `images` 명령으로 실사 트리 2종 새로 생성 — **완전히 평평한 단색 배경**(아이보리 `#F7F0E4` / 크림슨 `#8B060C`) 위에 트리만, 텍스트 없이.
   레퍼런스(2023 ANILLO · The XMAS CLUB · MERRY CHRISTMAS)는 무드만 참고하고 구도·트리·타이포는 새로 그렸습니다.
2. `build_assets.py` 가 배경색과의 색거리로 **알파 컷아웃**(가장자리 페더 + 하단 3.5% 페이드 + 잔여 알파 바닥 0.10 제거)을 만들고,
   같은 원본을 강하게 블러해 **배경 플레이트**를 뽑습니다.
3. 컷아웃 알파에서 **트리 실루엣 안쪽 9개 좌표**를 자동 계산해 `meta.json` 에 저장하고, `build.py` 가 `ANCHORS` 로 주입합니다.
4. 컷아웃(webp)·플레이트(jpg)를 **base64로 인라인** → `file://` 에서도 canvas `toDataURL` 이 막히지 않습니다(엽서 저장 동작의 핵심).

## 5. 검증 (2026-12-05 재검증)

```
LD_LIBRARY_PATH=/workspace/tmp/pwlibs/root/usr/lib/x86_64-linux-gnu \
  python3 haneum-tree/v2/check.py     →  83/83 PASS
```

- **콘솔/페이지 에러 0** (390×844 · 360×780 · 430×932 × 시안 2종)
- **가로 오버플로 0 / 세로 스크롤 0** (전 조합, `scrollWidth/scrollHeight` 기준)
- 9곡 순차 탭: 실 개수 1→9, 카운터, **가사 문구가 공식 가사와 정확히 일치**
- **나무 위 실 스티커 직접 탭**: `pointer-events/cursor` 확인 → 가사 카드·공식 가사·오르골 재생 (시안 1·2 모두)
- 9곡 후 `SAVE POSTCARD` 활성·완성 상태, 시안 전환 후 실 9개·카운터 유지
- 엽서 캔버스 **1080×1440**, 배경 픽셀(아이보리 / 딥크림슨) 확인, PNG 데이터 생성
- **UI 텍스트 영문 검사 통과** (한글은 공식 가사 인용에만)
- iPhone 실기기 확인은 아직 (헤드리스 Chromium 기준)

## 6. 배포 (GitHub Pages)
- 저장소: **`Haneum-DAYDREAM/haneum-tree`** (public) — `index.html` 이 저장소 루트에 오는 구조.
- 푸시: `python3 haneum-tree/v2/build.py` → `python3 haneum-tree/v2/deploy.py "커밋 메시지"`
  - `deploy.py` 가 `index.html` 의 폰트 경로를 `../assets/fonts/` → `assets/fonts/` 로 바꾸고, `haneum-tree/assets/fonts/` 를 `assets/fonts/` 로 함께 올립니다(로컬 소스는 그대로).
  - 이미지 생성 원본(`assets/*_raw.jpg`)·이전 시안 백업(`_prev/`)은 올리지 않습니다.
- Pages: **Settings → Pages → Source `Deploy from a branch` / `main` / `/ (root)`**. (Pickle 의 GitHub 연결로는 Pages 설정 권한이 없어 저장소 주인 계정에서 직접 켜야 합니다.)
- 주소: `https://haneum-daydream.github.io/haneum-tree/`

## 7. 남은 일
- 실기기 사파리에서 오디오·엽서 저장(길게 눌러 사진에 저장) 확인
- `og:image` 는 `preview/v2_concepts_2up.png` 또는 엽서 PNG
