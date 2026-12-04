import asyncio
import os
import shutil
import subprocess
import time
from pathlib import Path
from playwright.async_api import async_playwright

TOTAL_SECONDS = 82.19
FPS = 60
TOTAL_FRAMES = int(round(TOTAL_SECONDS * FPS))  # 4,931 frames
NUM_WORKERS = 8

FRAMES_DIR = "frames_refactored_final"
OUT_DIR = "output"
OUT_MP4 = os.path.join(OUT_DIR, "final_video.mp4")
AUDIO_FILE = "audio/final_soundtrack.wav"

async def render_worker(worker_id: int, frame_indices: list):
    html_path = Path("video-engine/refactored_video_engine.html").resolve().as_uri()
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
            frame_path = os.path.join(FRAMES_DIR, f"frame_{frame_idx:05d}.jpg")
            if os.path.exists(frame_path) and os.path.getsize(frame_path) > 1000:
                continue
                
            t = frame_idx / float(FPS)
            await page.evaluate(f"window.renderAt({t})")
            await page.screenshot(path=frame_path, type="jpeg", quality=95, timeout=60000)
            
            if (count + 1) % 100 == 0 or (count + 1) == total_for_worker:
                print(f"[Worker {worker_id:02d}] {count + 1}/{total_for_worker} frames ({((count + 1)/total_for_worker)*100:.1f}%) | t={t:.2f}s")
                
        await browser.close()

async def render_all():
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
            
    print(f"=== Rendering Final 60 FPS Master Video ===")
    print(f"Output: {OUT_MP4}")
    print(f"Duration: {TOTAL_SECONDS:.2f}s | FPS: {FPS} | Total Frames: {TOTAL_FRAMES}")
    print(f"Workers: {len(tasks)} (8 parallel Chromium workers)")
    print("-----------------------------------------------------------------")
    
    start_time = time.time()
    await asyncio.gather(*tasks)
    render_dur = time.time() - start_time
    print("-----------------------------------------------------------------")
    print(f"All {TOTAL_FRAMES} frames rendered in {render_dur:.1f}s ({render_dur/60:.2f} min)!")
    
    # Check for any missing frames
    missing = [i for i in range(TOTAL_FRAMES) if not os.path.exists(os.path.join(FRAMES_DIR, f"frame_{i:05d}.jpg"))]
    if missing:
        print(f"Warning: {len(missing)} missing frames found. Doing quick retry sweep...")
        retry_worker_id = 99
        await render_worker(retry_worker_id, missing)
        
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
    file_size_mb = os.path.getsize(OUT_MP4) / (1024 * 1024)
    print(f"COMPLETE: {OUT_MP4} rendered successfully! ({file_size_mb:.2f} MB, {TOTAL_SECONDS}s @ 60 FPS)")
    return True

if __name__ == "__main__":
    asyncio.run(render_all())
