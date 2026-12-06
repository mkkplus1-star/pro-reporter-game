#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""토스 빌드 중립성·번들 검사 (표준 라이브러리만 사용).

    python3 toss/check_neutral.py

1) 정치·시사 민감 표현 / 비속어가 toss/src·toss/dist 에 0건인지
2) toss/dist 가 toss/src 와 동일한지 (build.sh 재실행 여부)
3) 앱인토스 번들 연결(ait-bridge.js, tailwind.js, AdBridge)이 살아 있는지
를 확인합니다. 하나라도 어긋나면 종료코드 1.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / 'src/index.html'
DIST = ROOT / 'dist/index.html'

# 정치·시사 풍자로 읽힐 수 있는 표현 (검수 반려 위험)
SENSITIVE = [
    '계엄', '탄핵', '대통령', '국회', '의원', '정계', '여당', '야당', '청와대', '정권',
    '총선', '대선', '공천', '선관위', '국정', '하야', '파면', '촛불', '면책특권',
    '불체포특권', '특별사면', '대법관', '사법부', '정치', '포퓰리즘', '정부', '장관',
    '국무총리', '내각', '여소야대', '특검', '지지율', '의정', '당선', '낙선', '출마',
    '선거', '대한민국', '민심', '유권자', '지역구',
]
# 비속어·혐오 표현
PROFANITY = ['투기충', '알박기', '사기꾼', '폭주족', '양심불량', '악덕', '지랄', '새끼', '인간말종', '함문철']
WIRING = [
    '<script type="module" src="./ait-bridge.js"></script>',
    './assets/tailwind.js',
    'PRO_AD_OVERRIDE',
    'AdBridge',
    "'exp'", "'stamina'", "'money'",
]


def scan(path: pathlib.Path):
    text = path.read_text(encoding='utf-8')
    bad = {w: text.count(w) for w in SENSITIVE if w in text}
    pro = {w: text.count(w) for w in PROFANITY if w in text}
    missing = [w for w in WIRING if w not in text]
    return text, bad, pro, missing


def main():
    fail = 0
    for p in (SRC, DIST):
        if not p.exists():
            print('없음:', p)
            return 1
        _, bad, pro, missing = scan(p)
        rel = p.relative_to(ROOT.parent)
        print(f'[{rel}] 민감 표현 {len(bad)}종 / 비속어 {len(pro)}종 / 누락 연결 {len(missing)}개')
        if bad:
            print('  민감:', bad)
            fail = 1
        if pro:
            print('  비속어:', pro)
            fail = 1
        if missing:
            print('  누락:', missing)
            fail = 1

    # dist 에는 build.sh 가 넣는 PWA 배선 블록(manifest 링크·서비스 워커 등록)이 더 있다.
    # 그 두 블록만 걷어내고 나머지가 같아야 '번들 최신'이다.
    dist_text = re.sub(r'<!-- PWA-STORE-HEAD:BEGIN.*?PWA-STORE-HEAD:END -->\n', '',
                       DIST.read_text(encoding='utf-8'), flags=re.S)
    dist_text = re.sub(r'[ \t]*<!-- PWA-STORE:BEGIN.*?PWA-STORE:END -->\n', '', dist_text, flags=re.S)
    if SRC.read_text(encoding='utf-8') != dist_text:
        print('dist/index.html 이 src/index.html 과 다릅니다 → ./toss/build.sh 실행 필요')
        fail = 1
    else:
        print('dist == src (번들 최신, PWA 배선 제외)')

    # PWA(MS 스토어) 자산이 dist 에 함께 배포되는지
    pwa_missing = [str(p.relative_to(ROOT)) for p in (
        ROOT / 'dist/manifest.json', ROOT / 'dist/sw.js',
        ROOT / 'dist/icons/icon-192.png', ROOT / 'dist/icons/icon-512.png',
        ROOT / 'dist/icons/icon-maskable-512.png') if not p.exists()]
    if pwa_missing:
        print('dist PWA 자산 누락:', pwa_missing)
        fail = 1
    else:
        print('dist PWA 자산 OK (manifest·sw.js·아이콘)')

    print('RESULT:', 'FAIL' if fail else 'OK')
    return fail


if __name__ == '__main__':
    sys.exit(main())
