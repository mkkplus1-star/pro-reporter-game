# 앱인토스(WebView) 번들 — 프로신고러 키우기 (토스용 중립 빌드)

`../docs/toss-launch-checklist.md` 의 2번 절차를 이 폴더에서 실행합니다.

## 폴더 구성

| 경로 | 역할 |
| --- | --- |
| `src/index.html` | **토스 배포용 게임 본문(중립 빌드)**. 웹 버전 `../index.html` 에서 정치·시사 풍자 표현(계엄·탄핵·대통령·국회·정계 진출 등)을 가상의 '도시안전위원회' 설정으로 순화한 별도 파일입니다. 토스 쪽 문구 수정은 이 파일에서만 합니다. |
| `dist/` | `build.sh` 로 생성되는 번들(앱인토스 `webBundleDir`). 손으로 고치지 않습니다. |
| `ait-bridge.js` | 토스 광고·저장소 SDK를 게임에 주입 (`window.__AIT_ADS__`, `window.__AIT_STORAGE__`, `window.PRO_AD_OVERRIDE`) |
| `build.sh` | `src` → `dist` 번들 생성 |
| `check_neutral.py` | 민감 표현·비속어 0건, dist 최신 여부, 광고 연결 점검 |
| `tests/logic_test.py` | QuickJS 헤드리스 로직 테스트(선택, `pip install quickjs`) |
| `tests/save_test.py` | 저장·이어하기 테스트(자동 저장, 이어하기/새로 시작/기록 삭제, 손상·버전 불일치·저장 실패·토스 Storage 경로, 유세·임기 문항 중간 복원, 휴식(하루마감)은 질문 없이 진행) |

> ⚠️ 웹 버전(`../index.html`)을 `dist/index.html` 로 복사하지 마세요. 웹 버전에는 풍자 문구가 그대로 남아 있어 토스 검수에서 문제가 될 수 있습니다.

## 빌드

```bash
cd toss
./build.sh                       # src/index.html + assets/tailwind.js + ait-bridge.js → dist/
python3 check_neutral.py         # 민감 표현 0건 / dist 최신 확인
python3 tests/logic_test.py      # (선택) 로직 테스트
python3 tests/save_test.py       # (선택) 저장·이어하기 테스트 (index.html 도 인자로 가능)

npm install @apps-in-toss/web-framework
npx ait init                     # apps-in-toss.config.ts 덮어쓰기 → appName 확인
npm run dev                      # 샌드박스 확인
npm run build                    # pro-reporter-game.ait 생성
```

- 광고 그룹 ID는 콘솔 > 인앱 광고에서 발급 후 `ait-bridge.js` 에 입력
- 개발 중에는 테스트 ID(`ait-ad-test-rewarded-id`, `ait-ad-test-banner-id`) 사용
- `dist/index.html` 에는 `<script type="module" src="./ait-bridge.js"></script>` 가 `</body>` 앞에 이미 들어 있습니다.
- 게임 진행은 `proReporterSave.v1` 키로 저장됩니다. 토스 WebView에서는 SDK `Storage`(getItem/setItem/removeItem)를 우선 쓰고, 없거나 실패하면 `localStorage`로 폴백합니다.
