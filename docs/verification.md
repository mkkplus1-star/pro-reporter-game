# 검증 기록 (2026-12-07)

라이브 URL을 실제 브라우저로 열어 확인한 결과입니다.

| 항목 | 결과 |
| --- | --- |
| 390 / 360 / 1920px 레이아웃 | 가로 스크롤 없음, 하단 5버튼 한 줄, 상·하단 광고 자리 정상 |
| 순찰 · 채증 · 오신고 페널티 | 정상 (체력 -35, 포상금·명성·EXP 반영) |
| 빌런도감 12종 · 마일스톤 | 정상 |
| 상점·투자 | 정상 |
| 하루마감 · 아침 퀴즈 | 정상 |
| 생활비 부족 → 지원금 광고 | 모달 → 광고 → +35,000원 → 마감 진행 |
| 체력 부족 → 회복 광고 | 모달 → 광고 → +45 → 순찰 자동 재개 |
| 경험치 리워드 | 표기값 그대로 +60 (레벨 배율 미적용) |
| 일일 한도 · 쿨다운 | 경험치/체력 5회·20초, 지원금 3회·60초 |
| 새로고침 후 한도 유지 | localStorage 로 유지 |
| 비속어 검사 | 전체 HTML에서 금칙어 0건, `~충` 0건 |
| GA4 | `ad_reward_click` / `ad_reward_granted` / `game_start` 적재 확인 |

- 모바일 폭 확인용 페이지: `/mobile-check.html` (390·360 iframe)

## 토스용 중립 빌드 (`toss/src/index.html`) — 2026-12-07

헤드리스(QuickJS + DOM 스텁)로 실제 선택지를 골라 끝까지 진행시킨 결과입니다.

| 항목 | 결과 |
| --- | --- |
| 정적 검사 (`static_check.py`) | 인라인 스크립트 2개 문법 OK, onclick 핸들러 34개 모두 정의됨 |
| 로직 테스트 (`toss/tests/logic_test.py`) | 통과 — 순찰 12종 렌더, 도감·상점·방송, 하루마감, 체력/생활비 모달 |
| 명예 시민대표 1~3선 | 4단계 유세 → 선출 → 4년 활동(문제 4개) → 정산까지 정상 |
| 활동 평가 미달 | `mpLastTermFailed` 설정, 다음 선출 패널티 문구 표시 |
| 안전국장 선출 → 5년 임기 | 후보 검증 4단계 → 임기 이벤트 5개 → 엔딩(신뢰도 96%) 정상 |
| 엔딩 13종 | 전부 렌더 오류 없음 |
| 광고 리워드 3종 | +60 EXP / +45 체력 / +35,000원, 일일 한도 5·5·3 |
| 토스 광고 경로 | `__AIT_ADS__` 주입 시 env=toss, 테스트 광고 ID 사용, 보상 지급 정상 |
| 민감 표현 | 계엄·탄핵·대통령·국회·의원·정계·선거·대선·총선·공천·선관위 등 0건 |
| 비속어 | 금칙어 0건, `~충` 0건 |
| 번들 최신성 | `toss/dist` == `toss/src` |

실행:

```bash
./toss/build.sh && python3 toss/check_neutral.py && python3 toss/tests/logic_test.py
```

## 저장·이어하기 (`proReporterSave.v1`) — 2026-12-07

### 헤드리스(QuickJS + DOM 스텁) — `toss/tests/save_test.py`

| 항목 | 결과 |
| --- | --- |
| 자동 저장 배선 | 순찰·신고·하루마감·구매 후 `localStorage`에 저장(디바운스 400ms), 하단 배지 갱신 |
| 중복 쓰기 방지 | 상태 지문이 같으면 다시 쓰지 않음, 강제 저장만 항상 기록 |
| 새로 로드 → 이어하기 | DAY·자산·명성·체력·레벨·도감·업그레이드·선출 진행·사용 인덱스 전부 원본과 동일 |
| 손상 JSON / 버전 불일치 / 버전 없음 / 필드 형식 오류 / state 없음 / JSON null | 예외 없이 조용히 새 게임, 저장본은 덮어쓰지 않음 |
| 새로 시작 · 기록 삭제 | 저장본 삭제 후 1일차 초기 상태, 로그·도감·진행 초기화, 버튼 재활성 |
| 엔딩 도달 저장본 | "엔딩 기록 보기"로 엔딩 화면 재현 후 새 게임 전환 |
| 저장 실패(사생활 보호 모드) | `setItem` 예외에도 게임 진행·화면 정상, 안내 문구 표시 |
| 토스 SDK `Storage` 경로 | `window.__AIT_STORAGE__` 있으면 네이티브 저장소 우선, 없으면 `localStorage` 폴백 |
| 비정상 수치 | 레벨 0 → 1, 체력 상한 초과 → 최대치, 업그레이드 상한 4, 숫자 아닌 도감 값 제거 |

실행: `python3 toss/tests/save_test.py [index.html]`

### 라이브 (https://mkkplus1-star.github.io/pro-reporter-game/) — 커밋 `199b3bd`

| URL | 확인 내용 | 스크린샷 |
| --- | --- | --- |
| `/` (웹) | 순찰 → 신고 수용(자산 190,000원·명성 70·도감 1/12) 후 새로고침 → 이어하기 모달 → 이어서 하기 시 HUD·체력 75 그대로 복원 | `work/pro-reporter/evidence/save-resume/1-web-resume-modal.png`, `2-web-resumed.png` |
| `/toss/dist/index.html` (토스 중립 빌드) | 같은 흐름: 새로 시작으로 초기화 → 순찰·신고(170,000원) → 새로고침 → 이어하기 모달 → 하루마감·퀴즈까지 진행 후 새로고침 → DAY 2·135,000원·명성 75 복원 | `3-toss-resume-modal.png`, `4-toss-reset-confirm.png`, `5-toss-resume-day2.png` |
| 하단 '기록 삭제' | 확인 모달 표시 → 취소 시 기록 유지 | `4-toss-reset-confirm.png` |

## 선출 유세·임기 문항·아침 퀴즈 중간 저장 — 2026-12-07 (커밋 `401c624`·`b861920`)

이어하기가 "화면 중간"까지 이어지도록 저장 범위를 넓혔습니다. 스키마 `proReporterSave.v1`은 그대로 두고 필드만 추가했습니다.

### 저장에 추가된 항목

| 필드 | 내용 |
| --- | --- |
| `state.election` | 진행 중인 선출·임기 흐름. `kind`(mpCampaign 3단계 유세 / mpTerm 4년 활동 / presCampaign 4단계 안전국장 선출 / presTerm 5년 임기), `step`(현재 문항), `vote`(누적 득표·신뢰도), `term`, `score`(임기 통과 점수), `approval`(임기 신뢰도), `hadFailPenalty`, `seed` |
| `state.quiz` | 아침 퀴즈 대기. 뽑힌 문항 `idx`와 선택지 표시 순서 `order` |
| `state.screen` | 마지막으로 보던 화면(`election` / `quiz`). 유세 중 하루마감으로 퀴즈가 뜬 경우 어느 쪽을 먼저 되살릴지 정하는 기준 |

- 선택지 섞기는 흐름별 `seed`로 재현합니다(`withFlowSeed`). 같은 저장본이면 문항도 선택지 순서도 동일합니다.
- 아침 퀴즈 선택지는 화면에 그릴 때 한 번 섞어 `state.quiz.order`에 남깁니다(테이블 자체는 고정 순서).
- 확정된 보상·차감(체력 -60/-85, 명성·자금 정산, 나이 증가)은 기존처럼 `state` 본문에 바로 반영되어 흐름을 되살려도 두 번 지급되지 않습니다.
- 흐름이 끝나거나 중단(후보직 박탈·낙선·탄핵·엔딩)되면 `election`·`screen`을 함께 지웁니다.

### 스키마 호환

- `version`은 **1 유지**. `election`·`quiz`·`screen`은 추가 필드이고, 없으면 `null`로 채워 기존(v1) 저장본이 그대로 로드됩니다.
- 알 수 없는 `kind`, 문항 수를 벗어난 `step`, 숫자가 아닌 값, 범위 밖 `score`/`approval`/`order`는 그 흐름만 버리고 시작 화면으로 갑니다(게임 진행 자체는 유지).

### 헤드리스(QuickJS + DOM 스텁) — `toss/tests/save_test.py`

| 항목 | 결과 |
| --- | --- |
| 유세 도중 저장 → 복원 | 같은 단계(2/3)·같은 누적 득표·같은 문항·같은 선택지 순서로 복원, 이어서 다음 단계 진행 |
| 임기 문항 도중 저장 → 복원 | 3/4년 차 문항부터, 통과 점수 유지, 복원 후 완주 시 정산 지급 |
| 안전국장 선출·5년 임기 도중 저장 → 복원 | 선출 3/4단계·임기 2/5년 차에서 각각 같은 화면 복원, 복원 후 엔딩까지 진행 |
| 아침 퀴즈 도중 저장 → 복원 | 같은 문항·같은 선택지 순서, 정답 처리 후 대기 상태 해제 |
| 마지막 화면 우선 | 유세 중 하루마감 → 퀴즈 복원 → 정답 후 다시 이어하기하면 유세 지점 복원 |
| 구버전(v1) 저장본 | 새 필드 없이 로드, 시작 화면으로 복원, 저장본 덮어쓰지 않음 |
| 이상한 흐름 값 | 모르는 종류·범위 밖 단계·시드 없음·문항 인덱스 범위 밖 → 무시하고 정상 시작 |
| 회귀 | `toss/tests/logic_test.py` 전체 통과, `toss/check_neutral.py` OK(민감 0·비속어 0·dist==src), `static_check.py` 문법·핸들러 OK |

실행: `python3 toss/tests/save_test.py [index.html]`

### 라이브 (https://mkkplus1-star.github.io/pro-reporter-game/) — 커밋 `b861920`

확인용으로 브라우저 콘솔에서 게임 상태(레벨·명성)만 올려 선출 화면에 진입시킨 뒤, 선택은 실제 버튼 클릭으로 진행했습니다.

| URL | 확인 내용 | 스크린샷 |
| --- | --- | --- |
| `/` (웹) | 1선 유세 2단계(예상 득표 50.2%)에서 새로고침 → 모달 "🗳️ 1선 유세 2/3단계 진행 중" → 이어서 하기 시 같은 문항·같은 선택지 순서·같은 득표율 복원 | `work/pro-reporter/evidence/flow-save/1-web-campaign-stage2.png`, `2-web-resume-modal.png`, `3-web-resumed-stage2.png` |
| `/` (웹) | 이어서 유세 중 하루마감 → 아침 퀴즈 → 새로고침 → 모달 "🌅 DAY 2 아침 퀴즈 대기 중" → 같은 퀴즈 복원 | `4-web-quiz.png`, `5-web-quiz-resume-modal.png`, `6-web-quiz-resumed.png` |
| `/toss/dist/index.html` (토스 중립 빌드) | 안전국장 선출 2/4단계(시민 신뢰도 46.7%)에서 새로고침 → 복원 | `7-toss-campaign-stage2.png`, `8-toss-resumed-stage2.png` |
| `/toss/dist/index.html` | 하루마감 → 퀴즈(스쿨존 일시정지) → 새로고침 → 모달 "🌅 DAY 2 아침 퀴즈 대기 중" → 같은 퀴즈 복원 | `9-toss-quiz.png`, `10-toss-quiz-resume-modal.png`, `11-toss-quiz-resumed.png` |
| `/toss/dist/index.html` | 퀴즈 정답 처리 후 다시 새로고침 → 모달 "👑 선출 유세 2/4단계 진행 중"으로 유세 지점 재개 | `10-toss-quiz-resume-modal.png` |

## 난이도 상향 — 2026-12-08 (커밋 `a40ac7d` + 체력·레벨 추가 상향)

### 추가 상향한 수치 (웹·토스 순화 빌드 동일)

| 행동 | 체력 소모 | 필요 레벨 |
| --- | --- | --- |
| 📸 순찰하기 | 25 → **35** | – |
| 📺 블박 제보 채널 출연 | 35 → **45** | 3 → **4** |
| 🎓 지자체 공익신고 일타강사 특강 | 45 → **55** | 5 → **6** |
| 📡 공중파 시사토론 | 55 → **70** | 7 → **8** |
| 🏛️ 국회의원 선거 출마 (명예 시민대표 선출) | 50 → **60** | 10 → **11** |
| 👑 대통령 선거 출마 (안전국장 선출) | 70 → **85** | 14 → **15** |

- 버튼 라벨(`체력 -XX`), 대기 화면 안내(`순찰 1회 체력 -35`), 체력 부족 모달, 잠금 임계값(`state.stamina < X`), 실제 차감이 모두 같은 값입니다.
- 조건 문구(`조건: Lv.X …`)와 실제 레벨 체크(`state.level >= X`)도 함께 +1 했습니다.
- 100 체력에서 순찰 2회(35+35=70) 뒤 세 번째는 체력 부족 모달이 뜨고, 휴식(하루마감)이나 광고 회복(체력 +45)으로 이어서 플레이할 수 있습니다.

### 검증 (`difficulty_test.py` 8·9번 항목)

| 항목 | 결과 |
| --- | --- |
| 행동별 실제 차감량 | 순찰 -35 / 유튜브 -45 / 강연 -55 / 공중파 -70 / 출마 -60 / 대선 -85 |
| 잠금 임계값 | 각 비용 1 낮은 체력에서 잠김, 비용과 같은 체력에서 열림 |
| 레벨 경계 | Lv.3 잠김·Lv.4 열림, Lv.5·6, Lv.7·8, Lv.10·11, Lv.14·15 각각 확인 |
| 라벨·문구 일치 | 조건 문구·체력 라벨·안내 문구가 실제 값과 같음(정적 검사 포함) |
| 회귀 | `logic_test.py`, `toss_logic_test.py`, `toss/tests/logic_test.py`, `toss/tests/save_test.py` 19건, `static_check.py`, `toss/check_neutral.py`(민감 0·비속어 0·dist==src) 모두 통과 |

실행:

```bash
python3 logic_test.py repo/index.html
python3 difficulty_test.py repo/index.html
python3 difficulty_test.py repo/toss/dist/index.html
python3 toss_logic_test.py repo/toss/dist/index.html
cd repo && python3 toss/tests/logic_test.py && python3 toss/tests/save_test.py && python3 toss/check_neutral.py && cd ..
python3 static_check.py repo/index.html
```

## 직업 승급 연동 · 만 40세 이상 노화 — 2026-12-08 (커밋 `6918ee7`·`cf7fa05`)

### 1) 직업/칭호는 레벨 + 실제 출연·당선으로만 오른다

기존에는 `state.level`만 넘으면 상단 직업이 바뀌었습니다(레벨 3·5·7·12). 이제는 해당 방송 출연을 실제로 성공한 기록(`state.broadcastDone`)이 있어야 하고, 레벨 기준도 상향된 Lv.4/6/8/11과 맞췄습니다.

| 칭호 | 조건 |
| --- | --- |
| 동네 백수 파파라치 | 기본 |
| 블박 참교육 유튜버 | Lv.4 이상 + 블박 제보 채널 출연 성공 1회 이상 |
| 지자체 공익신고 일타강사 | Lv.6 이상 + 일타강사 특강 성공 1회 이상 |
| 공중파 출연 프로신고러 | Lv.8 이상 + 공중파 시사토론 출연 성공 1회 이상 |
| 국민 공익감시관 (토스: 도시 공익감시관) | Lv.11 이상 + 방송 3종 모두 출연 성공 |
| 초선~N선 국회의원 (토스: 명예 시민대표) | 총선 당선 기록(`mpTerms`)만으로 표시 — 레벨 무관 |

- 출연 성공은 `resolveBroadcast(ok=true)`에서만 `state.broadcastDone[type]`을 1 올립니다. 오답(말실수)은 기록하지 않습니다.
- 승급 시 `🎖️ [직업 승급!] 이전 칭호 ➜ 새 칭호` 로그가 남고, 대기 화면에 `다음 직업: ○○ · Lv.X + △△ 출연 성공` 안내가 표시됩니다(레벨이 이미 찼으면 "레벨 충족 · 출연만 남음").
- 옛 저장본에는 `broadcastDone`이 없습니다. 그 채널의 출연 이력(`usedBroadcastIdx[type]` 길이 > 0)이 있으면 1회 성공으로 인정해, 이미 출연했던 저장본의 직업이 백수로 되돌아가지 않게 했습니다. 당선 칭호(`mpTerms`)는 그대로 보존됩니다.

### 2) 만 40세 이상 노화 체력 감소

| 항목 | 값 |
| --- | --- |
| 시작 | 만 40세 (그 해는 감소 없음, 41세부터 1년마다) |
| 감소 | 1년(게임 2일)마다 최대 체력 **-3** |
| 하한 | **90** — 대통령(안전국장) 선거 출마 체력 85 소모가 계속 가능 |
| 반영 시점 | 하루마감(`state.day++` 직후, 회복 전), 선거 실패·후보직 박탈·임기 경과로 `ageOffset` 증가 직후, 저장본 로드 |
| 로그 | `👴 [노화] 만 N세 — 나이를 먹어 최대 체력이 N 줄었습니다. (지금 최대 N · 40세부터 매년 -3 · 하한 90)` |
| 화면 표시 | 대기 화면 하단 `👴 노화: 매년 최대 체력 -3 (만 40세부터) · 하한 90` (하한이면 "하한 90 도달") |

- 이미 적용한 햇수를 `state.agedYears`로 저장합니다. 같은 나이를 두 번 깎지 않고(멱등), 옛 저장본을 불러오면 지난 노화를 한 번에 따라잡습니다.
- 휴식은 `stamina = maxStamina` 구조이므로 최대 체력이 줄면 매일 쓸 수 있는 체력도 자연히 줄어듭니다. 레벨업 +2는 하한 위에서만 더해지고, 다음 생일에 다시 하한까지 줄어듭니다.

### 검증

| 항목 | 결과 |
| --- | --- |
| `difficulty_test.py` 10번 | Lv.3/10/12 + 출연 0회 → 백수 유지, 블박 출연 성공 → 즉시 유튜버 승급 + 로그, 오답은 미집계, Lv.4/6/8/11 경계별 칭호, 한 채널만 출연 시 Lv.11이어도 그 직업 유지, 당선 칭호는 별도 분기 |
| `difficulty_test.py` 11번 | 40세 0감소 / 41세 -3 / 멱등 / 45세·62세 하한 90 유지 / 하루마감으로 나이 오르면 그날부터 97로 회복 / 레벨업 +2 후 다음 생일 90 복귀 / 하한 90에서 대선 출마 가능(85 소모) |
| `toss/tests/save_test.py` 15번 | `broadcastDone`·`agedYears`·줄어든 `maxStamina` 저장 → 재로드 시 그대로, 중복 감소 없음, 직업 복원 |
| `toss/tests/save_test.py` 16번 | 필드 없는 옛 저장본: 출연 이력 → 1회 성공 인정, 당선 기록 보존, 만 53세 저장본은 로드 시 13년치 노화(130→91) 따라잡고 재저장·재로드에도 91 유지 |
| 회귀 | `logic_test.py`, `difficulty_test.py`(1~11), `toss_logic_test.py`, `toss/tests/logic_test.py`, `toss/tests/save_test.py` 21건, `static_check.py`, `toss/check_neutral.py`(민감 0·비속어 0·dist==src) — 웹·토스 src·토스 dist 전부 통과 |

### 라이브 (커밋 `cf7fa05`)

| URL | 확인 내용 | 스크린샷 |
| --- | --- | --- |
| `/` (웹) | 새 빌드 로드: `applyAging`·`getNextRankGoal`·`AGING_FLOOR=90` 존재, 저장본(만 41세) 로드 시 `agedYears=1`·`maxStamina 100→97` 적용, 직업 `Lv.14 재선 국회의원 (상임위 간사)` 유지 | `work/pro-reporter/evidence/rank-aging/1-live-web.png` |
| `/toss/dist/index.html` (토스 중립 빌드) | 같은 확인 + 순화 문구(`Lv.14 재선 명예 시민대표 (분과 간사)`), 민감 표현 0건 | `work/pro-reporter/evidence/rank-aging/2-live-toss-dist.png` |
| `/` (웹) 직업 미승급 | Lv.9 · 출연 0회 · 만 46세 → `Lv.9 동네 백수 파파라치` 유지, `다음 직업: 블박 참교육 유튜버 · Lv.4 + 블박 제보 채널 출연 성공 (레벨 충족 · 출연만 남음)` 안내, 최대 체력 120→102(6년치 노화) | `3-lv9-no-appearance.png` |
| `/` (웹) 출연 후 승급 | 블박 제보 채널 출연 성공 직후 `Lv.10 동네 백수 파파라치 ➜ Lv.10 블박 참교육 유튜버` 로그·HUD·대기 화면 동시 반영 | `4-promoted-youtube.png` |
| `/` (웹) 최상위 방송 직업 | Lv.11 + 방송 3종 출연 → `Lv.11 국민 공익감시관`, 안내가 `방송 직업 최고 단계 달성 — 선거 당선으로 이어가세요`로 바뀜 | `5-top-rank-watchdog.png` |
| `/` (웹) 노화 체감 | 만 46세에서 하루마감 → 만 47세, 최대 체력 102→99, 체력 99/99 회복, 로그 `👴 [노화] 만 47세 — 나이를 먹어 최대 체력이 3 줄었습니다. (지금 최대 99 · 40세부터 매년 -3 · 하한 90)` | `6-aging-rest-day.png` |

- 배포 본문 확인: 두 URL 모두 `AGING_FLOOR = 90`, `다음 직업:`, `노화: 매년 최대 체력`, `if (!state.broadcastDone)` 문자열 포함(curl 확인, 최종 커밋 `6b2dfa6`).
- 화면 캡처는 라이브 페이지에서 게임 상태(레벨·출연 기록·나이)만 콘솔로 맞춘 뒤 실제 렌더 함수로 그린 것이고, 캡처 중 저장은 막아 두었습니다. 캡처 후 새로고침해 기존 저장본(DAY 3 · 재선 · 유세 2/4단계 · 최대 체력 97)이 그대로 남은 것도 확인했습니다.

---

## 🕶️ AI 스마트 안경 장비 (2026-12-08, 커밋 `cc17d27` → `64d7d20`)

장비·투자 상점에 **1,000,000원**짜리 `👓 AI 스마트 안경`을 추가했습니다. 순찰에서 정답을 보여 주는 대신, 방송·선출·임기 활동에 쓴 채 들어가면 부정행위로 적발될 수 있습니다.

| 항목 | 값 |
| --- | --- |
| 가격 | 1,000,000원 (구매 시 잔액 차감, 구매 즉시 착용 ON) |
| 착용 토글 | 상점 카드 + 방송·선출 화면 상단. 벗으면 정답 표시·적발 리스크 모두 사라짐 |
| 순찰 힌트 | 정답 선택지 한 곳에만 `👓 AI 정답` 배지 + 시안색 테두리 (11종 단속 · 긴급특보 · 번호판 6지선다 · 2지선다) |
| 방송 출연 적발 | 30% → 명성 **-600**, 출연 무산, 안경 압수 |
| 선출 도전(유세) 적발 | 30% → 명성 **-800**, 도전 무산(1년 소모), 안경 압수 |
| 임기 활동 적발 | 20% → 명성 **-500**, 안경 압수 (임기는 계속, 이후 힌트 없음) |
| 저장 | `hasAiGlasses`·`aiGlassesWorn` — 옛 저장본(필드 없음)은 false |

- 적발 판정은 각 흐름에 **들어갈 때 1회** 굴립니다(문항마다 굴리지 않음). 적발되면 안경을 압수하므로 다시 사려면 1,000,000원이 필요합니다.
- 선출 도전이 적발로 무산될 때는 `mpTerms`·`mpLastTermFailed`를 건드리지 않습니다(당선된 임기가 아니므로 '직전 임기 실패 패널티'를 붙이지 않음).

### 검증

| 항목 | 결과 |
| --- | --- |
| `ai_glasses_test.py` 1~3 | 기본 미보유·미착용, 상점에 가격 표기, 999,999원이면 구매 불가(잔액·상태 불변), 정확히 1,000,000원이면 구매 후 잔액 0·보유·자동 착용 |
| `ai_glasses_test.py` 4~6 | 흡연 3지선다·장애인주차/표지위변조 2지선다·번호판 6지선다(실제 번호판 버튼)·긴급특보 모두 **표시 정확히 1개**, 정답 위치에만 |
| `ai_glasses_test.py` 7 | 벗으면 순찰 힌트 없음·방송 적발 없음(난수 0.01 강제에도 미적발)·방송 화면에 '벗음 — 힌트 없음 · 적발 없음' |
| `ai_glasses_test.py` 8 | 보유/착용 저장·복원, 필드 없는 옛 저장본 → false, 보유 없이 착용만 있는 저장본 → 착용 false |
| `ai_glasses_test.py` 9~11 | 방송 적발: 명성 -600·압수·출연료 0·적발 화면/로그. 미적발: 명성 유지·힌트 1개(정답 선택지). 화면에 30%/30%/20% 안내 |
| `ai_glasses_test.py` 12~14 | 선출 적발: 명성 -800·압수·흐름 무산(`state.election === null`)·'도전 무산' 화면. 미적발: 최고 delta 선택지에 힌트. 최종 단계 선출도 -800·무산 |
| `ai_glasses_test.py` 15~17 | 임기 적발: 명성 -500·압수·임기 문항 계속·이후 힌트 없음. 미적발: 정답 선택지 힌트. 최종 단계 임기(5년) 동일 |
| 회귀 | `logic_test.py`, `toss_logic_test.py`, `toss/tests/save_test.py`(21건), `static_check.py`, `difficulty_test.py`(1~11), `toss/check_neutral.py`(민감 0·비속어 0·dist==src) — 웹·토스 src·토스 dist 전부 통과 |

### 라이브 (커밋 `64d7d20`)

| URL | 확인 내용 | 스크린샷 (`work/pro-reporter/evidence/ai-glasses/`) |
| --- | --- | --- |
| `/` (웹) | 상점에 `👓 AI 스마트 안경` 카드(1,000,000원, 자금 부족 표시) | `ai1-shop-web-*.png` |
| `/` (웹) | 실제 클릭으로 구매 → 잔액 500,000원, `보유 · 착용 중`·ON·`벗기` 토글·적발 확률 안내 | `ai2-shop-owned-web-*.png` |
| `/` (웹) | 순찰 3지선다에서 정답 선택지에만 `👓 AI 정답` + 시안 테두리 | `ai3-patrol-hint-web-*.png` |
| `/` (웹) | 방송·정계 화면 상단 `AI 안경 착용 ON — 정답 표시 중 (적발 리스크)` + 벗기 버튼 + 30/30/20% 안내 | `ai4-broadcast-banner-web-*.png` |
| `/` (웹) | 공중파 출연 적발 화면: `AI 안경 부정행위 적발 — 출연 무산!`, 명성 50,015→49,415(-600), 안경 압수 | `ai5-caught-broadcast-web-*.png` |
| `/toss/dist/index.html` | 같은 상점 카드가 순화 문구(`방송·선출`)로 표시, 민감 표현 0건 | `ai6-shop-toss-*.png` |
| `/toss/dist/index.html` | 번호판 6지선다: 정답 번호판만 테두리+`AI 정답`, 오답 5개는 미표시 | `ai7-plate-hint-toss-*.png` |

- 두 URL 모두 새 빌드 문자열(`AI 정답`, `👓`) 포함 확인(curl). 브라우저는 `?v=64d7d20` 캐시 버스터로 새 문서를 받아 캡처했습니다.
- 캡처 중 `saveGame`/`scheduleSave`를 무력화해 저장하지 않았고, 캡처 후 새로고침해 기존 저장본이 `Lv.14 재선 국회의원 · 만 41세 · DAY 3 · 300,000원 · 명성 50,015 · 유세 2/4단계` 그대로 남은 것을 확인했습니다.

---

## 🏢 사업 경영 · 사업 엔딩 3종 (2026-12-08, 커밋 `07a9542` → `0e1d785`)

정계 진출과 별개로, '장비·투자'의 **🏢 사업 경영**에서 사업 3종(AI 채증·보안 테크 / 미디어 제국 / 탐정·법률 컨설팅)을 단계별로 투자해 **매일 배당**을 받고, 최종 단계 + 자산·명성·도감 조건을 채우면 **직접 엔딩 버튼**으로 사업 엔딩을 볼 수 있습니다. 엔딩은 13종이 되었습니다.

| 항목 | 결과 |
| --- | --- |
| 사업 화면 | 상점 진입 카드 + 대기 화면 사업 카드, 3종 카드에 단계 핍·일일 배당·조건 `✅/⬜`·투자 버튼 |
| 투자·배당 | 단계별 투자비 차감, 하루마감 때 배당 입금 → 생활비 정산(배당이 먼저), 잔고 0원도 배당으로 하루 경과 |
| 엔딩 3종 | 테크 Lv.3+자산 1,000만+안경/장비 Lv.3 · 미디어 Lv.2+방송 3종+명성 5,000+자산 800만 · 탐정 Lv.2+도감 8종+Lv.10+자산 500만 |
| 저장 | `bizTechLevel`(0~3)·`bizMediaLevel`(0~2)·`bizDetectiveLevel`(0~2), 옛 저장본은 0 |
| 헤드리스 | `toss/tests/business_test.py` 9묶음 — 웹·토스 src·토스 dist 통과 |
| 회귀 | `logic_test.py`(엔딩 키 13종), `toss/tests/logic_test.py`, `save_test.py`(21건), `difficulty_test.py`, `ai_glasses_test.py`, `static_check.py`, `check_neutral.py` 전부 통과 |
| 밸런스 | 순찰 2회/일·평균 7만 원·성공률 75% 시뮬레이션에서 테크 DAY 40(만 51세) · 미디어 DAY 42(만 52세) · 탐정 DAY 49(만 56세) 달성 |
| 라이브 | 웹·토스 dist 양쪽에서 사업 화면·투자·배당·엔딩 3종 실제 클릭 확인, 민감 표현 0건 |

설계·수치·시뮬레이션·스크린샷: [docs/business-endings.md](business-endings.md)

---

## 🗳️ 임기·행동 중 즉시 출마 (2026-12-09, 커밋 `58c170d` → `4939201`)

국회 임기 중이거나 순찰·상점·결과 화면을 보는 중에도 출마 요건(레벨·명성·선거 주기)이 차면 **어느 화면에서든 바로 출마**를 고를 수 있게 했습니다. 판정은 `electionRunInfo()` 한 곳에서 하고(`canRunMpNow()`·`canRunPresNow()`), 방송·정계 화면과 같은 조건을 씁니다.

| 항목 | 결과 |
| --- | --- |
| 상단 상태창 배너 | 조건이 차면 `🗳️ 지금 국회의원 / 👑 대통령 선거 출마 가능!` 한 줄 + 출마 버튼. 유세·대통령 임기 중에는 사라짐(유세 시작 즉시 갱신) |
| 대기·결과 화면 | 큰 배너(조건·체력 안내) — 순찰·방송·휴식 결과 포함. `electionCalloutHtml()` |
| 상점·빌런도감·사업 화면 | 상단 한 줄 버튼. `electionMiniCtaHtml()` |
| 국회 임기 화면 | 문항 위에 `👑 대통령 선거 출마`(또는 `🏛️ 국회의원 선거 출마`) 버튼 → 사퇴 확인 → 새 선거 흐름으로 전환 |
| 임기 중 사퇴 처리 | `clearFlow()` 후 새 흐름 시작, 임기 정산금 없음·의석 반납, '임기 평가 미달' 패널티(`mpLastTermFailed`)는 붙이지 않음. 방송·정계 모달·직접 호출도 같은 확인을 거침 |
| 같은 해 재도전 차단 | `mpTerm.startAge`를 저장해, 임기를 시작한 해와 같은 주기 나이에서는 다음 총선(시민대표) 도전을 띄우지 않음. 옛 저장본에 없으면 띄우지 않음(보수적) |
| 체력 부족 | 출마를 시작하지 않고 `조건은 모두 충족` + 체력 수치 + 광고(+45)·하루마감 동선 안내 |
| 저장 | `proReporterSave.v1` 형식 유지. `mpTerm` 흐름에 `startAge`(선택)만 추가 — 없으면 기존처럼 복원 |
| 헤드리스 | `work/pro-reporter/midterm_election_test.py` 신규 — 웹·토스 src·dist 3빌드 통과 |
| 회귀 | `logic_test.py` · `difficulty_test.py` · `save_test.py` · `business_test.py` · `toss_logic_test.py` · `static_check.py` · `check_neutral.py` 전부 통과 |
| 라이브 | 웹·토스 dist에서 임기(1선) 중 대통령 출마 버튼 노출·클릭 → 사퇴 확인 → 유세 전환까지 실제 클릭 확인. 민감 표현 0건 |

검증 스크린샷·절차: [../evidence/midterm-election-2026-12-09/README.md](../evidence/midterm-election-2026-12-09/README.md)

---

## 🎖️ 행정안전부 장관 제안 이벤트 + 은퇴·파산 엔딩 정리 (2026-12-09, 커밋 `ac49b92` → `a310c8c`)

Lv.12 · 명성 6,000 · 빌런 도감 14종을 채우면 하루마감·순찰 완료 후 27% 확률로 장관 내정 제안이 오고, 인사청문회 3문항(2문항 이상 통과) → 장관 임기 결재 3회(2회 이상 적절)를 거쳐 완주 보상을 받습니다. 토스 순화판은 같은 흐름을 `안전혁신본부 총괄본부장`·`적격 심사`·`총괄본부장 임기`로 순화했습니다.

| 항목 | 결과 |
| --- | --- |
| 발생 요건 | `ministerEligible()` — Lv.12 이상 · 명성 6,000 이상 · 도감 14종 이상 · 유세/임기(`state.election`) 없음 · 역임·완주 이력 없음 |
| 트리거 | `armMinisterRoll()`을 순찰 시작·하루마감에서 예약하고 `renderIdleScreen()` 끝에서 `rollMinisterOffer()`가 27%로 굴림 → `#minister-modal` 오버레이. 거절 시 패널티 없음·재제안 가능 |
| 청문회 | `ministerHearing`(3단계): 안전정책 · 공익신고 법령 · 공직 도덕성. 2문항 이상 통과 시 취임, 낙마 시 명성 -200 (역임 기록 없음) |
| AI 안경 | 보유 이력이 있으면 3문항이 '안경으로 정답을 받아 왔다'는 도덕성 압박 질문으로 교체. 착용 중이면 힌트(`AI 정답`) + 적발 30%(적발 시 내정 철회·명성 -1,000·압수). 제안 모달에서 바로 벗을 수 있음 |
| 임기 | `ministerTerm`(3단계) 결재 — 공익신고 포상금 확대 · 상습 무단투기 단속 강화 · 지자체 안전신고 앱 통합 개편. **체력 소모 없음**, 2회 이상 적절하면 완주 |
| 완주 보상 | 명성 +1,500 · 퇴임 특별 포상 1,500,000원 · `presMinisterBonus` +4%p(다음 대통령 선거 초기 지지율에 1회 적용) · HUD `🎖️ 전 행안부 장관` 배지 |
| 경질 | 결재 2회 미달 시 보상 없음 · 명성 -200, `ministerServed`만 기록 |
| 저장 | `ministerServed`·`ministerDone`·`presMinisterBonus` + `state.election`의 `ministerHearing`·`ministerTerm`(step·score·seed, vote 0). 옛 저장본은 기본값(false·0) |
| 80세 엔딩 우선순위 | `age80_minister`(전 장관) > `age80_mp`(전 N선 국회의원) > `hero_corp` > `star_mc` > `age80` |
| 파산 엔딩 | 제목·본문·요약 카드에 `getRankTitle()`(마지막 직위)와 `lastCareerSummary()`(장관·국회의원·방송·사업 이력)를 넣어 출신별 맞춤 마무리 |
| 헤드리스 | `work/pro-reporter/minister_test.py` 신규 — 요건·확률·거절·청문회 통과/낙마·임기 완주/경질·체력 무소모·안경 연동/적발·이어하기·저장 호환·대선 보너스·80세 우선순위·파산 요약. 웹·토스 src·dist 통과 |
| 회귀 | `logic_test.py` · `toss/tests/logic_test.py` · `save_test.py` · `business_test.py` · `difficulty_test.py`(웹·토스 dist) · `toss_logic_test.py` · `static_check.py` · `check_neutral.py` 전부 통과 |
| 라이브 | 웹·토스 dist에서 하루마감 → 제안 → 청문회 → 임기 → 완주 보상 → 80세 전 장관/전 국회의원 은퇴 → 파산 엔딩까지 실제 클릭 확인. 순화판 민감 표현 0건 |

검증 스크린샷·절차: [../evidence/minister-event-2026-12-09/README.md](../evidence/minister-event-2026-12-09/README.md)

---

## ⚖️ 체력소모·공익소송·난이도 상향 + 초과 명성 보너스 (2026-12-09)

사용자가 만 60세 대통령 레전드 엔딩을 본 뒤 요청한 4가지 밸런스 수정에, 이어서 확정한 AI 안경 가격·명성 보너스를 더해 웹(`index.html`)·토스 순화판(`toss/src` → `toss/dist`)에 함께 반영했습니다.

| 항목 | 결과 |
| --- | --- |
| 출마 기준 | 국회의원 `MP_FAME_BASE 5,800 + 임기×MP_FAME_PER_TERM 1,200 + 패널티 500`, 대통령 `PRES_FAME_BASE 12,000 + 패널티 1,000` **+ `PRES_MIN_DEX` 16종**. `electionRunInfo()`·`openSideJobModal()`·상단 배너가 같은 상수를 씀 |
| 장관 제안 | `MINISTER.minFame` 6,000 → **6,500**(Lv.12·도감 14종 유지) |
| 순찰 보상 | `PATROL_REWARD_MULT = 0.82` — `succeedReport()`의 명성·EXP와 긴급특보 보상에 적용(포상금 불변) |
| 투자 체력 | `INVEST_STAMINA = { docu: 15, lawsuit: 20, biz: 15 }`. 버튼 잠금·`체력 부족` 안내·광고/휴식 동선(`showInvestStaminaShortage`, `showBusinessStaminaShortage`) |
| 공익소송 회수 | 승소 시 `LAWSUIT_PRINCIPAL 1,200,000` 회수 + `LAWSUIT_AWARD 600,000` 입금, 명성 +600·즉시 레벨업 유지. 로그·결과 카드에 회수/배상금 표기. 패소는 1,500,000 손실·명성 -150 |
| 장관 결재 체력 | `MINISTER.termStamina = 20` — `answerMinister()`가 차감 전에 검사하고, 부족하면 `ministerTermStaminaHelp()`로 광고(+45)/하루마감 후 같은 결재 복귀(`resumeInProgress()`) |
| AI 안경 | `AI_GLASSES_PRICE` 1,000,000 → **800,000**, 상점 카드·구매 로그·압수 안내 문구 동기화 |
| 초과 명성 보너스 | `FAME_VOTE_BONUS = { mp: {per 1.2, cap 10, step 500}, pres: {per 1.2, cap 12, step 500} }`, `fameVoteBonus()` — 출마 화면·HUD 배너·유세 화면 배지·시작 로그에 `+X.X%p (500당 +1.2%p)` 표시. `presMinisterBonus`·실패 패널티(-3.5%p)와 합산 |
| 턱걸이 기준선 | `campaignBaseVote(stages)` = `50.1 - 정답 delta 합`. 국회의원 37.6%(합 12.5)·대통령 37.0%(합 13.1) → 모두 정답이면 50.1%, 한 문항 오답이면 미달. `buildPresCampaignStages()`로 대선 문항을 분리해 같은 함수로 역산 |
| 저장 | 유세 흐름에 `fameBonus`·`fameBonusBase` 추가(`normalizeElectionFlow`), 옛 저장본은 0으로 복원해 이어하기 유지 |
| 헤드리스 | `invest_test.py`(투자 체력·공익소송 원금 회수·기부 무소모), `fame_bonus_test.py`(턱걸이 전정답 당선/1오답 낙선·500당 보너스·상한·화면/로그·저장 복원), `difficulty_test.py`(순찰 18%·출마 기준·장관 6,500), `minister_test.py`(결재 -20·부족 시 복귀), `ai_glasses_test.py`(80만 원) |
| 회귀 | `logic_test.py` · `toss/tests/logic_test.py` · `save_test.py` · `business_test.py` · `toss_logic_test.py` · `midterm_election_test.py` · `static_check.py` · `check_neutral.py` 전부 통과(웹·토스 src/dist) |
| 시뮬 | `sim_q95_ads.py`(20시드)·`sim_q100.py`(12시드) — README 8차 표 참고. 95%: 대통령 무광고 4/20·2회 62세·4회 56세, 당선 76.3%(전설 63.0%) |
| 라이브 | 웹·토스 dist에서 투자 체력·공익소송 회수·장관 결재 -20·상향된 출마 조건·초과 명성 보너스 노출을 실제 클릭으로 확인. 순화판 민감 표현 0건 |

검증 스크린샷·절차: [../evidence/rebalance-2026-12-09/README.md](../evidence/rebalance-2026-12-09/README.md)

---

## ⚖️ 대통령 출마 기본 명성 12,000 → 11,000 (2026-12-09)

대통령(토스 순화판: 안전국장) 출마 기본 명성 기준만 낮췄습니다. 웹(`index.html`)·토스 순화판(`toss/src` → `toss/dist`) 함께 반영했습니다.

| 항목 | 결과 |
| --- | --- |
| 상수 | `PRES_FAME_BASE` **12,000 → 11,000**. 직전 임기 실패 패널티 `PRES_FAME_PENALTY 1,000`·빌런 도감 `PRES_MIN_DEX` 16종·Lv.15 조건은 그대로 |
| 화면 문구 | 출마 배너·방송·정계 화면(`모두 충족` 카드)·HUD·유세 배지·시작 로그가 `info.requiredFame.toLocaleString()`·`flow.fameBonusBase`를 쓰므로 기준 명성이 `11,000`으로 표시됨(별도 하드코딩 없음) |
| 턱걸이 기준선 | 대통령 턱걸이(명성 11,000) 시작 득표율 **37.0%** 유지 — 기준 명성을 넘긴 만큼만 초과 보너스(500당 +1.2%p, 상한 +12%p) |
| 헤드리스 | `difficulty_test.py`(출마 화면 '명성 11,000'·`const PRES_FAME_BASE = 11000;`), `fame_bonus_test.py`(기준 11,000에서 초과 2,500 → +6.0·상한 +12·턱걸이 전정답 당선·1오답 낙선·배지/로그·저장 복원), `midterm_election_test.py`(`requiredFame === 11,000 + 1,000`) |
| 회귀 | `logic_test.py` · `toss/tests/logic_test.py` · `save_test.py` · `business_test.py` · `minister_test.py` · `ai_glasses_test.py` · `invest_test.py` · `toss_logic_test.py` · `static_check.py` · `check_neutral.py` 전부 통과(웹·토스 src/dist) |
| 빌드 | `toss/build.sh` 재실행 — `dist == src`(PWA 배선 제외), 민감 표현·비속어 0건, 번들 연결 OK |
| 라이브 | GitHub Pages 웹·토스 dist HTTP 200, 응답 본문에 `PRES_FAME_BASE = 11000` 포함 확인 |

---

## 🎙️ 방송 질문 확장 · 방송 도감 8/11/14 · 장관 고난도 문항 · 겸직 은퇴 (2026-12-10)

사용자 요청 1·2·3·5번. 웹(`index.html`)·토스 순화판(`toss/src` → `toss/dist`) 함께 반영.

| 항목 | 결과 |
| --- | --- |
| 방송 질문 | `BROADCAST_QUESTIONS` 등급별 3 → **10문항**(총 30). 도로교통법·공익신고자 보호법·과태료/범칙금·정보공개 등 실무 사실 기반, 등급별 문항 중복 0. `usedBroadcastIdx` 순환 출제로 10문항 소진 전 재출제 없음 |
| 방송 도감 | 표시·판정 동시에 7/10/13 → **8/11/14**(`canYt`·`canLec`·`canTv`, 버튼 조건 문구) |
| 인사청문회 | 카테고리별 **4문항 풀**(안전정책·공익신고 법령·공직 도덕성, 안경 보유자용 3문항) → 시드로 1문항씩 3문항 구성. `MINISTER_HEARING_POOLS` |
| 임기 결재 | **9개 안건 풀**(`MINISTER_TERM_POOL`) → 시드로 3건. 함정·실무 디테일 선택지 포함 |
| 이어하기 | `withFlowSeed` + `shuffleArray` 로 문항 선택·선택지 순서까지 같은 시드에 재현 |
| 겸직 은퇴 | `bizCareerTitles()`·`politicalCareerTitles()`·`jointCareerRetirement()` — 공직+사업 모두 있을 때만 겸직 제목·본문·SVG 캡션·`🎖️ 겸직 이력` 카드 표기. 사업 직함은 `BUSINESS_DEFS.careerTitles`(단계별) |
| 헤드리스 | `broadcast_joint_test.py` — 문항 수·중복·정답 1개·10회 순환 출제 · 8/11/14 경계(13종에서 공중파만 잠김) · 청문회/결재 시드 재현 · 겸직/비겸직 엔딩(테크3·미디어2·탐정1) |
| 회귀 | `logic` · `difficulty` · `minister` · `ai_glasses` · `midterm_election` · `fame_bonus` · `invest` · `toss save/business/logic` 전부 통과(웹·토스 src/dist) |
| 순화 | `check_neutral.py` 민감 표현 0·비속어 0, `dist == src` |

## 💼 사업 돌발 이벤트 · 🏛️ 시민공익재단 노선 (2026-12-10, 사용자 추가 결정 6·7번)

| 항목 | 결과 |
| --- | --- |
| 돌발 이벤트 | `BIZ_EVENTS` 6종(역고소·보안 감사·팩트체크·세무 점검·지자체 공모·B2B 수주). 사업 1단계 이상 보유 시 하루마감마다 `BIZ_EVENT_CHANCE 0.32` 로 발생, B2B는 사업 Lv.2 이상만 후보 |
| 선택지 | 각 3개, 자금·명성·체력 증감(자금 0원 하한, 체력 0~최대 범위). `state.bizEvent` 로 선택 전 저장·복원(`normalizeBizEvent`) |
| 재단 노선 | `CIVIC_STAGES` 3단계(2,000,000 → 5,000,000 → 8,000,000원), 요건은 공익소송 승소 1/2/3회 · 기부 1/3/5회 · 시민 연대 0/3/5회. 설립마다 체력 -15 |
| 누적 | `lawsuitWins`(공익소송 승소), `donations`(기부 30만), `civicActivism`(시민 연대 활동, 체력 25·명성 +120) |
| 엔딩 | `civic_foundation` — 3단계 + 명성 6,000 + 자산 3,000,000원. 화면의 `🏁 재단 엔딩 도전`. 직함 `시민공익재단 이사장`(토스 `도시공익재단 이사장`) |
| 80세 연동 | 우선순위 전 장관 > 전 국회의원 > 재단 > 민간 치안 그룹 > 시사 앵커 > 골목 파수꾼. 공직·사업 겸직 시 재단 직함도 겸직 이력에 포함 |
| 헤드리스 | `civic_biz_event_test.py` — 이벤트 6종 형식·발생 조건·B2B 게이트·하루마감 발동·선택지 증감·자금 0 하한·저장 복원(정상/미정의 id/옛 저장본) · 재단 단계 요건·비용·체력·누적·엔딩·겸직 |
| 라이브 | 웹·토스 dist HTTP 200. 웹에서 방송·정계 화면 `도감 8종/11종/14종` 표시, 사업 경영 화면의 `🏛️ 시민·공익 노선 — 시민법률상담소 → 시민공익재단` 카드, `📣 시민 연대 활동` 실행(체력 -25·명성 +120·연대 1회 저장) 확인. 토스 dist는 같은 카드가 `도시공익재단` 표기로 노출 |
| 시뮬 | `sim_civic.py`(정답률 95%·시드 10회): 광고 2회 DAY 63.9(만 63.3세) 10/10 · 광고 4회 DAY 29.4(만 45.9세) 10/10 · 0회 0/10(자금 병목) |
| 회귀 | `business_test.py` 는 하루마감 난수를 고정(`restDay()`)해 돌발 이벤트가 자금 검증을 흔들지 않게 했고, 이벤트·재단은 전용 테스트로 분리 |
