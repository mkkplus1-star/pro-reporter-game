#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《프로신고러 키우기》 자동 저장·이어하기 테스트 (웹 빌드 / 토스 중립 빌드 공통).

- 기존 tests/logic_test.py 와 같은 방식(DOM 스텁 + QuickJS)으로 게임 스크립트를 그대로 돌린다.
- 저장 → 새 컨텍스트에서 로드 → 값 동일 / 자동 저장 배선 / 이어하기·새로 시작·기록 삭제
- 손상된 JSON·버전 불일치·필드 형식 오류 → 예외 없이 새 게임
- 저장소 쓰기 실패(사생활 보호 모드) → 게임은 계속 진행
- 토스 SDK Storage(window.__AIT_STORAGE__) 우선 사용
- 선출 유세·임기 문항·아침 퀴즈의 중간 지점 저장/복원 (같은 단계·같은 문항·같은 선택지 순서)
- 새 필드가 없는 구버전(v1) 저장본 → 정상 시작, 덮어쓰지 않음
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
    assert(document.getElementById('btn-villain-count').textContent === '2 / 18', 'HUD villain count');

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


# ---------------------------------------------------------------- 8. 유세 도중 저장 → 같은 단계·같은 점수
def t8_mp_campaign_midway():
    c = new_ctx()
    c.eval(r"""
    window.onload();
    state.level = 12; state.fame = 6000; state.stamina = 100; state.maxStamina = 100;
    state.money = 5000000;   // 2026-12-13: 출마 기탁금 2,000,000원
    state.mpTerms = 0; state.mpLastTermFailed = false; state.ageOffset = 4;   // 만 36세 (4년 주기)
    startMpElection();
    assert(!!state.election && state.election.kind === 'mpCampaign', 'flow stored in state');
    assert(state.election.step === 0, 'starts at stage 1');
    assert(state.election.term === 1 && state.election.seed > 0, 'term/seed stored');
    var first = stage();
    window.answerMpCampaign(4.2, '');
    var second = stage();
    assert(second !== first, 'screen advanced to stage 2');
    assert(state.election.step === 1, 'stage progress written to state');
    window.__keepStage = second;
    window.__keepVote = state.election.vote;
    window.__keepScore = stage().length;
    __runTimers();
    """)
    kept_stage = c.eval('window.__keepStage')
    kept_vote = c.eval('window.__keepVote')
    save = c.eval("localStorage.getItem('proReporterSave.v1')")
    payload = json.loads(save)['state']
    assert payload['election']['kind'] == 'mpCampaign', payload['election']
    assert payload['election']['step'] == 1 and payload['election']['term'] == 1
    assert abs(payload['election']['vote'] - kept_vote) < 1e-9, (payload['election'], kept_vote)

    c2 = new_ctx(save)
    c2.eval('var __keepStage = ' + json.dumps(kept_stage) + '; var __keepVote = ' + json.dumps(kept_vote) + ';')
    c2.eval(r"""
    window.onload();
    var modal = document.getElementById('save-modal').innerHTML;
    assert(modal.indexOf('유세 2/4단계 진행 중') >= 0, 'resume modal shows exact stage: ' + modal.slice(0, 240));
    resumeSavedGame();
    assert(!!state.election && state.election.step === 1, 'flow restored at stage 2');
    assert(state.election.vote === __keepVote, 'same accumulated score/share');
    assert(stage() === __keepStage, 'same question + same option order restored');
    window.answerMpCampaign(3.0, '');
    assert(state.election.step === 2, 'continues to stage 3 after resume');
    assert(stage().indexOf('3단계') >= 0, 'stage 3 screen');
    """)


check('유세 도중 저장 → 같은 단계·같은 점수', t8_mp_campaign_midway)


# ---------------------------------------------------------------- 9. 임기 문항 도중 저장 → 같은 문항부터
def t9_mp_term_midway():
    c = new_ctx()
    c.eval(r"""
    window.onload();
    state.mpTerms = 1; state.mpLastTermFailed = false; state.ageOffset = 0;
    startMpTerm(1, 52.3);
    assert(state.election.kind === 'mpTerm', 'term flow stored');
    window.answerMp(true);
    window.answerMp(true);
    assert(state.election.step === 2 && state.election.score === 2, 'step/score written');
    window.__keepStage = stage();
    window.__keepMoney = state.money;
    __runTimers();
    """)
    kept_stage = c.eval('window.__keepStage')
    kept_money = c.eval('window.__keepMoney')
    save = c.eval("localStorage.getItem('proReporterSave.v1')")
    payload = json.loads(save)['state']
    assert payload['election']['kind'] == 'mpTerm' and payload['election']['step'] == 2
    assert payload['election']['score'] == 2 and payload['election']['term'] == 1

    c2 = new_ctx(save)
    c2.eval('var __keepStage = ' + json.dumps(kept_stage) + ';')
    c2.eval(r"""
    window.onload();
    assert(document.getElementById('save-modal').innerHTML.indexOf('임기 3/4년 차 진행 중') >= 0, 'modal shows term stage');
    resumeSavedGame();
    assert(state.election.kind === 'mpTerm' && state.election.step === 2, 'term restored at question 3');
    assert(state.election.score === 2, 'score restored');
    assert(stage() === __keepStage, 'same question restored');
    window.answerMp(true);
    window.answerMp(true);
    assert(state.election === null, 'flow cleared when term finished');
    assert(state.mpLastTermFailed === false, 'term settlement branch ran');
    assert(state.money > 1000000, 'settlement paid after resume');
    """)


check('임기 문항 도중 저장 → 같은 문항부터', t9_mp_term_midway)


# ---------------------------------------------------------------- 10. 휴식은 질문 없이 진행
def t10_rest_without_quiz():
    c = new_ctx()
    c.eval(r"""
    window.onload();
    state.money = 500000; state.day = 3; state.stamina = 4;
    nextDay();
    assert(!state.quiz, 'no pending quiz after rest');
    assert(state.day === 4, 'day advanced: ' + state.day);
    assert(state.stamina === state.maxStamina, 'stamina refilled by rest');
    assert(stage().indexOf('휴식 완료') >= 0, 'rest screen shown');
    assert(stage().indexOf('퀴즈') < 0, 'rest screen has no quiz');
    __runTimers();
    """)
    save = c.eval("localStorage.getItem('proReporterSave.v1')")
    payload = json.loads(save)['state']
    assert 'quiz' not in payload, payload.get('quiz')
    assert payload['day'] == 4, payload['day']

    c2 = new_ctx(save)
    c2.eval(r"""
    window.onload();
    modal = document.getElementById('save-modal').innerHTML;
    assert(modal.indexOf('이어서') >= 0, 'resume offered');
    assert(modal.indexOf('아침 퀴즈') < 0, 'no quiz wording in resume modal');
    resumeSavedGame();
    assert(stage().indexOf('저장된 기록에서 이어서') >= 0, 'resumed to idle screen');
    """)


check('휴식(하루마감)은 질문 없이 진행·저장', t10_rest_without_quiz)


# ---------------------------------------------------------------- 11. 구버전(v1, 새 필드 없음) 저장본
def t11_legacy_v1():
    seed = json.dumps({'version': 1, 'savedAt': 1765000000000, 'state': FULL_STATE}, ensure_ascii=False)
    c = new_ctx(seed)
    c.eval('var __seed = ' + json.dumps(seed) + ';')
    c.eval(r"""
    window.onload();
    assert(state.election === null && !state.quiz, 'missing flow fields default to null');
    assert(document.getElementById('save-modal').innerHTML.indexOf('이어서 하시겠어요') >= 0, 'legacy save offers resume');
    assert(localStorage.getItem('proReporterSave.v1') === __seed, 'legacy save untouched before resume');
    resumeSavedGame();
    assert(stage().indexOf('저장된 기록에서 이어서') >= 0, 'legacy save resumes to idle screen');
    assert(localStorage.getItem('proReporterSave.v1') === __seed, 'legacy save not rewritten by resume');
    renderIdleScreen();
    startPatrol();
    assert(stage().length > 0, 'game playable on legacy save');
    """)


check('구버전(v1) 저장본 → 정상 시작·덮어쓰지 않음', t11_legacy_v1)


# ---------------------------------------------------------------- 12. 흐름 값이 이상하면 무시하고 시작
def t12_bad_flow():
    cases = [
        ('모르는 종류', {'kind': 'coup', 'step': 0, 'seed': 5, 'vote': 40}),
        ('단계 범위 밖', {'kind': 'mpCampaign', 'term': 1, 'step': 9, 'seed': 5, 'vote': 40}),
        ('시드 없음', {'kind': 'mpTerm', 'term': 1, 'step': 1, 'vote': 40}),
        ('득표율 이상', {'kind': 'mpCampaign', 'term': 1, 'step': 1, 'seed': 5, 'vote': 'x'}),
        ('문항 인덱스 범위 밖', None),
    ]
    for label, flow in cases:
        st = dict(FULL_STATE)
        st['election'] = flow
        if flow is None:
            st['quiz'] = {'idx': 999}
        seed = json.dumps({'version': 1, 'state': st}, ensure_ascii=False)
        c = new_ctx(seed)
        c.eval(r"""
        window.onload();
        assert(state.election === null, 'bad election flow dropped');
        assert(!state.quiz, 'legacy quiz field dropped');
        resumeSavedGame();
        assert(stage().indexOf('저장된 기록에서 이어서') >= 0, 'falls back to idle screen');
        """)
        print('   -', label, 'ok')


check('이상한 흐름 값 → 무시하고 정상 시작', t12_bad_flow)


# ---------------------------------------------------------------- 13. 안전국장 선출·5년 임기 중간 저장
def t13_presidential_flows():
    c = new_ctx()
    c.eval(r"""
    window.onload();
    state.level = 15; state.fame = 50000; state.ageOffset = 8; state.stamina = 100; state.maxStamina = 100;
    state.money = 5000000;   // 2026-12-13: 도전 기탁금 3,000,000원
    startPresidentialElection();
    assert(state.election.kind === 'presCampaign', 'director campaign flow stored');
    window.answerPresCampaign(3.2, false);
    window.answerPresCampaign(3.4, false);
    assert(state.election.step === 2, 'campaign stage 3');
    window.__keepStage = stage();
    __runTimers();
    """)
    kept = c.eval('window.__keepStage')
    save = c.eval("localStorage.getItem('proReporterSave.v1')")
    payload = json.loads(save)['state']
    assert payload['election']['kind'] == 'presCampaign' and payload['election']['step'] == 2

    c2 = new_ctx(save)
    c2.eval('var __keepStage = ' + json.dumps(kept) + ';')
    c2.eval(r"""
    window.onload();
    assert(document.getElementById('save-modal').innerHTML.indexOf('선출 유세 3/4단계 진행 중') >= 0, 'modal shows director campaign stage');
    resumeSavedGame();
    assert(stage() === __keepStage, 'same director campaign question restored');
    window.answerPresCampaign(3.5, false);
    window.answerPresCampaign(3.5, false);
    assert(state.election && state.election.kind === 'presTerm', '5-year term flow started: ' + JSON.stringify(state.election));
    window.answerPres(8, false);
    assert(state.election.step === 1 && state.election.approval > 40, 'year progress written');
    window.__keepTerm = stage();
    __runTimers();
    """)
    kept2 = c2.eval('window.__keepTerm')
    save2 = c2.eval("localStorage.getItem('proReporterSave.v1')")
    assert json.loads(save2)['state']['election']['kind'] == 'presTerm'

    c3 = new_ctx(save2)
    c3.eval('var __keepTerm = ' + json.dumps(kept2) + ';')
    c3.eval(r"""
    window.onload();
    assert(document.getElementById('save-modal').innerHTML.indexOf('임기 2/5년 차 진행 중') >= 0, 'modal shows year stage');
    resumeSavedGame();
    assert(state.election.kind === 'presTerm' && state.election.step === 1, 'term restored at year 2');
    assert(stage() === __keepTerm, 'same year question restored');
    window.answerPres(7, false);
    window.answerPres(7, false);
    window.answerPres(7, false);
    window.answerPres(7, false);
    assert(state.election === null, 'flow cleared when term finished');
    assert(state.gameEnded === true, 'ending reached after resume');
    """)


check('안전국장 선출·5년 임기 중간 저장 → 같은 지점', t13_presidential_flows)


# ---------------------------------------------------------------- 14. 유세 중 하루마감 → 이어하기에서 유세 화면 복원
def t14_rest_during_campaign():
    c = new_ctx()
    c.eval(r"""
    window.onload();
    state.level = 12; state.fame = 6000; state.stamina = 100; state.money = 5000000;
    state.ageOffset = 4;             // 만 36세 (4년 주기)
    startMpElection();
    window.answerMpCampaign(4.2, '');
    assert(state.election.step === 1, 'campaign progress kept');
    window.__campStage = stage();
    nextDay();                       // 유세 중 하루마감 — 질문 없이 하루만 넘어간다
    assert(state.election.step === 1, 'campaign survives the rest');
    assert(!state.quiz && state.screen === 'election', 'campaign is the screen to restore');
    assert(stage().indexOf('휴식 완료') >= 0, 'rest screen on top right after rest');
    __runTimers();
    """)
    kept = c.eval('window.__campStage')
    save = c.eval("localStorage.getItem('proReporterSave.v1')")

    c2 = new_ctx(save)
    c2.eval('var __campStage = ' + json.dumps(kept) + ';')
    c2.eval(r"""
    window.onload();
    assert(document.getElementById('save-modal').innerHTML.indexOf('유세 2/4단계 진행 중') >= 0, 'modal shows campaign progress');
    resumeSavedGame();
    assert(state.election.step === 1 && stage() === __campStage, 'campaign stage restored exactly');
    """)


check('유세 중 하루마감 → 같은 유세 단계 복원', t14_rest_during_campaign)


# ---------------------------------------------------------------- 15. 직업 승급 기록·노화 햇수 저장/복원
def t15_rank_and_aging_save():
    c = new_ctx()
    c.eval(r"""
    window.onload();
    state.level = 8; state.fame = 99999; state.maxStamina = 200; state.stamina = 200;
    startBroadcast('youtube', 45, 85000, 45, 55);
    window.resolveBroadcast(true, 85000, 45, 55);
    state.ageOffset = 9;              // 만 41세
    applyAging();
    assert(state.maxStamina === 197, 'aged max before save: ' + state.maxStamina);
    saveGame(true);
    var payload = JSON.parse(localStorage.getItem('proReporterSave.v1'));
    assert(payload.state.broadcastDone.youtube === 1, 'appearance count saved');
    assert(payload.state.agedYears === 1, 'aged years saved');
    assert(payload.state.maxStamina === 197, 'aged max stamina saved');
    """)
    save = c.eval("localStorage.getItem('proReporterSave.v1')")

    c2 = new_ctx(save)
    c2.eval(r"""
    window.onload();
    assert(state.broadcastDone.youtube === 1, 'appearance count restored');
    assert(state.agedYears === 1, 'aged years restored');
    assert(state.maxStamina === 197, 'max stamina not aged twice: ' + state.maxStamina);
    resumeSavedGame();
    assert(getRankTitle().indexOf('유튜버') >= 0, 'rank restored from the appearance record: ' + getRankTitle());
    """)


check('직업 승급 기록·노화 햇수 저장/복원', t15_rank_and_aging_save)


# ---------------------------------------------------------------- 16. 새 필드가 없는 옛 저장본(직업·노화) 호환
def t16_legacy_rank_aging():
    # (a) 출연 이력만 있는 옛 저장본 → 그 채널 1회 성공으로 인정, 당선 기록은 그대로
    st = dict(FULL_STATE)
    st['usedBroadcastIdx'] = {'youtube': [1], 'lecture': [], 'tv': [2]}
    seed = json.dumps({'version': 1, 'savedAt': 1, 'state': st}, ensure_ascii=False)
    c = new_ctx(seed)
    c.eval(r"""
    window.onload();
    assert(state.broadcastDone.youtube === 1 && state.broadcastDone.tv === 1, 'legacy appearance history counted once');
    assert(state.broadcastDone.lecture === 0, 'channel without history stays 0');
    assert(state.agedYears === 0, 'agedYears defaults to 0 before 40');
    assert(state.maxStamina === 125, 'legacy max stamina untouched under 40: ' + state.maxStamina);
    assert(state.mpTerms === 2, 'elected terms preserved');
    resumeSavedGame();
    assert(getRankTitle().indexOf('재선') >= 0, 'elected title preserved on legacy save: ' + getRankTitle());
    assert(stage().length > 0, 'legacy save renders');
    """)

    # (b) 만 53세 옛 저장본 → 불러올 때 지난 노화를 따라잡고, 다시 저장/복원해도 중복 감소 없음
    old = dict(FULL_STATE)
    old['ageOffset'] = 16
    old['maxStamina'] = 130
    old['stamina'] = 55
    seed2 = json.dumps({'version': 1, 'savedAt': 2, 'state': old}, ensure_ascii=False)
    c2 = new_ctx(seed2)
    c2.eval(r"""
    window.onload();
    assert(getCurrentAge() === 53, 'legacy age 53: ' + getCurrentAge());
    assert(state.agedYears === 13, '13 aged years caught up: ' + state.agedYears);
    assert(state.maxStamina === 91, 'legacy stamina aged down once: ' + state.maxStamina);
    resumeSavedGame();
    saveGame(true);
    """)
    save = c2.eval("localStorage.getItem('proReporterSave.v1')")
    c3 = new_ctx(save)
    c3.eval(r"""
    window.onload();
    assert(state.maxStamina === 91 && state.agedYears === 13, 'no double aging after reload: ' + state.maxStamina);
    """)


check('옛 저장본 직업·노화 호환', t16_legacy_rank_aging)

print('RESULT:', 'FAIL' if fail else 'OK')
sys.exit(1 if fail else 0)
