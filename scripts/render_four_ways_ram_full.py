import asyncio
import os
import shutil
import subprocess
import time
from pathlib import Path
from playwright.async_api import async_playwright

TOTAL_SECONDS = 71.44
FPS = 60
TOTAL_FRAMES = int(round(TOTAL_SECONDS * FPS))  # 4,286 frames
NUM_WORKERS = 12

FRAMES_DIR = "frames_four_ways_full"
OUT_DIR = "output"
OUT_MP4 = os.path.join(OUT_DIR, "four_ways_to_free_up_ram.mp4")
AUDIO_FILE = "audio/master_four_ways_ram.wav"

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
        
        total_for_worker = len(frame_indices)
        for count, frame_idx in enumerate(frame_indices):
            t = frame_idx / float(FPS)
            await page.evaluate(f"window.renderAt({t})")
            frame_path = os.path.join(FRAMES_DIR, f"frame_{frame_idx:05d}.jpg")
            await page.screenshot(path=frame_path, type="jpeg", quality=95)
            
            if (count + 1) % 50 == 0 or (count + 1) == total_for_worker:
                print(f"[Worker {worker_id:02d}] {count + 1}/{total_for_worker} frames ({((count + 1)/total_for_worker)*100:.1f}%) | t={t:.2f}s")
                
        await browser.close()

async def render_all():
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
            
    print(f"=== Starting 60 FPS Master Video Render ===")
    print(f"Output: {OUT_MP4}")
    print(f"Duration: {TOTAL_SECONDS:.2f}s | FPS: {FPS} | Total Frames: {TOTAL_FRAMES}")
    print(f"Workers: {len(tasks)} (using {NUM_WORKERS} logical cores)")
    print("-----------------------------------------------------------------")
    
    start_time = time.time()
    await asyncio.gather(*tasks)
    render_dur = time.time() - start_time
    print("-----------------------------------------------------------------")
    print(f"All {TOTAL_FRAMES} frames rendered in {render_dur:.1f}s ({render_dur/60:.2f} min)!")
    
    print(f"\nMuxing 60 FPS video + audio into {OUT_MP4}...")
    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", os.path.join(FRAMES_DIR, "frame_%05d.jpg"),
        "-i", AUDIO_FILE,
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-crf", "18",
        "-preset", "fast",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        "-t", f"{TOTAL_SECONDS:.3f}",
        OUT_MP4
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("FFmpeg error:", res.stderr)
        return False
        
    shutil.rmtree(FRAMES_DIR, ignore_errors=True)
    total_time = time.time() - start_time
    print(f"COMPLETE: Master video successfully rendered to {OUT_MP4} in {total_time:.1f}s ({total_time/60:.2f} min)!")
    return True

if __name__ == "__main__":
    asyncio.run(render_all())
