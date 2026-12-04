import requests
import json
import base64
import subprocess
import os
import re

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

DIALOGUE = [
    {"character": "peter", "sentence": "STOP SCROLLING! Is your PC using way too much RAM? Don't restart it just yet."},
    {"character": "stewie", "sentence": "There are four easy ways to free up RAM and make your PC feel faster."},
    {"character": "peter", "sentence": "Okay, what's the first one?"},
    {"character": "stewie", "sentence": "Method one: close unnecessary programs. Open Task Manager, go to the Processes tab, right-click the resource-consuming process, and choose End Task."},
    {"character": "peter", "sentence": "Easy enough. What's next?"},
    {"character": "stewie", "sentence": "Method two: disable startup programs. Go to the Startup Apps tab, right-click unnecessary programs, and choose Disable."},
    {"character": "peter", "sentence": "So those apps stop running every time I turn on my PC?"},
    {"character": "stewie", "sentence": "Exactly. Less unnecessary stuff running in the background means more RAM available for the things you're actually using."},
    {"character": "peter", "sentence": "Okay, give me the third method."},
    {"character": "stewie", "sentence": "Tweak your browser settings. In Google Chrome, go to Settings, then Performance, and turn on Memory Saver."},
    {"character": "peter", "sentence": "Anything else in Chrome?"},
    {"character": "stewie", "sentence": "Yes. Go to the System tab and disable the option to continue running background apps when Google Chrome is closed."},
    {"character": "peter", "sentence": "And the last one?"},
    {"character": "stewie", "sentence": "Method four: simply restart your PC. This can clear the RAM cache and give your system a fresh start."},
    {"character": "peter", "sentence": "That's it? Four ways to free up RAM without doing anything complicated?"},
    {"character": "stewie", "sentence": "Exactly. Try these the next time your PC feels slow because of high memory usage."},
    {"character": "peter", "sentence": "Like this? Then subscribe for more easy tech tips."}
]

out_dir = "audio/four_ways_ram_turns"
trimmed_dir = "audio/four_ways_ram_trimmed"
os.makedirs(out_dir, exist_ok=True)
os.makedirs(trimmed_dir, exist_ok=True)

print(f"=== Synthesizing {len(DIALOGUE)} dialogue turns for 4 Ways to Free Up RAM ===")

turns_meta = []
for idx, d in enumerate(DIALOGUE):
    tid = f"line_{idx:02d}"
    spk = d["character"]
    text = d["sentence"]
    v_id = VOICE_IDS[spk]
    
    mp3_file = f"{out_dir}/{tid}.mp3"
    payload = {
        "text": text,
        "reference_id": v_id,
        "format": "mp3",
        "model": "s2.1-pro-free"
    }
    
    resp = requests.post("https://api.fish.audio/v1/tts/stream/with-timestamp", headers=HEADERS, json=payload, stream=True, timeout=45)
    if resp.status_code != 200:
        print(f"Error {resp.status_code} on line {idx}: {resp.text[:120]}")
        continue
        
    audio_bytes = bytearray()
    raw_segments = []
    for raw_line in resp.iter_lines(decode_unicode=True):
        if not raw_line or not raw_line.startswith("data:"):
            continue
        payload_str = raw_line[len("data:"):].strip()
        if payload_str == "[DONE]":
            break
        try:
            event = json.loads(payload_str)
            if "audio_base64" in event:
                audio_bytes.extend(base64.b64decode(event["audio_base64"]))
            if "alignment" in event and event["alignment"]:
                for seg in event["alignment"].get("segments", []):
                    raw_segments.append(seg)
        except Exception:
            pass
            
    with open(mp3_file, "wb") as f:
        f.write(audio_bytes)
        
    unique_words = []
    seen = set()
    for s in raw_segments:
        key = (s.get("text"), round(s.get("start", 0), 3), round(s.get("end", 0), 3))
        if key not in seen:
            seen.add(key)
            unique_words.append(s)
            
    res = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", mp3_file], capture_output=True, text=True)
    dur = float(res.stdout.strip())
    
    print(f"[{tid}] {spk.upper():<7} | dur: {dur:.2f}s | words: {len(unique_words):2d} | \"{text[:45]}...\"")
    turns_meta.append({
        "line_index": idx,
        "id": tid,
        "speaker": spk,
        "text": text,
        "mp3_path": mp3_file,
        "duration": dur,
        "words": unique_words
    })

meta_path = f"{out_dir}/turns_metadata.json"
with open(meta_path, "w", encoding="utf-8") as f:
    json.dump(turns_meta, f, indent=2)

print("\n--- Audio synthesis complete. Now aligning and building master audio ---")

def clean_word(w):
    return re.sub(r'^[^\w\']+|[^\w\']+$', '', w)

INTER_TURN_GAP = 0.09  # 90ms snappy gap
current_time = 0.0

master_chunks = []
turn_ranges = []
concat_files = []

for idx, t in enumerate(turns_meta):
    tid = t["id"]
    spk = t["speaker"]
    sentence = t["text"]
    raw_words = t["words"]
    raw_dur = t["duration"]
    mp3_path = t["mp3_path"]
    
    last_word_end = raw_words[-1]["end"] if raw_words else raw_dur
    keep_dur = min(raw_dur, last_word_end + 0.08)
    
    trimmed_wav = f"{trimmed_dir}/{tid}.wav"
    subprocess.run([
        "ffmpeg", "-y", "-i", mp3_path,
        "-t", f"{keep_dur:.3f}",
        "-af", f"apad=pad_dur={INTER_TURN_GAP}",
        "-ar", "44100", "-ac", "2",
        trimmed_wav
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    
    p = subprocess.run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", trimmed_wav
    ], capture_output=True, text=True, check=True)
    turn_full_dur = float(p.stdout.strip())
    
    turn_start_time = current_time
    turn_speech_end_time = turn_start_time + keep_dur
    turn_end_time = turn_start_time + turn_full_dur
    
    turn_ranges.append({
        "line_index": idx,
        "speaker": spk,
        "start": round(turn_start_time, 3),
        "speech_end": round(turn_speech_end_time, 3),
        "end": round(turn_end_time, 3)
    })
    concat_files.append(trimmed_wav)
    
    sentence_tokens = sentence.split()
    aligned_words = []
    rw_idx = 0
    
    for s_i, tok in enumerate(sentence_tokens):
        w_clean = clean_word(tok)
        best_w = None
        for search_i in range(rw_idx, min(rw_idx + 4, len(raw_words))):
            cand_clean = clean_word(raw_words[search_i]["text"])
            if cand_clean.lower() == w_clean.lower():
                best_w = raw_words[search_i]
                rw_idx = search_i + 1
                break
                
        if best_w is None:
            prev_end = aligned_words[-1]["local_end"] if aligned_words else 0.0
            next_start = keep_dur
            if rw_idx < len(raw_words):
                next_start = raw_words[rw_idx]["start"]
            interpolated_dur = max(0.12, (next_start - prev_end) / max(1, len(sentence_tokens) - s_i))
            w_start = prev_end
            w_end = min(keep_dur, prev_end + interpolated_dur)
        else:
            w_start = best_w["start"]
            w_end = max(w_start + 0.10, best_w["end"])
            
        aligned_words.append({
            "text": tok,
            "local_start": round(w_start, 3),
            "local_end": round(w_end, 3),
            "global_start": round(turn_start_time + w_start, 3),
            "global_end": round(turn_start_time + w_end, 3)
        })
        
    chunks_in_turn = []
    chunk_buffer = []
    for w_idx, w in enumerate(aligned_words):
        chunk_buffer.append(w)
        has_punct = bool(re.search(r'[,.?!;:]$', w["text"]))
        if len(chunk_buffer) >= 3 or (has_punct and len(chunk_buffer) >= 2) or w_idx == len(aligned_words) - 1:
            c_start = chunk_buffer[0]["global_start"]
            c_end = chunk_buffer[-1]["global_end"]
            chunks_in_turn.append({
                "chunk_index": len(master_chunks) + len(chunks_in_turn),
                "turn_index": idx,
                "speaker": spk,
                "start": round(c_start, 3),
                "end": round(c_end, 3),
                "words": list(chunk_buffer)
            })
            chunk_buffer = []
            
    for c_i, c in enumerate(chunks_in_turn):
        if c_i < len(chunks_in_turn) - 1:
            disp_end = chunks_in_turn[c_i + 1]["start"]
        else:
            disp_end = turn_speech_end_time
        c["display_end"] = round(disp_end, 3)
        master_chunks.append(c)
        
    current_time = turn_end_time

concat_list_file = "audio/master_four_ways_ram_concat.txt"
with open(concat_list_file, "w", encoding="utf-8") as f:
    for cf in concat_files:
        f.write(f"file '{os.path.abspath(cf)}'\n")

master_wav = "audio/master_four_ways_ram.wav"
subprocess.run([
    "ffmpeg", "-y", "-f", "concat", "-safe", "0",
    "-i", concat_list_file,
    "-c", "copy",
    master_wav
], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

res_master = subprocess.run([
    "ffprobe", "-v", "error", "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1", master_wav
], capture_output=True, text=True, check=True)
master_dur = float(res_master.stdout.strip())

output_aligned_json = "video-engine/four_ways_ram_captions.json"
aligned_captions_data = {
    "total_duration": round(master_dur, 3),
    "turn_ranges": turn_ranges,
    "chunks": master_chunks
}
with open(output_aligned_json, "w", encoding="utf-8") as f:
    json.dump(aligned_captions_data, f, indent=2)

print(f"\n=======================================================")
print(f"Master Audio: {master_wav} ({master_dur:.2f}s)")
print(f"Total Captions: {len(master_chunks)} chunks across {len(turn_ranges)} turns")
print(f"Captions Saved: {output_aligned_json}")
print("=======================================================")
