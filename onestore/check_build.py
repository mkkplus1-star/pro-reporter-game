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
        getRewardStatus: async () => ({ status: 'received' })
      });
      const out = {};
      try {
        window.__ONESTORE_ADS__ = mk('rewarded');
        out.rewarded = await AdBridge.showRewarded('exp');
        window.__ONESTORE_ADS__ = mk('dismissed');
        out.dismissed = await AdBridge.showRewarded('money');
        window.__ONESTORE_ADS__ = real;
      } catch (e) { out.error = String(e); }
      return out;
    })()""")
    rec("가짜 브리지: 시청 완료 → 보상 지급(ok)", (flow.get("rewarded") or {}).get("ok") is True, flow.get("rewarded"))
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
    json.dumps({"url": URL, "info": info, "flow": flow, "played": played, "results": rows}, ensure_ascii=False, indent=2))
sys.exit(0 if ok == len(rows) else 1)
