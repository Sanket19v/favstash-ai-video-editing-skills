import asyncio
import os
from pathlib import Path
from playwright.async_api import async_playwright

TEST_TIMES = [
    ("snap_08_fresh_desktop.jpg", 61.5),
    ("snap_09_recap.jpg", 66.0)
]

async def snap_all():
    os.makedirs("output/snapshots", exist_ok=True)
    html_path = Path("video-engine/four_ways_ram.html").resolve().as_uri()
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--disable-background-timer-throttling",
                "--disable-backgrounding-occluded-windows",
                "--disable-renderer-backgrounding",
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--force-color-profile=srgb"
            ]
        )
        page = await browser.new_page(
            viewport={"width": 1080, "height": 1920},
            device_scale_factor=1
        )
        await page.goto(html_path)
        await page.wait_for_timeout(400)
        
        for fname, t in TEST_TIMES:
            await page.evaluate(f"window.renderAt({t})")
            await page.wait_for_timeout(100)
            out_file = os.path.join("output/snapshots", fname)
            await page.screenshot(path=out_file, type="jpeg", quality=90)
            print(f"Captured {fname} at t={t:.1f}s")
            
        await browser.close()
        print("Snapshots captured successfully!")

if __name__ == "__main__":
    asyncio.run(snap_all())
