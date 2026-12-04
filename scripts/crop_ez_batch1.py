import cv2
import json
import numpy as np
from pathlib import Path

REF_DIR = Path("E:/Ez_peter/reference/ez_batch_1")

CROP_BOXES = {
    # (x1, y1, x2, y2) for 720x1280 frames
    "vid1_dism": (110, 82, 602, 498),
    "vid2_cpu": (36, 94, 684, 496),
    "vid3_keyboard": (34, 472, 685, 878),
}

summary = {}
for slug, (x1, y1, x2, y2) in CROP_BOXES.items():
    src_dir = REF_DIR / f"{slug}_frames_2fps"
    out_dir = REF_DIR / f"{slug}_cropped"
    out_dir.mkdir(parents=True, exist_ok=True)
    files = sorted(src_dir.glob("frame_*.jpg"))
    crops = []
    metrics = []
    for i, f in enumerate(files):
        img = cv2.imread(str(f))
        crop = img[y1:y2, x1:x2]
        cpath = out_dir / f"crop_{i+1:03d}.png"
        cv2.imwrite(str(cpath), crop)
        cg = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        sharp = float(cv2.Laplacian(cg, cv2.CV_64F).var())
        crops.append(cg)
        metrics.append({"idx": i + 1, "ts": round(i * 0.5, 2), "file": cpath.name, "sharp": round(sharp, 1)})

    for i in range(len(metrics)):
        dp = float(np.mean(cv2.absdiff(crops[i], crops[i-1]))) if i > 0 else 0.0
        dn = float(np.mean(cv2.absdiff(crops[i], crops[i+1]))) if i < len(crops) - 1 else 0.0
        metrics[i]["dp"] = round(dp, 1)
        metrics[i]["dn"] = round(dn, 1)

    with open(REF_DIR / f"{slug}_metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    summary[slug] = len(metrics)
    print(f"Cropped {slug}: {len(metrics)} frames ({x2-x1}x{y2-y1})")
