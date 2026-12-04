import asyncio
import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from playwright.async_api import async_playwright

with open("E:/Ez_peter/video-engine/ps_geo_captions.json", "r", encoding="utf-8") as f:
    TOTAL_SECONDS = json.load(f)["total_duration"]

FPS = 60
TOTAL_FRAMES = int(round(TOTAL_SECONDS * FPS))
NUM_WORKERS = 12
TRIAL_DIR = "E:/Ez_peter/frames_ps_geo_trial"
FRAMES_DIR = "E:/Ez_peter/frames_ps_geo_full"
OUT_MP4 = "E:/Ez_peter/output/peter_stewie_geolocation_60fps.mp4"
FINAL_MP4 = "E:/Ez_peter/final_output/peter_stewie_geolocation_60fps.mp4"

async def render_worker(wid, indices, uri):
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True, args=["--disable-background-timer-throttling", "--disable-gpu", "--no-sandbox"])
        page = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        await page.goto(uri, wait_until="networkidle")
        for idx in indices:
            out_path = os.path.join(FRAMES_DIR, f"frame_{idx:05d}.jpg")
            if os.path.exists(out_path):
                continue
            await page.evaluate(f"window.renderAt({idx / float(FPS):.4f})")
            await page.screenshot(path=out_path, type="jpeg", quality=92)
        await b.close()

def main():
    os.makedirs(FRAMES_DIR, exist_ok=True)
    # Copy any already-rendered trial frames
    if os.path.exists(TRIAL_DIR):
        copied = 0
        for fname in os.listdir(TRIAL_DIR):
            if fname.endswith(".jpg"):
                dst = os.path.join(FRAMES_DIR, fname)
                if not os.path.exists(dst):
                    shutil.copy2(os.path.join(TRIAL_DIR, fname), dst)
                    copied += 1
        if copied:
            print(f"Reused {copied} trial frames.")

    missing = [i for i in range(TOTAL_FRAMES) if not os.path.exists(os.path.join(FRAMES_DIR, f"frame_{i:05d}.jpg"))]
    print(f"Rendering {len(missing)} remaining frames out of {TOTAL_FRAMES} ({TOTAL_SECONDS:.2f}s @ 60fps)...")

    if missing:
        uri = Path("E:/Ez_peter/video-engine/peter_stewie_geolocation_v2.html").resolve().as_uri()
        chunk = (len(missing) + NUM_WORKERS - 1) // NUM_WORKERS
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        t0 = time.time()
        loop.run_until_complete(asyncio.gather(*[
            render_worker(w, missing[w*chunk:(w+1)*chunk], uri)
            for w in range(NUM_WORKERS) if missing[w*chunk:(w+1)*chunk]
        ]))
        loop.close()
        print(f"Rendered {len(missing)} frames in {time.time()-t0:.1f}s")

    os.makedirs("E:/Ez_peter/output", exist_ok=True)
    os.makedirs("E:/Ez_peter/final_output", exist_ok=True)
    subprocess.run([
        "ffmpeg", "-y", "-r", "60",
        "-i", os.path.join(FRAMES_DIR, "frame_%05d.jpg"),
        "-i", "E:/Ez_peter/audio/master_ps_geo.wav",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", OUT_MP4
    ], check=True)
    shutil.copy2(OUT_MP4, FINAL_MP4)
    print(f"Full master MP4 ready: {FINAL_MP4}")

if __name__ == "__main__":
    main()
