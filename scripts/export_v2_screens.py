import cv2
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

CROPPED_DIR = Path("E:/Ez_peter/reference/v2_cropped_2fps")
SCREENS_DIR = Path("E:/Ez_peter/screens")
SCREENS_DIR.mkdir(parents=True, exist_ok=True)

with open("E:/Ez_peter/reference/v2_ocr_cropped.json", "r", encoding="utf-8-sig") as f:
    ocr_map = {x["crop_file"]: x for x in json.load(f)}
with open("E:/Ez_peter/reference/v2_frame_metrics.json", "r", encoding="utf-8-sig") as f:
    metrics_map = {x["crop_file"]: x for x in json.load(f)}

V2_SPECS = [
    {
        "filename": "run__services-msc.png",
        "crop_file": "crop_021.png",
        "detected_path": "Run > services.msc",
        "status": "CLEAN",
        "notes": "Clean Win+R Run dialog with services.msc",
    },
    {
        "filename": "services__geolocation-list.png",
        "crop_file": "crop_029.png",
        "detected_path": "Services > Geolocation Service",
        "status": "CLEAN",
        "notes": "Clean Services list showing Geolocation Service Running",
    },
    {
        "filename": "services__geolocation-properties-running.png",
        "crop_file": "crop_004.png",
        "detected_path": "Services > Geolocation Service > Properties (Running)",
        "status": "CLEAN",
        "notes": "Geolocation Service Properties (lfsvc) Running",
    },
    {
        "filename": "services__geolocation-properties-stopped.png",
        "crop_file": "crop_049.png",
        "detected_path": "Services > Geolocation Service > Properties (Stopped)",
        "status": "CLEAN",
        "notes": "Geolocation Service Properties Stopped",
    },
    {
        "filename": "services__geolocation-disabled.png",
        "crop_file": "crop_076.png",
        "detected_path": "Services > Geolocation Service (Disabled)",
        "status": "CLEAN",
        "notes": "Clean Services list showing Geolocation Service Disabled",
    },
]

index_path = SCREENS_DIR / "index.json"
existing = json.loads(index_path.read_text(encoding="utf-8")) if index_path.exists() else {"screens": []}
existing_by_name = {s["filename"]: s for s in existing["screens"]}

contact_items = []
for spec in V2_SPECS:
    img = cv2.imread(str(CROPPED_DIR / spec["crop_file"]))
    cv2.imwrite(str(SCREENS_DIR / spec["filename"]), img)
    m = metrics_map.get(spec["crop_file"], {})
    o = ocr_map.get(spec["crop_file"], {})
    ui_elements = [
        {"text": l.get("text", ""), "x": l.get("x", 0), "y": l.get("y", 0), "w": l.get("w", 0), "h": l.get("h", 0)}
        for l in o.get("lines", [])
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
        "ui_elements": ui_elements,
    }
    existing_by_name[spec["filename"]] = entry
    contact_items.append((entry, Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))))

index_path.write_text(json.dumps({"screens": list(existing_by_name.values())}, indent=2), encoding="utf-8")

# Build Contact Sheet V2 (3x2 grid)
cols, rows = 3, 2
cell_w, cell_h, pad = 440, 420, 24
sheet = Image.new("RGB", (cols * cell_w + (cols + 1) * pad, 90 + rows * cell_h + (rows + 1) * pad), (245, 246, 250))
draw = ImageDraw.Draw(sheet)
try:
    font_title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
    font_label = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 15)
    font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 13)
except Exception:
    font_title = font_label = font_sub = ImageFont.load_default()

draw.text((pad, 28), "Uploaded Video 2 (Geolocation Privacy) — Extracted Screens (5 Screens)", fill=(15, 23, 42), font=font_title)
for idx, (entry, pil_img) in enumerate(contact_items):
    r, c = idx // cols, idx % cols
    x0, y0 = pad + c * (cell_w + pad), 90 + pad + r * (cell_h + pad)
    draw.rounded_rectangle([x0, y0, x0 + cell_w, y0 + cell_h], radius=14, fill=(255, 255, 255), outline=(226, 232, 240), width=2)
    thumb = pil_img.resize((330, 330), Image.Resampling.LANCZOS)
    sheet.paste(thumb, (x0 + (cell_w - 330) // 2, y0 + 12))
    draw.text((x0 + 14, y0 + 352), entry["filename"], fill=(15, 23, 42), font=font_label)
    draw.text((x0 + 14, y0 + 376), f"t={entry['source_timestamp']}s | {entry['detected_path']}", fill=(100, 116, 139), font=font_sub)
    draw.rounded_rectangle([x0 + cell_w - 82, y0 + 350, x0 + cell_w - 14, y0 + 372], radius=8, fill=(16, 185, 129))
    draw.text((x0 + cell_w - 72, y0 + 353), "CLEAN", fill=(255, 255, 255), font=font_sub)

cs_path = SCREENS_DIR / "contact_sheet_v2.png"
sheet.save(str(cs_path))
print(f"Saved {len(contact_items)} v2 screens and {cs_path}")
