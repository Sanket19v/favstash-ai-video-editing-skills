import json
from pathlib import Path
from pydub import AudioSegment

with open("audio/new_script_optimized_timing.json", "r", encoding="utf-8") as f:
    timing = json.load(f)

voice = AudioSegment.from_file("audio/master_new_script_optimized.wav")
total_ms = len(voice)

# Load background music and duck it under voice
bg_music = AudioSegment.from_file("audio/bg_music.wav")[:total_ms] - 22 # -22dB ducking

# Load SFX
swish = AudioSegment.from_file(r"C:\videolab\assets\sfx\swish.mp3") - 6
woosh = AudioSegment.from_file(r"C:\videolab\assets\sfx\woosh.mp3") - 6

# Base mix: music + voice
mixed = bg_music.overlay(voice, position=0)

# Add SFX on each character entry
for t in timing["turns"]:
    entry_ms = int(t["start"] * 1000)
    sfx = woosh if t["speaker"] == "stewie" else swish
    mixed = mixed.overlay(sfx, position=max(0, entry_ms - 40))

# Fade out last 1.5s
mixed = mixed.fade_out(1500)

mixed.export("audio/final_soundtrack.wav", format="wav")
print(f"Exported audio/final_soundtrack.wav: {len(mixed)/1000:.2f}s")
