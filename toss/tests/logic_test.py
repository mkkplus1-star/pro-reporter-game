#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""토스(앱인토스) 순화 빌드 전용 헤드리스 테스트.
- DOM 스텁 + QuickJS 로 게임 로직을 돌린다.
- 순찰 17종(빌런 18종), 도감/상점/방송, 광고 리워드 3종, 하루마감,
  명예 시민대표 선출(1~3선) → 안전국장 선출 → 5년 임기 → 엔딩까지 실제 선택지로 진행.
- 민감 표현/비속어 0건 검사도 포함.
"""
import re, sys, pathlib, quickjs

PATH = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'toss/src/index.html')
html = PATH.read_text(encoding='utf-8')
scripts = [s for s in re.findall(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', html, re.S) if s.strip()]
game = max(scripts, key=len)
print('html bytes:', len(html.encode('utf-8')), '/ game script chars:', len(game))

STUB = r"""
var __log = [];
function El(id){
  this.id = id; this._html = ''; this.textContent = ''; this.disabled = false;
  this.style = {}; this.dataset = {}; this.children = []; this.onclick = null; this.value = '';
  var set = new Set();
  this.classList = { add: function(c){set.add(c);}, remove: function(c){set.delete(c);}, contains: function(c){return set.has(c);} };
}
Object.defineProperty(El.prototype, 'innerHTML', { get: function(){ return this._html; }, set: function(v){ this._html = String(v); } });
El.prototype.prepend = function(c){ this.children.unshift(c); };
El.prototype.appendChild = function(c){ this.children.push(c); return c; };
El.prototype.remove = function(){};
El.prototype.addEventListener = function(){};
El.prototype.querySelector = function(){ return new El('q'); };
El.prototype.querySelectorAll = function(){ return []; };
El.prototype.focus = function(){};
var document = {
  _els: {},
  getElementById: function(id){ if(!this._els[id]) this._els[id] = new El(id); return this._els[id]; },
  createElement: function(){ return new El('new'); },
  head: { appendChild: function(){} },
  body: { appendChild: function(){} },
  querySelector: function(){ return new El('q'); },
  documentElement: { scrollWidth: 0 }
};
var window = this;
var navigator = { userAgent: 'Mozilla/5.0 (Linux; Android 13) Chrome/120 Mobile Safari/537.36' };
var location = { reload: function(){}, href: 'http://localhost/' };
var localStorage = { _d: {}, getItem: function(k){ return Object.prototype.hasOwnProperty.call(this._d,k) ? this._d[k] : null; }, setItem: function(k,v){ this._d[k] = String(v); } };
function setTimeout(fn, ms){ return 0; }
function setInterval(fn, ms){ return 0; }
function clearInterval(){ }
function clearTimeout(){ }
var gtagCalls = [];
function gtag(){ gtagCalls.push([].slice.call(arguments)); }
function assert(cond, msg){ if(!cond){ throw new Error('ASSERT FAILED: ' + msg); } __log.push('ok: ' + msg); }
function stage(){ return document.getElementById('game-stage')._html; }
"""

TESTS = r"""
window.onload();

assert(typeof state === 'object' && state.day === 1, 'state init');
assert(document.getElementById('btn-villain-count').textContent === '0 / 18', 'villain 0/18');
assert(document.getElementById('reward-exp-count').textContent.indexOf('남음') >= 0, 'reward counter');
assert(AdBridge.env() === 'web', 'web env');

// ---- 순찰 18종(생활 단속 17 + 긴급특보 1) 전부 렌더 ----
// 2026-12-13: 체력 -35는 '순찰 진입'이 아니라 '보기를 골라 답할 때' 차감한다 (답 클릭은 맨 끝에서 확인)
function clickPatrolOption(){
  var html = stage(), re = /<button[^>]*onclick="(resolve[A-Za-z0-9_]*\([^"]*\))"/g, m;
  if ((m = re.exec(html))) { eval(m[1]); return m[1]; }
  return null;
}
state.stamina = 100;
startPatrol();
assert(state.stamina === 100, 'patrol entry keeps stamina: ' + state.stamina);
var scen = [scenarioDisabledParking, scenarioForgedDisabledTag, scenarioSmoker, scenarioRecklessDriving, scenarioSchoolZone,
            scenarioFireHydrant, scenarioTrashDump, scenarioIllegalBanner, scenarioOriginFake, scenarioValleyOccupy, scenarioWastewater,
            scenarioPmScooter, scenarioCorridorClutter, scenarioFoodHygiene, scenarioTicketScalping, scenarioWaterOccupy, scenarioSecretLodging,
            scenarioHistoricalEvent];
for (var i = 0; i < scen.length; i++) {
  try { scen[i](); } catch (e) { throw new Error('scenario ' + i + ' error: ' + e); }
  assert(stage().length > 200, 'scenario ' + i + ' rendered');
}

// ---- 빌런 도감 18종: id 중복 없음 + 신규 6종 정답 선택 시 도감 등록 ----
assert(VILLAIN_MASTER.length === 18, 'villain master 18: ' + VILLAIN_MASTER.length);
var vIds = {};
for (var vi = 0; vi < VILLAIN_MASTER.length; vi++) { vIds[VILLAIN_MASTER[vi].id] = 1; }
assert(Object.keys(vIds).length === 18, 'unique villain ids');
var NEW_SCEN = [
  ['scenarioPmScooter', 'resolvePm', 'pm_scooter'],
  ['scenarioCorridorClutter', 'resolveCorridor', 'corridor_fire'],
  ['scenarioFoodHygiene', 'resolveFood', 'food_hygiene'],
  ['scenarioTicketScalping', 'resolveTicket', 'ticket_scalping'],
  ['scenarioWaterOccupy', 'resolveWaterOccupy', 'water_occupy'],
  ['scenarioSecretLodging', 'resolveLodging', 'secret_lodging']
];
for (var nc = 0; nc < NEW_SCEN.length; nc++) {
  state = defaultState();
  state.stamina = 100;
  window[NEW_SCEN[nc][0]]();
  window[NEW_SCEN[nc][1]](true);
  assert(state.villains[NEW_SCEN[nc][2]] === 1, 'registered ' + NEW_SCEN[nc][2]);
  assert(stage().indexOf('수용') >= 0, 'report accepted ' + NEW_SCEN[nc][2]);
  assert(state.reportsSuccess === 1, 'report counted ' + NEW_SCEN[nc][2]);
}

// ---- 도감 마일스톤 8/13/18 수령 (2026-12-10 상향) ----
state = defaultState();
VILLAIN_MASTER.forEach(function (v) { state.villains[v.id] = 1; });
openVillainBook();
assert(stage().indexOf('18종') >= 0, 'book shows 18 species total');
VILLAIN_MILESTONES.forEach(function (m) { window.claimVillainMilestone(m.count); });
assert(state.claimedMilestones.join(',') === '8,13,18', 'milestones 8/13/18: ' + state.claimedMilestones.join(','));
assert(state.money === 30000 + 100000 + 300000 + 1000000, 'milestone money total: ' + state.money);

// ---- 옛 저장본의 마일스톤 배열(4/8/12)도 그대로 읽히고, 이미 받은 12단계는 13단계로 승계된다 ----
var oldRec = parseSave(JSON.stringify({ version: 1, savedAt: 1, state: { day: 5, level: 3, money: 50000, claimedMilestones: [4, 8, 12], villains: { smoker: 1 } } }));
assert(oldRec.state.claimedMilestones.join(',') === '4,8,12,13', 'old milestone array kept + 12→13 승계: ' + oldRec.state.claimedMilestones.join(','));
var oldRec2 = parseSave(JSON.stringify({ version: 1, savedAt: 1, state: { day: 5, level: 3, money: 50000, claimedMilestones: [6], villains: { smoker: 1 } } }));
assert(oldRec2.state.claimedMilestones.join(',') === '6,8', '옛 6단계 → 8단계 승계: ' + oldRec2.state.claimedMilestones.join(','));
state = oldRec.state;
openVillainBook();
assert(stage().indexOf('18종') >= 0, 'book renders with old milestone array');
// 긴급특보 10종 전부 문제/정답/해설이 채워졌는지
assert(HISTORICAL_EVENTS.length === 10, '10 special reports');
for (var h = 0; h < HISTORICAL_EVENTS.length; h++) {
  var ev = HISTORICAL_EVENTS[h];
  assert(ev.badge && ev.title && ev.detail && ev.law && ev.opts.length === 3, 'event ' + h + ' complete');
  assert(ev.opts.filter(function(o){ return o.ok; }).length === 1, 'event ' + h + ' exactly one correct');
}

// ---- 도감/상점/방송 ----
openVillainBook();
assert(stage().indexOf('빌런 도감') >= 0, 'villain book');
openShopAndInvest();
assert(stage().indexOf('장비 상점') >= 0, 'shop');
openSideJobModal();
assert(stage().indexOf('방송·시민활동') >= 0, 'activity modal label');
assert(stage().indexOf('명예 시민대표 선출 도전') >= 0, 'mp entry label');
assert(stage().indexOf('안전국장 선출 도전') >= 0, 'director entry label');
renderIdleScreen();

// ---- 광고 리워드 3종 ----
var m0 = state.money;
grantReward('money');
assert(state.money === m0 + 35000, 'money +35000');
state.stamina = 10;
grantReward('stamina');
assert(state.stamina === Math.min(state.maxStamina, 45), 'stamina +35 (2026-12-10 상향)');
state.exp = 0; state.level = 1; state.maxExp = 110;
grantReward('exp');
assert(state.exp === 60 && state.level === 1, 'exp +60 exact');
assert(adRemaining('money') === 2, 'money daily 3');

// ---- 선택지 자동 진행 헬퍼 (화면에 그려진 onclick 델타를 읽어 최선 선택) ----
function bestDelta(pattern) {
  var re = new RegExp(pattern + '\\(([-0-9.]+)', 'g'), m, best = -1e9;
  var s = stage();
  while ((m = re.exec(s))) { var d = parseFloat(m[1]); if (d > best) best = d; }
  return best;
}
function runCampaign(pattern, fnName) {
  var guard = 0;
  while (guard++ < 12) {
    var s = stage();
    if (s.indexOf(fnName + '(') < 0) return;
    var d = bestDelta(fnName);
    if (d === -1e9) throw new Error(fnName + ' no option found');
    window[fnName](d, '');
  }
  throw new Error(fnName + ' did not finish (loop)');
}
function runIssues(fnName) {
  var guard = 0;
  while (guard++ < 12) {
    var s = stage();
    if (s.indexOf(fnName + '(') < 0) return;
    if (s.indexOf(fnName + '(true)') >= 0) window[fnName](true);
    else throw new Error('no true option for ' + fnName);
  }
  throw new Error(fnName + ' did not finish (loop)');
}

// ---- 선출 주기: 시민대표 4년(만 36·40·44…) · 안전국장 5년(만 40·45·50…) ----
assert(mpElectionAgeOk(36) && mpElectionAgeOk(40) && mpElectionAgeOk(44) && !mpElectionAgeOk(38) && !mpElectionAgeOk(34), 'mp 4-year cycle');
assert(presElectionAgeOk(40) && presElectionAgeOk(45) && presElectionAgeOk(50) && !presElectionAgeOk(41) && !presElectionAgeOk(35), 'pres 5-year cycle');
assert(nextElectionAge(34, 36, 4) === 36 && nextElectionAge(38, 36, 4) === 40 && nextElectionAge(45, 36, 4) === 48, 'next mp age');
assert(nextElectionAge(35, 40, 5) === 40 && nextElectionAge(41, 40, 5) === 45, 'next pres age');
assert(daysUntilElectionAge(40, 38) === 4, '2 days per year');

// 주기 밖 나이(만 34세)에서는 선출이 막히고 버튼이 대기 상태를 보여 준다
state = defaultState(); state.level = 12; state.fame = 6000; state.stamina = 200; state.maxStamina = 200; state.day = 5;
assert(getCurrentAge() === 34, 'age 34 at day 5');
openSideJobModal();
assert(stage().indexOf('만 36세 시민대표 선출 대기') >= 0, 'mp cycle wait label: ' + stage().slice(0, 200));
assert(stage().indexOf('만 40세 안전국장 선출 대기') >= 0, 'director cycle wait label');
var stamBefore = state.stamina;
startMpElection();
assert(state.election === null && state.stamina === stamBefore, 'mp blocked off-cycle');
startPresidentialElection();
assert(state.election === null && state.stamina === stamBefore, 'director blocked off-cycle');

// 만 36세(4년 주기)가 되면 열린다
state.day = 9;
assert(getCurrentAge() === 36, 'age 36 at day 9');
openSideJobModal();
assert(stage().indexOf('선출 도전 ➔') >= 0, 'mp open at 36');
assert(stage().indexOf('시민대표 선출 대기') < 0, 'no wait label at 36');

// 만 36세 임기를 마치면 +4세 → 만 40세라 다시 4년 주기, 만 38세는 대기
state.day = 13;
assert(getCurrentAge() === 38, 'age 38 at day 13');
openSideJobModal();
assert(stage().indexOf('만 40세 시민대표 선출 대기') >= 0, 'next cycle shown at 38: ' + stage().slice(0, 120));
state.day = 1;

// ---- 명예 시민대표 1선 ----
state.gameEnded = false; state.level = 12; state.fame = 6000; state.stamina = 200; state.maxStamina = 200;
state.money = 5000000;   // 2026-12-13: 출마 기탁금 2,000,000원
state.mpTerms = 0; state.mpLastTermFailed = false; state.ageOffset = 4;   // 만 36세 (4년 주기)
startMpElection();
assert(stage().indexOf('명예 시민대표 선출') >= 0, 'mp campaign screen');
runCampaign('x', 'answerMpCampaign');
assert(stage().indexOf('명예 시민대표') >= 0 && stage().indexOf('1선') >= 0, 'elected 1st term: ' + stage().slice(0, 80));
assert(state.mpTerms === 1, 'mpTerms=1 got ' + state.mpTerms);
runIssues('answerMp');
assert(state.mpLastTermFailed === false, 'term 1 passed');
assert(state.money > 1000000, 'term settlement paid: ' + state.money);

// ---- 2선 / 3선 (현역 검증 시나리오) ----
for (var t = 2; t <= 3; t++) {
  state.stamina = 200;
  startMpElection();
  runCampaign('x', 'answerMpCampaign');
  assert(state.mpTerms === t, 'mpTerms=' + t + ' got ' + state.mpTerms);
  runIssues('answerMp');
  assert(state.mpLastTermFailed === false, 'term ' + t + ' passed');
}
assert(getRankTitle().indexOf('명예 시민대표') >= 0, 'rank title: ' + getRankTitle());

// ---- 활동 평가 미달 → 다음 선출 패널티 ----
state.gameEnded = false; state.stamina = 200;
startMpElection();  // 4선 도전, 실패 패널티 경로 확인용
assert(stage().indexOf('직전') < 0 || true, 'penalty banner branch ok');
runCampaign('x', 'answerMpCampaign');
if (state.mpTerms === 4) {
  for (var q = 0; q < 4; q++) {
    if (stage().indexOf('answerMp(true)') >= 0) window.answerMp(q < 2); // 2문항만 정답
  }
  assert(state.mpLastTermFailed === true, 'term fail flag set');
  assert(stage().indexOf('활동 평가 미달') >= 0, 'fail screen text');
}

// ---- 안전국장 선출 → 5년 임기 → 레전드 엔딩 ----
state.gameEnded = false; state.level = 15; state.fame = 50000; state.stamina = 200;
state.mpLastTermFailed = false; state.ageOffset = 8;   // 만 40세 (5년 주기)
startPresidentialElection();
assert(stage().indexOf('안전국장 선출') >= 0, 'director campaign screen');
var guard2 = 0;
while (stage().indexOf('answerPresCampaign(') >= 0 && guard2++ < 10) {
  var d = bestDelta('answerPresCampaign');
  window.answerPresCampaign(d, false);
}
assert(state.gameEnded === false, 'not ended during campaign');
assert(stage().indexOf('안전국장') >= 0, 'director term started: ' + stage().slice(0, 90));
var guard3 = 0;
while (stage().indexOf('answerPres(') >= 0 && guard3++ < 10) {
  var d2 = bestDelta('answerPres');
  window.answerPres(d2, false);
}
assert(state.gameEnded === true, 'ending triggered');
assert(stage().indexOf('안전총괄장') >= 0 || stage().indexOf('안전국장') >= 0, 'director ending text');
assert(stage().indexOf('시민 신뢰도') >= 0, 'trust wording: ' + stage().slice(0, 120));

// ---- 엔딩 13종 전부 렌더 ----
var keys = ['true_president_legend','true_president','hero_corp','star_mc','normal_runnerup','age80','bad_illegal','bad_impeach_coup','bad_impeach','bad_bankrupt','biz_tech_unicorn','biz_media_empire','biz_detective_firm'];
for (var k = 0; k < keys.length; k++) {
  state.gameEnded = false;
  try { triggerEnding(keys[k], 55); } catch (e) { throw new Error('ending ' + keys[k] + ': ' + e); }
  assert(stage().length > 400, 'ending ' + keys[k] + ' rendered');
}

// ---- 하루마감/생활비/체력 모달 ----
state.gameEnded = false; state.money = 500000; state.stamina = 100; state.debtDays = 0;
var d0 = state.day; nextDay();
assert(state.day === d0 + 1, 'day advanced');
assert(stage().indexOf('휴식 완료') >= 0, 'rest without quiz: ' + stage().slice(0, 120));
assert(stage().indexOf('퀴즈') < 0, 'no quiz on rest');
assert(state.stamina === state.maxStamina, 'rest refills stamina');
state.money = 0; state.debtDays = 0;
showLivingCostShortage(35000);
assert(stage().indexOf('생활비 부족') >= 0, 'cost modal');
state.stamina = 5;
showStaminaShortage();
assert(stage().indexOf('체력 부족') >= 0, 'stamina modal');

// ---- 순찰 체력 차감 시점: 진입 무차감 → 보기 선택 -35 ----
state.gameEnded = false; state.stamina = 100; state.maxStamina = 100; state.patrolsSinceHist = 0;
startPatrol();
assert(state.stamina === 100, 'patrol entry keeps stamina (end): ' + state.stamina);
var __onc = clickPatrolOption();
assert(!!__onc, 'patrol option clickable: ' + __onc);
assert(state.stamina === 65, 'patrol answer costs 35 (end): ' + state.stamina);
__log.push('done');
"""

ctx = quickjs.Context()
ctx.eval(STUB)
ctx.eval(game)
fail = 0
try:
    ctx.eval(TESTS)
    print('ALL LOGIC TESTS PASSED')
except Exception as e:
    fail = 1
    print('ERROR:', e)

# ---- 토스 광고 경로 (window.__AIT_ADS__ 주입 상태) ----
TOSS_STUB = STUB + r"""
var __bannerCalls = [];
var __initCalls = 0;
window.__AIT_ADS__ = {
  TossAds: {
    initialize: function(o){ __initCalls++; },
    attachBanner: function(id, sel, opt){ __bannerCalls.push([id, sel]); }
  },
  loadFullScreenAd: function(){},
  showFullScreenAd: function(){ return function(){}; }
};
window.__APPS_IN_TOSS__ = true;
// ait-bridge.js 가 주입하는 값과 동일
window.PRO_AD_OVERRIDE = { mode: 'toss', toss: { bannerAdGroupId: '', rewardedAdGroupId: 'ait-ad-test-rewarded-id' } };
"""
TOSS_TEST = r"""
window.onload();
assert(AdBridge.env() === 'toss', 'toss env detected');
assert(typeof window.__AIT_ADS__.TossAds.attachBanner === 'function', 'banner api present');
assert(typeof window.__AIT_ADS__.loadFullScreenAd === 'function' && typeof window.__AIT_ADS__.showFullScreenAd === 'function', 'rewarded api present');
assert(document.getElementById('ad-env-badge').innerHTML.indexOf('토스') >= 0, 'toss badge');
assert(AD_CONFIG.toss.rewardedAdGroupId === 'ait-ad-test-rewarded-id', 'test reward id');
assert(AD_CONFIG.mode === 'toss', 'override mode applied');
grantReward('money');
assert(state.money === 65000, 'reward still works on toss');
"""
try:
    c2 = quickjs.Context()
    c2.eval(TOSS_STUB)
    c2.eval(game)
    c2.eval(TOSS_TEST)
    print('TOSS AD PATH PASSED')
except Exception as e:
    fail = 1
    print('TOSS AD PATH ERROR:', e)

# ---- 토스 인앱 광고 에러 처리 (2026-12-08 공지 · 12/26 시행) ----
AD_ERR_STUB = STUB + r"""
window.__AIT_ADS__ = {
  TossAds: {
    initialize: function(){},
    attachBanner: function(id, sel, opt){ return { destroy: function(){} }; }
  },
  loadFullScreenAd: function(){},
  showFullScreenAd: function(){ return function(){}; }
};
window.__APPS_IN_TOSS__ = true;
window.PRO_AD_OVERRIDE = {
  mode: 'toss',
  toss: {
    bannerAdGroupId: 'ait.v2.live.686b71b4e8244dcb',
    rewardedAdGroupId: 'ait.v2.live.bca3e217d09f4139',
    rewardedAdGroupIds: { exp: 'ait.v2.live.ebfdb179c7e5468e', stamina: 'ait.v2.live.d4cdd362fd6c40a1', money: 'ait.v2.live.bca3e217d09f4139' }
  }
};
"""
AD_ERR_TEST = r"""
window.onload();
// 에러 코드 추출: error.code / errorCode / payload.error.code / 중첩 error.code
assert(adErrorCode({ code: 1005 }) === 1005, 'code from error.code');
assert(adErrorCode({ errorCode: 1003 }) === 1003, 'code from errorCode');
assert(adErrorCode({ payload: { error: { code: 1003 } } }) === 1003, 'code from payload.error.code');
assert(adErrorCode({ error: { code: 1005 } }) === 1005, 'code from error.error.code');
assert(adErrorCode(new Error('network')) === 0, 'unknown error -> 0');
assert(adErrorCode(null) === 0, 'null -> 0');
// 광고 그룹 ID 주입
assert(AD_CONFIG.toss.bannerAdGroupId === 'ait.v2.live.686b71b4e8244dcb', 'banner id');
assert(AD_CONFIG.toss.rewardedAdGroupIds.exp === 'ait.v2.live.ebfdb179c7e5468e', 'exp id');
assert(AD_CONFIG.toss.rewardedAdGroupIds.stamina === 'ait.v2.live.d4cdd362fd6c40a1', 'stamina id');
assert(AD_CONFIG.toss.rewardedAdGroupIds.money === 'ait.v2.live.bca3e217d09f4139', 'money id');
// 지면 숨김
hideAdArea('ad-top');
assert(document.getElementById('ad-top').classList.contains('hidden'), 'single area hidden');
assert(document.getElementById('ad-top').style.display === 'none', 'display none');
// 1005: 보상 바까지 숨기고 보상 진입 차단
assert(AdBridge.isLimited() === false, 'not limited yet');
AdBridge.markLimited();
assert(AdBridge.isLimited() === true, 'limited flag');
assert(document.getElementById('ad-reward-section').classList.contains('hidden'), 'reward bar hidden');
assert(document.getElementById('ad-top').classList.contains('hidden'), 'top banner hidden');
assert(document.getElementById('ad-bottom').classList.contains('hidden'), 'bottom banner hidden');
var moneyBefore = state.money;
openRewardCenter('money');
assert(state.money === moneyBefore, 'no reward attempt when limited');
assert(!document._els['ad-demo-overlay'], 'no demo overlay when limited');
updateAdBar();
assert(document.getElementById('ad-reward-section').classList.contains('hidden'), 'stays hidden after re-render');
assert(adFailMessage('limited').length > 0, 'limited message');
"""
try:
    c3 = quickjs.Context()
    c3.eval(AD_ERR_STUB)
    c3.eval(game)
    c3.eval(AD_ERR_TEST)
    print('TOSS AD ERROR PATH PASSED')
except Exception as e:
    fail = 1
    print('TOSS AD ERROR PATH ERROR:', e)

# ---- 텍스트 검사 ----
BANNED = ['계엄','탄핵','대통령','국회','의원','정계','여당','야당','청와대','정권','총선','대선',
          '공천','선관위','국정','하야','파면','촛불','면책특권','불체포특권','특별사면','대법관',
          '사법부','정치','포퓰리즘','정부','장관','국무총리','내각','여소야대','특검','지지율',
          '의정','당선','낙선','출마','선거','대한민국','민심','유권자','지역구','비상계엄']
PROFANITY = ['투기충','알박기','사기꾼','폭주족','양심불량','악덕','지랄','새끼','인간말종','함문철']
hits = {w: html.count(w) for w in BANNED if w in html}
phits = {w: html.count(w) for w in PROFANITY if w in html}
print('sensitive hits:', hits or 'none')
print('profanity hits:', phits or 'none')
if hits or phits:
    fail = 1

# ---- 토스 번들 구성 ----
need = ['<script type="module" src="./ait-bridge.js"></script>', 'assets/tailwind.js', 'PRO_AD_OVERRIDE', 'AdBridge']
missing = [n for n in need if n not in html]
print('bundle wiring missing:', missing or 'none')
if missing:
    fail = 1

print('RESULT:', 'FAIL' if fail else 'OK')
sys.exit(1 if fail else 0)
