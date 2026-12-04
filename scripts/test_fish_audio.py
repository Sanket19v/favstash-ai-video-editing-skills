import requests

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
PETER_ID = "b1d36a18f8d84bd59dead30474cbe3d7"
STEWIE_ID = "08311ef33d5243ef9d8cdd87234e5982"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# Test Peter
payload_p = {
    "text": "Holy crap, Stewie! What are you doing?",
    "reference_id": PETER_ID,
    "format": "mp3"
}

resp_p = requests.post("https://api.fish.audio/v1/tts", headers=headers, json=payload_p)
print("Peter status:", resp_p.status_code, "Length:", len(resp_p.content))

# Test Stewie
payload_s = {
    "text": "Silence, you fool! Change these settings immediately.",
    "reference_id": STEWIE_ID,
    "format": "mp3"
}

resp_s = requests.post("https://api.fish.audio/v1/tts", headers=headers, json=payload_s)
print("Stewie status:", resp_s.status_code, "Length:", len(resp_s.content))
