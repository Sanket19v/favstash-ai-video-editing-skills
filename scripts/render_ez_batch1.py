import asyncio
import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from playwright.async_api import async_playwright

FPS = 60
NUM_WORKERS = 12
GAMEPLAY = r"C:\videolab\assets\gameplays\Minecraft Parkour Gameplay NO COPYRIGHT (Vertical)(1080P_60FPS)_4.mp4"
BG_DIR = "E:/Ez_peter/video-engine/assets/bg_frames_ez_batch1"
OUT_FOLDER = "E:/Ez_peter/ez_batch_1_output"

JOBS = [
    ("01_dism", "01_dism_system_repair_60fps.mp4"),
    ("02_cpu", "02_fix_high_cpu_60fps.mp4"),
    ("03_keyboard", "03_4_keyboard_moves_60fps.mp4"),
]

def extract_shared_bg(max_dur):
    total_bg = int(round(max_dur * FPS)) + 30
    os.makedirs(BG_DIR, exist_ok=True)
    print(f"Extracting {total_bg} shared 60fps Minecraft background frames...")
    subprocess.run([
        "ffmpeg", "-y", "-ss", "20.0", "-t", f"{max_dur + 0.6:.2f}",
        "-i", GAMEPLAY, "-r", "60", "-q:v", "3", os.path.join(BG_DIR, "frame_%05d.jpg")
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

async def worker(wid, indices, uri, frames_dir):
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True, args=["--disable-background-timer-throttling", "--disable-gpu", "--no-sandbox"])
        page = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        await page.goto(uri, wait_until="networkidle")
        for idx in indices:
            await page.evaluate(f"window.renderAt({idx / float(FPS):.4f})")
            await page.screenshot(path=os.path.join(frames_dir, f"frame_{idx:05d}.jpg"), type="jpeg", quality=92)
        await b.close()

def render_job(vid_key, out_name):
    cap = json.loads(Path(f"E:/Ez_peter/video-engine/ez_{vid_key}_captions.json").read_text(encoding="utf-8"))
    dur = cap["total_duration"]
    total_frames = int(round(dur * FPS))
    frames_dir = f"E:/Ez_peter/frames_ez_{vid_key}"
    os.makedirs(frames_dir, exist_ok=True)
    uri = Path(f"E:/Ez_peter/video-engine/ez_{vid_key}.html").resolve().as_uri()

    all_idx = list(range(total_frames))
    chunk = (total_frames + NUM_WORKERS - 1) // NUM_WORKERS
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    t0 = time.time()
    print(f"\nRendering {vid_key}: {total_frames} frames ({dur:.2f}s @ 60fps)...")
    loop.run_until_complete(asyncio.gather(*[
        worker(w, all_idx[w*chunk:(w+1)*chunk], uri, frames_dir)
        for w in range(NUM_WORKERS) if all_idx[w*chunk:(w+1)*chunk]
    ]))
    loop.close()
    print(f"Rendered {vid_key} in {time.time()-t0:.1f}s")

    out_mp4 = os.path.join(OUT_FOLDER, out_name)
    subprocess.run([
        "ffmpeg", "-y", "-r", "60",
        "-i", os.path.join(frames_dir, "frame_%05d.jpg"),
        "-i", f"E:/Ez_peter/audio/master_ez_{vid_key}.wav",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", out_mp4
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    shutil.rmtree(frames_dir, ignore_errors=True)
    print(f"Saved & cleaned temp frames: {out_mp4}")

def main():
    os.makedirs(OUT_FOLDER, exist_ok=True)
    max_dur = max(json.loads(Path(f"E:/Ez_peter/video-engine/ez_{k}_captions.json").read_text(encoding="utf-8"))["total_duration"] for k, _ in JOBS)
    extract_shared_bg(max_dur)
    for vid_key, out_name in JOBS:
        render_job(vid_key, out_name)
    shutil.rmtree(BG_DIR, ignore_errors=True)
    for sub in ["vid1_dism_frames_2fps", "vid1_dism_cropped", "vid2_cpu_frames_2fps", "vid2_cpu_cropped", "vid3_keyboard_frames_2fps", "vid3_keyboard_cropped"]:
        shutil.rmtree(f"E:/Ez_peter/reference/ez_batch_1/{sub}", ignore_errors=True)
    print("\nALL 3 VIDEOS COMPLETE & TEMP FRAMES CLEANED!")

if __name__ == "__main__":
    main()
