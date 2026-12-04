import json
from pathlib import Path

# Load turns timing and visual catalog from build_deliverables_and_timeline.py
with open("audio/new_script_optimized_timing.json", "r", encoding="utf-8") as f:
    timing_data = json.load(f)

# Load word alignment for captions
# Generate 2-4 word caption chunks per turn
caption_chunks = []
chunk_counter = 0

for turn in timing_data["turns"]:
    spk = turn["speaker"]
    words = turn["line"].split()
    turn_start = turn["start"]
    turn_end = turn["end"]
    turn_dur = turn_end - turn_start
    
    # split words into chunks of 3-4 words
    chunk_size = 3
    turn_chunks = [words[i:i+chunk_size] for i in range(0, len(words), chunk_size)]
    num_chunks = len(turn_chunks)
    chunk_dur = turn_dur / float(num_chunks)
    
    for c_i, c_words in enumerate(turn_chunks):
        c_start = turn_start + c_i * chunk_dur
        c_end = c_start + chunk_dur
        
        # word timings inside chunk
        w_dur = chunk_dur / float(len(c_words))
        c_word_objs = []
        for w_i, w in enumerate(c_words):
            w_start = c_start + w_i * w_dur
            w_end = w_start + w_dur
            c_word_objs.append({
                "text": w,
                "start": round(w_start, 2),
                "end": round(w_end, 2)
            })
            
        caption_chunks.append({
            "chunk_index": chunk_counter,
            "turn_id": turn["id"],
            "speaker": spk,
            "start": round(c_start, 2),
            "end": round(c_end, 2),
            "words": c_word_objs
        })
        chunk_counter += 1

# Save captions data
with open("video-engine/new_script_captions.json", "w", encoding="utf-8") as f:
    json.dump({
        "total_duration": timing_data["total_duration"],
        "turns": timing_data["turns"],
        "chunks": caption_chunks
    }, f, indent=2)

print(f"Generated {len(caption_chunks)} caption chunks")
