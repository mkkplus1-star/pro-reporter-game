# 《프로신고러 키우기: 정의구현 백수생활》 원스토어(ONE store) Web 상품 — 인앱 광고·실행 페이지 기록

최종 갱신 2026-12-15 오전 (KST)

> 콘솔 등록·판매정보·IARC 등급 같은 스토어 콘솔 쪽 기록은 `work/GAMES_HANDOVER_2026-12-14.md` 게임 1 항목에 있다. 이 문서는 **실행 페이지(`/onestore/`) 빌드와 인앱 광고 규칙**만 다룬다.

## 1. 상태 요약

| 항목 | 값 |
| --- | --- |
| 실행 페이지 | `https://mkkplus1-star.github.io/pro-reporter-game/onestore/` (웹판 대통령 버전을 `build.py`로 변환한 산출물) |
| 상품 | PID `0001014888` · Web AID `OH01014888` · 판매자명 `데일리심 랩` · **판매중**(2026-12-12 07:01) |
| 광고 | 원스토어 인앱 광고만 사용(외부 SDK 금지). 전면 `xARTL-6PYZ-4XEC-NPL7` · 리워드 `xSSHU-YLPC-CA3B-26FL` |
| 최신 커밋 | `2e063e1`(**전면광고 후반부 2회 — DAY 70·90**, 빌드 전용 오버레이) — 지면 ID `8de55d3` · 리워드 즉시 지급 `68a500e` |
| 검증 | `onestore/check_build.py` **30/30**(로컬·라이브, 2026-12-15) |

## 2. 빌드

- 재생성: 저장소 루트에서 **`python3 onestore/build.py`** → `onestore/index.html` 생성 · `onestore/assets/tailwind.js` 복사.
- `build.py`가 하는 일
  1. `window.__ONESTORE_BUILD__ = true`를 head 초입에 넣는다(게임 코드보다 먼저).
  2. `AD_CONFIG.mode = 'onestore'` 고정 → 웹·토스 광고 분기 진입 차단.
  3. 웹 외부 광고(애드센스·애드핏) 설정·로더를 제거한다(원스토어는 인앱 광고만 허용).
  4. `one-bridge.js` 모듈 태그와 **전면광고 후반부 마일스톤 오버레이**를 본문 끝에 넣고 canonical을 `/onestore/`로 바꾼다.
- **전면광고 시점은 웹판 원문을 건드리지 않고 빌드에서만 덮어쓴다**(2026-12-15). `build.py`의 `INT_OVERLAY`가 본문 끝에서 `AdBridge.interstitialOnDayEnd`만 교체하므로, 웹판·토스판 게임 코드는 그대로다.
- 원본은 저장소 루트 `index.html`(웹판 원문). **웹판을 고치면 반드시 `build.py`를 다시 돌린다** — 안 돌리면 라이브 원스토어 페이지가 옛 코드로 남는다(2026-12-14 실제로 한 번 겪음).
- `one-bridge.js` — 원스토어 H5 SDK v1.2.0 로드·초기화(`createSDK → initializeAsync → setLoadingProgress(100) → startGameAsync`), pause/exit에서 `pagehide` 저장 훅, `onBackPressed`, `window.__ONESTORE_ADS__` 노출. **`PLACEMENTS`가 지면 ID 자리**다.

## 3. 인앱 광고

### 3-1. 리워드(경험치·체력·지원금 3버튼 = 리워드 지면 1개 공용)

- `AdBridge.showRewarded(type)` → `onestoreRewarded(type)` → `sdk.ads.showRewardedAsync({ placementId, requestId })`.
- **보상 판정: `status === 'rewarded'`면 즉시 지급**(2026-12-14 수정). SSV 콜백 서버가 없는 정적 HTML이라 `getRewardStatusAsync` 폴링(2초×15=30초)을 제거했다. 폴링을 두면 콜백이 없어 영영 `received`가 되지 않고, 끝까지 시청한 사용자에게 "광고 보상 확인이 지연되고 있습니다" 실패가 났다(실제 사용자 제보로 발견).
- `dismissed`(중도 이탈)·`no_fill`·`ad_opt_out`/`platform_not_supported`·`already_showing`은 기존처럼 **미지급**.

### 3-2. 전면(인터스티셜) — 후반부 2회만 (2026-12-15 조정)

사용자 결정(2026-12-15): 원스토어 전면광고가 길고 닫기 불편해 초반에 뜨면 이탈이 크다 → **초반·중반에는 절대 띄우지 않고 게임 후반부에서만 1~2회**.

| 항목 | 값 |
| --- | --- |
| 호출 지점 | `completeDayEnd()` — 하루마감 상태 저장(`saveGame()`)·화면 렌더(`renderIdleScreen`) 뒤 |
| 노출 시점 | **DAY 70 · DAY 90 두 번뿐** (전체 97일 = 만 32세 시작 → 2일에 1살 → 만 80세 은퇴 기준 · DAY 70 = 72%, DAY 90 = 93%) |
| 초반·중반 | DAY 1~69는 **0회** (이전 `state.day % 5 === 0`의 DAY 5·10·15… 주기는 2026-12-15 폐지 — 빌드 오버레이가 덮어씀) |
| 쿨다운 | 마지막 노출 후 **180초(3분)** —안전장치로 유지 |
| 일일 상한 | 로컬 날짜 기준 **하루 3회** — 안전장치로 유지 |
| 요청 조건 | `isOnestore()` + `window.__ONESTORE_ADS__.showInterstitial` + 전면 지면 ID 존재 + `isSupported('interstitial')` |
| 실패 처리 | 시도 자체를 기다리지 않고 `try/catch` + promise `.catch` — 미지원·거부·예외·타임아웃에도 하루마감은 이미 끝난 상태로 진행 |
| 상태 저장 키 | `proReporter.int.v1` (`{last, date, count}`, localStorage 차단 시 세션 기억으로 대체) |
| API | `AdBridge.interstitialCan()` · `interstitialShow(tag)` · `interstitialOnDayEnd(day)` — 마일스톤 목록은 빌드 오버레이의 `INT_MILESTONES = [70, 90]` |

- 조기 이탈 경로(생활비 연체 파산, 사업 돌발 이벤트가 화면을 먼저 차지하는 경우)에서는 부르지 않는다 — 선택 팝업 위에 광고를 덮지 않기 위해서다. 후반에도 이미 엔딩이 난 판은 당연히 부르지 않는다.

## 4. 검증 (`onestore/check_build.py`)

    python3 onestore/check_build.py [URL] [PNG접두]

- 기본값은 라이브 URL. 로컬은 저장소 루트에서 `python3 -m http.server 8931` 후 `http://127.0.0.1:8931/onestore/`로 돌린다.
- 확인 항목(30): 빌드 플래그·브리지 로드·모드·지면 ID 4종·배지·보상 바 3버튼·외부 광고 문자열/요청 0·canonical·**리워드 즉시 지급(<3s, 가짜 `getRewardStatus`는 계속 `pending`)**·중도 이탈 미지급·순찰 진입·**전면광고 타이밍 12종**(DAY 1~97 전체 스윕 → DAY 70·90 딱 2회 / 초반 0회 / 지면 ID / 180초 쿨다운(179초 차단) / 경과 후 노출 / 일 3회 상한 / 지면 없음 / SDK 미지원 / 거부·예외 / 웹·토스 모드 / 실제 `nextDay()` 배선(DAY 69 무호출·DAY 70 1회))·콘솔/예외 0.
- **스윕 검사**: DAY 1~97을 하나씩 넣어 호출이 `[70, 90]` 두 번인지 본다 — 초반·중반 무호출을 사후에 증명하는 항목이다.
- 결과 JSON·스크린샷: `onestore/evidence/check-build.json`, `check-onestore.png`.

## 5. 남은 일

1. **폰(원스토어 앱)에서 1회 확인** — 리워드 시청 완료 시 보상 즉시 지급, 전면광고가 **DAY 70(후반)에서 뜨는지**. 실제 광고는 앱 웹뷰에서만 노출되므로 브라우저 검증으로는 확인할 수 없다. DAY 70까지 가는 플레이가 필요해 짧은 세션으로는 확인이 어렵다(만 32세 시작 → DAY 70 = 만 66세).
2. 광고통계(D-1)에서 노출 수 확인.
3. 애드센스 승인 시: 웹판 `index.html`의 `AD_CONFIG.web.adsenseClient`·`adsenseSlots` 입력(원스토어 빌드는 `build.py`가 이 블록을 비우므로 영향 없음).
