import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

async def snap():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        
        for name in ['temp_invert_v1_blue', 'temp_invert_v2_white']:
            page = await browser.new_page(viewport={"width": 1080, "height": 1920})
            url = Path(f'video-engine/{name}.html').resolve().as_uri()
            await page.goto(url)
            await page.wait_for_timeout(300)
            
            # Snap 1: t=0.55s ("STOP SCROLLING!" with "SCROLLING!" active)
            await page.evaluate("window.renderAt(0.55)")
            await page.wait_for_timeout(100)
            p1 = f"output/snapshots/{name}_01.jpg"
            await page.screenshot(path=p1, quality=92, type="jpeg")
            print(f"Captured: {p1}")
            
            # Snap 2: t=1.8s ("Is your PC..." with "PC" active)
            await page.evaluate("window.renderAt(1.8)")
            await page.wait_for_timeout(100)
            p2 = f"output/snapshots/{name}_02.jpg"
            await page.screenshot(path=p2, quality=92, type="jpeg")
            print(f"Captured: {p2}")
            
            await page.close()
        await browser.close()

asyncio.run(snap())
print("ALL INVERTED SNAPSHOTS CAPTURED!")
