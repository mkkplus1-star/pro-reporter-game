import asyncio, json, sys, os
from playwright.async_api import async_playwright
from PIL import Image

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8765/onestore/"
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "/workspace/work/pro-reporter/onestore-assets/screens"
RAW = OUTDIR + "/raw"
os.makedirs(RAW, exist_ok=True)
os.makedirs(OUTDIR, exist_ok=True)

async def main():
    errors = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 430, "height": 764}, device_scale_factor=2)
        pg.on("pageerror", lambda e: errors.append(str(e)))
        await pg.goto(URL, wait_until="load", timeout=60000)
        await pg.wait_for_timeout(2500)
        await pg.screenshot(path=RAW + "/01-main.png")

        try:
            await pg.click("text=순찰하기", timeout=5000)
            await pg.wait_for_timeout(1800)
            await pg.screenshot(path=RAW + "/02-patrol.png")
        except Exception as e:
            errors.append("patrol: %s" % e)

        try:
            await pg.click("text=빌런도감", timeout=5000)
            await pg.wait_for_timeout(1200)
            await pg.screenshot(path=RAW + "/03-villain.png")
        except Exception as e:
            errors.append("villain: %s" % e)

        state = await pg.evaluate("""() => ({
            day: (document.getElementById('hud-day')||{}).textContent,
            rank: (document.getElementById('hud-rank')||{}).textContent
        })""")
        await b.close()

    # 9:16 (720x1280) 로 정리 — 좌우를 페이지 배경색으로 채워 비율만 맞춘다
    made = []
    for name in ["01-main", "02-patrol", "03-villain"]:
        src = RAW + "/%s.png" % name
        if not os.path.exists(src):
            continue
        im = Image.open(src).convert("RGB")
        im = im.resize((720, 1280), Image.LANCZOS)
        canvas = im
        out = "%s/%s-720x1280.png" % (OUTDIR, name)
        canvas.save(out, optimize=True)
        made.append((out, os.path.getsize(out)))
    print(json.dumps({"state": state, "errors": errors, "made": made}, ensure_ascii=False))

asyncio.run(main())
