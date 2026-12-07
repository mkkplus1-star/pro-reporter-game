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
| 엔딩 10종 | 전부 렌더 오류 없음 |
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

- 배포 본문 확인: 두 URL 모두 `AGING_FLOOR = 90`, `다음 직업:`, `노화: 매년 최대 체력` 문자열 포함(curl 확인).
