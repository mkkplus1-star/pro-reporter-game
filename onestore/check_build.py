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
    # 가짜 브리지(호출 기록)로 5일 주기·초반 보호·180초 쿨다운·일 3회 상한·실패 무영향을 확인한다.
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
        // A) 초반 보호 + 하루마감 5일 주기
        window.__ONESTORE_ADS__ = mk();
        clearSt();
        out.phase.day1 = AdBridge.interstitialOnDayEnd(1);
        out.phase.day2 = AdBridge.interstitialOnDayEnd(2);
        out.phase.day4 = AdBridge.interstitialOnDayEnd(4);
        out.phase.day6 = AdBridge.interstitialOnDayEnd(6);
        out.phase.day9 = AdBridge.interstitialOnDayEnd(9);
        out.phase.beforeAny = calls.length;
        out.phase.day5 = AdBridge.interstitialOnDayEnd(5);
        out.phase.afterDay5 = calls.length;
        out.phase.first = calls[0] ? { placementId: calls[0].placementId, tag: calls[0].tag } : null;
        // B) 180초 쿨다운 — 연속 요청·연달은 하루마감은 막힌다(179초도 막힌다)
        out.phase.again = AdBridge.interstitialShow('again');
        out.phase.day10 = AdBridge.interstitialOnDayEnd(10);
        out.phase.afterCooldown = calls.length;
        setSt({ date: today, count: 1, last: Date.now() - 179000 });
        out.phase.beforeGap = AdBridge.interstitialOnDayEnd(10);
        // C) 쿨다운 181초 경과 → DAY 10 노출
        setSt({ date: today, count: 1, last: Date.now() - 181000 });
        out.phase.day10b = AdBridge.interstitialOnDayEnd(10);
        out.phase.afterElapsed = calls.length;
        // D) 로컬 날짜 하루 3회 상한 — 3번째는 허용, 4번째는 차단
        setSt({ date: today, count: 2, last: Date.now() - 200000 });
        out.phase.thirdOk = AdBridge.interstitialOnDayEnd(15);
        out.phase.afterThird = calls.length;
        setSt({ date: today, count: 3, last: Date.now() - 200000 });
        out.phase.capped = AdBridge.interstitialShow('capped');
        out.phase.afterCap = calls.length;
        // E) 전면 지면 ID 없음 / F) SDK 미지원 → 요청하지 않는다
        clearSt();
        window.__ONESTORE_ADS__ = mk({ placements: { interstitial: '' } });
        out.phase.noPlacement = AdBridge.interstitialShow('noplace');
        window.__ONESTORE_ADS__ = mk({ supported: false });
        out.phase.unsupported = AdBridge.interstitialShow('unsupported');
        // G) SDK 거부·예외 — 요청해도 게임 진행은 그대로
        clearSt();
        window.__ONESTORE_ADS__ = mk({ fail: true });
        out.phase.failRequested = AdBridge.interstitialOnDayEnd(15);
        clearSt();
        window.__ONESTORE_ADS__ = mk({ throw: true });
        out.phase.throwRequested = AdBridge.interstitialOnDayEnd(20);
        // H) 웹·토스 모드에서는 요청 자체를 하지 않는다
        clearSt();
        window.__ONESTORE_ADS__ = mk();
        const mode = AD_CONFIG.mode;
        AD_CONFIG.mode = 'web';
        out.phase.webMode = AdBridge.interstitialShow('web');
        AD_CONFIG.mode = mode;
        // I) 호출 지점 배선 — 하루마감으로 DAY 5 도달 시 1회
        clearSt();
        const before = calls.length;
        state.money = 999999999;
        state.day = 4;
        state.gameEnded = false;
        nextDay();
        out.phase.afterNextDay = {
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
    rec("전면: 초반 4일·비5일은 호출 안 함", ph.get("beforeAny") == 0 and ph.get("day1") is False and ph.get("day2") is False
        and ph.get("day4") is False and ph.get("day6") is False and ph.get("day9") is False,
        {"day1": ph.get("day1"), "day2": ph.get("day2"), "day4": ph.get("day4"), "day6": ph.get("day6"), "day9": ph.get("day9"), "calls": ph.get("beforeAny")})
    rec("전면: DAY 5에 1회 호출", ph.get("day5") is True and ph.get("afterDay5") == 1, {"day5": ph.get("day5"), "n": ph.get("afterDay5")})
    rec("전면: 지면 ID = xARTL-6PYZ-4XEC-NPL7", (ph.get("first") or {}).get("placementId") == "xARTL-6PYZ-4XEC-NPL7", ph.get("first"))
    rec("전면: 180초 쿨다운 차단", ph.get("again") is False and ph.get("day10") is False and ph.get("beforeGap") is False
        and ph.get("afterCooldown") == 1,
        {"again": ph.get("again"), "day10": ph.get("day10"), "beforeGap": ph.get("beforeGap"), "n": ph.get("afterCooldown")})
    rec("전면: 쿨다운 경과 후 DAY 10 노출", ph.get("day10b") is True and ph.get("afterElapsed") == 2, ph.get("afterElapsed"))
    rec("전면: 하루 3회 상한(3번째 허용·4번째 차단)", ph.get("thirdOk") is True and ph.get("afterThird") == 3
        and ph.get("capped") is False and ph.get("afterCap") == 3,
        {"thirdOk": ph.get("thirdOk"), "n3": ph.get("afterThird"), "capped": ph.get("capped"), "n4": ph.get("afterCap")})
    rec("전면: 지면 ID 없으면 요청 안 함", ph.get("noPlacement") is False, ph.get("noPlacement"))
    rec("전면: SDK 미지원이면 요청 안 함", ph.get("unsupported") is False, ph.get("unsupported"))
    rec("전면: SDK 거부·예외에도 게임 진행", ph.get("failRequested") is True and ph.get("throwRequested") is False,
        {"reject": ph.get("failRequested"), "throw": ph.get("throwRequested")})
    rec("전면: 웹·토스 모드 미노출", ph.get("webMode") is False, ph.get("webMode"))
    nd = ph.get("afterNextDay") or {}
    rec("전면: 하루마감(DAY 5) 배선 1회", nd.get("day") == 5 and nd.get("calls") == 1, nd)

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
