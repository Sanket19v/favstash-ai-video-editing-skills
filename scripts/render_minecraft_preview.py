import asyncio
import glob
import json
import os
import random
import shutil
import subprocess
import time
from pathlib import Path
from playwright.async_api import async_playwright

TRIAL_SECONDS = 10.08
FPS = 30
TOTAL_FRAMES = int(round(TRIAL_SECONDS * FPS)) # 302 frames

FRAMES_DIR = "frames_trial_minecraft"
OUT_DIR = "output"
OUT_TRIAL_MP4 = os.path.join(OUT_DIR, "preview_minecraft_background.mp4")
AUDIO_FILE = "audio/master_four_ways_ram.wav"
NUM_WORKERS = 8

def extract_random_minecraft_bg(target_duration: float = 75.0):
    gameplays = glob.glob(r"C:\videolab\assets\gameplays\*.mp4")
    if not gameplays:
        print("No gameplays found in C:\\videolab\\assets\\gameplays")
        return False
        
    chosen = random.choice(gameplays)
    # probe duration
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", chosen]
    res = subprocess.check_output(cmd)
    duration = float(json.loads(res)["format"]["duration"])
    
    min_start = 10.0
    max_start = max(min_start, duration - target_duration - 5.0)
    start_time = round(random.uniform(min_start, max_start), 2)
    print(f"Cutting random Minecraft clip from: {Path(chosen).name}")
    print(f"Total clip duration: {duration:.1f}s | Random offset start: {start_time:.2f}s | Length: {target_duration:.1f}s")
    
    out_bg = os.path.join("video-engine", "assets", "minecraft_bg.mp4")
    os.makedirs(os.path.dirname(out_bg), exist_ok=True)
    
    cut_cmd = [
        "ffmpeg", "-y",
        "-ss", str(start_time),
        "-i", chosen,
        "-t", str(target_duration),
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "20",
        "-an",
        out_bg
    ]
    subprocess.run(cut_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Saved fresh Minecraft background clip to {out_bg} (size: {os.path.getsize(out_bg)/1024/1024:.2f} MB)")
    return True

async def render_worker(worker_id: int, frame_indices: list):
    html_path = Path("video-engine/four_ways_ram_minecraft.html").resolve().as_uri()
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
    extract_random_minecraft_bg(target_duration=80.0)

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
    print(f"Preview video rendered successfully to {OUT_TRIAL_MP4} (size: {os.path.getsize(OUT_TRIAL_MP4)/1024/1024:.2f} MB)!")
    return True

if __name__ == "__main__":
    asyncio.run(render_trial())

