import { defineConfig } from "@apps-in-toss/web-framework/config";

// npx ait init 이 만들어 주는 설정 파일 템플릿입니다.
// appName 은 앱인토스 콘솔에 등록한 값과 반드시 동일해야 합니다.
export default defineConfig({
  appName: "pro-reporter-game",
  webView: {},
  permissions: [],
  webBundleDir: "dist",
});
