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

TOTAL_SECONDS = 71.44
FPS = 60
TOTAL_FRAMES = int(round(TOTAL_SECONDS * FPS))  # 4,286 frames
NUM_WORKERS = 12

BG_FRAMES_DIR = os.path.join("video-engine", "assets", "bg_frames")
FRAMES_DIR = "frames_mc"
OUT_DIR = "output"
OUT_MP4 = os.path.join(OUT_DIR, "four_ways_to_free_up_ram_minecraft_60fps.mp4")
FINAL_OUT_MP4 = os.path.join("final_output", "four_ways_to_free_up_ram_minecraft_60fps.mp4")
AUDIO_FILE = "audio/master_four_ways_ram.wav"

def extract_smooth_gameplay_frames():
    os.makedirs(BG_FRAMES_DIR, exist_ok=True)
    existing_files = os.listdir(BG_FRAMES_DIR)
    if len(existing_files) >= TOTAL_FRAMES:
        print(f"Background frames already exist ({len(existing_files)} frames found). Reusing existing gameplay frames.")
        return

    gameplays = [
        r"C:\videolab\assets\gameplays\Minecraft Parkour Gameplay NO COPYRIGHT (Vertical)(1080P_60FPS)_4.mp4",
        r"C:\videolab\assets\gameplays\Minecraft Parkour Gameplay No Copyright (Vertical)(1080P_60FPS)_3.mp4"
    ]
    gameplays = [p for p in gameplays if os.path.exists(p)]
    if not gameplays:
        gameplays = glob.glob(r"C:\videolab\assets\gameplays\*.mp4")
        
    chosen = random.choice(gameplays)
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", chosen]
    res = subprocess.check_output(cmd)
    duration = float(json.loads(res)["format"]["duration"])
    
    min_start = 30.0
    max_start = max(min_start, duration - TOTAL_SECONDS - 10.0)
    start_time = round(random.uniform(min_start, max_start), 2)
    
    print(f"Selected gameplay: {Path(chosen).name} (total {duration:.1f}s)")
    print(f"Random offset start: {start_time:.2f}s | Decoding {TOTAL_FRAMES} native 60fps frames...")
    
    t0 = time.time()
    cut_cmd = [
        "ffmpeg", "-y",
        "-ss", str(start_time),
        "-t", str(TOTAL_SECONDS),
        "-i", chosen,
        "-r", "60",
        "-q:v", "2",
        os.path.join(BG_FRAMES_DIR, "frame_%05d.jpg")
    ]
    subprocess.run(cut_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Extracted {TOTAL_FRAMES} background frames in {time.time() - t0:.1f}s!")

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
        
        total_for_worker = len(frame_indices)
        for count, frame_idx in enumerate(frame_indices):
            t = frame_idx / float(FPS)
            await page.evaluate(f"window.renderAt({t})")
            frame_path = os.path.join(FRAMES_DIR, f"frame_{frame_idx:05d}.jpg")
            await page.screenshot(path=frame_path, type="jpeg", quality=92, timeout=60000)
            
            if (count + 1) % 60 == 0 or (count + 1) == total_for_worker:
                print(f"[Worker {worker_id:02d}] {count + 1}/{total_for_worker} frames ({((count + 1)/total_for_worker)*100:.1f}%) | t={t:.2f}s")
                
        await browser.close()

async def render_all():
    t_start = time.time()
    
    # 1. Background frames ready
    extract_smooth_gameplay_frames()

    if os.path.exists(FRAMES_DIR):
        shutil.rmtree(FRAMES_DIR, ignore_errors=True)
    os.makedirs(FRAMES_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs("final_output", exist_ok=True)
    os.makedirs("final_output/snapshots", exist_ok=True)
    
    all_frames = list(range(TOTAL_FRAMES))
    chunk_size = (len(all_frames) + NUM_WORKERS - 1) // NUM_WORKERS
    chunks = [all_frames[i * chunk_size:(i + 1) * chunk_size] for i in range(NUM_WORKERS)]
    
    print(f"\nLaunching {NUM_WORKERS} workers to render {TOTAL_FRAMES} frames (71.44s @ 60 FPS)...")
    tasks = [render_worker(i + 1, chunks[i]) for i in range(NUM_WORKERS)]
    await asyncio.gather(*tasks)
    
    t_render = time.time() - t_start
    print(f"\nAll {TOTAL_FRAMES} frames rendered in {t_render:.1f}s ({TOTAL_FRAMES/t_render:.1f} FPS composite speed).")
    
    # Save key presentation snapshots before cleanup
    snap_indices = [
        (int(1.2 * FPS), "mc_01_hook_redline.jpg"),
        (int(14.2 * FPS), "mc_02_taskmgr_processes.jpg"),
        (int(26.8 * FPS), "mc_03_startup_apps.jpg"),
        (int(44.5 * FPS), "mc_04_chrome_memory_saver.jpg"),
        (int(58.5 * FPS), "mc_05_clean_restart.jpg"),
        (int(69.5 * FPS), "mc_06_subscribe_cta.jpg")
    ]
    for idx, name in snap_indices:
        src = os.path.join(FRAMES_DIR, f"frame_{idx:05d}.jpg")
        if os.path.exists(src):
            shutil.copy2(src, os.path.join("final_output", "snapshots", name))
            print(f"Saved snapshot: final_output/snapshots/{name}")
    
    print("\nEncoding final 60 FPS MP4 with FFmpeg...")
    t_mux = time.time()
    
    mux_cmd = [
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", os.path.join(FRAMES_DIR, "frame_%05d.jpg"),
        "-i", AUDIO_FILE,
        "-c:v", "libx264",
        "-crf", "17",
        "-preset", "fast",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        OUT_MP4
    ]
    
    subprocess.run(mux_cmd, check=True)
    print(f"Encoding completed in {time.time() - t_mux:.1f}s.")
    print(f"Output saved to: {OUT_MP4} ({os.path.getsize(OUT_MP4)/1024/1024:.2f} MB)")
    
    # Copy to final_output
    shutil.copy2(OUT_MP4, FINAL_OUT_MP4)
    print(f"Copied to: {FINAL_OUT_MP4}")
    
    # Clean up temporary frames
    print("Cleaning up temporary render frames...")
    shutil.rmtree(FRAMES_DIR, ignore_errors=True)
    shutil.rmtree(BG_FRAMES_DIR, ignore_errors=True)
        
    print(f"\nTotal pipeline time: {time.time() - t_start:.1f}s. PRODUCTION COMPLETE!")

if __name__ == "__main__":
    asyncio.run(render_all())
