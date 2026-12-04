import json
import os
import re
import subprocess
import requests
from pydub import AudioSegment

def _load_fish_key() -> str:
    import os as _os
    from pathlib import Path as _Path
    if _os.environ.get("FISH_API_KEY"):
        return _os.environ["FISH_API_KEY"].strip()
    for _base in (_Path(__file__).resolve().parent, _Path(__file__).resolve().parent.parent):
        _env = _base / ".env"
        if _env.exists():
            for _ln in _env.read_text(encoding="utf-8", errors="ignore").splitlines():
                if _ln.strip().startswith("FISH_API_KEY="):
                    return _ln.split("=", 1)[1].strip().strip('"').strip("'")
    return ""

API_KEY = _load_fish_key()
VOICE_IDS = {
    "peter": "b1d36a18f8d84bd59dead30474cbe3d7",
    "stewie": "08311ef33d5243ef9d8cdd87234e5982"
}
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "model": "s2.1-pro-free"
}

from build_peter_stewie_windows_tips import SCENES

out_dir = "E:/Ez_peter/audio/ps_windows_tips_turns"
os.makedirs(out_dir, exist_ok=True)
os.makedirs("E:/Ez_peter/video-engine", exist_ok=True)

def trim_silence(seg: AudioSegment, thresh_db: float = -42.0, pad_ms: int = 80) -> AudioSegment:
    chunk_ms = 10
    start_ms = 0
    end_ms = len(seg)
    for ms in range(0, len(seg), chunk_ms):
        if seg[ms:ms+chunk_ms].dBFS > thresh_db:
            start_ms = max(0, ms - pad_ms)
            break
    for ms in range(len(seg) - chunk_ms, 0, -chunk_ms):
        if seg[ms:ms+chunk_ms].dBFS > thresh_db:
            end_ms = min(len(seg), ms + chunk_ms + pad_ms)
            break
    return seg[start_ms:end_ms]

print(f"=== Synthesizing {len(SCENES)} Peter & Stewie turns via Fish Audio ===")

master_audio = AudioSegment.empty()
turn_ranges = []
chunks = []
chunk_idx = 0
cur_time = 0.0

for idx, sc in enumerate(SCENES):
    tid = f"line_{idx:02d}"
    spk = sc["speaker"]
    text = sc["dialogue"]
    mp3_path = f"{out_dir}/{tid}.mp3"

    if not os.path.exists(mp3_path) or os.path.getsize(mp3_path) < 1000:
        payload = {
            "text": text,
            "reference_id": VOICE_IDS[spk],
            "format": "mp3",
            "model": "s2.1-pro-free"
        }
        resp = requests.post("https://api.fish.audio/v1/tts", headers=HEADERS, json=payload, timeout=60)
        resp.raise_for_status()
        with open(mp3_path, "wb") as f:
            f.write(resp.content)
        print(f"  Synthesized {tid} ({spk}): {text[:50]}...")
    else:
        print(f"  Reusing {tid} ({spk})")

    seg = AudioSegment.from_mp3(mp3_path).set_frame_rate(44100).set_channels(2)
    seg = trim_silence(seg)
    # Add tiny natural 120ms pause between speakers
    pause = AudioSegment.silent(duration=120, frame_rate=44100).set_channels(2)
    speech_dur = len(seg) / 1000.0
    total_turn_dur = (len(seg) + len(pause)) / 1000.0

    t_start = round(cur_time, 3)
    t_speech_end = round(cur_time + speech_dur, 3)
    t_end = round(cur_time + total_turn_dur, 3)

    master_audio += seg + pause

    turn_ranges.append({
        "line_index": idx,
        "scene_id": sc["id"],
        "speaker": spk,
        "start": t_start,
        "speech_end": t_speech_end,
        "end": t_end
    })

    # Build word-level chunks (2-3 words per chunk) evenly timed across speech_dur
    words_raw = text.split()
    total_chars = sum(len(w) for w in words_raw) or 1
    w_cur = t_start
    word_objs = []
    for w in words_raw:
        w_dur = speech_dur * (len(w) / total_chars)
        word_objs.append({
            "text": w,
            "global_start": round(w_cur, 3),
            "global_end": round(w_cur + w_dur, 3)
        })
        w_cur += w_dur

    # Group into 2-3 word chunks
    i = 0
    while i < len(word_objs):
        grp = word_objs[i:i+3]
        c_start = grp[0]["global_start"]
        c_end = grp[-1]["global_end"]
        disp_end = word_objs[i+3]["global_start"] if (i+3) < len(word_objs) else t_end
        chunks.append({
            "chunk_index": chunk_idx,
            "turn_index": idx,
            "speaker": spk,
            "start": c_start,
            "end": c_end,
            "display_end": disp_end,
            "words": grp
        })
        chunk_idx += 1
        i += 3

    cur_time = t_end

master_wav = "E:/Ez_peter/audio/master_ps_windows_tips.wav"
master_audio.export(master_wav, format="wav")

captions_json = {
    "total_duration": round(cur_time, 3),
    "turn_ranges": turn_ranges,
    "chunks": chunks
}
with open("E:/Ez_peter/video-engine/ps_windows_tips_captions.json", "w", encoding="utf-8") as f:
    json.dump(captions_json, f, indent=2)

print(f"\nMaster audio: {master_wav} ({cur_time:.2f}s)")
print(f"Saved {len(chunks)} caption chunks to video-engine/ps_windows_tips_captions.json")
