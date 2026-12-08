# 앱인토스(Apps in Toss) 출시 체크리스트 — 프로신고러 키우기

출처: 앱인토스 개발자센터(2026-12 확인)
- 미니앱 등록: https://developers-apps-in-toss.toss.im/guide/operation/console-workspace
- 기존 웹 프로젝트 SDK 연동: https://developers-apps-in-toss.toss.im/ai-vibe-coding/tutorials/webview
- 인앱 광고(보상형): https://developers-apps-in-toss.toss.im/documentation/common/monetization/iaa/interstitial-rewarded-ad
- 배너 SDK(TossAds): https://developers-apps-in-toss.toss.im/documentation/sdk/domains-api/ads/tossads
- 인앱 광고 정책: https://developers-apps-in-toss.toss.im/guide/monetization/in-app-ad
- 사업자 등록: https://developers-apps-in-toss.toss.im/guide/operation/register-business

## 0. 먼저 알아야 할 제약

| 항목 | 내용 |
| --- | --- |
| 사용 연령 | 앱인토스는 **만 19세 이상** 사용자만 제공 |
| 게임 등급분류 | **필수**. 스토어(자체등급분류: 구글/애플/원스토어) 링크 또는 게임물관리위원회 등급분류증명서 PDF |
| 사업자 | 출시는 비사업자도 가능. 단 **인앱 광고 수익 5,000원 초과 시** 사업자·정산 정보 등록 필요(도달 시 5영업일 유예) |
| 광고 시작 조건 | **자연 유입 방문자 누적 500명** 이상이면 콘솔에서 인앱 광고 시작(12/26부터 적용, 게임 예외는 2027-01-03 폐지) |
| 광고 정책 | 앱인토스 인앱 광고는 **Google AdMob 정책**을 따름 |
| 번들 크기 | `.ait` 압축 해제 기준 100MB 이하 |

## 1. 콘솔 가입 · 앱 등록

1. https://apps-in-toss.toss.im 접속 → 토스 비즈니스 계정으로 회원가입 (만 19세 이상 + 본인 명의 토스 앱 로그인 필요)
2. 워크스페이스 생성 (사업자당 1개, 이름은 고유)
3. 앱 등록: 앱 이름 `프로신고러 키우기`, **appName**(예: `pro-reporter-game`, 한 번 정하면 변경 불가), **앱 유형: 게임**
4. 카테고리 선택(게임 장르), 고객문의 이메일, 검색 키워드, 썸네일, 게임 설명 입력

## 2. 웹 프로젝트를 미니앱으로 빌드

이 저장소는 단일 HTML 웹게임이라 "기존 웹 프로젝트 SDK 연동" 경로를 씁니다.
**토스 빌드는 웹 버전이 아니라 중립 빌드(`toss/src/index.html`)를 씁니다.**

```bash
cd toss
./build.sh                       # src → dist (index.html, assets/tailwind.js, ait-bridge.js)
python3 check_neutral.py         # 민감 표현 0건 / dist 최신 확인

npm install @apps-in-toss/web-framework
npx ait init                     # apps-in-toss.config.ts 생성 → appName 확인 (webBundleDir: "dist")
npm run dev                      # 로컬 미니앱 확인
npm run build                    # pro-reporter-game.ait 생성
```

- console에 `.ait` 업로드 → **토스앱 테스트(QR)** 최소 1회 완료 → 검토 요청
- 검토: 영업일 3~7일 (앱 등록 검수는 1~2일)

## 2-1. 토스용 중립(순화) 빌드

웹 버전(`/index.html`)은 풍자 톤을 그대로 두고, 토스 배포본만 따로 중립화했습니다.
게임 구조(스탯·선출 미니게임·임기·엔딩 13종)와 광고 보상 3종(경험치 +60 / 체력 +45 / 지원금 35,000원)은 동일합니다.

| 구분 | 웹 버전 (`index.html`) | 토스 빌드 (`toss/src/index.html`) |
| --- | --- | --- |
| 최고 직책 | 대통령 (5년 국정) | **안전국장** (도시안전위원회, 5년 임기) |
| 중간 선출 | 국회의원 선거 (N선) | **명예 시민대표 선출** (N선) |
| 직책 표기 | 국회의원·원내대표·상임위원장 등 | 명예 시민대표·분과위원장·대표단장·원로 고문 |
| 선출 명칭 | 총선/대선, 공천, 선관위 | 시민투표, 추천 심사, 투표관리위원회 |
| 비상사태 이벤트 | 비상계엄 선포 | **긴급 재난대응령** 발동 (가상 도시 화학탱크 화재) |
| 4년차 최악 선택 | 계엄 선포 → 탄핵 파면 엔딩 | 대응령 남용 → 시민 해임 투표 퇴진 엔딩 |
| 지지율 | 국정 지지율 (하야선) | 시민 신뢰도 (해임선) |
| 긴급특보 10종 | 현대사 실제 사건 모티브 | 가상 도시 픽션 (실제 사건·인물명 없음) |
| 군납 비리 | 군 장병 급식 | 학교 급식 납품 비리 |
| 엔딩 문구 | 대통령·헌정사 표현 | 안전국장·안전총괄장 표현 |
| 사업 엔딩 3종 | 동일 (AI 테크·미디어 제국·탐정 법인) | 동일 문구 그대로 (정치 표현 없음) |

검사: `python3 toss/check_neutral.py` → 정치·시사 키워드(계엄·탄핵·대통령·국회·선거·정계 등)와 비속어 0건.
토스에서 문구를 고칠 때는 `toss/src/index.html` 만 수정하고 `./build.sh` 로 dist를 다시 만드세요.

## 3. 게임 등급분류 서류

자체등급분류(스토어 출시)를 받은 경우 콘솔에서 아래를 입력해야 합니다.

- 게임 등급 정보: 스토어 링크(앱스토어/구글플레이/원스토어/Microsoft Store) + 기본 정보(사업자 또는 개인 정보)
- 자체등급분류 게임물 정보: 게임물관리위원회 "자체등급분류 게임물 조회"에서 조회한 등록자명·자체등급분류사업자명·등급분류일자·등급분류번호·이용등급·내용정보
- 대표자 인감/사인 이미지, 플레이 화면 2장(자체등급분류본) + 2장(앱인토스본)
- 스토어 출시 없이 게임물위원회 심의를 받은 경우: 등급분류증명서 PDF

> 현재 이 게임은 스토어 등급분류 이력이 없으므로, **구글플레이(또는 원스토어)에 먼저 등급분류 후** 그 정보를 입력하거나 게임물위원회 심의를 받아야 합니다.

## 4. 광고 연동 (이미 코드에 반영됨)

1. 콘솔 → 인앱 광고 → 광고 그룹 생성
   - 배너: `메인_배너`, 리워드: `보상_경험치` 등 유형+위치로 이름 지정
   - 리워드 광고는 **보상 이름·수량**(예: 경험치 60)을 실제 지급값과 동일하게 입력
2. 발급된 `adGroupId`를 `toss/ait-bridge.js`의 `PRO_AD_OVERRIDE`에 넣고 배포
3. 개발 중에는 테스트 ID 사용: `ait-ad-test-rewarded-id`, `ait-ad-test-banner-id`
   (실제 ID로 테스트하면 정책 위반)
4. 리워드는 반드시 `userEarnedReward` 이벤트에서만 지급 (게임 코드 반영됨). `dismissed`만으로 지급 금지.
5. 자연 유입 500명 달성 전까지는 광고가 생성되지 않으므로, 게임은 광고 없이도 완결되게 동작해야 함(현재 코드: 광고 실패 시 안내만 하고 게임 진행 유지).

## 5. 출시 전 자체 점검

- [ ] 토스앱 5.241.0 이상에서 배너·리워드 광고 노출 확인 (구버전: `isSupported()` false → 안내)
- [ ] 광고 닫기 후 게임 상태 유지, 뒤로가기 정상
- [ ] 리워드 한도(하루 5/5/3회)와 쿨다운 동작
- [ ] 만 19세 미만 접근 불가 안내(플랫폼 정책)
- [x] 정치·사회 풍자 표현 — 토스 배포는 중립 빌드(`toss/src`)를 사용, 민감 키워드 0건(`toss/check_neutral.py`)
- [ ] 개인정보처리방침·문의처 노출 (게임 하단 고지)
