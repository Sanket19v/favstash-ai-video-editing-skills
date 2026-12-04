import cv2
import json
import numpy as np
import os
from pathlib import Path

FRAMES_DIR = Path("E:/Ez_peter/reference/frames_2fps")
CROPPED_DIR = Path("E:/Ez_peter/reference/cropped_2fps")
CROPPED_DIR.mkdir(parents=True, exist_ok=True)

# Laptop inner screen bounds in 720x1280
X1, Y1, X2, Y2 = 34, 472, 685, 878  # 651 x 406 clean interior

files = sorted(FRAMES_DIR.glob("frame_*.jpg"))
crops = []
metrics = []

for i, f in enumerate(files):
    img = cv2.imread(str(f))
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Check if laptop bezel is intact (dark pixels at bezel lines)
    top_bezel_mean = float(np.mean(gray[460:468, 100:620]))
    bot_bezel_mean = float(np.mean(gray[882:888, 100:620]))
    left_bezel_mean = float(np.mean(gray[500:850, 24:30]))
    right_bezel_mean = float(np.mean(gray[500:850, 690:696]))
    bezel_intact = (top_bezel_mean < 40 and bot_bezel_mean < 45 and left_bezel_mean < 40 and right_bezel_mean < 40)

    crop = img[Y1:Y2, X1:X2]
    crop_path = CROPPED_DIR / f"crop_{i+1:03d}.png"
    # Save 2x upscaled version for crisp OCR as well, or save native
    cv2.imwrite(str(crop_path), crop)

    crop_gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    sharpness = float(cv2.Laplacian(crop_gray, cv2.CV_64F).var())

    # Detect bright red creator overlay (e.g. "NOT A PDF" red pill/arrow)
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    mask1 = cv2.inRange(hsv, np.array([0, 140, 140]), np.array([10, 255, 255]))
    mask2 = cv2.inRange(hsv, np.array([170, 140, 140]), np.array([180, 255, 255]))
    red_pixels = int(np.sum((mask1 | mask2) > 0))

    crops.append(crop_gray)
    metrics.append({
        "frame_idx": i + 1,
        "timestamp": round(i * 0.5, 2),
        "filename": f.name,
        "crop_file": crop_path.name,
        "bezel_intact": bezel_intact,
        "sharpness": round(sharpness, 2),
        "red_overlay_pixels": red_pixels
    })

# Compute frame-to-frame motion diff
for i in range(len(metrics)):
    diff_prev = float(np.mean(cv2.absdiff(crops[i], crops[i-1]))) if i > 0 else 0.0
    diff_next = float(np.mean(cv2.absdiff(crops[i], crops[i+1]))) if i < len(crops) - 1 else 0.0
    metrics[i]["diff_prev"] = round(diff_prev, 2)
    metrics[i]["diff_next"] = round(diff_next, 2)
    metrics[i]["is_stable"] = (diff_prev < 8.0 or diff_next < 8.0)

with open("E:/Ez_peter/reference/frame_metrics.json", "w", encoding="utf-8") as f:
    json.dump(metrics, f, indent=2)

print(f"Analyzed {len(metrics)} frames. Bezel intact: {sum(1 for m in metrics if m['bezel_intact'])}")
