#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""원스토어(ONE store) Web 상품용 실행 페이지 생성.

- 원본: toss/src/index.html (중립/순화 빌드 — 스토어 제출용과 동일한 문구 기준)
- 하는 일:
  1. window.__ONESTORE_BUILD__ = true 를 head 초입에 넣어 광고 어댑터가 원스토어 분기를 타게 한다.
  2. 앱인토스 브리지(ait-bridge.js) 태그를 원스토어 브리지(one-bridge.js)로 바꾼다.
  3. assets/tailwind.js 를 함께 배치한다.
- 실행 URL: https://mkkplus1-star.github.io/pro-reporter-game/onestore/
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "toss", "src", "index.html")
OUT_DIR = HERE
FLAG = "<script>\n        window.__ONESTORE_BUILD__ = true;\n    </script>\n"

html = open(SRC, encoding="utf-8").read()

if "window.__ONESTORE_BUILD__ = true" in html:
    sys.exit("이미 생성된 파일입니다. toss/src/index.html(원본)에서 다시 생성하세요.")

# 1) 환경 플래그 — 게임 코드보다 먼저
anchor = '    <script src="./assets/tailwind.js"></script>'
if html.count(anchor) != 1:
    sys.exit("tailwind 스크립트 앵커를 찾지 못했습니다")
html = html.replace(anchor, FLAG + anchor, 1)

# 2) 토스 브리지 → 원스토어 브리지
ait_tag = '<script type="module" src="./ait-bridge.js"></script>'
if html.count(ait_tag) != 1:
    sys.exit("ait-bridge 태그를 찾지 못했습니다")
html = html.replace(
    "    <!-- 앱인토스 WebView 전용 어댑터 (토스 빌드에서만 로드). 웹 빌드에는 포함하지 않는다. -->\n",
    '',
)
html = html.replace(
    '    <script type="module" src="./ait-bridge.js"></script>',
    "    <!-- 원스토어 Web 상품 전용 브리지 (원스토어 빌드에서만 로드) -->\n"
    '    <script type="module" src="./one-bridge.js"></script>',
    1,
)

# 3) canonical 은 실행 URL 로
html = html.replace(
    '<link rel="canonical" href="https://mkkplus1-star.github.io/pro-reporter-game/">',
    '<link rel="canonical" href="https://mkkplus1-star.github.io/pro-reporter-game/onestore/">',
    1,
)

open(os.path.join(OUT_DIR, "index.html"), "w", encoding="utf-8").write(html)

os.makedirs(os.path.join(OUT_DIR, "assets"), exist_ok=True)
shutil.copy(os.path.join(HERE, "..", "assets", "tailwind.js"), os.path.join(OUT_DIR, "assets", "tailwind.js"))

checks = [
    ("환경 플래그", "window.__ONESTORE_BUILD__ = true" in html),
    ("one-bridge 태그", 'src="./one-bridge.js"' in html),
    ("ait-bridge 제거", "ait-bridge.js" not in html),
    ("onestore 분기", "onestoreRewarded" in html),
]
for name, ok in checks:
    print(("OK   " if ok else "FAIL ") + name)
print("index.html:", len(html), "bytes")
sys.exit(0 if all(ok for _, ok in checks) else 1)
