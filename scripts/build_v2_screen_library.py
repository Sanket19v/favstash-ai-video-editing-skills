import cv2
import json
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

CROPPED_DIR = Path("E:/Ez_peter/reference/v2_cropped_2fps")
SCREENS_DIR = Path("E:/Ez_peter/screens_v2")
SCREENS_DIR.mkdir(parents=True, exist_ok=True)

with open("E:/Ez_peter/reference/v2_ocr_cropped.json", "r", encoding="utf-8-sig") as f:
    ocr_map = {item["crop_file"]: item for item in json.load(f)}

with open("E:/Ez_peter/reference/v2_frame_metrics.json", "r", encoding="utf-8-sig") as f:
    metrics_map = {item["crop_file"]: item for item in json.load(f)}

V2_SPECS = [
    {
        "filename": "run__services-msc.png",
        "crop_file": "crop_021.png",
        "detected_path": "Win + R > Run > services.msc",
        "status": "CLEAN",
        "notes": "Clean Run dialog with services.msc",
        "inpaint_rects": []
    },
    {
        "filename": "services__geolocation-running.png",
        "crop_file": "crop_029.png",
        "detected_path": "Services > Geolocation Service (Running)",
        "status": "CLEAN",
        "notes": "Clean Services list showing Geolocation Service Running; cursor above inpainted",
        "inpaint_rects": [(418, 430, 462, 495)]
    },
    {
        "filename": "services__geolocation-properties-stop.png",
        "crop_file": "crop_039.png",
        "detected_path": "Geolocation Service Properties > Stop",
        "status": "CLEAN",
        "notes": "Clean Properties dialog (Running / Stop); cursor below Stop inpainted",
        "inpaint_rects": [(225, 505, 275, 565)]
    },
    {
        "filename": "services__geolocation-startup-disabled.png",
        "crop_file": "crop_055.png",
        "detected_path": "Geolocation Service Properties > Startup type > Disabled",
        "status": "CLEAN",
        "notes": "Clean Startup type dropdown selecting Disabled; cursor below inpainted",
        "inpaint_rects": [(305, 435, 352, 495)]
    },
    {
        "filename": "services__geolocation-disabled.png",
        "crop_file": "crop_080.png",
        "detected_path": "Services > Geolocation Service (Disabled)",
        "status": "CLEAN",
        "notes": "Clean Services list confirming Geolocation Service Disabled",
        "inpaint_rects": []
    }
]

entries = []
thumbs = []

for spec in V2_SPECS:
    img = cv2.imread(str(CROPPED_DIR / spec["crop_file"]))
    if spec["inpaint_rects"]:
        mask = np.zeros(img.shape[:2], dtype=np.uint8)
        for (x1, y1, x2, y2) in spec["inpaint_rects"]:
            mask[y1:y2, x1:x2] = 255
        img = cv2.inpaint(img, mask, 5, cv2.INPAINT_TELEA)

    out_path = SCREENS_DIR / spec["filename"]
    cv2.imwrite(str(out_path), img)

    m = metrics_map.get(spec["crop_file"], {})
    o = ocr_map.get(spec["crop_file"], {})
    ui_elements = [
        {"text": ln.get("text", ""), "x": ln.get("x", 0), "y": ln.get("y", 0), "w": ln.get("w", 0), "h": ln.get("h", 0)}
        for ln in o.get("lines", [])
    ]

    entry = {
        "filename": spec["filename"],
        "source_frame": spec["crop_file"],
        "source_timestamp": m.get("timestamp", 0.0),
        "width": int(img.shape[1]),
        "height": int(img.shape[0]),
        "detected_path": spec["detected_path"],
        "status": spec["status"],
        "notes": spec["notes"],
        "pii_warnings": [],
        "ui_elements": ui_elements
    }
    entries.append(entry)
    thumbs.append((entry, Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))))

with open(SCREENS_DIR / "index.json", "w", encoding="utf-8") as f:
    json.dump({"screens": entries}, f, indent=2)

# Contact sheet (3x2 grid)
cols, rows = 3, 2
cell_w, cell_h = 440, 420
pad = 24
sheet = Image.new("RGB", (cols * cell_w + (cols + 1) * pad, 90 + rows * cell_h + (rows + 1) * pad), (245, 246, 250))
draw = ImageDraw.Draw(sheet)

try:
    font_title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
    font_label = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 15)
    font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 13)
except Exception:
    font_title = font_label = font_sub = ImageFont.load_default()

draw.text((pad, 26), "Uploaded Video 2 (Geolocation Service) — Clean Screen Library", fill=(15, 23, 42), font=font_title)

for idx, (entry, pil_img) in enumerate(thumbs):
    r, c = idx // cols, idx % cols
    x0 = pad + c * (cell_w + pad)
    y0 = 90 + pad + r * (cell_h + pad)
    draw.rounded_rectangle([x0, y0, x0 + cell_w, y0 + cell_h], radius=14, fill=(255, 255, 255), outline=(226, 232, 240), width=2)
    tw = cell_w - 24
    th = min(330, int(tw * (pil_img.height / pil_img.width)))
    tw = int(th * (pil_img.width / pil_img.height))
    thumb = pil_img.resize((tw, th), Image.Resampling.LANCZOS)
    sheet.paste(thumb, (x0 + (cell_w - tw) // 2, y0 + 12))
    draw.text((x0 + 14, y0 + 352), entry["filename"], fill=(15, 23, 42), font=font_label)
    draw.text((x0 + 14, y0 + 375), f"t={entry['source_timestamp']}s | {entry['detected_path']}", fill=(100, 116, 139), font=font_sub)
    draw.rounded_rectangle([x0 + cell_w - 84, y0 + 350, x0 + cell_w - 14, y0 + 374], radius=8, fill=(16, 185, 129))
    draw.text((x0 + cell_w - 72, y0 + 353), "CLEAN", fill=(255, 255, 255), font=font_sub)

sheet.save(str(SCREENS_DIR / "contact_sheet.png"))
print(f"Saved {len(entries)} screens, index.json, and contact_sheet.png in screens_v2/")
