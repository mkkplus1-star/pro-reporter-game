# 앱인토스(WebView) 번들 — 프로신고러 키우기 (토스용 중립 빌드)

`../docs/toss-launch-checklist.md` 의 2번 절차를 이 폴더에서 실행합니다.

## 폴더 구성

| 경로 | 역할 |
| --- | --- |
| `src/index.html` | **토스 배포용 게임 본문(중립 빌드)**. 웹 버전 `../index.html` 에서 정치·시사 풍자 표현(계엄·탄핵·대통령·국회·정계 진출 등)을 가상의 '도시안전위원회' 설정으로 순화한 별도 파일입니다. 토스 쪽 문구 수정은 이 파일에서만 합니다. |
| `dist/` | `build.sh` 로 생성되는 번들(앱인토스 `webBundleDir`). 손으로 고치지 않습니다. |
| `ait-bridge.js` | 토스 광고 SDK를 게임에 주입 (`window.__AIT_ADS__`, `window.PRO_AD_OVERRIDE`) |
| `build.sh` | `src` → `dist` 번들 생성 |
| `check_neutral.py` | 민감 표현·비속어 0건, dist 최신 여부, 광고 연결 점검 |
| `tests/logic_test.py` | QuickJS 헤드리스 로직 테스트(선택, `pip install quickjs`) |

> ⚠️ 웹 버전(`../index.html`)을 `dist/index.html` 로 복사하지 마세요. 웹 버전에는 풍자 문구가 그대로 남아 있어 토스 검수에서 문제가 될 수 있습니다.

## 빌드

```bash
cd toss
./build.sh                       # src/index.html + assets/tailwind.js + ait-bridge.js → dist/
python3 check_neutral.py         # 민감 표현 0건 / dist 최신 확인
python3 tests/logic_test.py      # (선택) 로직 테스트

npm install @apps-in-toss/web-framework
npx ait init                     # apps-in-toss.config.ts 덮어쓰기 → appName 확인
npm run dev                      # 샌드박스 확인
npm run build                    # pro-reporter-game.ait 생성
```

- 광고 그룹 ID는 콘솔 > 인앱 광고에서 발급 후 `ait-bridge.js` 에 입력
- 개발 중에는 테스트 ID(`ait-ad-test-rewarded-id`, `ait-ad-test-banner-id`) 사용
- `dist/index.html` 에는 `<script type="module" src="./ait-bridge.js"></script>` 가 `</body>` 앞에 이미 들어 있습니다.
