#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""원스토어 Web 상품 실행 페이지 검증 — 《프로신고러 키우기》.

    python3 onestore/check_build.py [URL] [PNG접두]

확인
 1) 원스토어 빌드 플래그 · one-bridge 로드 · 지면 ID(PLACEMENTS) 주입
 2) 지면 ID 반영 후 보상 바 3버튼 노출(지면 제한 markLimited 해제) · 배지 문구
 3) 외부 광고(애드센스·애드핏) 문자열/요청 0건 · 콘솔 에러 0건
 4) SSV 없이 동작하는지: 가짜 브리지(광고 시청=rewarded, 보상 수신=received)로
    AdBridge.showRewarded() 가 { ok: true } 를 돌려주는지 / dismissed 는 지급 거부인지
 5) 게임 진입(순찰 시작) 확인
 6) 전면(인터스티셜) 노출 시점 — DAY 1~97 스윗에서 DAY 70·90 두 번만 요청하는지,
    초반·중반 무호출 · 180초 쿨다운 · 하루 3회 상한 · 지면/SDK 없으면 패스 · 웹 모드 미노출
"""
import json
import sys

from playwright.sync_api import sync_playwright

CHROME = "/workspace/.chromelibs/chrome-wrap.sh"
URL = sys.argv[1] if len(sys.argv) > 1 else "https://mkkplus1-star.github.io/pro-reporter-game/onestore/"
SHOT = sys.argv[2] if len(sys.argv) > 2 else "/workspace/work/pro-reporter/repo/onestore/evidence/check"

EXPECT = {
    "exp": "xSSHU-YLPC-CA3B-26FL",
    "stamina": "xSSHU-YLPC-CA3B-26FL",
    "money": "xSSHU-YLPC-CA3B-26FL",
    "interstitial": "xARTL-6PYZ-4XEC-NPL7",
}

rows = []


def rec(name, ok, detail=""):
    rows.append({"name": name, "ok": bool(ok), "detail": detail})
    print(("OK   " if ok else "FAIL ") + name + ((" — " + str(detail)) if detail != "" else ""))


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-gpu"])
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs, perrs, hosts = [], [], set()
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: perrs.append(str(e)))
    pg.on("request", lambda r: hosts.add(r.url.split("/")[2] if "://" in r.url else r.url))
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(2500)

    info = pg.evaluate("""(() => {
      const vis = id => { const e = document.getElementById(id); return e ? getComputedStyle(e).display !== 'none' : null; };
      const ads = window.__ONESTORE_ADS__ || null;
      return {
        buildFlag: !!window.__ONESTORE_BUILD__,
        bridge: !!ads,
        placements: (ads && ads.placements) || null,
        methods: ads ? ['isSupported','showRewarded','showInterstitial','getRewardStatus'].filter(k => typeof ads[k] === 'function') : [],
        mode: (typeof AD_CONFIG !== 'undefined' && AD_CONFIG.mode) || null,
        rewardSection: vis('ad-reward-section'),
        rewardBtns: ['reward-exp','reward-stamina','reward-money'].map(id => vis(id)),
        limited: (typeof AdBridge !== 'undefined' && AdBridge.isLimited) ? AdBridge.isLimited() : null,
        badge: (document.getElementById('ad-env-badge') || {}).innerText || '',
        adsenseStrings: (document.documentElement.innerHTML.match(/adsbygoogle|googlesyndication|daumcdn/g) || []).length,
        canonical: (document.querySelector('link[rel="canonical"]') || {}).href || ''
      };
    })()""")
    rec("원스토어 빌드 플래그", info["buildFlag"] is True, info["buildFlag"])
    rec("one-bridge 로드", info["bridge"] is True, info["bridge"])
    rec("광고 모드 onestore", info["mode"] == "onestore", info["mode"])
    rec("브리지 메서드 4종", len(info["methods"]) == 4, info["methods"])
    rec("지면 ID 4종 주입", info["placements"] == EXPECT, info["placements"])
    rec("지면 제한 해제(markLimited 미적용)", info["limited"] is False, info["limited"])
    rec("보상 바 노출", info["rewardSection"] is True, info["rewardSection"])
    rec("보상 버튼 3종 노출", all(v is True for v in info["rewardBtns"]), info["rewardBtns"])
    rec("배지 문구 = 원스토어 리워드 광고", "리워드 광고" in (info["badge"] or ""), info["badge"])
    rec("외부 광고 문자열 0건", info["adsenseStrings"] == 0, info["adsenseStrings"])
    rec("canonical = /onestore/", info["canonical"].endswith("/onestore/"), info["canonical"])

    # SSV 없이 동작하는지 — 가짜 브리지로 보상 흐름만 검사한다(앱 웹뷰 밖에서는 실제 SDK가 응답하지 않음)
    flow = pg.evaluate("""(async () => {
      const real = window.__ONESTORE_ADS__;
      const mk = (shownStatus) => ({
        placements: real.placements,
        isSupported: () => true,
        showRewarded: async () => ({ status: shownStatus, reason: shownStatus === 'rewarded' ? '' : 'user_canceled' }),
        showInterstitial: async () => ({ status: 'shown' }),
        getRewardStatus: async () => ({ status: 'pending' })   // SSV 콜백 서버가 없는 정적 웹 — 영영 received 가 아니다
      });
      const out = {};
      try {
        window.__ONESTORE_ADS__ = mk('rewarded');
        const t0 = Date.now();
        out.rewarded = await AdBridge.showRewarded('exp');
        out.ms = Date.now() - t0;
        window.__ONESTORE_ADS__ = mk('dismissed');
        out.dismissed = await AdBridge.showRewarded('money');
        window.__ONESTORE_ADS__ = real;
      } catch (e) { out.error = String(e); }
      return out;
    })()""")
    rec("가짜 브리지: 시청 완료 → 보상 지급(ok)", (flow.get("rewarded") or {}).get("ok") is True, flow.get("rewarded"))
    rec("가짜 브리지: SSV 없이 지연 없이 지급(<3s)",
        (flow.get("rewarded") or {}).get("reason") == "rewarded" and (flow.get("ms") if flow.get("ms") is not None else 99999) < 3000,
        {"reason": (flow.get("rewarded") or {}).get("reason"), "ms": flow.get("ms")})
    rec("가짜 브리지: 중도 이탈 → 보상 거부", (flow.get("dismissed") or {}).get("ok") is False, flow.get("dismissed"))

    # 게임 진입
    played = {}
    try:
        # 일일 보상 팝업(2026-12-14 추가)이 떠 있으면 먼저 닫는다 — 순찰 버튼 클릭을 가로막는다
        pg.evaluate("""() => {
            try {
                const dm = document.getElementById('daily-modal');
                if (dm && !dm.classList.contains('hidden') && typeof closeDailyReward === 'function') closeDailyReward();
            } catch (e) {}
        }""")
        pg.wait_for_timeout(300)
        # 스토리 팝업(프롤로그·마일스톤)이 떠 있으면 모두 닫는다
        pg.evaluate("""() => {
            for (let i = 0; i < 12; i++) {
                const el = document.getElementById('story-modal') || document.getElementById('story-popup-overlay');
                if (!el) break;
                const btn = [...el.querySelectorAll('button')].find(b => /closeStoryPopup/.test(b.getAttribute('onclick') || ''));
                if (!btn) break;
                btn.click();
            }
        }""")
        pg.wait_for_timeout(300)
        pg.evaluate("nextDay()")
        pg.wait_for_timeout(500)
        boot = pg.evaluate("({day: state.day, stamina: state.stamina, level: state.level})")
        pg.click("#btn-patrol", timeout=5000)
        pg.wait_for_timeout(1200)
        played = pg.evaluate("({stage: (document.getElementById('game-stage') || {}).innerText ? document.getElementById('game-stage').innerText.slice(0, 80) : '', buttons: document.querySelectorAll('#game-stage button').length})")
        played["before"] = boot
    except Exception as e:
        played = {"error": str(e)}
    rec("게임 진행(순찰 진입)", bool(played.get("buttons")) or "stage" in played, played.get("stage") or played.get("error"))

    # ---------- 원스토어 전면(인터스티셜) 광고 노출 타이밍 ----------
    # 가짜 브리지(호출 기록)로 후반부 마일스톤(DAY 70·90)·180초 쿨다운·일 3회 상한·실패 무영향을 확인한다.
    ad = pg.evaluate("""(() => {
      const real = window.__ONESTORE_ADS__;
      const KEY = 'proReporter.int.v1';
      const calls = [];
      const today = (() => { const d = new Date(); return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate(); })();
      const setSt = (o) => { try { localStorage.setItem(KEY, JSON.stringify(o)); } catch (e) {} };
      const clearSt = () => { try { localStorage.removeItem(KEY); } catch (e) {} };
      const mk = (opt) => {
        opt = opt || {};
        return {
          placements: Object.assign({}, real.placements, opt.placements || {}),
          isSupported: () => opt.supported === false ? false : true,
          showRewarded: async () => ({ status: 'rewarded' }),
          getRewardStatus: async () => ({ status: 'received' }),
          showInterstitial: (o) => {
            calls.push(o);
            if (opt.fail) return Promise.reject(new Error('sdk fail'));
            if (opt.throw) throw new Error('sdk throw');
            return Promise.resolve({ status: 'shown' });
          }
        };
      };
      const out = { phase: {} };
      try {
        // A) 전체 구간 스윕 — DAY 1~97 중 후반부 마일스톤 DAY 70·90 에서만 호출된다
        window.__ONESTORE_ADS__ = mk();
        clearSt();
        const hits = [];
        for (let d = 1; d <= 97; d++) {
          setSt({ date: today, count: 0, last: 0 });   // 쿨다운·상한은 따로 검사 — 여기선 시점만 본다
          const n = calls.length;
          if (AdBridge.interstitialOnDayEnd(d) === true && calls.length === n + 1) hits.push(d);
        }
        out.phase.hits = hits;
        out.phase.total = hits.length;
        out.phase.earlyCalls = hits.filter(d => d < 70).length;
        out.phase.midCalls = hits.filter(d => d >= 70 && d !== 90).length;
        out.phase.first = calls[0] ? { placementId: calls[0].placementId, tag: calls[0].tag } : null;
        // B) 180초 쿨다운 — 방금 노출 뒤·179초는 막히고 181초에 풀린다
        clearSt();
        const b1 = calls.length;
        setSt({ date: today, count: 0, last: 0 });
        out.phase.day70 = AdBridge.interstitialOnDayEnd(70);
        out.phase.nAfterDay70 = calls.length - b1;
        out.phase.again = AdBridge.interstitialOnDayEnd(90);          // 바로 이어서 → 쿨다운에 막힌다
        setSt({ date: today, count: 1, last: Date.now() - 179000 });
        out.phase.beforeGap = AdBridge.interstitialOnDayEnd(90);
        out.phase.nAfterCooldown = calls.length - b1;
        setSt({ date: today, count: 1, last: Date.now() - 181000 });
        out.phase.day90 = AdBridge.interstitialOnDayEnd(90);
        out.phase.nAfterDay90 = calls.length - b1;
        // C) 로컬 날짜 하루 3회 상한 — 3번째는 허용, 4번째는 차단
        const b2 = calls.length;
        setSt({ date: today, count: 2, last: Date.now() - 200000 });
        out.phase.thirdOk = AdBridge.interstitialShow('third');
        setSt({ date: today, count: 3, last: Date.now() - 200000 });
        out.phase.capped = AdBridge.interstitialShow('capped');
        out.phase.nCap = calls.length - b2;
        // D) 전면 지면 ID 없음 / SDK 미지원 → 요청하지 않는다
        clearSt();
        window.__ONESTORE_ADS__ = mk({ placements: { interstitial: '' } });
        out.phase.noPlacement = AdBridge.interstitialOnDayEnd(70);
        window.__ONESTORE_ADS__ = mk({ supported: false });
        out.phase.unsupported = AdBridge.interstitialOnDayEnd(70);
        // E) SDK 거부·예외 — 요청해도 게임 진행은 그대로
        clearSt();
        window.__ONESTORE_ADS__ = mk({ fail: true });
        out.phase.failRequested = AdBridge.interstitialOnDayEnd(70);
        clearSt();
        window.__ONESTORE_ADS__ = mk({ throw: true });
        out.phase.throwRequested = AdBridge.interstitialOnDayEnd(70);
        // F) 웹·토스 모드에서는 요청 자체를 하지 않는다
        clearSt();
        window.__ONESTORE_ADS__ = mk();
        const mode = AD_CONFIG.mode;
        AD_CONFIG.mode = 'web';
        out.phase.webMode = AdBridge.interstitialOnDayEnd(70);
        AD_CONFIG.mode = mode;
        // G) 호출 지점 배선 — 하루마감 DAY 68→69 는 0회, DAY 69→70 은 1회
        clearSt();
        state.money = 999999999;
        state.day = 68;
        state.gameEnded = false;
        const before = calls.length;
        nextDay();
        out.phase.at69 = { day: state.day, calls: calls.length - before };
        state.day = 69;
        nextDay();
        out.phase.at70 = {
          day: state.day,
          calls: calls.length - before,
          last: calls[calls.length - 1] || null,
          stage: ((document.getElementById('game-stage') || {}).innerText || '').slice(0, 40)
        };
      } catch (e) { out.error = String(e); }
      window.__ONESTORE_ADS__ = real;
      out.calls = calls.length;
      return out;
    })()""")
    ph = (ad or {}).get("phase", {}) or {}
    rec("전면: 전체 97일 스윕 — 호출은 DAY 70·90 2회뿐", ph.get("hits") == [70, 90] and ph.get("total") == 2,
        {"hits": ph.get("hits"), "n": ph.get("total")})
    rec("전면: 초반부(DAY 1~69) 호출 0회", ph.get("earlyCalls") == 0, ph.get("earlyCalls"))
    rec("전면: 지면 ID = xARTL-6PYZ-4XEC-NPL7", (ph.get("first") or {}).get("placementId") == "xARTL-6PYZ-4XEC-NPL7", ph.get("first"))
    rec("전면: DAY 70 1회 호출", ph.get("day70") is True and ph.get("nAfterDay70") == 1,
        {"day70": ph.get("day70"), "n": ph.get("nAfterDay70")})
    rec("전면: 180초 쿨다운 차단(즉시·179초)", ph.get("again") is False and ph.get("beforeGap") is False
        and ph.get("nAfterCooldown") == 1,
        {"again": ph.get("again"), "beforeGap": ph.get("beforeGap"), "n": ph.get("nAfterCooldown")})
    rec("전면: 쿨다운 경과 후 DAY 90 노출", ph.get("day90") is True and ph.get("nAfterDay90") == 2,
        {"day90": ph.get("day90"), "n": ph.get("nAfterDay90")})
    rec("전면: 하루 3회 상한(3번째 허용·4번째 차단)", ph.get("thirdOk") is True and ph.get("capped") is False
        and ph.get("nCap") == 1,
        {"thirdOk": ph.get("thirdOk"), "capped": ph.get("capped"), "n": ph.get("nCap")})
    rec("전면: 지면 ID 없으면 요청 안 함", ph.get("noPlacement") is False, ph.get("noPlacement"))
    rec("전면: SDK 미지원이면 요청 안 함", ph.get("unsupported") is False, ph.get("unsupported"))
    rec("전면: SDK 거부·예외에도 게임 진행", ph.get("failRequested") is True and ph.get("throwRequested") is False,
        {"reject": ph.get("failRequested"), "throw": ph.get("throwRequested")})
    rec("전면: 웹·토스 모드 미노출", ph.get("webMode") is False, ph.get("webMode"))
    n69 = ph.get("at69") or {}
    n70 = ph.get("at70") or {}
    rec("전면: 하루마감 배선(DAY 69 무호출 / DAY 70 1회)",
        n69.get("day") == 69 and n69.get("calls") == 0 and n70.get("day") == 70 and n70.get("calls") == 1,
        {"at69": n69, "at70": n70})

    bad_hosts = sorted(h for h in hosts if "doubleclick" in h or "googlesyndication" in h or "adservice" in h or "daumcdn" in h)
    rec("외부 광고 요청 0건", len(bad_hosts) == 0, bad_hosts)
    rec("콘솔 에러 0건", len(errs) == 0, errs[:3])
    rec("페이지 예외 0건", len(perrs) == 0, perrs[:3])

    pg.screenshot(path=SHOT + "-onestore.png")
    ctx.close()
    b.close()

ok = sum(1 for r in rows if r["ok"])
print("\n결과: %d / %d 통과" % (ok, len(rows)))
out_dir = SHOT.rsplit("/", 1)[0]
open(out_dir + "/check-build.json", "w", encoding="utf-8").write(
    json.dumps({"url": URL, "info": info, "flow": flow, "played": played, "interstitial": ad, "results": rows}, ensure_ascii=False, indent=2))
sys.exit(0 if ok == len(rows) else 1)
