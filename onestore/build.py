#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""원스토어(ONE store) Web 상품용 실행 페이지 생성.

- 원본: ../index.html (웹판 원문 — 대통령·국회의원 버전)
- 하는 일:
  1. window.__ONESTORE_BUILD__ = true 를 head 초입에 넣어 광고 어댑터가 원스토어 분기를 타게 한다.
  2. AD_CONFIG.mode 를 'onestore' 로 고정한다(웹·토스 분기 진입 차단).
  3. 웹 외부 광고(구글 애드센스·카카오 애드핏) 설정·로더를 제거한다.
     → 원스토어는 인앱 광고만 허용하고 외부 광고 SDK·스크립트를 금지한다.
  4. 원스토어 브리지(one-bridge.js) 태그를 본문 끝에 넣는다.
  5. canonical 을 실행 URL 로 바꾸고 assets/tailwind.js 를 함께 배치한다.
- 실행 URL: https://mkkplus1-star.github.io/pro-reporter-game/onestore/
- 전면광고: 웹판 원문은 건드리지 않고, 이 빌드에서만 노출 시점을 후반부 마일스톤
  (DAY 70·90, 전체 97일의 72%·93%)으로 덮어쓴다. 초반·중반에는 요청하지 않는다.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "index.html")          # 웹판 원문(대통령·국회의원 버전)
OUT_DIR = HERE
FLAG = "<script>\n        window.__ONESTORE_BUILD__ = true;\n    </script>\n"
BRIDGE = (
    "    <!-- 원스토어 Web 상품 전용 브리지 (원스토어 빌드에서만 로드) -->\n"
    '    <script type="module" src="./one-bridge.js"></script>\n'
)

# 전면광고 노출 시점 오버레이 — 웹판 원문(index.html)은 그대로 두고 원스토어 빌드에서만 덮어쓴다.
# 2026-12-15 사용자 결정: 전면광고가 길고 닫기 불편해 초반에 뜨면 이탈이 크다 →
#   초반·중반에는 절대 띄우지 않고 게임 후반부 마일스톤 2곳에서만 요청한다.
#   만 32세 시작 → 2일에 1살 → 만 80세 은퇴 엔딩 = DAY 97.  DAY 70(72%) · DAY 90(93%).
#   쿨다운(180초)·하루 3회 상한·지면 ID 확인은 기존 AdBridge.interstitialShow 가 그대로 지킨다.
INT_OVERLAY = (
    "    <!-- 원스토어 전면광고: 후반부 마일스톤에서만 (빌드 전용 오버레이 · 웹 원문 무수정) -->\n"
    "    <script>\n"
    "      (function () {\n"
    "        var AD = (typeof AdBridge !== 'undefined') ? AdBridge : null;\n"
    "        if (!AD || typeof AD.interstitialOnDayEnd !== 'function' || typeof AD.interstitialShow !== 'function') return;\n"
    "        var INT_MILESTONES = [70, 90];   // 전체 97일 중 DAY 70(72%) · DAY 90(93%) — 이 두 날에만\n"
    "        AD.interstitialOnDayEnd = function (day) {\n"
    "          try {\n"
    "            var d = Math.floor(Number(day));\n"
    "            if (!isFinite(d) || INT_MILESTONES.indexOf(d) < 0) return false;\n"
    "            return AD.interstitialShow('day' + d);\n"
    "          } catch (e) { return false; }\n"
    "        };\n"
    "      })();\n"
    "    </script>\n"
)

# 웹 외부 광고 설정 블록(원본 그대로) — 원스토어 빌드에서는 빈 객체로 대체한다.
WEB_AD_BLOCK = """            web: {
                adsenseClient: '',        // 애드센스 승인 후 'ca-pub-0000000000000000'
                adsenseSlots: { top: '', bottom: '' },   // 광고 단위(슬롯) ID
                adfitUnits: { top: '', bottom: '' },     // 카카오 애드핏 광고단위 ID (선택)
                h5Rewarded: true          // AdSense H5 보상형(adBreak) 훅 사용
            },"""
WEB_AD_BLOCK_NEW = "            web: {},                  // 원스토어 빌드: 웹 외부 광고(애드센스·애드핏) 설정 제거"

# 제거할 외부 광고 로더 함수 — 이름만 남기고 본문을 비운다(호출부는 그대로 둔다).
EXTERNAL_AD_FUNCS = {
    "loadAdSense": "원스토어 빌드: 구글 애드센스 스크립트 로드 제거",
    "adfitLoader": "원스토어 빌드: 카카오 애드핏 스크립트 로드 제거",
    "renderWebBanner": "원스토어 빌드: 웹 배너(애드센스·애드핏) 렌더 제거",
}


def strip_function_body(src, name, note):
    """`function name(...) { ... }` 의 본문을 빈 스텁으로 바꾼다. 찾지 못하면 None."""
    marker = "function %s(" % name
    i = src.find(marker)
    if i < 0:
        return None
    line_start = src.rfind("\n", 0, i) + 1
    indent = src[line_start:i]
    j = src.find("{", i)
    depth = 0
    k = j
    quote = None
    while k < len(src):
        c = src[k]
        if quote:
            if c == "\\":
                k += 2
                continue
            if c == quote:
                quote = None
            k += 1
            continue
        if c in "\"'`":
            quote = c
        elif c == "/" and src[k:k + 2] == "//":
            nl = src.find("\n", k)
            if nl < 0:
                return None
            k = nl + 1
            continue
        elif c == "/" and src[k:k + 2] == "/*":
            endc = src.find("*/", k)
            if endc < 0:
                return None
            k = endc + 2
            continue
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                break
        k += 1
    else:
        return None
    body_end = src.find("\n", k)
    if body_end < 0:
        body_end = len(src)
    stub = "%sfunction %s() { /* %s */ }" % (indent, name, note)
    return src[:line_start] + stub + src[body_end:]


html = open(SRC, encoding="utf-8").read()

if "window.__ONESTORE_BUILD__ = true" in html:
    sys.exit("이미 생성된 파일입니다. ../index.html(웹판 원문)에서 다시 생성하세요.")
if "대통령" not in html:
    sys.exit("원본이 웹판 원문(대통령 버전)이 아닙니다: %s" % SRC)

# 1) 환경 플래그 — 게임 코드보다 먼저
anchor = '    <script src="./assets/tailwind.js"></script>'
if html.count(anchor) != 1:
    sys.exit("tailwind 스크립트 앵커를 찾지 못했습니다")
html = html.replace(anchor, FLAG + anchor, 1)

# 2) 광고 모드 고정 — 웹/토스 분기로 새지 않게
mode_old = "            mode: 'auto',                 // 'auto' | 'web' | 'toss' (강제 지정용)"
if html.count(mode_old) != 1:
    sys.exit("AD_CONFIG.mode 앵커를 찾지 못했습니다")
html = html.replace(
    mode_old,
    "            mode: 'onestore',             // 원스토어 빌드 고정 — 웹/토스 광고 분기 차단",
    1,
)

# 3) 웹 외부 광고 설정 제거
if html.count(WEB_AD_BLOCK) != 1:
    sys.exit("AD_CONFIG.web 블록을 찾지 못했거나 형태가 다릅니다")
html = html.replace(WEB_AD_BLOCK, WEB_AD_BLOCK_NEW, 1)

# 4) 웹 외부 광고 로더 함수 본문 제거 (애드센스·애드핏 스크립트를 만들지 않는다)
for name, note in EXTERNAL_AD_FUNCS.items():
    out = strip_function_body(html, name, note)
    if out is None:
        sys.exit("%s 함수를 찾지 못했습니다" % name)
    html = out

# 5) 원스토어 브리지 태그 + 전면광고 후반부 마일스톤 오버레이 (본문 끝)
if 'src="./one-bridge.js"' in html:
    sys.exit("one-bridge 태그가 이미 있습니다")
if html.count("</body>") != 1:
    sys.exit("</body> 앵커를 찾지 못했습니다")
html = html.replace("</body>", BRIDGE + INT_OVERLAY + "</body>", 1)

# 6) canonical 은 실행 URL 로
html = html.replace(
    '<link rel="canonical" href="https://mkkplus1-star.github.io/pro-reporter-game/">',
    '<link rel="canonical" href="https://mkkplus1-star.github.io/pro-reporter-game/onestore/">',
    1,
)

# 검색 색인 제외(2026-12-20): 원스토어 Web 상품 실행 페이지는 본체 웹판과 같은 내용이라 중복 색인을 막는다.
_ROBOTS_INDEX = '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">'
if _ROBOTS_INDEX in html:
    html = html.replace(_ROBOTS_INDEX, '<meta name="robots" content="noindex,follow">', 1)
else:
    html = html.replace('</head>', '    <meta name="robots" content="noindex,follow">\n</head>', 1)

open(os.path.join(OUT_DIR, "index.html"), "w", encoding="utf-8").write(html)

os.makedirs(os.path.join(OUT_DIR, "assets"), exist_ok=True)
shutil.copy(os.path.join(HERE, "..", "assets", "tailwind.js"), os.path.join(OUT_DIR, "assets", "tailwind.js"))

checks = [
    ("환경 플래그", "window.__ONESTORE_BUILD__ = true" in html),
    ("one-bridge 태그", 'src="./one-bridge.js"' in html),
    ("ait-bridge 제거", "ait-bridge.js" not in html),
    ("광고 모드 고정", "mode: 'onestore'" in html),
    ("onestore 분기", "onestoreRewarded" in html),
    ("원스토어 지면 배선", "onestorePlacement" in html),
    ("전면광고 가드", "function interstitialOnDayEnd(day)" in html and "INT_GATE" in html),
    ("전면광고 호출 지점(하루마감)", "AdBridge.interstitialOnDayEnd(state.day)" in html),
    ("전면광고 후반부 오버레이", "var INT_MILESTONES = [70, 90];" in html and "AD.interstitialOnDayEnd = function (day)" in html),
    ("웹판 원문 무수정(5일 주기 가드 그대로)", "const INT_GATE = { earlyDay: 5, stepDay: 5" in html),
    ("보상 즉시 지급(SSV 폴링 없음)", "getRewardStatus(requestId)" not in html),
    ("보상 바 숨김 정책", "function markLimited()" in html and 'id="ad-reward-section"' in html),
    ("애드센스 제거", "adsbygoogle" not in html and "pagead2.googlesyndication" not in html),
    ("애드핏 제거", "daumcdn" not in html and "kakao_ad_area" not in html),
    ("대통령 버전 원문", "대통령" in html),
]
for name, ok in checks:
    print(("OK   " if ok else "FAIL ") + name)
print("index.html:", len(html), "bytes")
sys.exit(0 if all(ok for _, ok in checks) else 1)
