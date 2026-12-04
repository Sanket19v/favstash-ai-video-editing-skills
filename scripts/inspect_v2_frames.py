import cv2
import json
import numpy as np
from pathlib import Path

FRAMES_DIR = Path("E:/Ez_peter/reference/v2_frames_2fps")
CROPPED_DIR = Path("E:/Ez_peter/reference/v2_cropped_2fps")
CROPPED_DIR.mkdir(parents=True, exist_ok=True)

files = sorted(FRAMES_DIR.glob("frame_*.jpg"))
metrics = []
crops = []

for i, f in enumerate(files):
    img = cv2.imread(str(f))
    h, w, _ = img.shape
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Detect non-black letterbox top/bottom rows
    row_means = np.mean(gray, axis=1)
    non_black = np.where(row_means > 12)[0]
    y1 = int(non_black.min()) if len(non_black) else 240
    y2 = int(non_black.max()) if len(non_black) else 1040

    crop = img[y1:y2, 0:w]
    crop_path = CROPPED_DIR / f"crop_{i+1:03d}.png"
    cv2.imwrite(str(crop_path), crop)

    crop_gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    sharpness = float(cv2.Laplacian(crop_gray, cv2.CV_64F).var())
    crops.append(crop)

    metrics.append({
        "idx": i + 1,
        "timestamp": round(i * 0.5, 2),
        "crop_file": crop_path.name,
        "w": int(crop.shape[1]),
        "h": int(crop.shape[0]),
        "sharpness": round(sharpness, 1)
    })

for i in range(len(metrics)):
    if i > 0 and crops[i].shape == crops[i-1].shape:
        dp = float(np.mean(cv2.absdiff(crops[i], crops[i-1])))
    else:
        dp = 99.0
    metrics[i]["diff_prev"] = round(dp, 2)

with open("E:/Ez_peter/reference/v2_metrics.json", "w", encoding="utf-8") as f:
    json.dump(metrics, f, indent=2)

# Print summary of key distinct frames (where diff_prev > 5 or every 5th frame)
for m in metrics:
    if m["diff_prev"] > 4.0 or m["idx"] in (1, 10, 20, 30, 40, 50, 60, 70, 80):
        print(f"{m['idx']:02d} ({m['timestamp']:4.1f}s) | {m['w']}x{m['h']} | shp={m['sharpness']:6.1f} | dp={m['diff_prev']:5.2f}")
