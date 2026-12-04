import cv2
import json
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

CROPPED_DIR = Path("E:/Ez_peter/reference/cropped_2fps")
SCREENS_DIR = Path("E:/Ez_peter/screens")
SCREENS_DIR.mkdir(parents=True, exist_ok=True)

with open("E:/Ez_peter/reference/ocr_cropped_2fps.json", "r", encoding="utf-8-sig") as f:
    ocr_data = json.load(f)
ocr_map = {item["crop_file"]: item for item in ocr_data}

with open("E:/Ez_peter/reference/frame_metrics.json", "r", encoding="utf-8-sig") as f:
    metrics_data = json.load(f)
metrics_map = {item["crop_file"]: item for item in metrics_data}

# Curated distinct screens from reference/windows_tips.mp4
SCREEN_SPECS = [
    {
        "filename": "windows__desktop.png",
        "crop_file": "crop_003.png",
        "detected_path": "Windows > Desktop",
        "status": "CLEAN",
        "notes": "Clean Windows 11 desktop & taskbar",
        "inpaint_rects": [],
        "pii_warnings": []
    },
    {
        "filename": "file-explorer__documents.png",
        "crop_file": "crop_012.png",
        "detected_path": "File Explorer > Documents",
        "status": "CLEAN",
        "notes": "Clean File Explorer before extensions; cursor in blank area inpainted",
        "inpaint_rects": [(430, 330, 465, 370)],
        "pii_warnings": ["File names visible (Budget, Invoice.pdf, Notes, Report, Song, Vacation)"]
    },
    {
        "filename": "file-explorer__view__show.png",
        "crop_file": "crop_020.png",
        "detected_path": "File Explorer > View > Show",
        "status": "DIRTY",
        "notes": "DIRTY: Cursor overlaps 'File name extensions' target & menu is zoomed/cropped",
        "inpaint_rects": [],
        "pii_warnings": []
    },
    {
        "filename": "file-explorer__documents__extensions.png",
        "crop_file": "crop_024.png",
        "detected_path": "File Explorer > Documents (Extensions On)",
        "status": "CLEAN",
        "notes": "Clean File Explorer showing extensions without red creator overlay",
        "inpaint_rects": [],
        "pii_warnings": ["File names visible (Budget.xlsx, Invoice.pdf.exe, Notes.txt, Report.docx, Song.mp3, Vacation.jpg)"]
    },
    {
        "filename": "notepad__grocery-list.png",
        "crop_file": "crop_031.png",
        "detected_path": "Notepad > Grocery list",
        "status": "CLEAN",
        "notes": "Clean Notepad window; cursor in blank area inpainted",
        "inpaint_rects": [(235, 210, 265, 245)],
        "pii_warnings": []
    },
    {
        "filename": "clipboard__turn-on.png",
        "crop_file": "crop_036.png",
        "detected_path": "Clipboard > Turn on",
        "status": "DIRTY",
        "notes": "DIRTY: Creator-added 'Win + V' keycap overlay at bottom",
        "inpaint_rects": [],
        "pii_warnings": []
    },
    {
        "filename": "clipboard__history.png",
        "crop_file": "crop_042.png",
        "detected_path": "Clipboard > History",
        "status": "CLEAN",
        "notes": "Clean Win + V Clipboard history popup",
        "inpaint_rects": [],
        "pii_warnings": ["Phone number (+1 555 0142 2290), URL, and Flight AB 2041 visible"]
    },
    {
        "filename": "start-menu__recommended.png",
        "crop_file": "crop_047.png",
        "detected_path": "Start Menu > Recommended",
        "status": "DIRTY",
        "notes": "DIRTY: Creator-added red highlight box around Recommended section",
        "inpaint_rects": [],
        "pii_warnings": ["Username 'Alex' visible at bottom-left"]
    },
    {
        "filename": "settings__home.png",
        "crop_file": "crop_058.png",
        "detected_path": "Settings > Home",
        "status": "CLEAN",
        "notes": "Clean Settings Home page",
        "inpaint_rects": [],
        "pii_warnings": []
    },
    {
        "filename": "settings__personalization__start.png",
        "crop_file": "crop_056.png",
        "detected_path": "Settings > Personalization > Start",
        "status": "CLEAN",
        "notes": "Clean Personalization > Start toggles; cursor in margin inpainted",
        "inpaint_rects": [(620, 315, 651, 365)],
        "pii_warnings": []
    },
    {
        "filename": "settings__system__for-developers.png",
        "crop_file": "crop_064.png",
        "detected_path": "Settings > System > For developers",
        "status": "CLEAN",
        "notes": "Clean System > For developers (End task toggle); cursor inpainted",
        "inpaint_rects": [(255, 300, 290, 345)],
        "pii_warnings": []
    },
    {
        "filename": "taskbar__end-task.png",
        "crop_file": "crop_069.png",
        "detected_path": "Taskbar > End task",
        "status": "CLEAN",
        "notes": "Clean Taskbar right-click menu showing End task; cursor inpainted",
        "inpaint_rects": [(352, 350, 386, 392)],
        "pii_warnings": []
    }
]

index_entries = []
contact_items = []

for spec in SCREEN_SPECS:
    src_path = CROPPED_DIR / spec["crop_file"]
    img = cv2.imread(str(src_path))

    # Inpaint small cursors in non-target areas if specified
    if spec["inpaint_rects"]:
        mask = np.zeros(img.shape[:2], dtype=np.uint8)
        for (x1, y1, x2, y2) in spec["inpaint_rects"]:
            mask[y1:y2, x1:x2] = 255
        img = cv2.inpaint(img, mask, 5, cv2.INPAINT_TELEA)

    out_path = SCREENS_DIR / spec["filename"]
    cv2.imwrite(str(out_path), img)

    m = metrics_map.get(spec["crop_file"], {})
    o = ocr_map.get(spec["crop_file"], {})
    ui_elements = []
    for line in o.get("lines", []):
        ui_elements.append({
            "text": line.get("text", ""),
            "x": line.get("x", 0),
            "y": line.get("y", 0),
            "w": line.get("w", 0),
            "h": line.get("h", 0)
        })

    entry = {
        "filename": spec["filename"],
        "source_frame": spec["crop_file"],
        "source_timestamp": m.get("timestamp", 0.0),
        "width": int(img.shape[1]),
        "height": int(img.shape[0]),
        "detected_path": spec["detected_path"],
        "status": spec["status"],
        "notes": spec["notes"],
        "pii_warnings": spec["pii_warnings"],
        "ui_elements": ui_elements
    }
    index_entries.append(entry)
    contact_items.append((entry, Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))))

with open(SCREENS_DIR / "index.json", "w", encoding="utf-8") as f:
    json.dump({"screens": index_entries}, f, indent=2)

# Build Contact Sheet (3 columns x 4 rows)
cols, rows = 3, 4
cell_w, cell_h = 460, 350
pad = 24
sheet_w = cols * cell_w + (cols + 1) * pad
sheet_h = 90 + rows * cell_h + (rows + 1) * pad

sheet = Image.new("RGB", (sheet_w, sheet_h), (245, 246, 250))
draw = ImageDraw.Draw(sheet)

try:
    font_title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 28)
    font_label = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 16)
    font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 13)
except Exception:
    font_title = ImageFont.load_default()
    font_label = ImageFont.load_default()
    font_sub = ImageFont.load_default()

draw.text((pad, 26), "Extracted Windows UI Screen Library — Contact Sheet (12 Screens)", fill=(15, 23, 42), font=font_title)

for idx, (entry, pil_img) in enumerate(contact_items):
    r = idx // cols
    c = idx % cols
    x0 = pad + c * (cell_w + pad)
    y0 = 90 + pad + r * (cell_h + pad)

    # Card background
    draw.rounded_rectangle([x0, y0, x0 + cell_w, y0 + cell_h], radius=14, fill=(255, 255, 255), outline=(226, 232, 240), width=2)

    # Thumbnail
    thumb_w = cell_w - 20
    thumb_h = int(thumb_w * (pil_img.height / pil_img.width))
    if thumb_h > 255:
        thumb_h = 255
        thumb_w = int(thumb_h * (pil_img.width / pil_img.height))
    thumb = pil_img.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
    tx = x0 + (cell_w - thumb_w) // 2
    ty = y0 + 10
    sheet.paste(thumb, (tx, ty))

    # Filename & timestamp
    draw.text((x0 + 14, y0 + 275), f"{entry['filename']}", fill=(15, 23, 42), font=font_label)
    draw.text((x0 + 14, y0 + 298), f"t={entry['source_timestamp']}s | {entry['detected_path']}", fill=(100, 116, 139), font=font_sub)

    # Status badge (CLEAN / DIRTY)
    is_clean = entry["status"] == "CLEAN"
    badge_bg = (16, 185, 129) if is_clean else (239, 68, 68)
    draw.rounded_rectangle([x0 + cell_w - 86, y0 + 272, x0 + cell_w - 14, y0 + 296], radius=8, fill=badge_bg)
    draw.text((x0 + cell_w - 76, y0 + 275), entry["status"], fill=(255, 255, 255), font=font_sub)

    # PII warning indicator
    if entry["pii_warnings"]:
        draw.rounded_rectangle([x0 + cell_w - 146, y0 + 272, x0 + cell_w - 92, y0 + 296], radius=8, fill=(245, 158, 11))
        draw.text((x0 + cell_w - 134, y0 + 275), "PII!", fill=(255, 255, 255), font=font_sub)

contact_path = SCREENS_DIR / "contact_sheet.png"
sheet.save(str(contact_path))
print(f"Saved {len(index_entries)} screens, index.json, and {contact_path}")
