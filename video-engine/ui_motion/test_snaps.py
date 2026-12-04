import asyncio
import os
from pathlib import Path
from playwright.async_api import async_playwright

async def take_snaps():
    out_dir = Path("video-engine/ui_motion/test_snaps")
    out_dir.mkdir(parents=True, exist_ok=True)
    html_path = Path("video-engine/ui_motion/index.html").resolve().as_uri()

    timestamps = [1.0, 5.5, 10.5, 13.5, 18.5]

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--disable-background-timer-throttling",
                "--disable-gpu",
                "--no-sandbox"
            ]
        )
        page = await browser.new_page(
            viewport={"width": 1080, "height": 1920},
            device_scale_factor=1
        )
        await page.goto(html_path, wait_until="networkidle")

        for t in timestamps:
            await page.evaluate(f"window.renderAt({t})")
            snap_path = out_dir / f"snap_{t:.1f}s.png"
            await page.screenshot(path=str(snap_path), type="png")
            print(f"Captured {snap_path}")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(take_snaps())
