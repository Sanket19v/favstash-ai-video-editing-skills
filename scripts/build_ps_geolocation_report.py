import json
from pathlib import Path

with open("E:/Ez_peter/screens_v2/index.json", "r", encoding="utf-8") as f:
    v2_screens = {s["filename"]: s for s in json.load(f).get("screens", [])}

SCENES = [
    {
        "id": "hook_peter",
        "speaker": "peter",
        "step_path": "Hook > Windows GPS Tracking",
        "screen_used": "MOCK (Motion Graphic: GPS Radar Ping)",
        "target_kw": None,
        "motion_graphic": "📡 LIVE GPS RADAR SWEEP + RED ALERT",
        "dialogue": "WAIT—Windows is literally tracking your GPS location twenty-four seven?!",
        "duration": 3.5
    },
    {
        "id": "hook_stewie",
        "speaker": "stewie",
        "step_path": "Privacy > Geolocation Service (lfsvc)",
        "screen_used": "MOCK (Motion Graphic: Threat Meter)",
        "target_kw": None,
        "motion_graphic": "🛡️ PRIVACY THREAT METER → KILL lfsvc",
        "dialogue": "Yes, fat man. Microsoft's Geolocation Service runs in the background—here is how to kill it in ten seconds.",
        "duration": 4.5
    },
    {
        "id": "step1_keys",
        "speaker": "peter",
        "step_path": "Keyboard > Win + R",
        "screen_used": "MOCK (Motion Graphic: 3D Keycaps Win + R)",
        "target_kw": None,
        "motion_graphic": "⌨️ 3D KEYCAP PRESS: WIN + R",
        "dialogue": "Okay, how do I even open that?",
        "duration": 2.5
    },
    {
        "id": "step1_run",
        "speaker": "stewie",
        "step_path": "Win + R > Run > services.msc",
        "screen_used": "run__services-msc.png",
        "target_kw": "services.msc",
        "motion_graphic": "⚡ 1.45x ZOOM + CLICK OK",
        "dialogue": "Press Windows and R, type services dot m s c, and hit Enter.",
        "duration": 3.5
    },
    {
        "id": "step2_find",
        "speaker": "stewie",
        "step_path": "Services > Geolocation Service (Running)",
        "screen_used": "services__geolocation-running.png",
        "target_kw": "Geolocation",
        "motion_graphic": "🔍 HIGHLIGHT RING + DOUBLE-CLICK",
        "dialogue": "Scroll down to Geolocation Service and double-click it.",
        "duration": 3.5
    },
    {
        "id": "step3_stop",
        "speaker": "stewie",
        "step_path": "Geolocation Service Properties > Stop",
        "screen_used": "services__geolocation-properties-stop.png",
        "target_kw": "Stop",
        "motion_graphic": "🛑 CLICK STOP (RUNNING → STOPPED)",
        "dialogue": "First, click Stop so it shuts down immediately.",
        "duration": 3.0
    },
    {
        "id": "step4_disable",
        "speaker": "stewie",
        "step_path": "Geolocation Service Properties > Startup type > Disabled",
        "screen_used": "services__geolocation-startup-disabled.png",
        "target_kw": "Disabled",
        "motion_graphic": "🔒 DROPDOWN: MANUAL → DISABLED",
        "dialogue": "Then change Startup type from Manual to Disabled, and hit Apply.",
        "duration": 4.0
    },
    {
        "id": "outro_peter",
        "speaker": "peter",
        "step_path": "Services > Geolocation Service (Disabled)",
        "screen_used": "services__geolocation-disabled.png",
        "target_kw": "Geolocation",
        "motion_graphic": "✅ PRIVACY LOCKED · FOLLOW FOR MORE",
        "dialogue": "Boom—location tracking is dead! Follow for more Windows privacy hacks.",
        "duration": 4.0
    }
]

md = [
    "# Uploaded Video 2 (Geolocation Privacy) — Pre-Render Scene Report (~28.5s @ 60 FPS)\n",
    "| # | Speaker | Step Path | Screen Used (or MOCK) | Target Found | Related Motion Graphic | PII Warning |",
    "|:---:|:---:|:---|:---|:---:|:---|:---|"
]

for idx, sc in enumerate(SCENES, start=1):
    sf = sc["screen_used"]
    found = "No"
    if sf in v2_screens and sc["target_kw"]:
        kw = sc["target_kw"].lower()
        found = "Yes" if any(kw in el.get("text", "").lower() for el in v2_screens[sf].get("ui_elements", [])) else "No"
    md.append(f"| **{idx}** | {sc['speaker'].capitalize()} | {sc['step_path']} | `{sf}` | {found} | {sc['motion_graphic']} | None |")

out_path = Path("E:/Ez_peter/output/ps_geolocation_scene_report.md")
out_path.parent.mkdir(parents=True, exist_ok=True)
with open(out_path, "w", encoding="utf-8") as f:
    f.write("\n".join(md))

print("\n".join(md))
print(f"\nSaved report to: {out_path}")
