#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《프로신고러 키우기》 사업·부자 엔딩 3종 테스트 (웹 빌드 / 토스 순화 빌드 공통).

    python3 toss/tests/business_test.py                 # 토스 src
    python3 toss/tests/business_test.py index.html      # 웹 빌드

검증 항목
- 사업 3종 초기 상태(0) · 사업 화면 렌더 · 일일 배당 합계
- 단계별 투자: 비용 차감(250만/650만/1,400만 등)·단계 상승·자금 부족 시 무효·최종 단계 이후 추가 투자 무효
- 누적 투자금(bizInvestedOf)과 '회수 약 N일' 표시
- 하루마감: 사업 배당 입금 → 생활비 정산, 배당으로 생활비 충당, 배당 없으면 기존과 동일
- 사업 엔딩 3종 조건(자산 400만/350만/300만·명성·도감 14/없음/15종·레벨·방송·장비) 충족/미달 판정과 실제 엔딩 발동
- 저장·복원: 사업 단계가 proReporterSave.v1 로 저장되고 새 컨텍스트에서 복원
- 옛 저장본(사업 필드 없음) → 0 호환, 범위 밖 값 보정
- '놀고먹기' 차단: 테크 1단계 배당은 레벨 7에서 본전(생활비 6.5만)이고 레벨 8부터는 하루 -5,000원이며, 누적 투자 회수에 33~54일이 걸린다
- 엔딩 13종 전부 렌더 오류 없음
"""
import json, re, sys, pathlib, quickjs

PATH = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'toss/src/index.html')
html = PATH.read_text(encoding='utf-8')
scripts = [s for s in re.findall(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', html, re.S) if s.strip()]
game = max(scripts, key=len)
print('html:', PATH, 'bytes:', len(html.encode('utf-8')), '/ game script chars:', len(game))

STUB = r"""
var __log = [];
function El(id){
  this.id = id; this._html = ''; this.textContent = ''; this.disabled = false;
  this.style = {}; this.dataset = {}; this.children = []; this.onclick = null; this.value = '';
  var set = new Set();
  this.classList = {
    add: function(c){ set.add(c); }, remove: function(c){ set.delete(c); },
    contains: function(c){ return set.has(c); }, toggle: function(c){ if(set.has(c)){set.delete(c);}else{set.add(c);} }
  };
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
// 사업 돌발 이벤트(랜덤)가 하루마감 자금 검증을 흔들지 않게 고정 난수로 하루를 마감한다.
// 돌발 이벤트 자체는 civic_biz_event_test.py 가 따로 검증한다.
function restDay(){ var r = Math.random; Math.random = function(){ return 0.99; }; nextDay(); Math.random = r; }
var navigator = { userAgent: 'Mozilla/5.0 (Linux; Android 13) Chrome/120 Mobile Safari/537.36' };
var location = { reload: function(){}, href: 'http://localhost/' };
var localStorage = {
  _d: {},
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(this._d,k) ? this._d[k] : null; },
  setItem: function(k,v){ this._d[k] = String(v); },
  removeItem: function(k){ delete this._d[k]; }
};
function setTimeout(fn, ms){ return 0; }
function setInterval(fn, ms){ return 0; }
function clearInterval(){ }
function clearTimeout(){ }
var gtagCalls = [];
function gtag(){ gtagCalls.push([].slice.call(arguments)); }
function assert(cond, msg){ if(!cond){ throw new Error('ASSERT FAILED: ' + msg); } __log.push('ok: ' + msg); }
function stage(){ return document.getElementById('game-stage')._html; }
function logs(){ return document.getElementById('log-box').children.map(function(c){ return c.innerHTML; }).join(' | '); }
"""

KEY = 'proReporterSave.v1'


def new_ctx(seed=None):
    c = quickjs.Context()
    c.eval(STUB)
    if seed is not None:
        c.eval("localStorage.setItem(" + json.dumps(KEY) + ", " + json.dumps(seed) + ");")
    c.eval(game)
    return c


fail = 0


def check(name, fn):
    global fail
    try:
        fn()
        print('PASS', name)
    except Exception as e:
        fail = 1
        print('FAIL', name, '->', e)


# ---------------------------------------------------------------- 1. 초기 상태·사업 화면
def t1_initial():
    c = new_ctx()
    c.eval(r"""
    window.onload();
    assert(state.bizTechLevel === 0, 'tech level 0');
    assert(state.bizMediaLevel === 0, 'media level 0');
    assert(state.bizDetectiveLevel === 0, 'detective level 0');
    assert(getBusinessDailyIncome() === 0, 'no daily income at start');
    assert(bizOwnedCount() === 0, 'no venture owned');
    assert(BUSINESS_DEFS.tech.maxLevel === 3, 'tech has 3 stages');
    assert(BUSINESS_DEFS.media.maxLevel === 2 && BUSINESS_DEFS.detective.maxLevel === 2, 'media/detective 2 stages');

    // 대기 화면 사업 카드
    assert(stage().indexOf('사업 경영') >= 0, 'idle biz card: ' + stage().slice(0, 120));
    assert(stage().indexOf('아직 사업 없음') >= 0, 'idle biz card empty state');

    // 사업 화면
    openBusinessScreen();
    var s = stage();
    assert(s.indexOf('사업 경영') >= 0, 'business screen title');
    assert(s.indexOf('AI 채증·보안 테크') >= 0 && s.indexOf('미디어 제국') >= 0 && s.indexOf('탐정·법률 컨설팅') >= 0, 'three ventures listed');
    assert(s.indexOf('조건 미달') >= 0, 'ending blocked when unmet');
    assert(s.indexOf('achieveBusinessEnding') >= 0, 'ending button present');

    // 장비·투자 탭에서 사업 화면 진입
    openShopAndInvest();
    assert(stage().indexOf('사업 경영') >= 0, 'shop links to business screen');
    assert(stage().indexOf('openBusinessScreen()') >= 0, 'shop business button wired');
    """)


# ---------------------------------------------------------------- 2. 단계별 투자
def t2_invest():
    c = new_ctx()
    c.eval(r"""
    window.onload();
    // 1단계 투자금 2,500,000원 — 260만으로는 1단계만 가능
    state.money = 2600000;
    buyBusinessStage('tech');
    assert(state.bizTechLevel === 1, 'tech stage 1 bought');
    assert(state.money === 100000, 'tech stage1 cost 2500000: ' + state.money);
    assert(bizIncomeOf('tech') === 65000, 'tech stage1 income 65000');
    assert(getBusinessDailyIncome() === 65000, 'daily income total');
    assert(logs().indexOf('사업 투자') >= 0, 'invest log');

    // 자금 부족 → 무효 (2단계 650만)
    var beforeMoney = state.money;
    buyBusinessStage('tech');
    assert(state.bizTechLevel === 1 && state.money === beforeMoney, 'no buy without money');

    // 최종 단계까지 (2단계 650만 + 3단계 1,400만)
    state.money = 50000000;
    buyBusinessStage('tech');
    assert(state.money === 43500000, 'tech stage2 cost 6500000: ' + state.money);
    buyBusinessStage('tech');
    assert(state.money === 29500000, 'tech stage3 cost 14000000: ' + state.money);
    assert(state.bizTechLevel === 3, 'tech maxed');
    assert(bizIncomeOf('tech') === 510000, 'tech stage3 income 510000');
    var beforeMax = state.money;
    buyBusinessStage('tech');
    assert(state.bizTechLevel === 3 && state.money === beforeMax, 'cannot invest past max');

    // 미디어(350만)·탐정(400만)
    buyBusinessStage('media');
    buyBusinessStage('detective');
    assert(state.bizMediaLevel === 1 && state.bizDetectiveLevel === 1, 'media/detective stage1');
    assert(getBusinessDailyIncome() === 510000 + 90000 + 100000, 'stacked daily income');

    // 누적 투자금 (회수 기간 표시용)
    assert(bizInvestedOf('tech') === 23000000, 'tech invested total: ' + bizInvestedOf('tech'));
    assert(bizInvestedOf('media') === 3500000, 'media invested total');
    assert(bizInvestedOf('detective') === 4000000, 'detective invested total');

    // 사업 화면에 현재 단계·배당·회수 기간 반영
    openBusinessScreen();
    assert(stage().indexOf('Lv.3/3') >= 0, 'tech Lv.3/3 shown');
    assert(stage().indexOf('일일 배당') >= 0, 'daily income shown on card');
    assert(stage().indexOf('510000') >= 0 || stage().indexOf('510,000') >= 0, 'tech stage3 income value on card');
    assert(stage().indexOf('회수 약') >= 0, 'payback days shown on card');
    assert(stage().indexOf('회수 약 46일') >= 0 || stage().indexOf('46일') >= 0, 'tech cumulative payback 46d on card: ' + stage().slice(0, 120));
    """)


# ---------------------------------------------------------------- 3. 하루마감 배당 정산
def t3_daily():
    c = new_ctx()
    c.eval(r"""
    window.onload();
    // 배당 없음 → 기존과 동일
    state = defaultState();
    state.money = 100000;
    var d0 = state.day;
    restDay();
    assert(state.day === d0 + 1, 'day advanced without business');
    assert(state.money === 100000 - 35000, 'living cost only: ' + state.money);
    assert(logs().indexOf('사업 배당') < 0, 'no biz log without business');

    // 테크 1단계: 6.5만 배당 → 3.5만 생활비
    state = defaultState();
    state.bizTechLevel = 1;
    state.money = 100000;
    restDay();
    assert(state.money === 100000 + 65000 - 35000, 'income then living cost: ' + state.money);
    assert(state.day === 2, 'day 2');
    assert(logs().indexOf('사업 배당 입금') >= 0, 'biz income log');
    assert(stage().indexOf('사업 배당') >= 0 && stage().indexOf('입금') >= 0, 'rest card shows income: ' + stage().slice(0, 200));
    assert(state.stamina === state.maxStamina, 'rest refilled stamina');

    // 배당으로 생활비 충당 (잔고 0원 · 테크 최종 단계 51만)
    state = defaultState();
    state.bizTechLevel = 3;
    state.money = 0;
    state.debtDays = 0;
    restDay();
    assert(state.day === 2, 'day advanced thanks to dividend');
    assert(state.money === 510000 - 35000, 'dividend covered living cost: ' + state.money);
    assert(state.debtDays === 0, 'no debt');

    // 배당이 없고 잔고도 없으면 기존처럼 생활비 부족 화면
    state = defaultState();
    state.money = 0;
    restDay();
    assert(state.day === 1, 'stays on same day when short');
    assert(stage().indexOf('생활비 부족') >= 0, 'shortage screen');

    // 생활비 부족 화면의 부족액은 배당을 반영한다
    state.bizTechLevel = 0;
    state.money = 10000;
    showLivingCostShortage(35000);
    assert(stage().indexOf('25000') >= 0, 'lack excludes dividend: ' + stage().slice(0, 400));
    state.bizTechLevel = 1;
    showLivingCostShortage(35000);
    assert(stage().indexOf('생활비 부족') >= 0, 'shortage screen with small dividend');
    """)
    # 테크 최종 단계 배당(51만)이면 생활비(3.5만)를 넘기므로 nextDay 자체가 막히지 않는다
    c.eval(r"""
    state = defaultState();
    state.bizTechLevel = 3;
    state.money = 0;
    restDay();
    assert(state.money === 475000, 'dividend-first path ok');
    """)


# ---------------------------------------------------------------- 4. 테크 엔딩
def t4_tech_ending():
    c = new_ctx()
    c.eval(r"""
    window.onload();
    state = defaultState();
    state.bizTechLevel = 3;
    state.money = 4000000;
    state.upgrades.camera = 4;
    state.hasAiGlasses = true;                      // 2026-12-10: 채증 Lv.4 + AI 안경 둘 다 필요
    ['smoker','disabled_park','disabled_block','forged_tag','reckless','school_zone','fire_hydrant','trash_dump','banner','origin_fake','valley_occupy','wastewater','pm_scooter','corridor_fire'].forEach(function(id){ state.villains[id] = 1; });
    assert(Object.keys(state.villains).length === 14, '14 villains');
    var chk = bizEndingCheck('tech');
    assert(chk.ok === true, 'tech ending ready (camera Lv.4 + AI glasses)');
    assert(chk.reqs.length === 5, 'tech has 5 requirements');
    assert(chk.reqs.some(function(r){ return r.label.indexOf('채증 장비 Lv.4') >= 0; }), 'camera Lv.4 requirement listed');
    assert(chk.reqs.some(function(r){ return r.label === '👓 AI 스마트 안경 보유'; }), 'AI glasses requirement listed');
    openBusinessScreen();
    assert(stage().indexOf('AI 안경 보유') >= 0, 'business screen shows the equipment lock note');

    openBusinessScreen();
    assert(stage().indexOf('사업 엔딩 도전!') >= 0, 'ready button shown: ' + stage().slice(0, 200));

    achieveBusinessEnding('tech');
    assert(state.gameEnded === true, 'game ended');
    assert(state.endingType === 'biz_tech_unicorn', 'tech ending type');
    assert(state.endingVal === 4000000, 'final asset recorded');
    var s = stage();
    assert(s.indexOf('BIZ ENDING 1') >= 0, 'tech ending badge');
    assert(s.indexOf('유니콘') >= 0, 'tech ending title');
    assert(s.length > 400, 'tech ending rendered');

    // 조건 미달: 장비 없음 (카메라 Lv.3 + 안경 없음)
    state = defaultState();
    state.bizTechLevel = 3;
    state.money = 4000000;
    state.upgrades.camera = 3;
    state.hasAiGlasses = false;
    ['smoker','disabled_park','disabled_block','forged_tag','reckless','school_zone','fire_hydrant','trash_dump','banner','origin_fake','valley_occupy','wastewater','pm_scooter','corridor_fire'].forEach(function(id){ state.villains[id] = 1; });
    assert(bizEndingCheck('tech').ok === false, 'blocked without gear');
    openBusinessScreen();
    assert(stage().indexOf('조건 미달') >= 0, 'blocked button label');
    achieveBusinessEnding('tech');
    assert(state.gameEnded === false && state.endingType === null, 'no ending when blocked');

    // AI 안경만으로는 부족 — 채증 장비 Lv.3 이면 여전히 미달
    state.hasAiGlasses = true;
    state.aiGlassesWorn = true;
    assert(bizEndingCheck('tech').ok === false, 'glasses alone do not open the tech ending (needs camera Lv.4)');
    state.upgrades.camera = 4;
    assert(bizEndingCheck('tech').ok === true, 'camera Lv.4 + AI glasses open the tech ending');

    // 자산 조건 미달 (테크는 4,000,000원 이상)
    state.money = 3999999;
    assert(bizEndingCheck('tech').ok === false, 'asset just below threshold');

    // 빌런 도감 13종 → 미달 (테크는 14종 이상)
    state.money = 4000000;
    delete state.villains['corridor_fire'];
    assert(Object.keys(state.villains).length === 13, '13 villains');
    assert(bizEndingCheck('tech').ok === false, 'blocked at 13 villains');
    state.villains['corridor_fire'] = 1;

    // 사업 단계 미달
    state.money = 4000000;
    state.bizTechLevel = 2;
    assert(bizEndingCheck('tech').ok === false, 'stage below max');
    """)


# ---------------------------------------------------------------- 5. 미디어 엔딩
def t5_media_ending():
    c = new_ctx()
    c.eval(r"""
    window.onload();
    state = defaultState();
    state.bizMediaLevel = 2;
    state.fame = 5000;
    state.money = 5000000;
    state.broadcastDone = { youtube: 1, lecture: 1, tv: 1 };
    // 도감 조건은 삭제됨 — 도감이 0종이어도 방송 3종·명성·자산·단계만 차면 열린다
    assert(Object.keys(state.villains).length === 0, '0 villains');
    assert(hasAllBroadcasts() === true, 'all broadcasts done');
    var mchk = bizEndingCheck('media');
    assert(mchk.ok === true, 'media ending ready without dex condition');
    assert(mchk.reqs.length === 4, 'media has 4 requirements (dex removed): ' + mchk.reqs.length);
    assert(mchk.reqs.every(function(r){ return r.label.indexOf('도감') < 0; }), 'media reqs have no dex label');

    achieveBusinessEnding('media');
    assert(state.gameEnded === true && state.endingType === 'biz_media_empire', 'media ending fired');
    var s = stage();
    assert(s.indexOf('BIZ ENDING 2') >= 0, 'media ending badge');
    assert(s.indexOf('1,000만') >= 0, 'media ending title');

    // 방송 3종 미완 → 미달
    state = defaultState();
    state.bizMediaLevel = 2;
    state.fame = 5000;
    state.money = 5000000;
    state.broadcastDone = { youtube: 1, lecture: 1, tv: 0 };
    assert(bizEndingCheck('media').ok === false, 'blocked without all broadcasts');

    // 명성 미달
    state.broadcastDone = { youtube: 1, lecture: 1, tv: 1 };
    state.fame = 4999;
    assert(bizEndingCheck('media').ok === false, 'blocked on fame');

    // 자산 미달 (미디어는 5,000,000원 이상)
    state.fame = 5000;
    state.money = 4999999;
    assert(bizEndingCheck('media').ok === false, 'blocked on asset');

    // 자산 5,000,000원은 통과 · 도감이 비어 있어도 통과 (도감 조건 삭제 확인)
    state.money = 5000000;
    assert(bizEndingCheck('media').ok === true, 'asset exactly 5000000 passes');
    """)


# ---------------------------------------------------------------- 6. 탐정 엔딩
def t6_detective_ending():
    c = new_ctx()
    c.eval(r"""
    window.onload();
    state = defaultState();
    state.bizDetectiveLevel = 2;
    state.level = 10;
    state.money = 3000000;
    ['smoker','disabled_park','disabled_block','forged_tag','reckless','school_zone','fire_hydrant','trash_dump','banner','origin_fake','valley_occupy','wastewater','pm_scooter','corridor_fire','food_hygiene','ticket_scalping'].forEach(function(id){ state.villains[id] = 1; });
    assert(Object.keys(state.villains).length === 16, '16 villains');
    assert(bizEndingCheck('detective').ok === true, 'detective ending ready');

    achieveBusinessEnding('detective');
    assert(state.gameEnded === true && state.endingType === 'biz_detective_firm', 'detective ending fired');
    var s = stage();
    assert(s.indexOf('BIZ ENDING 3') >= 0, 'detective ending badge');
    assert(s.indexOf('탐정') >= 0, 'detective ending title');

    // 도감 15종 → 미달 (탐정은 16종 이상, 2026-12-10 상향)
    state = defaultState();
    state.bizDetectiveLevel = 2;
    state.level = 10;
    state.money = 3000000;
    ['smoker','disabled_park','disabled_block','forged_tag','reckless','school_zone','fire_hydrant','trash_dump','banner','origin_fake','valley_occupy','wastewater','pm_scooter','corridor_fire','food_hygiene'].forEach(function(id){ state.villains[id] = 1; });
    assert(Object.keys(state.villains).length === 15, '15 villains');
    assert(bizEndingCheck('detective').ok === false, 'blocked at 15 villains');
    var dchk = bizEndingCheck('detective');
    var dexReq = dchk.reqs.filter(function(r){ return r.label.indexOf('도감') >= 0; })[0];
    assert(dexReq && dexReq.label === '빌런 도감 16종 이상' && dexReq.met === false, 'dex label 16: ' + (dexReq && dexReq.label));

    // 레벨 미달 (도감은 16종으로 채워 둔다)
    state.villains['ticket_scalping'] = 1;
    assert(Object.keys(state.villains).length === 16, '16 villains');
    state.level = 9;
    assert(bizEndingCheck('detective').ok === false, 'blocked on level');

    // 자산 미달
    state.level = 10;
    state.money = 2999999;
    assert(bizEndingCheck('detective').ok === false, 'blocked on asset');
    """)


# ---------------------------------------------------------------- 7. 저장·복원
def t7_save_restore():
    c = new_ctx()
    c.eval(r"""
    window.onload();
    state = defaultState();
    state.money = 100000000;
    state.fame = 6000;
    state.level = 12;
    buyBusinessStage('tech');
    buyBusinessStage('tech');
    buyBusinessStage('tech');
    buyBusinessStage('media');
    buyBusinessStage('detective');
    assert(state.bizTechLevel === 3 && state.bizMediaLevel === 1 && state.bizDetectiveLevel === 1, 'levels before save');
    saveGame(true);
    var payload = JSON.parse(localStorage.getItem('proReporterSave.v1'));
    assert(payload.state.bizTechLevel === 3, 'tech saved');
    assert(payload.state.bizMediaLevel === 1, 'media saved');
    assert(payload.state.bizDetectiveLevel === 1, 'detective saved');
    """)
    seed = c.eval("localStorage.getItem(%s)" % json.dumps(KEY))
    assert isinstance(seed, str) and seed

    c2 = new_ctx(seed)
    c2.eval(r"""
    window.onload();
    assert(state.bizTechLevel === 3, 'tech restored');
    assert(state.bizMediaLevel === 1, 'media restored');
    assert(state.bizDetectiveLevel === 1, 'detective restored');
    assert(getBusinessDailyIncome() === 510000 + 90000 + 100000, 'income restored');
    assert(bizOwnedCount() === 3, '3 ventures restored');
    resumeSavedGame();
    openBusinessScreen();
    assert(stage().indexOf('Lv.3/3') >= 0, 'screen after restore');
    restDay();
    assert(logs().indexOf('사업 배당 입금') >= 0, 'dividend after restore');
    """)


# ---------------------------------------------------------------- 8. 옛 저장본 호환·값 보정
def t8_old_save():
    c = new_ctx()
    c.eval(r"""
    window.onload();
    var old = { version: 1, savedAt: 1, state: { day: 5, level: 3, money: 50000 } };
    var rec = parseSave(JSON.stringify(old));
    assert(rec !== null, 'old save parses');
    assert(rec.state.bizTechLevel === 0 && rec.state.bizMediaLevel === 0 && rec.state.bizDetectiveLevel === 0, 'old save -> 0');

    var odd = { version: 1, savedAt: 1, state: { day: 5, level: 3, money: 50000, bizTechLevel: 99, bizMediaLevel: -4, bizDetectiveLevel: 'x' } };
    var rec2 = parseSave(JSON.stringify(odd));
    assert(rec2.state.bizTechLevel === 3, 'clamp max 3');
    assert(rec2.state.bizMediaLevel === 0, 'clamp negative to 0');
    assert(rec2.state.bizDetectiveLevel === 0, 'non number -> 0');

    var frac = { version: 1, savedAt: 1, state: { day: 5, level: 3, money: 50000, bizTechLevel: 2.7 } };
    assert(parseSave(JSON.stringify(frac)).state.bizTechLevel === 2, 'floor fraction');
    """)


# ---------------------------------------------------------------- 9. 엔딩 13종 렌더
def t9_all_endings():
    c = new_ctx()
    c.eval(r"""
    window.onload();
    var keys = ['true_president_legend','true_president','hero_corp','star_mc','normal_runnerup','age80',
                'bad_illegal','bad_impeach_coup','bad_impeach','bad_bankrupt',
                'biz_tech_unicorn','biz_media_empire','biz_detective_firm'];
    assert(keys.length === 13, '13 endings');
    for (var k = 0; k < keys.length; k++) {
      state = defaultState();
      try { triggerEnding(keys[k], 55); } catch (e) { throw new Error('ending ' + keys[k] + ': ' + e); }
      assert(stage().length > 400, 'ending ' + keys[k] + ' rendered');
      assert(state.endingType === keys[k], 'ending type ' + keys[k]);
      var svg = getEndingSvg(keys[k]);
      assert(svg.indexOf('<svg') >= 0, 'ending svg ' + keys[k]);
    }
    assert(getEndingSvg('biz_tech_unicorn') !== getEndingSvg('hero_corp'), 'tech svg distinct');
    assert(getEndingSvg('biz_media_empire') !== getEndingSvg('biz_detective_firm'), 'media/detective svg distinct');
    """)


# ---------------------------------------------------------------- 10. '놀고먹기' 차단 (배당만으로는 못 버틴다)
def t10_no_freeload():
    c = new_ctx()
    c.eval(r"""
    window.onload();

    // 1) 사업 없이 하루마감만 반복 → 생활비가 모자라 '생활비 부족' 화면에 막힌다
    state = defaultState();
    state.money = 50000;
    restDay();
    assert(state.money === 15000, 'living cost only 1: ' + state.money);
    restDay();
    assert(state.day === 2 && stage().indexOf('생활비 부족') >= 0, 'blocked at shortage screen');
    // '그래도 하루 마감'을 누르면 연체가 쌓여 3일째 파산한다
    completeDayEnd(getDailyLivingCost());
    assert(state.money === -20000 && state.debtDays === 1, 'debt dot 1: ' + state.money);
    completeDayEnd(getDailyLivingCost());
    completeDayEnd(getDailyLivingCost());
    assert(state.gameEnded === true && state.endingType === 'bad_bankrupt', 'idle only -> bankrupt');

    // 2) 테크 1단계(일 6.5만)만 투자하고 하루마감만 반복 → 생활비가 오르면 적자로 돌아선다
    //    생활비 = 35,000 + (레벨-1)*5,000 → 레벨 7에서 본전(6.5만), 레벨 8부터 하루 -5,000원
    assert(BUSINESS_DEFS.tech.stages[0].income === 65000, 'Lv1 dividend 65000');
    assert(getDailyLivingCost() === 35000, 'base living cost 35000');
    state = defaultState();
    state.level = 7;
    assert(getDailyLivingCost() === 65000, 'break-even at level 7: ' + getDailyLivingCost());
    state.level = 8;
    assert(getDailyLivingCost() === 70000, 'level 8 living cost 70000');
    state = defaultState();
    state.bizTechLevel = 1;
    state.level = 8;
    state.money = 30000;
    restDay();
    assert(state.money === 25000, 'Lv1 alone loses 5000/day at level 6: ' + state.money);
    completeDayEnd(getDailyLivingCost(), getBusinessDailyIncome());
    assert(state.money === 20000, 'Lv1 idle keeps shrinking: ' + state.money);
    for (var idle = 0; idle < 5; idle++) { completeDayEnd(getDailyLivingCost(), getBusinessDailyIncome()); }
    assert(state.money === -5000 && state.debtDays === 1, 'Lv1 idle goes into debt: ' + state.money);

    //    미디어·탐정 1단계는 생활비와 본전이 되는 레벨이 더 높다 (9만 → 레벨 12 · 10만 → 레벨 14)
    assert(BUSINESS_DEFS.media.stages[0].income === 90000, 'media Lv1 90000');
    assert(BUSINESS_DEFS.detective.stages[0].income === 100000, 'detective Lv1 100000');

    // 3) 투자 회수 기간이 길다 (놀고먹기 방지) — 1단계 33~40일 · 누적 41~46일
    assert(Math.ceil(2500000 / 65000) === 39, 'tech Lv1 payback 39d');
    assert(Math.ceil(6500000 / 200000) === 33, 'tech Lv2 stage payback 33d');
    assert(Math.ceil(14000000 / 510000) === 28, 'tech Lv3 stage payback 28d');
    assert(Math.ceil(23000000 / 510000) === 46, 'tech cumulative payback 46d');
    assert(Math.ceil(3500000 / 90000) === 39, 'media Lv1 payback 39d');
    assert(Math.ceil(17500000 / 330000) === 54, 'media cumulative payback 54d');
    assert(Math.ceil(4000000 / 100000) === 40, 'detective Lv1 payback 40d');
    assert(Math.ceil(15000000 / 350000) === 43, 'detective cumulative payback 43d');

    // 4) 세 사업을 모두 풀업해도 하루 최대 1,190,000원 · 누적 투자 51,500,000원
    state = defaultState();
    state.bizTechLevel = 3;
    state.bizMediaLevel = 2;
    state.bizDetectiveLevel = 2;
    assert(getBusinessDailyIncome() === 1190000, 'all max daily 1190000');
    assert(bizInvestedOf('media') === 17500000, 'media cumulative invest 17500000: ' + bizInvestedOf('media'));
    var totalInvest = bizInvestedOf('tech') + bizInvestedOf('media') + bizInvestedOf('detective');
    assert(totalInvest === 55500000, 'all max invested 55500000: ' + totalInvest);
    assert(Math.ceil(totalInvest / getBusinessDailyIncome()) === 47, 'all max payback 47d');

    // 5) 초반에는 1단계조차 열기 어렵다 — 시작 자금 3만 원으로는 어떤 사업도 못 산다
    state = defaultState();
    ['tech', 'media', 'detective'].forEach(function (k) { buyBusinessStage(k); });
    assert(state.bizTechLevel === 0 && state.bizMediaLevel === 0 && state.bizDetectiveLevel === 0, 'cannot buy at start');
    assert(BUSINESS_DEFS.tech.stages[0].cost === 2500000, 'tech Lv1 2500000');
    assert(BUSINESS_DEFS.tech.stages[1].cost === 6500000 && BUSINESS_DEFS.tech.stages[2].cost === 14000000, 'tech Lv2/Lv3 costs');
    assert(BUSINESS_DEFS.media.stages[0].cost === 3500000 && BUSINESS_DEFS.media.stages[1].cost === 14000000, 'media costs');
    assert(BUSINESS_DEFS.detective.stages[0].cost === 4000000 && BUSINESS_DEFS.detective.stages[1].cost === 11000000, 'detective costs');
    """)


check('1. 초기 상태·사업 화면', t1_initial)
check('2. 단계별 사업 투자', t2_invest)
check('3. 하루마감 사업 배당 정산', t3_daily)
check('4. 테크 유니콘 엔딩', t4_tech_ending)
check('5. 미디어 제국 엔딩', t5_media_ending)
check('6. 탐정·법률 컨설팅 엔딩', t6_detective_ending)
check('7. 사업 단계 저장·복원', t7_save_restore)
check('8. 옛 저장본 호환·값 보정', t8_old_save)
check('9. 엔딩 13종 렌더', t9_all_endings)
check('10. 놀고먹기 차단·투자 회수', t10_no_freeload)

print('RESULT:', 'FAIL' if fail else 'OK')
sys.exit(1 if fail else 0)
