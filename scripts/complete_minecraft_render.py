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
NUM_WORKERS = 6

FRAMES_DIR = "frames_minecraft_full"
OUT_DIR = "output"
OUT_MP4 = os.path.join(OUT_DIR, "four_ways_to_free_up_ram_minecraft_60fps.mp4")
AUDIO_FILE = "audio/master_four_ways_ram.wav"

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
            await page.screenshot(path=frame_path, type="jpeg", quality=95, timeout=60000)
            
            if (count + 1) % 50 == 0 or (count + 1) == total_for_worker:
                print(f"[Worker {worker_id:02d}] {count + 1}/{total_for_worker} frames ({((count + 1)/total_for_worker)*100:.1f}%)")
                
        await browser.close()

async def finish_render():
    os.makedirs(FRAMES_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    
    missing = [i for i in range(TOTAL_FRAMES) if not os.path.exists(os.path.join(FRAMES_DIR, f"frame_{i:05d}.jpg"))]
    print(f"Missing frames to render: {len(missing)} out of {TOTAL_FRAMES}")
    
    if missing:
        chunk_size = (len(missing) + NUM_WORKERS - 1) // NUM_WORKERS
        tasks = []
        for w_id in range(NUM_WORKERS):
            chunk = missing[w_id * chunk_size : (w_id + 1) * chunk_size]
            if chunk:
                tasks.append(render_worker(w_id, chunk))
                
        t0 = time.time()
        await asyncio.gather(*tasks)
        print(f"Missing frames rendered in {time.time() - t0:.2f}s!")
        
    # Verify all frames exist
    still_missing = [i for i in range(TOTAL_FRAMES) if not os.path.exists(os.path.join(FRAMES_DIR, f"frame_{i:05d}.jpg"))]
    if still_missing:
        print(f"ERROR: Still missing {len(still_missing)} frames!")
        return False
        
    print(f"All {TOTAL_FRAMES} frames are ready! Muxing into {OUT_MP4}...")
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
    print(f"SUCCESS! Master video generated at {OUT_MP4} ({file_size_mb:.2f} MB)")
    return True

if __name__ == "__main__":
    asyncio.run(finish_render())
