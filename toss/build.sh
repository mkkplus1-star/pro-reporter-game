#!/usr/bin/env bash
# 토스(앱인토스) 번들 생성 — toss/src 의 중립(순화) 빌드를 dist 로 복사합니다.
# 주의: 웹 버전(../index.html)을 dist 로 복사하지 마세요. 웹 버전에는 정치 풍자 문구가 남아 있습니다.
set -euo pipefail
cd "$(dirname "$0")"

test -f src/index.html || { echo "src/index.html 없음"; exit 1; }
mkdir -p dist/assets
cp src/index.html dist/index.html
cp ../assets/tailwind.js dist/assets/tailwind.js
cp ait-bridge.js dist/ait-bridge.js

grep -q 'src="./ait-bridge.js"' dist/index.html || {
  echo "dist/index.html 에 ait-bridge.js 스크립트 태그가 없습니다"; exit 1;
}

echo "dist/ 생성 완료: $(wc -c < dist/index.html) bytes"
