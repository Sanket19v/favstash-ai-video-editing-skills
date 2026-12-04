import json

with open("E:/Ez_peter/reference/frame_metrics.json", "r", encoding="utf-8-sig") as f:
    metrics = json.load(f)

with open("E:/Ez_peter/reference/ocr_cropped_2fps.json", "r", encoding="utf-8-sig") as f:
    ocr_data = json.load(f)

ocr_map = {item["crop_file"]: item for item in ocr_data}

for m in metrics:
    o = ocr_map.get(m["crop_file"], {})
    txt = o.get("text", "").replace("\n", " | ")[:85]
    print(f"{m['frame_idx']:02d} ({m['timestamp']:4.1f}s) | shp={m['sharpness']:6.1f} | dp={m['diff_prev']:5.1f} dn={m['diff_next']:5.1f} | red={m['red_overlay_pixels']:4d} | {txt}")
