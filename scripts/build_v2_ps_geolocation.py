import json
from pathlib import Path

INDEX_PATH = Path("E:/Ez_peter/screens/index.json")
with open(INDEX_PATH, "r", encoding="utf-8") as f:
    screens_map = {s["filename"]: s for s in json.load(f).get("screens", [])}

SCENES = [
    {
        "id": "hook_peter",
        "speaker": "peter",
        "step_label": "⚠️ PRIVACY ALERT",
        "scene_title": "Windows Is Tracking You 24/7?!",
        "step_path": "Hook > Live GPS Radar",
        "breadcrumbs": ["Windows 11", "lfsvc.exe", "Live GPS Tracking"],
        "screen_used": "MOCK",
        "mock_kind": "gps_radar",
        "target_keyword": None,
        "motion_graphic": "📡 LIVE GPS RADAR SWEEP",
        "dialogue": "WAIT, Windows is literally tracking my exact GPS location right now?!"
    },
    {
        "id": "setup_stewie",
        "speaker": "stewie",
        "step_label": "HIDDEN BACKGROUND SERVICE",
        "scene_title": "Meet Geolocation Service",
        "step_path": "Windows > Background > lfsvc",
        "breadcrumbs": ["Background", "Geolocation", "Always Active"],
        "screen_used": "MOCK",
        "mock_kind": "process_scanner",
        "target_keyword": None,
        "motion_graphic": "🔍 PROCESS SCANNER: LFSVC.EXE",
        "dialogue": "Of course it is, you paranoid potato. Microsoft leaves a hidden service called Geolocation running in the background."
    },
    {
        "id": "step1_stewie_keys",
        "speaker": "stewie",
        "step_label": "STEP 01 · OPEN RUN",
        "scene_title": "Press Win + R",
        "step_path": "Keyboard > Win + R",
        "breadcrumbs": ["Keyboard", "Win + R", "Run Dialog"],
        "screen_used": "MOCK (Ref Win+R swirl graphic marked DIRTY)",
        "mock_kind": "win_r_keycaps",
        "target_keyword": None,
        "motion_graphic": "⌨️ 3D KEYCAPS: WIN + R",
        "dialogue": "Press Windows and R right now,"
    },
    {
        "id": "step2_stewie_run",
        "speaker": "stewie",
        "step_label": "STEP 02 · LAUNCH SERVICES",
        "scene_title": "Type services.msc",
        "step_path": "Run > services.msc",
        "breadcrumbs": ["Win + R", "services.msc", "OK"],
        "screen_used": "run__services-msc.png",
        "mock_kind": None,
        "target_keyword": "OK",
        "motion_graphic": "⚡ RUN: SERVICES.MSC",
        "dialogue": "type services dot M S C, and hit Enter."
    },
    {
        "id": "step3_peter_scroll",
        "speaker": "peter",
        "step_label": "STEP 03 · FIND SERVICE",
        "scene_title": "Locate Geolocation Service",
        "step_path": "Services > Geolocation Service",
        "breadcrumbs": ["Services", "Scroll Down", "Geolocation Service"],
        "screen_used": "services__geolocation-list.png",
        "mock_kind": None,
        "target_keyword": "Geolocation",
        "motion_graphic": "🎯 TARGET: GEOLOCATION SERVICE",
        "dialogue": "Whoa, there's like a hundred things in here! Which one is it?"
    },
    {
        "id": "step3_stewie_open",
        "speaker": "stewie",
        "step_label": "STEP 03 · OPEN PROPERTIES",
        "scene_title": "Double-Click Geolocation",
        "step_path": "Services > Geolocation Service > Properties (Running)",
        "breadcrumbs": ["Geolocation Service", "Properties", "Running"],
        "screen_used": "services__geolocation-properties-running.png",
        "mock_kind": None,
        "target_keyword": "Stop",
        "motion_graphic": "🛑 CLICK STOP TO KILL",
        "dialogue": "Scroll down to Geolocation Service, double-click it, and hit Stop so it shuts down immediately."
    },
    {
        "id": "step4_peter_reboot",
        "speaker": "peter",
        "step_label": "STEP 04 · PREVENT RESTART",
        "scene_title": "Won't It Come Back?",
        "step_path": "Services > Geolocation Service > Properties (Stopped)",
        "breadcrumbs": ["Service Status", "Stopped", "Startup Type"],
        "screen_used": "services__geolocation-properties-stopped.png",
        "mock_kind": None,
        "target_keyword": "Manual",
        "motion_graphic": "🔄 STARTUP TYPE: MANUAL",
        "dialogue": "Wait, won't it just turn back on when I reboot?"
    },
    {
        "id": "step4_stewie_disable",
        "speaker": "stewie",
        "step_label": "STEP 04 · LOCK DISABLED",
        "scene_title": "Set Startup Type: Disabled",
        "step_path": "Properties > Startup type > Disabled",
        "breadcrumbs": ["Startup type", "Disabled", "Apply", "OK"],
        "screen_used": "MOCK",
        "mock_kind": "startup_dropdown",
        "target_keyword": None,
        "motion_graphic": "🔒 MANUAL → DISABLED",
        "dialogue": "Not if you switch Startup type from Manual to Disabled, then hit Apply and OK."
    },
    {
        "id": "step5_stewie_verify",
        "speaker": "stewie",
        "step_label": "VERIFIED · DISABLED",
        "scene_title": "Geolocation Locked Off",
        "step_path": "Services > Geolocation Service (Disabled)",
        "breadcrumbs": ["Geolocation Service", "Status: Blank", "Disabled"],
        "screen_used": "services__geolocation-disabled.png",
        "mock_kind": None,
        "target_keyword": "Disabled",
        "motion_graphic": "✅ STATUS: DISABLED",
        "dialogue": "Now it stays dead permanently."
    },
    {
        "id": "outro_peter",
        "speaker": "peter",
        "step_label": "PRIVACY PROTECTED",
        "scene_title": "Follow for More Tips!",
        "step_path": "Privacy > Shield Active",
        "breadcrumbs": ["GPS Off", "Tracker Dead", "Follow"],
        "screen_used": "MOCK",
        "mock_kind": "privacy_shield",
        "target_keyword": None,
        "motion_graphic": "🛡️ PRIVACY LOCKED · FOLLOW",
        "dialogue": "Boom, invisible! Follow before Windows invents another tracker."
    }
]

def lookup_target(screen_filename: str, keyword: str):
    if not keyword or screen_filename not in screens_map:
        return None, False
    sc = screens_map[screen_filename]
    if sc.get("status") != "CLEAN":
        return None, False
    kw_lower = keyword.lower()
    for el in sc.get("ui_elements", []):
        if kw_lower in el.get("text", "").lower():
            return {"x": el["x"], "y": el["y"], "w": el["w"], "h": el["h"]}, True
    return None, False

def generate_report():
    rows = []
    for idx, sc in enumerate(SCENES, start=1):
        sf = sc["screen_used"]
        is_mock = sf.startswith("MOCK")
        _, found = (None, False) if is_mock else lookup_target(sf, sc["target_keyword"])
        rows.append({
            "idx": idx,
            "speaker": sc["speaker"].capitalize(),
            "step_path": sc["step_path"],
            "screen_used": sf,
            "target_found": "Yes" if found else "No",
            "motion_graphic": sc["motion_graphic"]
        })

    md = [
        "# Uploaded Video 2 (Geolocation Privacy) — Pre-Render Scene Report\n",
        "| # | Speaker | Step Path | Screen Used (or MOCK) | Target Found | Motion Graphic & Effect |",
        "|:---:|:---:|:---|:---|:---:|:---|"
    ]
    for r in rows:
        md.append(f"| **{r['idx']}** | {r['speaker']} | {r['step_path']} | `{r['screen_used']}` | {r['target_found']} | {r['motion_graphic']} |")

    out_path = Path("E:/Ez_peter/output/v2_ps_scene_report.md")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    print(f"\nSaved report to: {out_path}")

if __name__ == "__main__":
    generate_report()
