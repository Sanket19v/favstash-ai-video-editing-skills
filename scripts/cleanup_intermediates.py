import glob
import os
import shutil
from pathlib import Path

ROOT = Path("E:/Ez_peter")

DIRS_TO_REMOVE = [
    *glob.glob(str(ROOT / "frames*")),
    str(ROOT / "video-engine/assets/bg_frames_ps_win"),
    str(ROOT / "video-engine/assets/bg_frames"),
    str(ROOT / "video-engine/ui_motion/test_snaps"),
    str(ROOT / "reference/frames"),
    str(ROOT / "reference/frames_2fps"),
    str(ROOT / "reference/cropped_2fps"),
    str(ROOT / "reference/v2_frames_2fps"),
    str(ROOT / "reference/v2_cropped_2fps"),
    str(ROOT / "final_output/preview_snaps"),
    str(ROOT / "final_output/ps_win_snaps"),
    str(ROOT / "final_output/ps_geo_snaps"),
    str(ROOT / "output"),
]

FILES_TO_REMOVE = [
    str(ROOT / "final_output/trial_ps_geolocation_60fps.mp4"),
    *glob.glob(str(ROOT / "reference/*.wav")),
    *glob.glob(str(ROOT / "reference/*.json")),
    *glob.glob(str(ROOT / "reference/*.ps1")),
    *glob.glob(str(ROOT / "reference/*.py")),
    *glob.glob(str(ROOT / "reference/*.xml")),
    *glob.glob(str(ROOT / "reference/*.txt")),
]

removed_dirs = []
for d in DIRS_TO_REMOVE:
    p = Path(d)
    if p.exists() and p.is_dir():
        shutil.rmtree(p, ignore_errors=True)
        removed_dirs.append(str(p))

removed_files = []
for f in FILES_TO_REMOVE:
    p = Path(f)
    if p.exists() and p.is_file():
        p.unlink()
        removed_files.append(str(p))

print(f"Removed {len(removed_dirs)} directories and {len(removed_files)} intermediate files.")
print("\nRemaining files in E:\\Ez_peter\\final_output:")
for item in sorted((ROOT / "final_output").iterdir()):
    size_mb = item.stat().st_size / (1024 * 1024)
    print(f"  - {item.name} ({size_mb:.2f} MB)")
