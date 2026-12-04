import cv2
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REF = Path("E:/Ez_peter/reference/ez_batch_1")
OUT_DIR = Path("E:/Ez_peter/screens_ez_batch1")
OUT_DIR.mkdir(parents=True, exist_ok=True)

SPECS = [
    ("vid1_dism", "crop_015.png", "vid1__cmd-admin.png", "Start > Command Prompt > Run as admin", "DIRTY", "Creator red highlight box around Run as administrator -> Use MOCK", []),
    ("vid1_dism", "crop_021.png", "vid1__dism-terminal.png", "CMD > DISM /RestoreHealth", "DIRTY", "Creator red boxes & caption overlap -> Use Terminal Typing MOCK", []),
    ("vid2_cpu", "crop_007.png", "vid2__taskmgr-cpu100.png", "Task Manager > Performance > CPU 100%", "CLEAN", "Clean Task Manager CPU 100% graph", []),
    ("vid2_cpu", "crop_024.png", "vid2__msconfig-general.png", "System Configuration > General > Selective startup", "CLEAN", "Clean msconfig General tab", []),
    ("vid2_cpu", "crop_033.png", "vid2__msconfig-services.png", "System Configuration > Services > Hide Microsoft", "CLEAN", "Clean msconfig Services tab", []),
    ("vid2_cpu", "crop_090.png", "vid2__devmgr-hpet.png", "Device Manager > System devices > HPET > Disable", "CLEAN", "Clean Device Manager HPET Disable menu", ["PC name 'DESKTOP-7Q4F8PL' visible"]),
    ("vid3_keyboard", "crop_012.png", "vid3__mouse-keys.png", "Settings > Accessibility > Mouse keys", "CLEAN", "Clean Mouse keys toggle screen", []),
    ("vid3_keyboard", "crop_024.png", "vid3__shift-f10-menu.png", "Desktop > Shift + F10 Context Menu", "CLEAN", "Clean Desktop context menu", []),
    ("vid3_keyboard", "crop_035.png", "vid3__win-a-quicksettings.png", "Quick Settings > Wi-Fi & Volume", "CLEAN", "Clean Quick Settings flyout", []),
    ("vid3_keyboard", "crop_044.png", "vid3__win-x-shutdown.png", "Win + X > Shut down or sign out", "CLEAN", "Clean Win+X power menu", []),
]

ocr_cache = {}
metrics_cache = {}
for slug in ["vid1_dism", "vid2_cpu", "vid3_keyboard"]:
    ocr_cache[slug] = {x["file"]: x for x in json.loads((REF / f"{slug}_ocr.json").read_text(encoding="utf-8-sig"))}
    metrics_cache[slug] = {x["file"]: x for x in json.loads((REF / f"{slug}_metrics.json").read_text(encoding="utf-8-sig"))}

entries = []
thumbs = []
for slug, crop_file, out_name, path_str, status, notes, pii in SPECS:
    img = cv2.imread(str(REF / f"{slug}_cropped" / crop_file))
    cv2.imwrite(str(OUT_DIR / out_name), img)
    o = ocr_cache[slug].get(crop_file, {})
    m = metrics_cache[slug].get(crop_file, {})
    entry = {
        "filename": out_name,
        "source_video": slug,
        "source_timestamp": m.get("ts", 0.0),
        "width": int(img.shape[1]),
        "height": int(img.shape[0]),
        "detected_path": path_str,
        "status": status,
        "notes": notes,
        "pii_warnings": pii,
        "ui_elements": o.get("lines", [])
    }
    entries.append(entry)
    thumbs.append((entry, Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))))

(OUT_DIR / "index.json").write_text(json.dumps({"screens": entries}, indent=2), encoding="utf-8")

# Contact sheet (2 cols x 5 rows)
cols, rows = 2, 5
cw, ch, pad = 540, 360, 24
sheet = Image.new("RGB", (cols*cw + (cols+1)*pad, 90 + rows*ch + (rows+1)*pad), (245, 246, 250))
draw = ImageDraw.Draw(sheet)
try:
    ft = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
    fl = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 16)
    fs = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 13)
except Exception:
    ft = fl = fs = ImageFont.load_default()

draw.text((pad, 26), "EZ Batch 1 (Videos 1-3) — Extracted Screen Library Contact Sheet", fill=(15,23,42), font=ft)
for idx, (entry, pimg) in enumerate(thumbs):
    r, c = idx // cols, idx % cols
    x0, y0 = pad + c*(cw+pad), 90 + pad + r*(ch+pad)
    draw.rounded_rectangle([x0, y0, x0+cw, y0+ch], radius=14, fill=(255,255,255), outline=(226,232,240), width=2)
    th = min(265, int((cw-24)*(pimg.height/pimg.width)))
    tw = int(th*(pimg.width/pimg.height))
    sheet.paste(pimg.resize((tw, th), Image.Resampling.LANCZOS), (x0+(cw-tw)//2, y0+12))
    draw.text((x0+14, y0+290), entry["filename"], fill=(15,23,42), font=fl)
    draw.text((x0+14, y0+315), f"{entry['source_video']} t={entry['source_timestamp']}s | {entry['detected_path']}", fill=(100,116,139), font=fs)
    bg = (16,185,129) if entry["status"] == "CLEAN" else (239,68,68)
    draw.rounded_rectangle([x0+cw-86, y0+288, x0+cw-14, y0+312], radius=8, fill=bg)
    draw.text((x0+cw-76, y0+291), entry["status"], fill=(255,255,255), font=fs)
    if entry["pii_warnings"]:
        draw.rounded_rectangle([x0+cw-144, y0+288, x0+cw-92, y0+312], radius=8, fill=(245,158,11))
        draw.text((x0+cw-132, y0+291), "PII!", fill=(255,255,255), font=fs)

sheet.save(str(OUT_DIR / "contact_sheet.png"))
print(f"Saved {len(entries)} screens and contact_sheet.png in screens_ez_batch1/")
