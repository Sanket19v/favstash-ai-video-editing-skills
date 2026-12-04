import json
import os
from pathlib import Path

SCREENS_INDEX_PATH = Path("E:/Ez_peter/screens/index.json")

with open(SCREENS_INDEX_PATH, "r", encoding="utf-8") as f:
    screens_data = {s["filename"]: s for s in json.load(f).get("screens", [])}

# Peter & Stewie Windows Tips Scenes (combining CLEAN screenshots + MOCKs + related motion graphics)
SCENES = [
    {
        "id": "hook_peter",
        "speaker": "peter",
        "step_label": "NEW WINDOWS PC?",
        "scene_title": "Why Is My New PC Slow?",
        "step_path": "Windows > Desktop",
        "breadcrumbs": ["Windows 11", "Default Settings", "Slowdown"],
        "screen_used": "windows__desktop.png",
        "target_keyword": None,
        "motion_graphic": "⚡ 4 HIDDEN SETTINGS",
        "dialogue": "Bro, my brand new Windows laptop already feels slower than a dial-up toaster!",
        "duration": 4.0
    },
    {
        "id": "hook_stewie",
        "speaker": "stewie",
        "step_label": "4 MUST-CHANGE SETTINGS",
        "scene_title": "Fix These 4 Defaults First",
        "step_path": "Windows > Checklist",
        "breadcrumbs": ["1. Extensions", "2. Clipboard", "3. Ads", "4. End Task"],
        "screen_used": "MOCK",
        "target_keyword": None,
        "motion_graphic": "🛠️ SYSTEM TWEAK CARD",
        "dialogue": "Because you didn't change the four default settings Microsoft hides from you, fat man.",
        "duration": 4.0
    },
    {
        "id": "tip1_peter",
        "speaker": "peter",
        "step_label": "TIP 01 · SECURITY",
        "scene_title": "Show File Extensions",
        "step_path": "File Explorer > Documents",
        "breadcrumbs": ["File Explorer", "Documents", "Hidden Extensions"],
        "screen_used": "file-explorer__documents.png",
        "target_keyword": "Invoice.pdf",
        "motion_graphic": "📄 FAKE PDF RISK",
        "dialogue": "Wait, why would I care about file extensions?",
        "duration": 2.5
    },
    {
        "id": "tip1_stewie_menu",
        "speaker": "stewie",
        "step_label": "TIP 01 · SECURITY",
        "scene_title": "File Explorer > View > Show",
        "step_path": "File Explorer > View > Show > File name extensions",
        "breadcrumbs": ["File Explorer", "View", "Show", "File name extensions"],
        "screen_used": "MOCK (Ref 'file-explorer__view__show.png' marked DIRTY)",
        "target_keyword": "File name extensions",
        "motion_graphic": "☑️ MENU DROPDOWN MOCK",
        "dialogue": "Open File Explorer, click View, then Show, and turn on File name extensions.",
        "duration": 4.0
    },
    {
        "id": "tip1_stewie_reveal",
        "speaker": "stewie",
        "step_label": "TIP 01 · SECURITY",
        "scene_title": "Spot Fake .EXE Traps",
        "step_path": "File Explorer > Documents (Extensions On)",
        "breadcrumbs": ["File Explorer", "Invoice.pdf.exe", "Malware Blocked"],
        "screen_used": "file-explorer__documents__extensions.png",
        "target_keyword": "Invoice.pdf.exe",
        "motion_graphic": "🚨 NOT A PDF — .EXE TRAP!",
        "dialogue": "Otherwise that Invoice dot PDF could actually be an executable virus!",
        "duration": 3.5
    },
    {
        "id": "tip2_peter",
        "speaker": "peter",
        "step_label": "TIP 02 · PRODUCTIVITY",
        "scene_title": "Lost Your Copied Text?",
        "step_path": "Notepad > Grocery list",
        "breadcrumbs": ["Copy", "Overwrite", "Lost Text"],
        "screen_used": "notepad__grocery-list.png",
        "target_keyword": "Grocery",
        "motion_graphic": "📋 CLIPBOARD OVERWRITTEN",
        "dialogue": "Ugh, I just copied over my password again. Now it's gone forever!",
        "duration": 3.5
    },
    {
        "id": "tip2_stewie_keys",
        "speaker": "stewie",
        "step_label": "TIP 02 · PRODUCTIVITY",
        "scene_title": "Press Win + V",
        "step_path": "Keyboard > Win + V > Turn on",
        "breadcrumbs": ["Win + V", "Clipboard History", "Turn On"],
        "screen_used": "MOCK (Ref 'clipboard__turn-on.png' marked DIRTY)",
        "target_keyword": "Win + V",
        "motion_graphic": "⌨️ 3D KEYCAP PRESS: WIN + V",
        "dialogue": "Press Windows and V right now.",
        "duration": 2.0
    },
    {
        "id": "tip2_stewie_history",
        "speaker": "stewie",
        "step_label": "TIP 02 · PRODUCTIVITY",
        "scene_title": "Keep Everything You Copy",
        "step_path": "Clipboard > History",
        "breadcrumbs": ["Win + V", "History Stack", "Pinned Clips"],
        "screen_used": "clipboard__history.png",
        "target_keyword": "Clipboard history",
        "motion_graphic": "📚 MULTI-CLIP STACK",
        "dialogue": "Turn on Clipboard History and every link, code, and screenshot stays saved in one stack.",
        "duration": 4.5
    },
    {
        "id": "tip3_peter",
        "speaker": "peter",
        "step_label": "TIP 03 · CLEAN UI",
        "scene_title": "Ads in Your Start Menu?",
        "step_path": "Start Menu > Recommended",
        "breadcrumbs": ["Start Menu", "Recommended", "Promoted Ads"],
        "screen_used": "MOCK (Ref 'start-menu__recommended.png' marked DIRTY)",
        "target_keyword": "Promoted",
        "motion_graphic": "🚫 START MENU AD BLOCKER",
        "dialogue": "Also, why is my Start Menu trying to sell me Puzzle Kingdom?",
        "duration": 3.0
    },
    {
        "id": "tip3_stewie_settings",
        "speaker": "stewie",
        "step_label": "TIP 03 · CLEAN UI",
        "scene_title": "Settings > Personalization > Start",
        "step_path": "Settings > Personalization > Start",
        "breadcrumbs": ["Settings", "Personalization", "Start", "Recommendations OFF"],
        "screen_used": "settings__personalization__start.png",
        "target_keyword": "recommendations",
        "motion_graphic": "🎚️ TOGGLE RECOMMENDATIONS OFF",
        "dialogue": "Open Settings, go to Personalization, click Start, and flip off those sneaky recommendations.",
        "duration": 4.5
    },
    {
        "id": "tip4_peter",
        "speaker": "peter",
        "step_label": "TIP 04 · POWER USER",
        "scene_title": "App Frozen Solid?",
        "step_path": "Settings > Home",
        "breadcrumbs": ["Frozen App", "Task Manager", "Too Slow"],
        "screen_used": "settings__home.png",
        "target_keyword": "Recommended",
        "motion_graphic": "❄️ APP FROZEN FREEZE",
        "dialogue": "And what if an app freezes solid?",
        "duration": 2.5
    },
    {
        "id": "tip4_stewie_dev",
        "speaker": "stewie",
        "step_label": "TIP 04 · POWER USER",
        "scene_title": "Enable End Task Toggle",
        "step_path": "Settings > System > For developers",
        "breadcrumbs": ["Settings", "System", "For developers", "End task ON"],
        "screen_used": "settings__system__for-developers.png",
        "target_keyword": "End task",
        "motion_graphic": "🎚️ TOGGLE END TASK: OFF → ON",
        "dialogue": "Search End task in Settings, switch it on,",
        "duration": 2.5
    },
    {
        "id": "tip4_stewie_kill",
        "speaker": "stewie",
        "step_label": "TIP 04 · POWER USER",
        "scene_title": "Right-Click Taskbar to Kill",
        "step_path": "Taskbar > End task",
        "breadcrumbs": ["Taskbar", "Right-Click", "End task"],
        "screen_used": "taskbar__end-task.png",
        "target_keyword": "End task",
        "motion_graphic": "⚡ INSTANT TASK KILL",
        "dialogue": "and next time just right-click the taskbar icon to kill it instantly.",
        "duration": 3.5
    },
    {
        "id": "outro_peter",
        "speaker": "peter",
        "step_label": "NEW PC CHECKLIST",
        "scene_title": "Follow for Part 2!",
        "step_path": "Checklist > All 4 Complete",
        "breadcrumbs": ["✓ Extensions", "✓ Win + V", "✓ No Ads", "✓ End Task"],
        "screen_used": "MOCK",
        "target_keyword": None,
        "motion_graphic": "✅ 4/4 COMPLETE · FOLLOW",
        "dialogue": "Whoa, that actually worked! Follow for part two before I break something else.",
        "duration": 4.0
    }
]

def lookup_target(screen_filename: str, keyword: str):
    if not keyword or screen_filename not in screens_data:
        return None, False
    sc = screens_data[screen_filename]
    if sc.get("status") != "CLEAN":
        return None, False
    kw_lower = keyword.lower()
    for el in sc.get("ui_elements", []):
        if kw_lower in el.get("text", "").lower():
            return {"x": el["x"], "y": el["y"], "w": el["w"], "h": el["h"]}, True
    return None, False

def generate_report():
    rows = []
    t_cur = 0.0
    for idx, sc in enumerate(SCENES, start=1):
        t_start = round(t_cur, 2)
        t_end = round(t_cur + sc["duration"], 2)
        t_cur = t_end

        screen_file = sc["screen_used"]
        is_mock = screen_file.startswith("MOCK")
        rect, found = (None, False) if is_mock else lookup_target(screen_file, sc["target_keyword"])
        pii = []
        if not is_mock and screen_file in screens_data:
            pii = screens_data[screen_file].get("pii_warnings", [])

        rows.append({
            "idx": idx,
            "time": f"{t_start:.1f}s - {t_end:.1f}s",
            "speaker": sc["speaker"].capitalize(),
            "step_path": sc["step_path"],
            "screen_used": screen_file,
            "target_found": "Yes" if found else "No",
            "motion_graphic": sc["motion_graphic"],
            "pii_warning": "; ".join(pii) if pii else "None"
        })

    md = [
        f"# Peter & Stewie Windows Tips — Pre-Render Scene Report ({t_cur:.1f}s @ 60 FPS)\n",
        "| # | Time | Speaker | Step Path | Screen Used (or MOCK) | Target Found | Related Motion Graphic | PII Warning |",
        "|:---:|:---:|:---:|:---|:---|:---:|:---|:---|"
    ]
    for r in rows:
        md.append(
            f"| **{r['idx']}** | {r['time']} | {r['speaker']} | {r['step_path']} | `{r['screen_used']}` | {r['target_found']} | {r['motion_graphic']} | {r['pii_warning']} |"
        )

    out_path = Path("E:/Ez_peter/output/peter_stewie_scene_report.md")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    print("\n".join(md))
    print(f"\nSaved report to: {out_path}")

if __name__ == "__main__":
    generate_report()
