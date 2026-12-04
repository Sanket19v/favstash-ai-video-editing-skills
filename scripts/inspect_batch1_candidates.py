import json
from pathlib import Path

REF = Path("E:/Ez_peter/reference/ez_batch_1")
for slug in ["vid1_dism", "vid2_cpu", "vid3_keyboard"]:
    print(f"\n==================== {slug} ====================")
    metrics = json.loads((REF / f"{slug}_metrics.json").read_text(encoding="utf-8-sig"))
    ocr = {x["file"]: x["text"].replace("\n", " | ")[:75] for x in json.loads((REF / f"{slug}_ocr.json").read_text(encoding="utf-8-sig"))}
    for m in metrics:
        txt = ocr.get(m["file"], "")
        if txt.strip():
            print(f"{m['idx']:02d} ({m['ts']:4.1f}s) | shp={m['sharp']:6.1f} | dp={m['dp']:4.1f} dn={m['dn']:4.1f} | {txt}")
