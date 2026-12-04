import json
import os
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

GEO_TURNS = [
    {"id": "hook_radar", "speaker": "peter", "dialogue": "WAIT—Windows is literally tracking your GPS location twenty-four seven?!"},
    {"id": "stewie_threat", "speaker": "stewie", "dialogue": "Yes, fat man. Microsoft's Geolocation Service runs silently in the background—let's shut it down in ten seconds."},
    {"id": "peter_keycaps", "speaker": "peter", "dialogue": "Wait, how do I even open that?"},
    {"id": "stewie_run", "speaker": "stewie", "dialogue": "Press Windows and R, type services dot m s c, and hit Enter."},
    {"id": "stewie_find", "speaker": "stewie", "dialogue": "Scroll down to Geolocation Service and double-click it."},
    {"id": "stewie_stop", "speaker": "stewie", "dialogue": "First, click Stop so the tracker shuts down immediately."},
    {"id": "stewie_disable", "speaker": "stewie", "dialogue": "Then switch Startup type from Manual to Disabled, and hit Apply."},
    {"id": "outro_peter", "speaker": "peter", "dialogue": "Boom—location tracking is dead! Follow for more Windows privacy hacks."}
]

out_dir = "E:/Ez_peter/audio/ps_geo_turns"
os.makedirs(out_dir, exist_ok=True)

def trim_silence(seg: AudioSegment, thresh_db: float = -42.0, pad_ms: int = 80) -> AudioSegment:
    chunk_ms = 10
    start_ms, end_ms = 0, len(seg)
    for ms in range(0, len(seg), chunk_ms):
        if seg[ms:ms+chunk_ms].dBFS > thresh_db:
            start_ms = max(0, ms - pad_ms)
            break
    for ms in range(len(seg) - chunk_ms, 0, -chunk_ms):
        if seg[ms:ms+chunk_ms].dBFS > thresh_db:
            end_ms = min(len(seg), ms + chunk_ms + pad_ms)
            break
    return seg[start_ms:end_ms]

master = AudioSegment.empty()
turn_ranges = []
chunks = []
c_idx = 0
cur = 0.0

for idx, t in enumerate(GEO_TURNS):
    mp3_path = f"{out_dir}/line_{idx:02d}.mp3"
    if not os.path.exists(mp3_path) or os.path.getsize(mp3_path) < 1000:
        resp = requests.post(
            "https://api.fish.audio/v1/tts",
            headers=HEADERS,
            json={"text": t["dialogue"], "reference_id": VOICE_IDS[t["speaker"]], "format": "mp3", "model": "s2.1-pro-free"},
            timeout=60
        )
        resp.raise_for_status()
        with open(mp3_path, "wb") as f:
            f.write(resp.content)
        print(f"Synthesized line_{idx:02d} ({t['speaker']})")

    seg = trim_silence(AudioSegment.from_mp3(mp3_path).set_frame_rate(44100).set_channels(2))
    pause = AudioSegment.silent(duration=120, frame_rate=44100).set_channels(2)
    s_dur = len(seg) / 1000.0
    t_dur = (len(seg) + len(pause)) / 1000.0

    t_start = round(cur, 3)
    t_end = round(cur + t_dur, 3)
    master += seg + pause

    turn_ranges.append({
        "line_index": idx, "scene_id": t["id"], "speaker": t["speaker"],
        "start": t_start, "speech_end": round(cur + s_dur, 3), "end": t_end
    })

    words_raw = t["dialogue"].split()
    total_chars = sum(len(w) for w in words_raw) or 1
    w_cur = t_start
    word_objs = []
    for w in words_raw:
        w_dur = s_dur * (len(w) / total_chars)
        word_objs.append({"text": w, "global_start": round(w_cur, 3), "global_end": round(w_cur + w_dur, 3)})
        w_cur += w_dur

    i = 0
    while i < len(word_objs):
        grp = word_objs[i:i+3]
        disp_end = word_objs[i+3]["global_start"] if (i+3) < len(word_objs) else t_end
        chunks.append({
            "chunk_index": c_idx, "turn_index": idx, "speaker": t["speaker"],
            "start": grp[0]["global_start"], "end": grp[-1]["global_end"],
            "display_end": disp_end, "words": grp
        })
        c_idx += 1
        i += 3

    cur = t_end

master.export("E:/Ez_peter/audio/master_ps_geo.wav", format="wav")
with open("E:/Ez_peter/video-engine/ps_geo_captions.json", "w", encoding="utf-8") as f:
    json.dump({"total_duration": round(cur, 3), "turn_ranges": turn_ranges, "chunks": chunks}, f, indent=2)
print(f"Done: master_ps_geo.wav ({cur:.2f}s), {len(chunks)} chunks")
