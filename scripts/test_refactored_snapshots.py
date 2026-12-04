import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

test_times = [
    (1.2, "snap_01_stewie_hook"),
    (5.5, "snap_02_peter_fbi"),
    (17.5, "snap_03_stewie_standby"),
    (26.5, "snap_04_stewie_search_rammap"),
    (47.5, "snap_05_peter_rammap_ui"),
    (65.5, "snap_06_peter_8gb_freed"),
    (80.5, "snap_07_stewie_follow_cta")
]

async def snap():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        page = await b.new_page(viewport={"width": 1080, "height": 1920})
        url = Path("video-engine/refactored_video_engine.html").resolve().as_uri()
        await page.goto(url)
        await page.wait_for_timeout(300)
        
        for t, name in test_times:
            await page.evaluate(f"window.renderAt({t})")
            await page.wait_for_timeout(100)
            out_p = f"output/snapshots/{name}.jpg"
            await page.screenshot(path=out_p, quality=92, type="jpeg")
            print(f"Captured: {out_p} at t={t}s")
            
        await b.close()

asyncio.run(snap())
print("ALL TEST SNAPSHOTS CAPTURED!")
