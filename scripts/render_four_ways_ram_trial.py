import asyncio
import os
import shutil
import subprocess
import time
from pathlib import Path
from playwright.async_api import async_playwright

TRIAL_SECONDS = 10.08
FPS = 30
TOTAL_FRAMES = int(round(TRIAL_SECONDS * FPS)) # 302 frames

FRAMES_DIR = "frames_trial_four_ways"
OUT_DIR = "output"
OUT_TRIAL_MP4 = os.path.join(OUT_DIR, "trial_four_ways_ram.mp4")
AUDIO_FILE = "audio/master_four_ways_ram.wav"
NUM_WORKERS = 6

async def render_worker(worker_id: int, frame_indices: list):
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
        await page.wait_for_timeout(300)
        
        for frame_idx in frame_indices:
            t = frame_idx / float(FPS)
            await page.evaluate(f"window.renderAt({t})")
            frame_path = os.path.join(FRAMES_DIR, f"frame_{frame_idx:05d}.jpg")
            await page.screenshot(path=frame_path, type="jpeg", quality=95)
            
        await browser.close()

async def render_trial():
    if os.path.exists(FRAMES_DIR):
        shutil.rmtree(FRAMES_DIR, ignore_errors=True)
    os.makedirs(FRAMES_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    
    all_frames = list(range(TOTAL_FRAMES))
    chunk_size = (TOTAL_FRAMES + NUM_WORKERS - 1) // NUM_WORKERS
    
    tasks = []
    for w_id in range(NUM_WORKERS):
        start_i = w_id * chunk_size
        end_i = min(start_i + chunk_size, TOTAL_FRAMES)
        worker_frames = all_frames[start_i:end_i]
        if worker_frames:
            tasks.append(render_worker(w_id, worker_frames))
            
    print(f"Rendering {TOTAL_FRAMES} frames ({TRIAL_SECONDS:.2f}s @ {FPS}fps) across {len(tasks)} workers...")
    t0 = time.time()
    await asyncio.gather(*tasks)
    print(f"Frames rendered in {time.time() - t0:.2f}s!")
    
    print(f"Muxing into {OUT_TRIAL_MP4}...")
    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", os.path.join(FRAMES_DIR, "frame_%05d.jpg"),
        "-ss", "00:00:00",
        "-t", str(TRIAL_SECONDS),
        "-i", AUDIO_FILE,
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-crf", "18",
        "-preset", "fast",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        OUT_TRIAL_MP4
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("FFmpeg error:", res.stderr)
        return False
        
    shutil.rmtree(FRAMES_DIR, ignore_errors=True)
    print(f"Trial video rendered successfully to {OUT_TRIAL_MP4}!")
    return True

if __name__ == "__main__":
    asyncio.run(render_trial())
