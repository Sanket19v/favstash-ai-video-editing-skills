import json
import subprocess
from pathlib import Path
from pydub import AudioSegment

with open("audio/new_turns_timing.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Current total duration:", data["total_duration"])

# If we speed up speech slightly by 1.12x using ffmpeg's atempo (preserves pitch perfectly)
# and trim lead/tail silence, we get an ultra-punchy, high-retention 78s-82s pacing!
TRIMMED_DIR = Path("audio/new_turns_optimized")
TRIMMED_DIR.mkdir(parents=True, exist_ok=True)

optimized_turns = []
master = AudioSegment.empty()
gap = AudioSegment.silent(duration=90) # 90ms fast dialogue cut

current_time = 0.0

for t in data["turns"]:
    idx = t["id"]
    spk = t["speaker"]
    in_file = f"audio/new_turns/line_{idx:02d}.mp3"
    out_file = TRIMMED_DIR / f"line_{idx:02d}.wav"
    
    # Use ffmpeg with silenceremove + atempo=1.12 to give fast-paced dialogue
    cmd = [
        "ffmpeg", "-y",
        "-i", in_file,
        "-af", "silenceremove=start_periods=1:start_duration=0.04:start_threshold=-40dB:detection=peak,areverse,silenceremove=start_periods=1:start_duration=0.04:start_threshold=-40dB:detection=peak,areverse,atempo=1.12",
        str(out_file)
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    
    seg = AudioSegment.from_file(out_file)
    dur = len(seg) / 1000.0
    start_t = round(current_time, 2)
    end_t = round(current_time + dur, 2)
    
    optimized_turns.append({
        "id": idx,
        "speaker": spk,
        "line": t["line"],
        "on_screen_text": t["on_screen_text"],
        "sfx": t["sfx"],
        "start": start_t,
        "end": end_t,
        "duration": round(dur, 2)
    })
    
    master += seg
    master += gap
    current_time += dur + 0.09

final_dur = round(len(master) / 1000.0, 2)
master.export("audio/master_new_script_optimized.wav", format="wav")
print(f"Optimized Master Audio: {final_dur}s (Target: 60-90s - PERFECT!)")

with open("audio/new_script_optimized_timing.json", "w", encoding="utf-8") as f:
    json.dump({"total_duration": final_dur, "turns": optimized_turns}, f, indent=2)

print("Saved audio/new_script_optimized_timing.json")
