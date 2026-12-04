import asyncio
import os
import shutil
import subprocess
import time
from pathlib import Path
from playwright.async_api import async_playwright

TRIAL_SECONDS = 12.0
FPS = 60
TOTAL_FRAMES = int(round(TRIAL_SECONDS * FPS))  # 720 frames
NUM_WORKERS = 12
FRAMES_DIR = "E:/Ez_peter/frames_ps_geo_trial"
OUT_MP4 = "E:/Ez_peter/output/trial_ps_geolocation_60fps.mp4"
FINAL_MP4 = "E:/Ez_peter/final_output/trial_ps_geolocation_60fps.mp4"

async def render_worker(wid, indices, uri):
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True, args=["--disable-background-timer-throttling", "--disable-gpu", "--no-sandbox"])
        page = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        await page.goto(uri, wait_until="networkidle")
        for idx in indices:
            await page.evaluate(f"window.renderAt({idx / float(FPS):.4f})")
            await page.screenshot(path=os.path.join(FRAMES_DIR, f"frame_{idx:05d}.jpg"), type="jpeg", quality=92)
        await b.close()

def main():
    os.makedirs(FRAMES_DIR, exist_ok=True)
    uri = Path("E:/Ez_peter/video-engine/peter_stewie_geolocation_v2.html").resolve().as_uri()
    all_idx = list(range(TOTAL_FRAMES))
    chunk = (TOTAL_FRAMES + NUM_WORKERS - 1) // NUM_WORKERS
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    t0 = time.time()
    print(f"Rendering {TOTAL_FRAMES} trial frames ({TRIAL_SECONDS}s @ 60fps)...")
    loop.run_until_complete(asyncio.gather(*[
        render_worker(w, all_idx[w*chunk:(w+1)*chunk], uri)
        for w in range(NUM_WORKERS) if all_idx[w*chunk:(w+1)*chunk]
    ]))
    loop.close()
    print(f"Rendered {TOTAL_FRAMES} frames in {time.time()-t0:.1f}s")

    os.makedirs("E:/Ez_peter/final_output", exist_ok=True)
    subprocess.run([
        "ffmpeg", "-y", "-r", "60",
        "-i", os.path.join(FRAMES_DIR, "frame_%05d.jpg"),
        "-t", str(TRIAL_SECONDS),
        "-i", "E:/Ez_peter/audio/master_ps_geo.wav",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", OUT_MP4
    ], check=True)
    shutil.copy2(OUT_MP4, FINAL_MP4)
    print(f"Trial MP4 ready: {FINAL_MP4}")

if __name__ == "__main__":
    main()
