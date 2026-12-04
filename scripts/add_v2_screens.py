import cv2
import json
import numpy as np
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

V2_CROPPED = Path("E:/Ez_peter/reference/v2_cropped_2fps")
SCREENS_DIR = Path("E:/Ez_peter/screens")
SCREENS_DIR.mkdir(parents=True, exist_ok=True)

V2_SPECS = [
    {
        "filename": "run__services-msc.png",
        "crop_file": "crop_020.png",
        "timestamp": 9.5,
        "detected_path": "Run > services.msc",
        "status": "CLEAN",
        "notes": "Clean Windows Run dialog typing services.msc",
        "inpaint_rects": []
    },
    {
        "filename": "services__geolocation-list.png",
        "crop_file": "crop_030.png",
        "timestamp": 14.5,
        "detected_path": "Services > Geolocation Service",
        "status": "CLEAN",
        "notes": "Services list showing Geolocation Service Running; cursor inpainted",
        "inpaint_rects": [(265, 505, 315, 570)]
    },
    {
        "filename": "services__geolocation-properties-running.png",
        "crop_file": "crop_001.png",
        "timestamp": 0.0,
        "detected_path": "Services > Geolocation Service > Properties (Running)",
        "status": "CLEAN",
        "notes": "Geolocation Service Properties (Running, Stop button); cursor inpainted",
        "inpaint_rects": [(220, 445, 275, 510)]
    },
    {
        "filename": "services__geolocation-properties-stopped.png",
        "crop_file": "crop_050.png",
        "timestamp": 24.5,
        "detected_path": "Services > Geolocation Service > Properties (Stopped)",
        "status": "CLEAN",
        "notes": "Geolocation Service Properties (Stopped, Startup type); cursor inpainted",
        "inpaint_rects": [(305, 375, 355, 445)]
    },
    {
        "filename": "services__geolocation-disabled.png",
        "crop_file": "crop_080.png",
        "timestamp": 39.5,
        "detected_path": "Services > Geolocation Service (Disabled)",
        "status": "CLEAN",
        "notes": "Clean Services list with Geolocation Service Disabled",
        "inpaint_rects": []
    }
]

for spec in V2_SPECS:
    img = cv2.imread(str(V2_CROPPED / spec["crop_file"]))
    if spec["inpaint_rects"]:
        mask = np.zeros(img.shape[:2], dtype=np.uint8)
        for (x1, y1, x2, y2) in spec["inpaint_rects"]:
            mask[y1:y2, x1:x2] = 255
        img = cv2.inpaint(img, mask, 5, cv2.INPAINT_TELEA)
    cv2.imwrite(str(SCREENS_DIR / spec["filename"]), img)

# Run Windows OCR on the 5 new screens
ps_script = r"""
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | ? { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($WinRtTask, $ResultType) {
    $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
    $netTask = $asTask.Invoke($null, @($WinRtTask))
    $netTask.Wait(-1) | Out-Null
    $netTask.Result
}
[Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine, Windows.Media.Ocr, ContentType = WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType = WindowsRuntime] | Out-Null

$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
$files = @("run__services-msc.png", "services__geolocation-list.png", "services__geolocation-properties-running.png", "services__geolocation-properties-stopped.png", "services__geolocation-disabled.png")
$out = @{}
foreach ($fn in $files) {
    $p = "E:\Ez_peter\screens\" + $fn
    $file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($p)) ([Windows.Storage.StorageFile])
    $stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    $decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $res = Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
    $lines = @()
    foreach ($line in $res.Lines) {
        $minX = 9999; $minY = 9999; $maxX = 0; $maxY = 0
        foreach ($w in $line.Words) {
            $r = $w.BoundingRect
            if ($r.X -lt $minX) { $minX = $r.X }
            if ($r.Y -lt $minY) { $minY = $r.Y }
            if (($r.X + $r.Width) -gt $maxX) { $maxX = $r.X + $r.Width }
            if (($r.Y + $r.Height) -gt $maxY) { $maxY = $r.Y + $r.Height }
        }
        $lines += @{ text = $line.Text; x = [math]::Round($minX,1); y = [math]::Round($minY,1); w = [math]::Round(($maxX-$minX),1); h = [math]::Round(($maxY-$minY),1) }
    }
    $out[$fn] = $lines
    $stream.Dispose()
}
$out | ConvertTo-Json -Depth 5 | Out-File -Encoding utf8 "E:\Ez_peter\reference\v2_ocr_screens.json"
"""
ps_path = Path("E:/Ez_peter/reference/run_v2_ocr.ps1")
ps_path.write_text(ps_script, encoding="utf-8")
subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File", str(ps_path)], check=True)

with open("E:/Ez_peter/reference/v2_ocr_screens.json", "r", encoding="utf-8-sig") as f:
    v2_ocr = json.load(f)

index_path = SCREENS_DIR / "index.json"
with open(index_path, "r", encoding="utf-8") as f:
    idx_data = json.load(f)

existing_map = {s["filename"]: s for s in idx_data["screens"]}
for spec in V2_SPECS:
    fn = spec["filename"]
    existing_map[fn] = {
        "filename": fn,
        "source_frame": spec["crop_file"],
        "source_timestamp": spec["timestamp"],
        "width": 720,
        "height": 720,
        "detected_path": spec["detected_path"],
        "status": spec["status"],
        "notes": spec["notes"],
        "pii_warnings": [],
        "ui_elements": v2_ocr.get(fn, [])
    }

idx_data["screens"] = list(existing_map.values())
with open(index_path, "w", encoding="utf-8") as f:
    json.dump(idx_data, f, indent=2)

# Build V2 Contact Sheet
cols, rows = 3, 2
cell_w, cell_h = 460, 360
pad = 24
sheet = Image.new("RGB", (cols*cell_w + (cols+1)*pad, 90 + rows*cell_h + (rows+1)*pad), (245, 246, 250))
draw = ImageDraw.Draw(sheet)
try:
    f_title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
    f_lbl = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 15)
    f_sub = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 13)
except Exception:
    f_title = f_lbl = f_sub = ImageFont.load_default()

draw.text((pad, 26), "Uploaded Video 2 (Geolocation Service) — Extracted Clean Screens", fill=(15, 23, 42), font=f_title)
for i, spec in enumerate(V2_SPECS):
    r, c = i // cols, i % cols
    x0 = pad + c * (cell_w + pad)
    y0 = 90 + pad + r * (cell_h + pad)
    draw.rounded_rectangle([x0, y0, x0+cell_w, y0+cell_h], radius=14, fill=(255,255,255), outline=(226,232,240), width=2)
    pil_im = Image.open(SCREENS_DIR / spec["filename"]).convert("RGB").resize((260, 260), Image.Resampling.LANCZOS)
    sheet.paste(pil_im, (x0 + (cell_w - 260)//2, y0 + 12))
    draw.text((x0 + 14, y0 + 286), spec["filename"], fill=(15, 23, 42), font=f_lbl)
    draw.text((x0 + 14, y0 + 310), f"t={spec['timestamp']}s | {spec['detected_path']}", fill=(100, 116, 139), font=f_sub)
    draw.rounded_rectangle([x0+cell_w-86, y0+284, x0+cell_w-14, y0+308], radius=8, fill=(16, 185, 129))
    draw.text((x0+cell_w-76, y0+287), "CLEAN", fill=(255,255,255), font=f_sub)

cs_v2 = SCREENS_DIR / "contact_sheet_v2.png"
sheet.save(str(cs_v2))
print(f"Added {len(V2_SPECS)} screens to index.json and saved {cs_v2}")
