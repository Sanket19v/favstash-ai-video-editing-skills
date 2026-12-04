import os
import json
import time
import requests
import subprocess
from pathlib import Path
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
    "stewie": "08311ef33d5243ef9d8cdd87234e5982",
    "peter": "b1d36a18f8d84bd59dead30474cbe3d7"
}
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "model": "s2.1-pro-free"
}

DIALOGUE = [
    {
        "id": 0,
        "speaker": "stewie",
        "sentence": "Stop blaming your graphics card for game stutters! Windows has been secretly holding twelve gigabytes of your RAM hostage.",
        "on_screen_text": "STOP BLAMING YOUR GPU! 🛑🎮",
        "sfx": "woosh"
    },
    {
        "id": 1,
        "speaker": "peter",
        "sentence": "Hostage?! Should I call the FBI or sell a kidney for sixty-four gigs of DDR5?!",
        "on_screen_text": "SHOULD I CALL THE FBI?! 🚨💸",
        "sfx": "swish"
    },
    {
        "id": 2,
        "speaker": "stewie",
        "sentence": "Calm down, you giant potato. You don't need new hardware. Windows just refuses to let go of closed programs.",
        "on_screen_text": "NO NEW RAM NEEDED 🥔❌",
        "sfx": "woosh"
    },
    {
        "id": 3,
        "speaker": "peter",
        "sentence": "Closed programs? You mean like that game I rage-quit three hours ago?",
        "on_screen_text": "RAGE-QUIT 3 HOURS AGO? 🤬🕹️",
        "sfx": "swish"
    },
    {
        "id": 4,
        "speaker": "stewie",
        "sentence": "Precisely. Windows dumps dead apps into a phantom memory pool called the Standby List and locks it away.",
        "on_screen_text": "THE PHANTOM STANDBY LIST 👻🔒",
        "sfx": "woosh"
    },
    {
        "id": 5,
        "speaker": "peter",
        "sentence": "Can't I just smash End Task in Task Manager?",
        "on_screen_text": "WHAT ABOUT TASK MANAGER? 📊❌",
        "sfx": "swish"
    },
    {
        "id": 6,
        "speaker": "stewie",
        "sentence": "Task Manager is completely blind to it. Go to your browser and look up Microsoft RAMMap.",
        "on_screen_text": "SEARCH: MICROSOFT RAMMAP 🔍💻",
        "sfx": "woosh"
    },
    {
        "id": 7,
        "speaker": "peter",
        "sentence": "Hold on... is this some sketchy third-party junk that's gonna mine crypto on my PC?",
        "on_screen_text": "IS THIS A CRYPTO VIRUS?! ⚠️⛏️",
        "sfx": "swish"
    },
    {
        "id": 8,
        "speaker": "stewie",
        "sentence": "It's from Microsoft Sysinternals, you paranoid baboon. Built by Microsoft engineers. Completely safe.",
        "on_screen_text": "OFFICIAL MICROSOFT TOOL 🛡️✅",
        "sfx": "woosh"
    },
    {
        "id": 9,
        "speaker": "peter",
        "sentence": "Alright, downloaded the zip! Do I just click it?",
        "on_screen_text": "ZIP FILE DOWNLOADED! 📦📂",
        "sfx": "swish"
    },
    {
        "id": 10,
        "speaker": "stewie",
        "sentence": "Extract it and run RAMMap as administrator so it gets kernel-level permissions to flush memory.",
        "on_screen_text": "RUN AS ADMINISTRATOR ⚡🛡️",
        "sfx": "woosh"
    },
    {
        "id": 11,
        "speaker": "peter",
        "sentence": "Whoa, look at all these colorful bars! Why is half of my memory bar completely purple?",
        "on_screen_text": "WHY IS MY RAM PURPLE?! 🟣📊",
        "sfx": "swish"
    },
    {
        "id": 12,
        "speaker": "stewie",
        "sentence": "That giant purple chunk is trapped zombie cache. Click the Empty menu at the top.",
        "on_screen_text": "CLICK EMPTY MENU 🔝👆",
        "sfx": "woosh"
    },
    {
        "id": 13,
        "speaker": "peter",
        "sentence": "Okay, I see five different options. Which one nukes it?",
        "on_screen_text": "5 OPTIONS... WHICH ONE? 🤔💥",
        "sfx": "swish"
    },
    {
        "id": 14,
        "speaker": "stewie",
        "sentence": "Select Empty Standby List first. Now watch your available memory gauge.",
        "on_screen_text": "SELECT EMPTY STANDBY LIST 🧹⚡",
        "sfx": "woosh"
    },
    {
        "id": 15,
        "speaker": "peter",
        "sentence": "Holy crap! It just dumped eight point two gigs of junk in half a second!",
        "on_screen_text": "8.2 GB FREED INSTANTLY! 🤯🚀",
        "sfx": "swish"
    },
    {
        "id": 16,
        "speaker": "stewie",
        "sentence": "Now click Empty Working Sets to squeeze the bloat out of idle background processes.",
        "on_screen_text": "EMPTY WORKING SETS 🧼📉",
        "sfx": "woosh"
    },
    {
        "id": 17,
        "speaker": "peter",
        "sentence": "My RAM usage just dropped from ninety-two percent down to nineteen percent! Games are locked at smooth frames!",
        "on_screen_text": "92% DROPPED TO 19%! 🎮🔥",
        "sfx": "swish"
    },
    {
        "id": 18,
        "speaker": "stewie",
        "sentence": "And you didn't waste two hundred dollars on new RAM. Hit that follow button before Windows bloats your memory again.",
        "on_screen_text": "SAVED $200! FOLLOW FOR MORE 🔔💙",
        "sfx": "woosh"
    }
]

AUDIO_DIR = Path("audio/new_turns")
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

def generate_lines():
    print(f"Generating {len(DIALOGUE)} dialogue lines with Fish Audio...")
    for item in DIALOGUE:
        idx = item["id"]
        spk = item["speaker"]
        txt = item["sentence"]
        out_file = AUDIO_DIR / f"line_{idx:02d}.mp3"
        
        if out_file.exists() and out_file.stat().st_size > 1000:
            print(f"Line {idx:02d} already exists ({out_file.stat().st_size} bytes)")
            continue
            
        data = {
            "text": txt,
            "reference_id": VOICE_IDS[spk],
            "format": "mp3"
        }
        res = requests.post("https://api.fish.audio/v1/tts", headers=HEADERS, json=data, timeout=25)
        if res.status_code == 200:
            out_file.write_bytes(res.content)
            print(f"Synthesized Line {idx:02d} [{spk}]: {len(res.content)} bytes")
        else:
            print(f"ERROR on line {idx:02d}: {res.status_code} - {res.text}")
        time.sleep(0.4)

def assemble_master_timeline():
    # Load each line audio and measure duration
    silence = AudioSegment.silent(duration=140) # 140ms natural gap between speakers
    master = AudioSegment.empty()
    
    timeline_turns = []
    current_time = 0.0
    
    for item in DIALOGUE:
        idx = item["id"]
        spk = item["speaker"]
        txt = item["sentence"]
        audio_path = AUDIO_DIR / f"line_{idx:02d}.mp3"
        
        seg = AudioSegment.from_file(audio_path)
        dur = len(seg) / 1000.0
        
        start_t = round(current_time, 2)
        end_t = round(current_time + dur, 2)
        
        timeline_turns.append({
            "id": idx,
            "speaker": spk,
            "line": txt,
            "on_screen_text": item["on_screen_text"],
            "sfx": item["sfx"],
            "start": start_t,
            "end": end_t,
            "duration": round(dur, 2)
        })
        
        master += seg
        master += silence
        current_time += dur + 0.14
        
    master_path = Path("audio/master_new_script.wav")
    master.export(master_path, format="wav")
    total_duration = round(len(master) / 1000.0, 2)
    print(f"Master audio assembled: {master_path} ({total_duration}s duration, {len(timeline_turns)} turns)")
    return timeline_turns, total_duration

if __name__ == "__main__":
    generate_lines()
    timeline, total_dur = assemble_master_timeline()
    
    # Save raw turns info for engine
    with open("audio/new_turns_timing.json", "w", encoding="utf-8") as f:
        json.dump({"total_duration": total_dur, "turns": timeline}, f, indent=2)
    print("Saved audio/new_turns_timing.json")
