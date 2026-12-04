import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

async def snap_variants():
    async with async_playwright() as p:
        b = await p.chromium.launch(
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
        # Snap V1: White Card
        page1 = await b.new_page(viewport={"width": 1080, "height": 1920})
        await page1.goto(Path("video-engine/test_v1_white_card.html").resolve().as_uri())
        await page1.wait_for_timeout(400)
        await page1.evaluate("window.renderAt(3.0)")
        await page1.screenshot(path="output/snapshots/caption_v1_white_card.jpg", quality=90)
        await page1.close()

        # Snap V2: Bold White Text
        page2 = await b.new_page(viewport={"width": 1080, "height": 1920})
        await page2.goto(Path("video-engine/test_v2_bold_white.html").resolve().as_uri())
        await page2.wait_for_timeout(400)
        await page2.evaluate("window.renderAt(3.0)")
        await page2.screenshot(path="output/snapshots/caption_v2_bold_white.jpg", quality=90)
        await page2.close()

        await b.close()
        print("Captured caption variants!")

if __name__ == "__main__":
    asyncio.run(snap_variants())
