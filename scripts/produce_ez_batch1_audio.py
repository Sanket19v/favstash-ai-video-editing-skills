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
HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json", "model": "s2.1-pro-free"}

VIDEOS = {
    "01_dism": [
        {"speaker": "peter", "line": "Windows freezing? Watch this!"},
        {"speaker": "stewie", "line": "Don't reinstall Windows, fat man. There's a hidden Microsoft repair command built right in."},
        {"speaker": "peter", "line": "Wait, how do I run it?"},
        {"speaker": "stewie", "line": "Search Command Prompt, right-click it, and choose Run as administrator."},
        {"speaker": "stewie", "line": "Now type DISM slash Online slash Cleanup-Image slash RestoreHealth and hit Enter."},
        {"speaker": "peter", "line": "What does that even do?"},
        {"speaker": "stewie", "line": "It scans your Windows system image, checks the WinSxS store, and repairs corrupted files from Microsoft's servers."},
        {"speaker": "peter", "line": "So it fixes the foundation, not just the symptoms! Follow for more Windows hacks."}
    ],
    "02_cpu": [
        {"speaker": "peter", "line": "CPU stuck at 100%? Fix it!"},
        {"speaker": "stewie", "line": "Unnecessary background services are choking it. Let's fix it in two steps."},
        {"speaker": "stewie", "line": "First, open System Configuration, pick Selective startup, and uncheck Load startup items."},
        {"speaker": "stewie", "line": "Then go to Services, check Hide all Microsoft services, uncheck junk apps, and hit Apply."},
        {"speaker": "peter", "line": "Nice! What's the second trick?"},
        {"speaker": "stewie", "line": "Press Windows plus X, open Device Manager, and expand System devices."},
        {"speaker": "stewie", "line": "Right-click High precision event timer and select Disable device."},
        {"speaker": "peter", "line": "Whoa, my CPU just dropped instantly! Subscribe for more PC fixes."}
    ],
    "03_keyboard": [
        {"speaker": "peter", "line": "Mouse just died? Do this!"},
        {"speaker": "stewie", "line": "Relax, you don't need a mouse. Here are four keyboard moves that control everything."},
        {"speaker": "stewie", "line": "Move one: press Left Alt, Left Shift, and Num Lock to turn on Mouse Keys and steer with your numpad."},
        {"speaker": "stewie", "line": "Move two: press Shift plus F10 anywhere to open the right-click menu."},
        {"speaker": "peter", "line": "What about Wi-Fi and volume?"},
        {"speaker": "stewie", "line": "Move three: press Windows plus A to pop open Quick Settings instantly."},
        {"speaker": "stewie", "line": "And move four: press Windows plus X, then tap U twice to shut down your PC with zero mouse."},
        {"speaker": "peter", "line": "Number four feels illegal! Follow for part two."}
    ]
}

def trim_silence(seg: AudioSegment, thresh_db: float = -42.0, pad_ms: int = 80) -> AudioSegment:
    chunk_ms = 10
    s_ms, e_ms = 0, len(seg)
    for ms in range(0, len(seg), chunk_ms):
        if seg[ms:ms+chunk_ms].dBFS > thresh_db:
            s_ms = max(0, ms - pad_ms); break
    for ms in range(len(seg) - chunk_ms, 0, -chunk_ms):
        if seg[ms:ms+chunk_ms].dBFS > thresh_db:
            e_ms = min(len(seg), ms + chunk_ms + pad_ms); break
    return seg[s_ms:e_ms]

os.makedirs("E:/Ez_peter/video-engine", exist_ok=True)
for vid_key, turns in VIDEOS.items():
    out_dir = f"E:/Ez_peter/audio/ez_batch1/{vid_key}"
    os.makedirs(out_dir, exist_ok=True)
    master = AudioSegment.empty()
    turn_ranges, chunks = [], []
    cur, c_idx = 0.0, 0

    for idx, t in enumerate(turns):
        mp3 = f"{out_dir}/line_{idx:02d}_{t['speaker']}.mp3"
        if not os.path.exists(mp3) or os.path.getsize(mp3) < 1000:
            r = requests.post("https://api.fish.audio/v1/tts", headers=HEADERS,
                              json={"text": t["line"], "reference_id": VOICE_IDS[t["speaker"]], "format": "mp3", "model": "s2.1-pro-free"}, timeout=60)
            r.raise_for_status()
            with open(mp3, "wb") as f:
                f.write(r.content)

        seg = trim_silence(AudioSegment.from_mp3(mp3).set_frame_rate(44100).set_channels(2))
        pause = AudioSegment.silent(duration=110, frame_rate=44100).set_channels(2)
        s_dur = len(seg) / 1000.0
        t_dur = (len(seg) + len(pause)) / 1000.0
        t_start, t_end = round(cur, 3), round(cur + t_dur, 3)
        master += seg + pause

        turn_ranges.append({"line_index": idx, "speaker": t["speaker"], "start": t_start, "speech_end": round(cur + s_dur, 3), "end": t_end})
        words_raw = t["line"].split()
        total_chars = sum(len(w) for w in words_raw) or 1
        w_cur, word_objs = t_start, []
        for w in words_raw:
            w_dur = s_dur * (len(w) / total_chars)
            word_objs.append({"text": w, "global_start": round(w_cur, 3), "global_end": round(w_cur + w_dur, 3)})
            w_cur += w_dur
        i = 0
        while i < len(word_objs):
            grp = word_objs[i:i+3]
            disp_end = word_objs[i+3]["global_start"] if (i+3) < len(word_objs) else t_end
            chunks.append({"chunk_index": c_idx, "turn_index": idx, "speaker": t["speaker"], "start": grp[0]["global_start"], "end": grp[-1]["global_end"], "display_end": disp_end, "words": grp})
            c_idx += 1; i += 3
        cur = t_end

    wav_out = f"E:/Ez_peter/audio/master_ez_{vid_key}.wav"
    master.export(wav_out, format="wav")
    json_out = f"E:/Ez_peter/video-engine/ez_{vid_key}_captions.json"
    with open(json_out, "w", encoding="utf-8") as f:
        json.dump({"total_duration": round(cur, 3), "turn_ranges": turn_ranges, "chunks": chunks}, f, indent=2)
    print(f"Synthesized {vid_key}: {cur:.2f}s, {len(chunks)} chunks -> {wav_out}")
