import cv2
import json
import numpy as np
from pathlib import Path

FRAMES_DIR = Path("E:/Ez_peter/reference/v2_frames_2fps")
CROPPED_DIR = Path("E:/Ez_peter/reference/v2_cropped_2fps")
CROPPED_DIR.mkdir(parents=True, exist_ok=True)

files = sorted(FRAMES_DIR.glob("frame_*.jpg"))
sample = cv2.imread(str(files[0]))
g0 = cv2.cvtColor(sample, cv2.COLOR_BGR2GRAY)
rows = np.where(g0.mean(axis=1) > 15)[0]
Y1, Y2 = int(rows.min()), int(rows.max()) + 1
print(f"Detected UI vertical band: Y1={Y1}, Y2={Y2}, width={sample.shape[1]}, height={Y2-Y1}")

crops = []
metrics = []
for i, f in enumerate(files):
    img = cv2.imread(str(f))
    crop = img[Y1:Y2, :]
    cpath = CROPPED_DIR / f"crop_{i+1:03d}.png"
    cv2.imwrite(str(cpath), crop)

    cg = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    sharp = float(cv2.Laplacian(cg, cv2.CV_64F).var())
    crops.append(cg)
    metrics.append({
        "frame_idx": i + 1,
        "timestamp": round(i * 0.5, 2),
        "crop_file": cpath.name,
        "sharpness": round(sharp, 2)
    })

for i in range(len(metrics)):
    dp = float(np.mean(cv2.absdiff(crops[i], crops[i-1]))) if i > 0 else 0.0
    dn = float(np.mean(cv2.absdiff(crops[i], crops[i+1]))) if i < len(crops) - 1 else 0.0
    metrics[i]["diff_prev"] = round(dp, 2)
    metrics[i]["diff_next"] = round(dn, 2)

with open("E:/Ez_peter/reference/v2_frame_metrics.json", "w", encoding="utf-8") as f:
    json.dump(metrics, f, indent=2)
print(f"Processed {len(metrics)} cropped frames.")
