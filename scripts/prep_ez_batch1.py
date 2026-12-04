import glob
import json
import os
import shutil
import subprocess
from pathlib import Path

SRC_DIR = Path("C:/Users/Sanket/Desktop/EZ")
REF_DIR = Path("E:/Ez_peter/reference/ez_batch_1")
REF_DIR.mkdir(parents=True, exist_ok=True)
Path("E:/Ez_peter/ez_batch_1_output").mkdir(parents=True, exist_ok=True)

TARGETS = [
    ("vid1_dism", "Apps freezing*"),
    ("vid2_cpu", "Is your Windows PC*"),
    ("vid3_keyboard", "Mouse just died*"),
]

info = {}
for slug, pattern in TARGETS:
    matches = list(SRC_DIR.glob(pattern))
    if not matches:
        print(f"MISSING: {pattern}")
        continue
    src = matches[0]
    dst = REF_DIR / f"{slug}.mp4"
    shutil.copy2(src, dst)

    frames_dir = REF_DIR / f"{slug}_frames_2fps"
    frames_dir.mkdir(parents=True, exist_ok=True)
    wav_path = REF_DIR / f"{slug}_audio.wav"

    probe = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-show_entries", "stream=width,height", "-of", "json", str(dst)])
    pjson = json.loads(probe)

    subprocess.run(["ffmpeg", "-y", "-i", str(dst), "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1", str(wav_path)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-y", "-i", str(dst), "-vf", "fps=2", "-q:v", "2", str(frames_dir / "frame_%03d.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    n_frames = len(list(frames_dir.glob("frame_*.jpg")))
    info[slug] = {
        "source_name": src.name,
        "duration": float(pjson["format"]["duration"]),
        "width": pjson["streams"][0]["width"],
        "height": pjson["streams"][0]["height"],
        "frames_2fps": n_frames
    }
    print(f"{slug}: {info[slug]['duration']:.2f}s, {info[slug]['width']}x{info[slug]['height']}, {n_frames} frames")

with open(REF_DIR / "batch1_info.json", "w", encoding="utf-8") as f:
    json.dump(info, f, indent=2)
