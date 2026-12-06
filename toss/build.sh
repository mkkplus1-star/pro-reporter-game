#!/usr/bin/env bash
# 토스(앱인토스) 번들 생성 — toss/src 의 중립(순화) 빌드를 dist 로 복사합니다.
# 주의: 웹 버전(../index.html)을 dist 로 복사하지 마세요. 웹 버전에는 정치 풍자 문구가 남아 있습니다.
#       MS 스토어 PWA 등록은 이 dist 를 그대로 씁니다(manifest·서비스 워커·아이콘).
set -euo pipefail
cd "$(dirname "$0")"

test -f src/index.html || { echo "src/index.html 없음"; exit 1; }
mkdir -p dist/assets dist/icons dist/screenshots
cp src/index.html dist/index.html
cp ../assets/tailwind.js dist/assets/tailwind.js
cp ait-bridge.js dist/ait-bridge.js

# --- PWA 자산 (MS 스토어 PWA 등록용) ---
cp pwa/manifest.json dist/manifest.json
cp pwa/sw.js dist/sw.js
cp pwa/icons/*.png dist/icons/
cp pwa/screenshots/*.png dist/screenshots/
# 게임 본문은 건드리지 않고 head/body 에 배선 블록만 삽입(여러 번 실행해도 안전)
python3 pwa/inject_pwa.py dist/index.html

grep -q 'src="./ait-bridge.js"' dist/index.html || {
  echo "dist/index.html 에 ait-bridge.js 스크립트 태그가 없습니다"; exit 1;
}
grep -q 'rel="manifest"' dist/index.html || {
  echo "dist/index.html 에 manifest 링크가 없습니다"; exit 1;
}
grep -q "register('./sw.js')" dist/index.html || {
  echo "dist/index.html 에 서비스 워커 등록이 없습니다"; exit 1;
}

echo "dist/ 생성 완료: $(wc -c < dist/index.html) bytes"
