import json
from pathlib import Path

INDEX_PATH = Path("E:/Ez_peter/screens_v2/index.json")
with open(INDEX_PATH, "r", encoding="utf-8") as f:
    screens_data = {s["filename"]: s for s in json.load(f).get("screens", [])}

SCENES = [
    {
        "id": "hook_peter",
        "speaker": "peter",
        "step_label": "PRIVACY ALERT · HOOK",
        "scene_title": "Windows Is Tracking Your GPS!",
        "step_path": "Windows > Background > Geolocation",
        "breadcrumbs": ["Windows 11", "Background", "GPS Tracking"],
        "screen_used": "MOCK (GPS Radar Hook)",
        "target_keyword": None,
        "motion_graphic": "📡 LIVE GPS RADAR PING",
        "dialogue": "WAIT—is Windows literally tracking my GPS location 24/7?!",
        "duration": 3.5
    },
    {
        "id": "hook_stewie",
        "speaker": "stewie",
        "step_label": "HIDDEN SERVICE · LFSVC",
        "scene_title": "Kill Geolocation Service",
        "step_path": "Windows > Services > lfsvc",
        "breadcrumbs": ["lfsvc", "Geofencing", "Kill Switch"],
        "screen_used": "MOCK (Privacy Threat Meter)",
        "target_keyword": None,
        "motion_graphic": "🛡️ PRIVACY THREAT METER",
        "dialogue": "Yes, fat man. Microsoft's Geolocation Service runs silently in the background—let's shut it down in ten seconds.",
        "duration": 4.5
    },
    {
        "id": "step1_keys",
        "speaker": "peter",
        "step_label": "STEP 01 · SHORTCUT",
        "scene_title": "Press Win + R",
        "step_path": "Keyboard > Win + R > Run",
        "breadcrumbs": ["Keyboard", "Win + R", "Run Dialog"],
        "screen_used": "MOCK (3D Keycaps Win + R)",
        "target_keyword": None,
        "motion_graphic": "⌨️ 3D KEYCAP PRESS: WIN + R",
        "dialogue": "Alright, how do I open the hidden services menu?",
        "duration": 2.5
    },
    {
        "id": "step1_run",
        "speaker": "stewie",
        "step_label": "STEP 01 · COMMAND",
        "scene_title": "Run services.msc",
        "step_path": "Win + R > Run > services.msc",
        "breadcrumbs": ["Win + R", "services.msc", "OK"],
        "screen_used": "run__services-msc.png",
        "target_keyword": "services.msc",
        "motion_graphic": "⚡ LAUNCH SERVICES.MSC",
        "dialogue": "Press Windows and R, type services dot m s c, and hit Enter.",
        "duration": 3.5
    },
    {
        "id": "step2_find",
        "speaker": "stewie",
        "step_label": "STEP 02 · LOCATE",
        "scene_title": "Find Geolocation Service",
        "step_path": "Services > Geolocation Service (Running)",
        "breadcrumbs": ["Services", "Geolocation Service", "Double-Click"],
        "screen_used": "services__geolocation-running.png",
        "target_keyword": "Geolocation Service",
        "motion_graphic": "🔍 TARGET: GEOLOCATION SERVICE",
        "dialogue": "Scroll down to Geolocation Service—see how it says Running? Double-click it.",
        "duration": 4.0
    },
    {
        "id": "step3_stop",
        "speaker": "stewie",
        "step_label": "STEP 03 · STOP",
        "scene_title": "Stop the Service Now",
        "step_path": "Geolocation Service Properties > Stop",
        "breadcrumbs": ["Properties", "Service status", "Stop"],
        "screen_used": "services__geolocation-properties-stop.png",
        "target_keyword": "Stop",
        "motion_graphic": "🛑 STATUS: RUNNING → STOPPED",
        "dialogue": "First, click Stop so it shuts down immediately.",
        "duration": 3.0
    },
    {
        "id": "step4_disable",
        "speaker": "stewie",
        "step_label": "STEP 04 · DISABLE",
        "scene_title": "Set Startup to Disabled",
        "step_path": "Geolocation Service Properties > Startup type > Disabled",
        "breadcrumbs": ["Startup type", "Disabled", "Apply & OK"],
        "screen_used": "services__geolocation-startup-disabled.png",
        "target_keyword": "Disabled",
        "motion_graphic": "🔒 STARTUP: MANUAL → DISABLED",
        "dialogue": "Then switch Startup type from Manual to Disabled, and hit Apply.",
        "duration": 4.0
    },
    {
        "id": "outro_peter",
        "speaker": "peter",
        "step_label": "PRIVACY LOCKED",
        "scene_title": "Tracking Disabled!",
        "step_path": "Services > Geolocation Service (Disabled)",
        "breadcrumbs": ["Geolocation Service", "Disabled", "Protected"],
        "screen_used": "services__geolocation-disabled.png",
        "target_keyword": "Geolocation Service",
        "motion_graphic": "✅ PRIVACY LOCKED · FOLLOW",
        "dialogue": "Boom—location tracking is dead! Follow for more Windows privacy hacks.",
        "duration": 4.0
    }
]

def lookup_target(screen_filename: str, keyword: str):
    if not keyword or screen_filename not in screens_data:
        return None, False
    sc = screens_data[screen_filename]
    kw_lower = keyword.lower()
    for el in sc.get("ui_elements", []):
        if kw_lower in el.get("text", "").lower():
            return {"x": el["x"], "y": el["y"], "w": el["w"], "h": el["h"]}, True
    return None, False

def generate_report():
    rows = []
    t_cur = 0.0
    for idx, sc in enumerate(SCENES, start=1):
        t0, t1 = round(t_cur, 2), round(t_cur + sc["duration"], 2)
        t_cur = t1
        sfile = sc["screen_used"]
        is_mock = sfile.startswith("MOCK")
        _, found = (None, False) if is_mock else lookup_target(sfile, sc["target_keyword"])
        rows.append({
            "idx": idx,
            "time": f"{t0:.1f}s - {t1:.1f}s",
            "speaker": sc["speaker"].capitalize(),
            "step_path": sc["step_path"],
            "screen_used": sfile,
            "target_found": "Yes" if found else "No",
            "motion_graphic": sc["motion_graphic"]
        })

    md = [
        f"# Peter & Stewie — Geolocation Privacy (Uploaded Video 2) Pre-Render Report (~{t_cur:.1f}s @ 60 FPS)\n",
        "| # | Time | Speaker | Step Path | Screen Used (or MOCK) | Target Found | Motion Graphic Effect |",
        "|:---:|:---:|:---:|:---|:---|:---:|:---|"
    ]
    for r in rows:
        md.append(f"| **{r['idx']}** | {r['time']} | {r['speaker']} | {r['step_path']} | `{r['screen_used']}` | {r['target_found']} | {r['motion_graphic']} |")

    out_path = Path("E:/Ez_peter/output/ps_v2_scene_report.md")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print("\n".join(md))
    print(f"\nSaved report to: {out_path}")

if __name__ == "__main__":
    generate_report()
