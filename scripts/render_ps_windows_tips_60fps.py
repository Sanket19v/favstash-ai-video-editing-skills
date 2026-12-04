import asyncio
import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from playwright.async_api import async_playwright

with open("E:/Ez_peter/video-engine/ps_windows_tips_captions.json", "r", encoding="utf-8") as f:
    cap = json.load(f)

TOTAL_SECONDS = cap["total_duration"]
FPS = 60
TOTAL_FRAMES = int(round(TOTAL_SECONDS * FPS))
NUM_WORKERS = 12

GAMEPLAY_MP4 = r"C:\videolab\assets\gameplays\Minecraft Parkour Gameplay NO COPYRIGHT (Vertical)(1080P_60FPS)_4.mp4"
BG_FRAMES_DIR = "E:/Ez_peter/video-engine/assets/bg_frames_ps_win"
FRAMES_DIR = "E:/Ez_peter/frames_ps_win"
OUT_MP4 = "E:/Ez_peter/output/peter_stewie_windows_tips_60fps.mp4"
FINAL_MP4 = "E:/Ez_peter/final_output/peter_stewie_windows_tips_60fps.mp4"


def extract_bg_frames():
    os.makedirs(BG_FRAMES_DIR, exist_ok=True)
    existing = len([f for f in os.listdir(BG_FRAMES_DIR) if f.endswith(".jpg")])
    if existing >= TOTAL_FRAMES:
        print(f"Reusing {existing} existing Minecraft 60fps background frames.")
        return

    print(f"Extracting {TOTAL_FRAMES} Minecraft 60fps frames...")
    t0 = time.time()
    cmd = [
        "ffmpeg", "-y",
        "-ss", "35.0",
        "-t", f"{TOTAL_SECONDS + 0.5:.2f}",
        "-i", GAMEPLAY_MP4,
        "-r", "60",
        "-q:v", "3",
        os.path.join(BG_FRAMES_DIR, "frame_%05d.jpg")
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Extracted Minecraft frames in {time.time() - t0:.1f}s")


async def render_worker(worker_id: int, indices: list, html_uri: str):
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=["--disable-background-timer-throttling", "--disable-gpu", "--no-sandbox"]
        )
        page = await browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        await page.goto(html_uri, wait_until="networkidle")
        for idx in indices:
            t = idx / float(FPS)
            await page.evaluate(f"window.renderAt({t:.4f})")
            await page.screenshot(path=os.path.join(FRAMES_DIR, f"frame_{idx:05d}.jpg"), type="jpeg", quality=92)
        await browser.close()


def render_all():
    os.makedirs(FRAMES_DIR, exist_ok=True)
    html_uri = Path("E:/Ez_peter/video-engine/peter_stewie_windows_tips.html").resolve().as_uri()
    all_idx = list(range(TOTAL_FRAMES))
    chunk = (TOTAL_FRAMES + NUM_WORKERS - 1) // NUM_WORKERS

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    async def main():
        coros = [
            render_worker(w, all_idx[w*chunk:(w+1)*chunk], html_uri)
            for w in range(NUM_WORKERS) if all_idx[w*chunk:(w+1)*chunk]
        ]
        await asyncio.gather(*coros)

    print(f"Rendering {TOTAL_FRAMES} frames ({TOTAL_SECONDS:.2f}s @ 60fps) across {NUM_WORKERS} workers...")
    t0 = time.time()
    loop.run_until_complete(main())
    loop.close()
    print(f"Rendered {TOTAL_FRAMES} frames in {time.time() - t0:.1f}s")


def encode_final():
    os.makedirs("E:/Ez_peter/output", exist_ok=True)
    os.makedirs("E:/Ez_peter/final_output", exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-r", "60",
        "-i", os.path.join(FRAMES_DIR, "frame_%05d.jpg"),
        "-i", "E:/Ez_peter/audio/master_ps_windows_tips.wav",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest", OUT_MP4
    ]
    print("Encoding final 60 FPS MP4...")
    subprocess.run(cmd, check=True)
    shutil.copy2(OUT_MP4, FINAL_MP4)
    print(f"Master saved to: {FINAL_MP4}")


if __name__ == "__main__":
    extract_bg_frames()
    render_all()
    encode_final()
