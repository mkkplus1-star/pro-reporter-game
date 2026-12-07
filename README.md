# 프로신고러 키우기: 정의구현 백수생활

불법 주정차·꽁초 투기·원산지 둔갑 같은 생활 위반(게임 속 명칭 **빌런**)을 순찰·채증·신고로 잡으며
백수에서 국회의원·대통령까지 키우는 **법령 퀴즈 생활 시뮬레이션 게임**입니다.
브라우저에서 바로 실행되는 단일 웹게임이며, 웹(GitHub Pages + 애드센스/애드핏)과
토스 앱인토스(리워드 광고) 양쪽 배포를 전제로 광고 어댑터가 분리돼 있습니다.

- 라이브(웹): https://mkkplus1-star.github.io/pro-reporter-game/
- 토스 앱인토스 배포본: 정치 풍자 표현을 가상 설정으로 중립화한 별도 빌드입니다. `toss/README.md` 참고 (`toss/src/index.html` → `./build.sh` → `dist/`)
- 원본 제작: Gemini로 만든 단일 HTML → 이 저장소에서 순화·광고 연동 개편

## 게임 구성

| 화면 | 내용 |
| --- | --- |
| 📸 순찰 | 생활 단속 11종 + 실제 사건 모티브 긴급특보 10종. 번호판 대조·1분 간격 채증 등 실제 신고 요건을 퀴즈로 판별 |
| 🎙️ 방송·정계 | 유튜브 제보 채널 출연 → 일타강사 → 공중파 → 국회의원 선거(유세 3단계, 초선·재선·3선·4선 이상 문항 구분) → 대통령 선거(4단계) → 5년 국정 |
| 👹 빌런도감 | 12종 빌런 수집, 4·8·12종 마일스톤 보상 |
| 💎 장비·투자 | 채증 장비/체력 업그레이드, 공익재단 기부, 탐사 다큐·공익소송 투자 |
| 🛌 하루마감 | 일일 생활비 정산 후 질문 없이 바로 휴식(체력 전부 회복·날짜 경과), 3일 연체 시 파산 엔딩 |
| 🎁 광고 보상 | 광고 시청으로 경험치 +60 / 체력 +45 / 긴급 지원금 35,000원 (리워드별 하루 한도·쿨다운) |
| 💾 저장·이어하기 | 진행 상황을 기기에 자동 저장. 다시 열면 "이어서 하기 / 새로 시작" 선택, 하단 '기록 삭제'로 초기화. 선출 유세·임기 문항 도중에 새로고침해도 보던 그 지점에서 이어집니다 |

엔딩 8종(대통령 2, 영웅, 스타, 은퇴, 준우승, 파산, 탄핵 등)이 있습니다.

### 직업·칭호 승급 규칙 (2026-12-08)

상단 직업/칭호는 레벨만으로는 바뀌지 않습니다. 해당 방송 출연(또는 선거 당선)을 **실제로 성공한 기록**이 있어야 오릅니다.

| 칭호 | 필요 조건 |
| --- | --- |
| 동네 백수 파파라치 | 기본 |
| 블박 참교육 유튜버 | Lv.4 + 블박 제보 채널 출연 성공 1회 이상 |
| 지자체 공익신고 일타강사 | Lv.6 + 일타강사 특강 성공 1회 이상 |
| 공중파 출연 프로신고러 | Lv.8 + 공중파 시사토론 출연 성공 1회 이상 |
| 국민 공익감시관 | Lv.11 + 방송 3종 모두 출연 성공 |
| 초선~N선 국회의원 | 총선 당선 (레벨과 무관하게 당선 기록으로 표시) |

출연 성공 횟수는 저장본(`broadcastDone`)에 남고, 옛 저장본에는 이 값이 없으므로 그 채널의 출연 이력(`usedBroadcastIdx`)이 있으면 1회 성공으로 인정합니다. 대기 화면에 '다음 직업' 조건이 표시됩니다.

### 노화 (만 40세 이상)

만 40세가 넘으면 1년(게임 2일)마다 최대 체력이 3씩 줄어듭니다. 하한은 90이라 최종 단계(대통령 선거 출마, 체력 85 소모)는 계속 도전할 수 있습니다. 하루마감·선거 실패·임기 경과로 나이가 오를 때마다 `👴 [노화]` 로그가 뜨고, 대기 화면에 노화 상태가 표시됩니다. 이미 적용한 햇수(`agedYears`)를 저장해 같은 나이를 두 번 깎지 않습니다.

## 광고 구조 (웹 · 토스 겸용)

게임 코드는 하나이고 `AdBridge`가 실행 환경을 자동 감지해 광고 호출만 바꿔 끼웁니다.

```
                 ┌──────────── 게임(공통) ────────────┐
                 │ openRewardCenter('exp'|'stamina'|'money') │
                 └──────────────┬─────────────────────┘
                                │  AdBridge.showRewarded(type)
              ┌─────────────────┴──────────────────┐
       env = 'toss'                          env = 'web'
  loadFullScreenAd → showFullScreenAd   ① AdSense H5 Ad Placement (window.adBreak)
  userEarnedReward 수신 시에만 지급       ② 없으면 데모 시청 화면(승인 전)
              │                                  │
        TossAds.attachBanner               ins.adsbygoogle / kakao_ad_area
```

- **토스**: `loadFullScreenAd` → `showFullScreenAd` (`userEarnedReward` 이벤트에서만 보상), 배너는 `TossAds.attachBanner`.
  웹뷰 번들에서 `toss/ait-bridge.js`가 `window.__AIT_ADS__`를 주입하면 자동으로 토스 경로로 동작합니다.
- **웹**: 애드센스 승인 전에는 상·하단에 **광고 영역(자리표시)** 만 두고, 보상 버튼은 5초 데모 시청 화면으로 동작합니다.
  승인 후 `AD_CONFIG.web.adsenseClient`(+슬롯 ID) 또는 `AD_CONFIG.web.adfitUnits`만 채우면 실제 광고로 바뀝니다.
- **리워드 밸런스**: 경험치·체력 하루 5회(쿨다운 20초), 지원금 하루 3회(쿨다운 60초). 사용량은 `localStorage`에 날짜와 함께 저장되어 새로고침으로 초기화되지 않습니다.
- **체력/생활비 구제**: 체력 35 미만에서 순찰 버튼을 누르면 광고 회복 선택지, 생활비가 부족해 하루마감을 누르면 지원금 선택지가 뜹니다.
- **GA4**: `G-NTSP6HP2P4` 로드 + `ad_reward_click` / `ad_reward_granted` / `ad_impression` / `game_start` 이벤트.

### 광고 ID 넣는 곳

`index.html`의 `AD_CONFIG` (또는 배포 시 `window.PRO_AD_OVERRIDE` 주입):

```js
web:  { adsenseClient: 'ca-pub-...', adsenseSlots: { top: '1234567890', bottom: '0987654321' },
        adfitUnits: { top: '', bottom: '' }, h5Rewarded: true }
toss: { bannerAdGroupId: '콘솔 발급 ID', rewardedAdGroupId: 'ait-ad-test-rewarded-id' }
```

## 파일

- `index.html` — 게임 본체(단일 파일 + Tailwind 런타임)
- `assets/tailwind.js` — Tailwind Play 런타임 동봉본(CDN 미사용, 토스 WebView 오프라인 대응)
- `docs/toss-launch-checklist.md` — 앱인토스 출시 절차·요건 정리
- `docs/verification.md` — 라이브 검증 기록
- `mobile-check.html` — 390·360px 뷰포트 확인용(iframe) 페이지
- `toss/` — 앱인토스 WebView 번들용 어댑터/설정 템플릿

## 로컬 실행

```bash
python3 -m http.server 8123
# http://localhost:8123/index.html
```

## 고지

가상의 상황을 다룬 오락 콘텐츠이며, 등장 법령·과태료 수치는 공개 자료 기반 참고 설명입니다.
게임은 서버 저장·회원가입이 없고, 통계(GA4)와 광고(AdSense/AdFit/앱인토스 SDK)만 쿠키를 사용할 수 있습니다.
진행 상황은 기기 브라우저 저장소(`localStorage`, 토스 WebView는 SDK `Storage` 우선)에만 자동 저장되며 서버로 전송되지 않습니다.
