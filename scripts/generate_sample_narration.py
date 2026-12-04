import asyncio
import os
import edge_tts

VOICE = "en-US-ChristopherNeural"

SCRIPT_PARTS = [
    ("First, open Google Chrome to launch your browser.", 0.0, 4.0),
    ("Next, open Command Prompt as an administrator.", 4.0, 8.0),
    ("Now type ipconfig to instantly find your local IP.", 8.0, 12.0),
    ("Then press Windows and V to unlock your clipboard history.", 12.0, 16.0),
    ("Finally, go to Settings, System, and toggle Clipboard on.", 16.0, 20.0),
]

FULL_TEXT = "First, open Google Chrome to launch your browser. Next, open Command Prompt as an administrator. Now type ipconfig to instantly find your local IP. Then press Windows and V to unlock your clipboard history. Finally, go to Settings, System, and toggle Clipboard on."

async def generate_narration():
    os.makedirs("audio", exist_ok=True)
    mp3_path = "audio/sample_20s_narration.mp3"
    vtt_path = "audio/sample_20s_narration.vtt"

    communicate = edge_tts.Communicate(FULL_TEXT, VOICE, rate="+8%")
    submaker = edge_tts.SubMaker()

    with open(mp3_path, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                submaker.feed(chunk)

    with open(vtt_path, "w", encoding="utf-8") as f:
        f.write(submaker.get_srt())

    print(f"Generated {mp3_path} and {vtt_path}")

if __name__ == "__main__":
    asyncio.run(generate_narration())
