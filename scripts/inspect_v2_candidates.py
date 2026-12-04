import json

with open("E:/Ez_peter/reference/v2_frame_metrics.json", "r", encoding="utf-8-sig") as f:
    metrics = json.load(f)
with open("E:/Ez_peter/reference/v2_ocr_cropped.json", "r", encoding="utf-8-sig") as f:
    ocr_map = {x["crop_file"]: x["text"].replace("\n", " | ")[:80] for x in json.load(f)}

for m in metrics:
    print(f"{m['frame_idx']:02d} ({m['timestamp']:4.1f}s) | shp={m['sharpness']:6.1f} | dp={m['diff_prev']:4.1f} dn={m['diff_next']:4.1f} | {ocr_map.get(m['crop_file'], '')}")
