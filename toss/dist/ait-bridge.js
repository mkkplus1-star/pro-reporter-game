// 앱인토스 WebView 번들에서만 로드되는 어댑터 주입 스크립트
// 게임(index.html)은 window.__AIT_ADS__ 를 발견하면 토스 광고 경로로,
// window.__AIT_STORAGE__ 를 발견하면 토스 네이티브 저장소로 자동 분기한다.
// 빌드 시 dist/index.html 의 </body> 앞에 다음을 추가:
//   <script type="module" src="./ait-bridge.js"></script>
import * as AIT from "@apps-in-toss/web-framework";

const { loadFullScreenAd, showFullScreenAd, TossAds } = AIT;

window.__APPS_IN_TOSS__ = true;
window.__AIT_ADS__ = { loadFullScreenAd, showFullScreenAd, TossAds };

// 게임 진행 상황 저장용 네이티브 저장소(Storage.getItem/setItem/removeItem).
// SDK 버전이 Storage 를 내보내지 않으면 null 로 두고, 게임은 localStorage 로 폴백한다.
window.__AIT_STORAGE__ = AIT.Storage || null;

// 광고 그룹 ID는 콘솔 > 인앱 광고 > 광고 그룹에서 발급된 값을 넣는다.
// 보상 유형(exp / stamina / money)마다 따로 만든 그룹 ID를 넣으면 유형별로 다른 광고가 뜬다.
// 유형별 ID를 비워 두면 rewardedAdGroupId 하나를 공통으로 쓴다.
window.PRO_AD_OVERRIDE = {
  mode: "toss",
  toss: {
    // 2026-12-11 앱인토스 콘솔 > 인앱 광고 > 광고 그룹에서 발급된 실제 ID
    bannerAdGroupId: "ait.v2.live.686b71b4e8244dcb",   // 메인 배너
    rewardedAdGroupId: "ait.v2.live.bca3e217d09f4139", // 공통 폴백(지원금 그룹)
    rewardedAdGroupIds: {
      exp: "ait.v2.live.ebfdb179c7e5468e",     // 보상_경험치 +60
      stamina: "ait.v2.live.d4cdd362fd6c40a1", // 보상_체력 +45
      money: "ait.v2.live.bca3e217d09f4139",   // 보상_지원금 35000원
    },
  },
};
