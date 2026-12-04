"""
Pipeline UI Motion Graphics Engine
1080x1920 @ 60 FPS Automated Video Producer

Features:
- Natural dialogue / topic parsing
- Screenshot Library matching from /screens/index.json (CLEAN vs DIRTY / MOCK fallback)
- OCR target element coordinate lookup for cursor easing, click ripple, highlight ring, 1.3x-1.6x zoom, and toggle animation
- PII warning detection & optional blurring
- Pre-render approval report (--report-only)
- Parallel Playwright frame rendering + FFmpeg H.264 60 FPS encoding
"""

import argparse
import asyncio
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from playwright.async_api import async_playwright

FPS = 60
WIDTH = 1080
HEIGHT = 1920
NUM_WORKERS = 10
SCREENS_INDEX_PATH = Path("screens/index.json")


def load_screen_library():
    if SCREENS_INDEX_PATH.exists():
        with open(SCREENS_INDEX_PATH, "r", encoding="utf-8") as f:
            return json.load(f).get("screens", [])
    return []


def match_screen_from_library(step_text: str, breadcrumbs: list, screens: list):
    """
    Matches a step against CLEAN screens in screens/index.json.
    Returns (screen_entry_or_None, target_rect_or_None, target_found_bool, source_label)
    """
    lower = step_text.lower()
    bc_lower = " ".join(breadcrumbs).lower()
    combined = f"{lower} {bc_lower}"

    best_screen = None
    best_score = 0

    for sc in screens:
        sc_path = sc.get("detected_path", "").lower()
        sc_file = sc.get("filename", "").lower()
        score = 0
        for token in re.findall(r'[a-z0-9]+', combined):
            if len(token) < 3:
                continue
            if token in sc_path or token in sc_file:
                score += 2
        if score > best_score:
            best_score = score
            best_screen = sc

    if not best_screen or best_score < 2:
        return None, None, False, "MOCK"

    if best_screen.get("status") != "CLEAN":
        return None, None, False, f"MOCK (Ref '{best_screen['filename']}' marked DIRTY)"

    # Search OCR ui_elements for target element
    target_rect = None
    target_found = False
    search_terms = [b.lower() for b in breadcrumbs[-2:]] + re.findall(r'[a-z0-9]{3,}', lower)
    stopwords = {"open", "go", "to", "press", "type", "settings", "and", "the", "turn", "switch", "enable"}
    keywords = [t for t in search_terms if t not in stopwords]

    for elem in best_screen.get("ui_elements", []):
        etxt = elem.get("text", "").lower()
        for kw in keywords:
            if kw in etxt:
                target_rect = {"x": elem["x"], "y": elem["y"], "w": elem["w"], "h": elem["h"]}
                target_found = True
                break
        if target_found:
            break

    return best_screen, target_rect, target_found, best_screen["filename"]


class StepDetector:
    @staticmethod
    def detect_step(text: str, step_index: int = 1):
        clean = text.strip()
        lower = clean.lower()

        if ">" in clean or "→" in clean:
            delims = ">" if ">" in clean else "→"
            parts = [p.strip() for p in clean.split(delims)]
            return {
                "type": "settings_path",
                "title": " > ".join(parts),
                "breadcrumbs": parts,
                "view": "settings",
                "windowTitle": f"Windows Settings - {parts[-1]}",
                "zoom": {"scale": 1.08, "x": 20, "y": -10},
                "hasToggle": any(k in lower for k in ["enable", "toggle", "turn on", "turn off", "start", "end task", "clipboard", "developers"])
            }

        if "win +" in lower or "ctrl +" in lower or "alt +" in lower or "shortcut" in lower or "press " in lower:
            m = re.search(r'(win|ctrl|alt|shift)\s*\+\s*([a-z0-9]+)', lower, re.I)
            keys = [m.group(1).capitalize(), m.group(2).upper()] if m else ["Win", "V"]
            key_str = " + ".join(keys)
            return {
                "type": "shortcut",
                "title": f"Press {key_str}",
                "breadcrumbs": ["Keyboard", key_str, "Clipboard History" if keys == ["Win", "V"] else "Action"],
                "view": "keycaps",
                "windowTitle": f"Keyboard Shortcut - {key_str}",
                "zoom": {"scale": 1.0, "x": 0, "y": 0},
                "keys": keys,
                "hasToggle": False
            }

        if lower.startswith("type ") or lower.startswith("run ") or "cmd" in lower or "command prompt" in lower or "ipconfig" in lower or "ping" in lower:
            cmd = clean
            for prefix in ["type ", "run ", "execute "]:
                if lower.startswith(prefix):
                    cmd = clean[len(prefix):].strip()
                    break

            if "command prompt" in lower or cmd.lower() == "cmd":
                return {
                    "type": "open_app",
                    "title": "Open Command Prompt",
                    "breadcrumbs": ["Win + S", "cmd", "Run as Administrator"],
                    "view": "terminal",
                    "windowTitle": "Command Prompt (Administrator)",
                    "zoom": {"scale": 1.05, "x": 0, "y": 0},
                    "hasToggle": False
                }

            return {
                "type": "run_command",
                "title": f"Type {cmd}",
                "breadcrumbs": ["Terminal", cmd, "Output"],
                "view": "terminal",
                "windowTitle": f"Command Prompt - {cmd}",
                "zoom": {"scale": 1.14, "x": -15, "y": -20},
                "command": cmd,
                "hasToggle": False
            }

        if lower.startswith("open ") or lower.startswith("launch ") or lower.startswith("start "):
            app_name = clean
            for prefix in ["open ", "launch ", "start "]:
                if lower.startswith(prefix):
                    app_name = clean[len(prefix):].strip()
                    break

            return {
                "type": "open_app",
                "title": f"Open {app_name.capitalize()}",
                "breadcrumbs": ["Start Menu", "Search", app_name.capitalize()],
                "view": "chrome",
                "windowTitle": f"{app_name.capitalize()} Application",
                "zoom": {"scale": 1.0, "x": 0, "y": 0},
                "hasToggle": False
            }

        if "http://" in lower or "https://" in lower or ".com" in lower or ".org" in lower:
            return {
                "type": "website_card",
                "title": f"Visit {clean}",
                "breadcrumbs": ["Browser", "URL", clean],
                "view": "chrome",
                "windowTitle": f"Web - {clean}",
                "zoom": {"scale": 1.05, "x": 0, "y": 0},
                "hasToggle": False
            }

        return {
            "type": "custom_step",
            "title": clean.capitalize(),
            "breadcrumbs": ["Windows", f"Step {step_index}", clean[:24]],
            "view": "settings",
            "windowTitle": f"Windows - {clean[:24]}",
            "zoom": {"scale": 1.0, "x": 0, "y": 0},
            "hasToggle": any(k in lower for k in ["enable", "toggle", "turn on", "turn off", "end task"])
        }


def parse_dialogue_to_scenes(dialogue_input: str, total_seconds: float = 20.0, use_screens: bool = True, blur_pii: bool = False):
    raw_steps = [s.strip() for s in re.split(r'[,;\n]|\band then\b|\bthen\b', dialogue_input) if s.strip()]
    if not raw_steps:
        raw_steps = [dialogue_input]

    screens = load_screen_library() if use_screens else []
    num_steps = len(raw_steps)
    step_duration = total_seconds / float(num_steps)

    scenes = []
    report_rows = []
    current_time = 0.0

    for i, step_text in enumerate(raw_steps, start=1):
        detected = StepDetector.detect_step(step_text, step_index=i)
        start_t = round(current_time, 2)
        end_t = round(current_time + step_duration, 2)
        current_time = end_t

        num_beats = max(1, int(round(step_duration)))
        words = []
        tokens = step_text.split()
        for b in range(num_beats):
            b_start = round(start_t + b * (step_duration / num_beats), 2)
            b_end = round(start_t + (b + 1) * (step_duration / num_beats), 2)
            token = tokens[b] if b < len(tokens) else tokens[-1] if tokens else "step"
            words.append({"text": token, "start": b_start, "end": b_end})

        matched_screen, target_rect, target_found, screen_label = match_screen_from_library(
            step_text, detected["breadcrumbs"], screens
        )

        view_mode = "screenshot" if matched_screen else detected["view"]
        pii_warnings = matched_screen.get("pii_warnings", []) if matched_screen else []

        scene = {
            "id": f"scene_{i}_{detected['type']}",
            "step": i,
            "title": detected["title"],
            "breadcrumbs": detected["breadcrumbs"],
            "start": start_t,
            "end": end_t,
            "view": view_mode,
            "windowTitle": detected["windowTitle"],
            "zoom": detected["zoom"],
            "caption": step_text,
            "words": words
        }

        if matched_screen:
            scene["screenFile"] = matched_screen["filename"]
            scene["screenWidth"] = matched_screen["width"]
            scene["screenHeight"] = matched_screen["height"]
            scene["targetRect"] = target_rect
            scene["screenshotZoom"] = 1.45
            scene["hasToggle"] = detected.get("hasToggle", False)
            scene["blurPii"] = blur_pii
            scene["piiRects"] = []

        scenes.append(scene)
        report_rows.append({
            "step": i,
            "step_path": " > ".join(detected["breadcrumbs"]),
            "screen_used": screen_label,
            "target_found": "Yes" if target_found else "No",
            "pii_warning": "; ".join(pii_warnings) if pii_warnings else "None"
        })

    return scenes, report_rows


def generate_report_markdown(scenes: list, report_rows: list, total_seconds: float) -> str:
    md = [
        f"# Pre-Render Scene Report ({total_seconds:.1f}s @ 60 FPS)\n",
        "| Step # | Step Path | Screen Used (or MOCK) | Target Element Found | PII Warning |",
        "|:---:|:---|:---|:---:|:---|"
    ]
    for r in report_rows:
        md.append(f"| **{r['step']}** | {r['step_path']} | `{r['screen_used']}` | {r['target_found']} | {r['pii_warning']} |")
    return "\n".join(md)


def inject_config_to_html(scenes: list, total_seconds: float, src_html: str, dest_html: str):
    with open(src_html, "r", encoding="utf-8") as f:
        html = f.read()
    config_obj = {"fps": FPS, "totalDuration": total_seconds, "scenes": scenes}
    pattern = re.compile(r'window\.SCENE_CONFIG\s*=\s*\{.*?\n\s*\};', re.DOTALL)
    replacement = f"window.SCENE_CONFIG = {json.dumps(config_obj, indent=2)};"
    new_html = pattern.sub(replacement, html, count=1)
    with open(dest_html, "w", encoding="utf-8") as f:
        f.write(new_html)


async def render_worker(worker_id: int, frame_indices: list, html_uri: str, frames_dir: str):
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=["--disable-background-timer-throttling", "--disable-gpu", "--no-sandbox"]
        )
        page = await browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
        await page.goto(html_uri, wait_until="networkidle")
        for idx in frame_indices:
            t = idx / float(FPS)
            await page.evaluate(f"window.renderAt({t:.4f})")
            frame_path = os.path.join(frames_dir, f"frame_{idx:05d}.jpg")
            await page.screenshot(path=frame_path, type="jpeg", quality=95)
        await browser.close()


def render_all_frames_parallel(total_frames: int, html_file: str, frames_dir: str):
    os.makedirs(frames_dir, exist_ok=True)
    html_uri = Path(html_file).resolve().as_uri()
    all_indices = list(range(total_frames))
    chunk_size = (total_frames + NUM_WORKERS - 1) // NUM_WORKERS
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    async def main_render():
        coros = [
            render_worker(w, all_indices[w * chunk_size:(w + 1) * chunk_size], html_uri, frames_dir)
            for w in range(NUM_WORKERS)
            if all_indices[w * chunk_size:(w + 1) * chunk_size]
        ]
        await asyncio.gather(*coros)

    t0 = time.time()
    print(f"Rendering {total_frames} frames across {NUM_WORKERS} workers...")
    loop.run_until_complete(main_render())
    loop.close()
    print(f"Rendered {total_frames} frames in {time.time() - t0:.2f}s")


def encode_mp4(frames_dir: str, audio_file: str, out_mp4: str):
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    cmd = ["ffmpeg", "-y", "-r", str(FPS), "-i", os.path.join(frames_dir, "frame_%05d.jpg")]
    if audio_file and os.path.exists(audio_file):
        cmd.extend(["-i", audio_file, "-c:a", "aac", "-b:a", "192k"])
    else:
        cmd.extend(["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100", "-c:a", "aac", "-b:a", "128k"])
    cmd.extend(["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-shortest", out_mp4])
    subprocess.run(cmd, check=True)


def run_pipeline(dialogue_input: str, total_seconds: float = 20.0, audio_file: str = None,
                 out_mp4: str = "output/ui_sample_20s_60fps.mp4", report_only: bool = False, blur_pii: bool = False):
    scenes, report_rows = parse_dialogue_to_scenes(dialogue_input, total_seconds=total_seconds, use_screens=True, blur_pii=blur_pii)
    report_md = generate_report_markdown(scenes, report_rows, total_seconds)
    os.makedirs("output", exist_ok=True)
    with open("output/scene_report.md", "w", encoding="utf-8") as f:
        f.write(report_md)
    print("\n" + report_md + "\n")

    if report_only:
        print("Report-only mode enabled. Waiting for user approval before rendering.")
        return None

    html_src = "video-engine/ui_motion/index.html"
    html_job = "video-engine/ui_motion/render_job.html"
    inject_config_to_html(scenes, total_seconds, html_src, html_job)

    total_frames = int(round(total_seconds * FPS))
    frames_dir = "frames_ui_motion"
    render_all_frames_parallel(total_frames, html_job, frames_dir)
    encode_mp4(frames_dir, audio_file, out_mp4)

    final_dest = os.path.join("final_output", os.path.basename(out_mp4))
    os.makedirs("final_output", exist_ok=True)
    shutil.copy2(out_mp4, final_dest)
    print(f"Master video saved to: {final_dest}")
    return final_dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UI Motion Graphics Pipeline")
    parser.add_argument("--dialogue", type=str, default="open Chrome, open Command Prompt, type ipconfig, press Win + V, Settings > System > Clipboard")
    parser.add_argument("--seconds", type=float, default=20.0)
    parser.add_argument("--audio", type=str, default="audio/sample_20s_narration.wav")
    parser.add_argument("--out", type=str, default="output/ui_sample_20s_60fps.mp4")
    parser.add_argument("--report-only", action="store_true", help="Print pre-render scene report and exit without rendering")
    parser.add_argument("--blur-pii", action="store_true", help="Blur detected PII regions on screenshots")

    args = parser.parse_args()
    run_pipeline(
        dialogue_input=args.dialogue,
        total_seconds=args.seconds,
        audio_file=args.audio,
        out_mp4=args.out,
        report_only=args.report_only,
        blur_pii=args.blur_pii
    )
