# 앱인토스(WebView) 번들 준비 폴더

`../docs/toss-launch-checklist.md` 의 2번 절차를 이 폴더에서 실행합니다.

```bash
npm install @apps-in-toss/web-framework
npx ait init                     # apps-in-toss.config.ts 덮어쓰기 → appName 확인
mkdir -p dist/assets
cp ../index.html dist/index.html
cp ../assets/tailwind.js dist/assets/tailwind.js
cp ait-bridge.js dist/ait-bridge.js
# dist/index.html 의 </body> 앞에 <script type="module" src="./ait-bridge.js"></script> 추가
npm run dev                      # 샌드박스 확인
npm run build                    # pro-reporter-game.ait 생성
```

- `ait-bridge.js` : 토스 광고 SDK를 게임에 주입 (`window.__AIT_ADS__`, `window.PRO_AD_OVERRIDE`)
- 광고 그룹 ID는 콘솔 > 인앱 광고에서 발급 후 `ait-bridge.js` 에 입력
- 개발 중에는 테스트 ID(`ait-ad-test-rewarded-id`, `ait-ad-test-banner-id`) 사용
