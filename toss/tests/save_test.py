#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《프로신고러 키우기》 자동 저장·이어하기 테스트 (웹 빌드 / 토스 중립 빌드 공통).

- 기존 tests/logic_test.py 와 같은 방식(DOM 스텁 + QuickJS)으로 게임 스크립트를 그대로 돌린다.
- 저장 → 새 컨텍스트에서 로드 → 값 동일 / 자동 저장 배선 / 이어하기·새로 시작·기록 삭제
- 손상된 JSON·버전 불일치·필드 형식 오류 → 예외 없이 새 게임
- 저장소 쓰기 실패(사생활 보호 모드) → 게임은 계속 진행
- 토스 SDK Storage(window.__AIT_STORAGE__) 우선 사용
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
var navigator = { userAgent: 'Mozilla/5.0 (Linux; Android 13) Chrome/120 Mobile Safari/537.36' };
var location = { reload: function(){}, href: 'http://localhost/' };
var __writes = 0;
var __failWrites = false;
var localStorage = {
  _d: {},
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(this._d,k) ? this._d[k] : null; },
  setItem: function(k,v){ if(__failWrites) throw new Error('QuotaExceeded'); __writes++; this._d[k] = String(v); },
  removeItem: function(k){ delete this._d[k]; }
};
var __timers = [];
function setTimeout(fn, ms){ __timers.push(fn); return __timers.length; }
function __runTimers(){ var t = __timers; __timers = []; for (var i = 0; i < t.length; i++) { t[i](); } }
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

FULL_STATE = {
    'day': 12, 'ageOffset': 2, 'level': 6, 'exp': 40, 'maxExp': 320,
    'money': 1234567, 'fame': 980, 'stamina': 55, 'maxStamina': 125,
    'debtDays': 1, 'reportsSuccess': 14, 'mpTerms': 2, 'mpLastTermFailed': True,
    'gameEnded': False, 'endingType': None, 'endingVal': 0,
    'upgrades': {'camera': 3, 'stamina': 2},
    'villains': {'smoker': 3, 'wastewater': 1, 'unknown_id': 9},
    'claimedMilestones': [4],
    'usedQuizIdx': [1, 2],
    'usedHistIdx': [0, 5],
    'usedBroadcastIdx': {'youtube': [1], 'lecture': [], 'tv': [2]},
}


def new_ctx(seed=None, extra_stub=''):
    c = quickjs.Context()
    c.eval(STUB + extra_stub)
    if seed is not None:
        c.eval("localStorage.setItem(" + json.dumps(KEY) + ", " + json.dumps(seed) + ");")
    c.eval(game)
    return c


def drain(c, limit=20):
    for _ in range(limit):
        if not c.execute_pending_job():
            break


fail = 0
saved_json = None


def check(name, fn):
    global fail
    try:
        fn()
        print('PASS', name)
    except Exception as e:
        fail = 1
        print('FAIL', name, '->', e)


# ---------------------------------------------------------------- 1. 저장 배선
def t1_autosave():
    global saved_json
    c = new_ctx()
    c.eval(r"""
    window.onload();
    assert(state.day === 1 && state.money === 30000, 'fresh game starts');
    assert(document.getElementById('save-modal').innerHTML === '', 'no resume modal on first run');
    assert(localStorage.getItem('proReporterSave.v1') === null, 'nothing written before any change');

    // 실제 진행: 순찰 → 신고 수용 → 자동 저장(디바운스) → 하루 마감
    state.stamina = 100;
    startPatrol();
    succeedReport('smoker', '길빵', 50000, 40, 30, '폐기물관리법');
    state.mpTerms = 2;
    state.upgrades.camera = 3;
    state.claimedMilestones.push(4);
    __runTimers();
    assert(localStorage.getItem('proReporterSave.v1') !== null, 'auto save fired after actions');
    assert(document.getElementById('save-state').textContent.indexOf('자동 저장') >= 0, 'save badge updated');
    var payload = JSON.parse(localStorage.getItem('proReporterSave.v1'));
    assert(payload.version === 1, 'payload version');
    assert(payload.state.day === state.day && payload.state.money === state.money, 'payload matches state');
    assert(payload.state.upgrades.camera === 3, 'upgrade saved');

    // 상태가 그대로면 중복 저장하지 않는다(쓰기 횟수 유지)
    var w = __writes;
    saveGame();
    __runTimers();
    assert(__writes === w, 'no redundant write when unchanged');

    // 강제 저장은 항상 쓴다
    saveGame(true);
    assert(__writes === w + 1, 'force save writes');
    """)
    saved_json = json.loads(c.eval("localStorage.getItem('proReporterSave.v1')"))
    assert saved_json['state']['day'] == 1 and saved_json['state']['upgrades']['camera'] == 3


check('자동 저장 배선 / 중복 쓰기 방지', t1_autosave)


# ---------------------------------------------------------------- 2. 새로 로드 → 이어하기
def t2_reload_resume():
    seed = json.dumps({'version': 1, 'savedAt': 1765000000000, 'state': FULL_STATE}, ensure_ascii=False)
    c = new_ctx(seed)
    c.eval(r"""
    window.onload();
    var modal = document.getElementById('save-modal');
    assert(modal.innerHTML.indexOf('이어서 하시겠어요') >= 0, 'resume modal shown');
    assert(modal.innerHTML.indexOf('DAY') >= 0 && modal.innerHTML.indexOf('12') >= 0, 'modal summary day');
    assert(state.day === 12 && state.money === 1234567, 'saved state applied');
    assert(state.villains.unknown_id === undefined, 'unknown villain id dropped');
    assert(state.villains.smoker === 3 && state.villains.wastewater === 1, 'villain book restored');
    assert(state.stamina === 55 && state.maxStamina === 125, 'stamina restored');
    assert(state.mpTerms === 2 && state.mpLastTermFailed === true, 'term progress restored');

    resumeSavedGame();
    window.__restored = JSON.stringify(state);
    assert(document.getElementById('save-modal').innerHTML === '', 'modal closed after resume');
    assert(stage().indexOf('저장된 기록에서 이어서') >= 0, 'idle screen after resume');
    assert(logs().indexOf('이어서 하기') >= 0, 'resume log');
    assert(document.getElementById('hud-day').textContent === 'DAY 12', 'HUD day');
    assert(document.getElementById('hud-money').textContent.replace(/,/g,'') === '1234567원', 'HUD money');
    assert(document.getElementById('btn-villain-count').textContent === '2 / 12', 'HUD villain count');

    // 이어하기 직후에는 불필요한 재저장이 없다
    var w = __writes;
    __runTimers();
    assert(__writes === w, 'no write right after resume');

    // 이후 진행하면 다시 저장된다
    state.money += 1000;
    updateHUD();
    __runTimers();
    assert(__writes === w + 1, 'saves again after progress');
    assert(JSON.parse(localStorage.getItem('proReporterSave.v1')).state.money === 1235567, 'new value saved');
    """)
    # 저장된 값이 원본과 일치하는지 (정규화 후)
    got = json.loads(c.eval("window.__restored"))
    for k in ['day', 'level', 'money', 'fame', 'stamina', 'maxStamina', 'debtDays', 'reportsSuccess', 'mpTerms', 'ageOffset']:
        assert got[k] == FULL_STATE[k], (k, got[k], FULL_STATE[k])


check('새로 로드 → 이어하기(상태 복원)', t2_reload_resume)


# ---------------------------------------------------------------- 3. 손상/버전 불일치/형식 오류
def corrupt_case(label, raw):
    c = new_ctx(raw)
    c.eval("var __seed = " + json.dumps(raw) + ";")
    c.eval(r"""
    window.onload();
    assert(document.getElementById('save-modal').innerHTML === '', 'no resume modal for ' );
    assert(state.day === 1 && state.money === 30000 && state.level === 1, 'silent new game');
    assert(localStorage.getItem('proReporterSave.v1') === __seed, 'bad save left as is, not overwritten by boot');
    renderIdleScreen();
    assert(stage().length > 100, 'game playable');
    startPatrol();
    assert(stage().length > 0, 'patrol works');
    """)
    print('   -', label, 'ok')


check('손상된 JSON → 새 게임', lambda: corrupt_case('broken json', '{not json'))
check('버전 불일치 → 새 게임', lambda: corrupt_case(
    'version 99', json.dumps({'version': 99, 'state': FULL_STATE}, ensure_ascii=False)))
check('버전 없음 → 새 게임', lambda: corrupt_case(
    'no version', json.dumps({'state': FULL_STATE}, ensure_ascii=False)))
check('필드 형식 오류 → 새 게임', lambda: corrupt_case(
    'bad day type', json.dumps({'version': 1, 'state': {'day': 'x', 'level': 3, 'money': 10}}, ensure_ascii=False)))
check('state 없음 → 새 게임', lambda: corrupt_case(
    'no state', json.dumps({'version': 1}, ensure_ascii=False)))
check('JSON null → 새 게임', lambda: corrupt_case('null', 'null'))


# ---------------------------------------------------------------- 4. 새로 시작 / 기록 삭제
def t4_start_new():
    partial = dict(FULL_STATE)
    partial['gameEnded'] = True
    partial['endingType'] = 'star_mc'
    partial['endingVal'] = 0
    seed = json.dumps({'version': 1, 'savedAt': 1, 'state': partial}, ensure_ascii=False)
    c = new_ctx(seed)
    c.eval(r"""
    window.onload();
    assert(document.getElementById('save-modal').innerHTML.indexOf('엔딩 기록 보기') >= 0, 'ended save label');

    // '새로 시작' 경로
    startNewGame();
    assert(document.getElementById('save-modal').innerHTML === '', 'modal closed');
    assert(localStorage.getItem('proReporterSave.v1') === null, 'save cleared');
    assert(state.day === 1 && state.money === 30000 && state.level === 1, 'fresh state');
    assert(state.villains && Object.keys(state.villains).length === 0, 'villain book cleared');
    assert(state.mpTerms === 0 && state.gameEnded === false, 'progress cleared');
    assert(document.getElementById('hud-day').textContent === 'DAY 1', 'HUD reset');
    assert(logs().indexOf('시작') >= 0 && logs().indexOf('이어서') < 0, 'fresh start log only');
    assert(document.getElementById('btn-patrol').disabled === false, 'buttons enabled again');

    // 기록 삭제 확인 모달
    openResetConfirm();
    var m = document.getElementById('reset-modal');
    assert(m.innerHTML.indexOf('기록 삭제하고 새로 시작') >= 0, 'reset confirm modal');
    closeResetConfirm();
    assert(m.innerHTML === '' && m.classList.contains('hidden'), 'reset modal closed');

    // 진행 후 삭제 → 저장본도 사라진다
    startPatrol();
    state.money = 999999;
    updateHUD();
    __runTimers();
    assert(localStorage.getItem('proReporterSave.v1') !== null, 'saved before reset');
    openResetConfirm();
    startNewGame();
    assert(localStorage.getItem('proReporterSave.v1') === null, 'reset removes save');
    __runTimers();
    assert(localStorage.getItem('proReporterSave.v1') === null, 'fresh game not written immediately');
    """)
    # 엔딩 기록 이어보기
    c2 = new_ctx(seed)
    c2.eval(r"""
    window.onload();
    resumeSavedGame();
    assert(state.gameEnded === true, 'ended state restored');
    assert(stage().indexOf('STAR ENDING') >= 0, 'ending screen re-rendered');
    assert(stage().indexOf('새 게임 시작하기') >= 0, 'new game button present');
    startNewGame();
    assert(state.gameEnded === false && state.day === 1, 'new game after ending');
    """)


check('새로 시작 / 기록 삭제 / 엔딩 기록', t4_start_new)


# ---------------------------------------------------------------- 5. 저장 실패해도 게임은 계속
def t5_write_failure():
    c = new_ctx(extra_stub='')
    c.eval(r"""
    __failWrites = true;
    window.onload();
    state.stamina = 100;
    startPatrol();
    succeedReport('smoker', '길빵', 50000, 40, 30, '폐기물관리법');
    __runTimers();
    assert(stage().length > 0, 'game keeps running when storage throws');
    assert(document.getElementById('save-state').textContent.indexOf('저장할 수 없습니다') >= 0, 'failure notice');
    nextDay();
    assert(state.day >= 1, 'day flow works');
    """)


check('저장 실패(사생활 보호 모드) → 계속 진행', t5_write_failure)


# ---------------------------------------------------------------- 6. 토스 SDK Storage 경로
def t6_toss_storage():
    native_stub = r"""
    var __native = {};
    var __nativeCalls = 0;
    window.__AIT_STORAGE__ = {
      getItem: function(k){ __nativeCalls++; return Promise.resolve(Object.prototype.hasOwnProperty.call(__native,k) ? __native[k] : null); },
      setItem: function(k,v){ __nativeCalls++; __native[k] = String(v); return Promise.resolve(); },
      removeItem: function(k){ delete __native[k]; return Promise.resolve(); }
    };
    window.__APPS_IN_TOSS__ = true;
    """
    c = new_ctx(None, native_stub)
    c.eval("__native[" + json.dumps(KEY) + "] = " + json.dumps(
        json.dumps({'version': 1, 'savedAt': 2, 'state': FULL_STATE}, ensure_ascii=False)) + ";")
    c.eval("window.onload();")
    drain(c)
    c.eval(r"""
    assert(document.getElementById('save-modal').innerHTML.indexOf('이어서 하시겠어요') >= 0, 'resume modal from native storage');
    assert(state.day === 12, 'native save applied');
    resumeSavedGame();
    state.money = 777;
    updateHUD();
    __runTimers();
    assert(__nativeCalls > 1, 'native storage used');
    var raw = null;
    // 네이티브 저장본에도 새 값이 기록되는지(비동기 setItem 완료 후)
    assert(JSON.parse(localStorage.getItem('proReporterSave.v1')).state.money === 777, 'local mirror updated');
    """)
    drain(c)
    native_raw = c.eval("__native[" + json.dumps(KEY) + "]")
    assert json.loads(native_raw)['state']['money'] == 777, native_raw

    # 저장본이 없으면 네이티브 조회 후 새 게임
    c2 = new_ctx(None, native_stub)
    c2.eval("window.onload();")
    drain(c2)
    c2.eval("""
    assert(document.getElementById('save-modal').innerHTML === '', 'no modal when native empty');
    assert(state.day === 1, 'new game after empty native');
    """)


check('토스 SDK Storage 우선 사용 / 없으면 localStorage', t6_toss_storage)


# ---------------------------------------------------------------- 7. 손상 방어: 저장본의 비정상 수치 클램프
def t7_clamp():
    odd = dict(FULL_STATE)
    odd['stamina'] = 9999
    odd['level'] = 0
    odd['upgrades'] = {'camera': 99, 'stamina': -3}
    odd['villains'] = {'smoker': 'many', 'wastewater': 1.7}
    seed = json.dumps({'version': 1, 'state': odd}, ensure_ascii=False)
    c = new_ctx(seed)
    c.eval(r"""
    window.onload();
    assert(state.level === 1, 'level clamped to 1');
    assert(state.stamina === state.maxStamina, 'stamina clamped to max');
    assert(state.upgrades.camera === 4, 'camera upgrade capped');
    assert(state.upgrades.stamina === 1, 'stamina upgrade floored');
    assert(state.villains.smoker === undefined, 'non-numeric villain count dropped');
    assert(state.villains.wastewater === 1, 'fractional villain count floored');
    resumeSavedGame();
    assert(stage().length > 0, 'game renders after clamp');
    """)


check('비정상 수치 클램프', t7_clamp)

print('RESULT:', 'FAIL' if fail else 'OK')
sys.exit(1 if fail else 0)
