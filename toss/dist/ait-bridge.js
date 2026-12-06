// 앱인토스 WebView 번들에서만 로드되는 어댑터 주입 스크립트
// 게임(index.html)은 window.__AIT_ADS__ 를 발견하면 토스 광고 경로로 자동 분기한다.
// 빌드 시 dist/index.html 의 </body> 앞에 다음을 추가:
//   <script type="module" src="./ait-bridge.js"></script>
import { loadFullScreenAd, showFullScreenAd, TossAds } from "@apps-in-toss/web-framework";

window.__APPS_IN_TOSS__ = true;
window.__AIT_ADS__ = { loadFullScreenAd, showFullScreenAd, TossAds };

// 광고 그룹 ID는 콘솔 > 인앱 광고 > 광고 그룹에서 발급된 값을 넣는다.
// 보상 유형(exp / stamina / money)마다 따로 만든 그룹 ID를 넣으면 유형별로 다른 광고가 뜬다.
// 유형별 ID를 비워 두면 rewardedAdGroupId 하나를 공통으로 쓴다.
window.PRO_AD_OVERRIDE = {
  mode: "toss",
  toss: {
    bannerAdGroupId: "",
    rewardedAdGroupId: "ait-ad-test-rewarded-id", // 테스트 ID. 출시 전 실제 리워드 광고 그룹 ID 로 교체
    rewardedAdGroupIds: {
      exp: "",
      stamina: "",
      money: "",
    },
  },
};
