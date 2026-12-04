import asyncio
import json
import edge_tts

VOICE = "en-US-ChristopherNeural"
FULL_TEXT = "First, open Google Chrome to launch your browser. Next, open Command Prompt as an administrator. Now type ipconfig to instantly find your local IP. Then press Windows and V to unlock your clipboard history. Finally, go to Settings, System, and toggle Clipboard on."

async def get_word_boundaries():
    communicate = edge_tts.Communicate(FULL_TEXT, VOICE, rate="+8%")
    words = []
    async for chunk in communicate.stream():
        if chunk["type"] == "WordBoundary":
            # offset and duration in 100ns units (ticks)
            start_sec = chunk["offset"] / 10_000_000.0
            dur_sec = chunk["duration"] / 10_000_000.0
            words.append({
                "text": chunk["text"],
                "start": round(start_sec, 3),
                "end": round(start_sec + dur_sec, 3)
            })
    
    with open("audio/words_timing.json", "w", encoding="utf-8") as f:
        json.dump(words, f, indent=2)
    print(f"Captured {len(words)} words timing!")

if __name__ == "__main__":
    asyncio.run(get_word_boundaries())
