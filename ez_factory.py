r"""
ez_factory.py — Unified, Low-Token All-in-One 60 FPS Video Factory for E:\Ez_peter
Runs audio synthesis, word alignment, HTML engine build, 60 FPS rendering, MP4 encoding,
and temp-frame cleanup in ONE command with minimal console output.

Usage:
  python ez_factory.py --job path/to/job.json
"""

import argparse
import asyncio
import base64
from concurrent.futures import ThreadPoolExecutor
import json
import os
import shutil
import subprocess
import time
from pathlib import Path
import requests
from pydub import AudioSegment
from playwright.async_api import async_playwright

from web_media import resolve_scene_web_media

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
    "peter": "b1d36a18f8d84bd59dead30474cbe3d7",
    "stewie": "08311ef33d5243ef9d8cdd87234e5982"
}
HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json", "model": "s2.1-pro-free"}
FPS = 60
NUM_WORKERS = 12
_WIN_GAMEPLAY = r"C:\videolab\assets\gameplays\Minecraft Parkour Gameplay NO COPYRIGHT (Vertical)(1080P_60FPS)_4.mp4"
_REPO_GAMEPLAY = str(Path(__file__).resolve().parent / "video-engine" / "assets" / "minecraft_bg.mp4")
DEFAULT_GAMEPLAY = _WIN_GAMEPLAY if Path(_WIN_GAMEPLAY).exists() else _REPO_GAMEPLAY


def _has_amf_encoder() -> bool:
    """Return True if FFmpeg supports AMD AMF hardware H.264 encoding."""
    try:
        res = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True, timeout=5)
        return "h264_amf" in res.stdout
    except Exception:
        return False


def _download_tts_if_missing(task: tuple[int, str, str, Path]):
    idx, spk, line, mp3 = task
    if not mp3.exists() or mp3.stat().st_size < 1000:
        r = requests.post(
            "https://api.fish.audio/v1/tts",
            headers=HEADERS,
            json={"text": line, "reference_id": VOICE_IDS[spk], "format": "mp3", "model": "s2.1-pro-free"},
            timeout=60,
        )
        r.raise_for_status()
        mp3.write_bytes(r.content)


def trim_silence(seg: AudioSegment, thresh_db: float = -42.0, pad_ms: int = 80) -> AudioSegment:
    step = 10
    s_ms, e_ms = 0, len(seg)
    for ms in range(0, len(seg), step):
        if seg[ms:ms+step].dBFS > thresh_db:
            s_ms = max(0, ms - pad_ms); break
    for ms in range(len(seg) - step, 0, -step):
        if seg[ms:ms+step].dBFS > thresh_db:
            e_ms = min(len(seg), ms + step + pad_ms); break
    return seg[s_ms:e_ms]


def synthesize_audio(slug: str, scenes: list, audio_dir: Path):
    turn_dir = audio_dir / slug
    turn_dir.mkdir(parents=True, exist_ok=True)
    tasks = []
    for idx, sc in enumerate(scenes):
        spk = sc["speaker"].lower()
        mp3 = turn_dir / f"line_{idx:02d}_{spk}.mp3"
        tasks.append((idx, spk, sc["line"], mp3))
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(_download_tts_if_missing, tasks))

    master = AudioSegment.empty()
    turn_ranges, chunks = [], []
    cur, c_idx = 0.0, 0

    for idx, sc in enumerate(scenes):
        spk = sc["speaker"].lower()
        line = sc["line"]
        mp3 = turn_dir / f"line_{idx:02d}_{spk}.mp3"

        seg = trim_silence(AudioSegment.from_mp3(mp3).set_frame_rate(44100).set_channels(2))
        pause = AudioSegment.silent(duration=110, frame_rate=44100).set_channels(2)
        s_dur = len(seg) / 1000.0
        t_dur = (len(seg) + len(pause)) / 1000.0
        t_start, t_end = round(cur, 3), round(cur + t_dur, 3)
        master += seg + pause

        turn_ranges.append({"line_index": idx, "speaker": spk, "start": t_start, "speech_end": round(cur + s_dur, 3), "end": t_end})
        words_raw = line.split()
        total_chars = sum(len(w) for w in words_raw) or 1
        w_cur, word_objs = t_start, []
        for w in words_raw:
            w_dur = s_dur * (len(w) / total_chars)
            word_objs.append({"text": w, "global_start": round(w_cur, 3), "global_end": round(w_cur + w_dur, 3)})
            w_cur += w_dur
        i = 0
        while i < len(word_objs):
            grp = word_objs[i:i+3]
            disp_end = word_objs[i+3]["global_start"] if (i+3) < len(word_objs) else t_end
            chunks.append({"chunk_index": c_idx, "turn_index": idx, "speaker": spk, "start": grp[0]["global_start"], "end": grp[-1]["global_end"], "display_end": disp_end, "words": grp})
            c_idx += 1; i += 3
        cur = t_end

    wav_path = audio_dir / f"master_{slug}.wav"
    master.export(wav_path, format="wav")
    return wav_path, {"total_duration": round(cur, 3), "turn_ranges": turn_ranges, "chunks": chunks}


async def _cdp_worker(browser, indices, uri: str, frames_dir: str, fps: int):
    """Render assigned frame indices using a CDP session on a shared GPU Chromium browser."""
    ctx = await browser.new_context(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    page = await ctx.new_page()
    cdp = await ctx.new_cdp_session(page)
    await page.goto(uri, wait_until="load")
    for idx in indices:
        await page.evaluate(f"window.renderAt({idx / float(fps):.4f})")
        shot = await cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 90})
        Path(frames_dir, f"frame_{idx:05d}.jpg").write_bytes(base64.b64decode(shot["data"]))
    await ctx.close()


async def _render_frames_with_browser(browser, html_path: Path, frames_dir: Path, total_frames: int, fps: int):
    uri = html_path.resolve().as_uri()
    all_idx = list(range(total_frames))
    chunk = (total_frames + NUM_WORKERS - 1) // NUM_WORKERS
    await asyncio.gather(*[
        _cdp_worker(browser, all_idx[w * chunk:(w + 1) * chunk], uri, str(frames_dir), fps)
        for w in range(NUM_WORKERS) if all_idx[w * chunk:(w + 1) * chunk]
    ])


def _encode_mp4(frames_dir: Path, wav_path: Path, out_mp4: Path, fps: int, use_amf: bool):
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    vcodec = (
        ["-c:v", "h264_amf", "-quality", "speed", "-rc", "cqp", "-qp_i", "18", "-qp_p", "18", "-pix_fmt", "yuv420p"]
        if use_amf
        else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"]
    )
    subprocess.run([
        "ffmpeg", "-y", "-r", str(fps),
        "-i", str(frames_dir / "frame_%05d.jpg"),
        "-i", str(wav_path),
        *vcodec,
        "-c:a", "aac", "-b:a", "192k", "-shortest", str(out_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def render_video(html_path: Path, wav_path: Path, total_dur: float, out_mp4: Path, fps: int = FPS, browser=None, use_amf: bool | None = None):
    """Render HTML frames via shared CDP Chromium pool and encode to MP4."""
    total_frames = int(round(total_dur * fps))
    frames_dir = Path(f"E:/Ez_peter/frames_tmp_{html_path.stem}")
    shutil.rmtree(frames_dir, ignore_errors=True)
    frames_dir.mkdir(parents=True, exist_ok=True)

    if use_amf is None:
        use_amf = _has_amf_encoder()

    async def _run_standalone():
        async with async_playwright() as p:
            b = await p.chromium.launch(headless=True, args=["--disable-background-timer-throttling", "--no-sandbox"])
            await _render_frames_with_browser(b, html_path, frames_dir, total_frames, fps)
            await b.close()

    if browser is None:
        asyncio.run(_run_standalone())
    else:
        asyncio.get_event_loop().run_until_complete(_render_frames_with_browser(browser, html_path, frames_dir, total_frames, fps))

    _encode_mp4(frames_dir, wav_path, out_mp4, fps, use_amf)
    shutil.rmtree(frames_dir, ignore_errors=True)
    print(f"OK: {out_mp4} ({total_dur:.2f}s, {total_frames}f @ {fps}fps)")


def build_html(vid: dict, cap: dict, total_bg_frames: int, out_html: Path, bg_rel: str = "assets/bg_frames_factory", fps: int = FPS) -> Path:
    """Build self-contained HTML engine from job video spec + synthesized timings."""
    with ThreadPoolExecutor(max_workers=4) as pool:
        web_results = list(pool.map(lambda sc: resolve_scene_web_media(sc, fps=fps), vid["scenes"]))

    scenes_out = []
    for idx, sc in enumerate(vid["scenes"]):
        tr = cap["turn_ranges"][idx]
        s_copy = dict(sc)
        s_copy["speaker"] = tr["speaker"]
        s_copy["start"] = tr["start"]
        s_copy["end"] = tr["end"]
        if web_results[idx]:
            s_copy["web_media"] = web_results[idx]
        scenes_out.append(s_copy)

    pill_tag = vid.get("pill_tag", "WINDOWS TIPS BY EZ_PETER")
    screens_rel = vid.get("screens_rel", "../screens_ez_batch1")
    title = vid.get("title", vid["slug"])
    total_dur = cap["total_duration"]

    template = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>__TITLE__</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; -webkit-font-smoothing: antialiased; }
    body { background: #000; display: flex; justify-content: center; align-items: center; min-height: 100vh; font-family: 'Segoe UI Variable Display', 'Segoe UI', Inter, sans-serif; overflow: hidden; }
    #stage { position: relative; width: 1080px; height: 1920px; background: #000; overflow: hidden; }
    #minecraftBg { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 1; filter: brightness(0.84); }
    #topArea { position: absolute; top: 40px; left: 40px; width: 1000px; display: flex; flex-direction: column; align-items: center; z-index: 20; }
    #progressBar { width: 100%; height: 9px; display: flex; gap: 4px; margin-bottom: 16px; }
    .prog-seg { flex: 1; height: 100%; background: rgba(255,255,255,0.25); border-radius: 4px; overflow: hidden; }
    .prog-fill { width: 0%; height: 100%; background: #38bdf8; box-shadow: 0 0 10px #38bdf8; }
    #pillTag { background: rgba(0,0,0,0.8); backdrop-filter: blur(14px); color: #fff; font-size: 18px; font-weight: 800; letter-spacing: 2px; padding: 5px 22px; border-radius: 20px; margin-bottom: 8px; border: 1px solid rgba(255,255,255,0.2); }
    #stepLabel { color: #38bdf8; font-size: 24px; font-weight: 900; letter-spacing: 3px; text-transform: uppercase; margin-bottom: 4px; text-shadow: 0 2px 12px rgba(0,0,0,0.95); }
    #sceneTitle { font-size: 46px; font-weight: 900; text-align: center; line-height: 1.1; margin-bottom: 10px; color: #fff; text-shadow: 0 4px 18px rgba(0,0,0,0.95); }
    #breadcrumb { display: flex; align-items: center; justify-content: center; gap: 8px; background: rgba(15,23,42,0.85); backdrop-filter: blur(12px); padding: 6px 20px; border-radius: 20px; border: 1px solid rgba(255,255,255,0.2); }
    .path-token { background: rgba(255,255,255,0.18); color: #fff; padding: 2px 12px; border-radius: 8px; font-size: 18px; font-weight: 800; }
    .path-arrow { color: #38bdf8; font-size: 18px; }
    .path-action { background: #4f46e5; color: #fff; padding: 2px 14px; border-radius: 8px; font-size: 18px; font-weight: 800; }
    #showcaseContainer { position: absolute; top: 245px; left: 40px; width: 1000px; height: 700px; z-index: 10; display: flex; align-items: center; justify-content: center; }
    .showcase-card { width: 100%; height: 100%; background: rgba(248,250,252,0.96); border-radius: 30px; border: 2.5px solid rgba(255,255,255,0.9); box-shadow: 0 30px 70px rgba(0,0,0,0.68); overflow: hidden; display: flex; flex-direction: column; position: relative; }
    .card-header { height: 52px; background: #fff; border-bottom: 1.5px solid #e2e8f0; display: flex; align-items: center; justify-content: space-between; padding: 0 24px; flex-shrink: 0; }
    .card-dots { display: flex; gap: 9px; }
    .card-dot { width: 13px; height: 13px; border-radius: 50%; }
    .card-title-text { color: #475569; font-size: 16px; font-weight: 800; letter-spacing: 1.2px; text-transform: uppercase; }
    .card-badge { padding: 4px 14px; border-radius: 10px; font-size: 13px; font-weight: 900; }
    .badge-clean { background: #dcfce7; color: #15803d; }
    .badge-mock { background: #e0e7ff; color: #4338ca; }
    .card-body { flex: 1; position: relative; overflow: hidden; display: flex; align-items: center; justify-content: center; background: radial-gradient(circle at 50% 30%, #ffffff 0%, #edf2f7 100%); }
    .hook-stage { width: 100%; height: 100%; background: radial-gradient(circle at 50% 50%, #1e1b4b 0%, #090d16 78%); display: flex; flex-direction: column; align-items: center; justify-content: center; position: relative; overflow: hidden; }
    .shock-ring { position: absolute; border-radius: 50%; border: 3px solid rgba(239,68,68,0.55); pointer-events: none; }
    .hook-card { position: relative; z-index: 10; background: rgba(239,68,68,0.16); border: 2.5px solid #ef4444; border-radius: 26px; padding: 34px 48px; text-align: center; box-shadow: 0 0 45px rgba(239,68,68,0.45); }
    .floating-keys { position: absolute; bottom: 22px; left: 50%; transform: translateX(-50%); display: flex; align-items: center; gap: 14px; z-index: 60; background: rgba(15,23,42,0.88); backdrop-filter: blur(14px); padding: 14px 24px; border-radius: 22px; border: 2px solid rgba(129,140,248,0.7); box-shadow: 0 18px 40px rgba(0,0,0,0.45); }
    .mini-key { min-width: 78px; height: 74px; padding: 0 16px; background: #fff; border-radius: 14px; display: flex; align-items: center; justify-content: center; font-size: 24px; font-weight: 900; color: #0f172a; box-shadow: 0 8px 0 #cbd5e1; }
    .mini-key.pressed { transform: translateY(6px); box-shadow: 0 2px 0 #818cf8; background: #4f46e5; color: #fff; }
    .ss-wrap { position: relative; width: 920px; height: 580px; display: flex; align-items: center; justify-content: center; transform-origin: center center; }
    .ss-img { width: 920px; height: 580px; object-fit: contain; border-radius: 16px; box-shadow: 0 18px 40px rgba(15,23,42,0.16); }
    .hl-ring { position: absolute; border: 4px solid #4f46e5; border-radius: 12px; background: rgba(79,70,229,0.14); box-shadow: 0 0 28px rgba(79,70,229,0.6); pointer-events: none; }
    .status-pill { position: absolute; top: 22px; right: 22px; background: #4f46e5; color: #fff; font-size: 20px; font-weight: 900; padding: 10px 22px; border-radius: 16px; border: 2px solid #fff; box-shadow: 0 12px 28px rgba(79,70,229,0.45); z-index: 30; }
    .ui-cursor { position: absolute; width: 40px; height: 40px; z-index: 50; pointer-events: none; filter: drop-shadow(0 4px 10px rgba(0,0,0,0.35)); }
    .ui-ripple { position: absolute; width: 64px; height: 64px; border-radius: 50%; border: 4px solid #4f46e5; background: rgba(79,70,229,0.25); z-index: 49; pointer-events: none; }
    .panel { width: 860px; background: #fff; border-radius: 26px; padding: 34px; border: 2px solid #e2e8f0; box-shadow: 0 20px 45px rgba(15,23,42,0.1); display: flex; flex-direction: column; gap: 20px; }
    .term { width: 900px; height: 560px; background: #0b0f19; border-radius: 24px; padding: 34px; font-family: 'JetBrains Mono', Consolas, monospace; color: #e2e8f0; font-size: 22px; line-height: 1.65; border: 2px solid #334155; box-shadow: 0 25px 50px rgba(0,0,0,0.35); }
    #motionBadge { position: absolute; top: 960px; left: 50%; transform: translateX(-50%); z-index: 25; padding: 8px 28px; border-radius: 32px; font-size: 22px; font-weight: 900; letter-spacing: 1.5px; text-transform: uppercase; background: #4f46e5; color: #fff; border: 2px solid rgba(255,255,255,0.4); box-shadow: 0 12px 30px rgba(0,0,0,0.65); white-space: nowrap; }
    #captions { position: absolute; top: 1020px; left: 40px; width: 1000px; height: 160px; display: flex; align-items: center; justify-content: center; flex-wrap: wrap; gap: 12px 16px; text-align: center; z-index: 30; }
    .caption-word { font-size: 56px; font-weight: 900; color: #fff; letter-spacing: -1px; line-height: 1.1; padding: 6px 18px; border-radius: 20px; display: inline-block; background: rgba(10,10,10,0.8); backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.18); }
    .caption-word.word-active { background: #1a6cf0 !important; color: #fff !important; transform: scale(1.08); border: 2px solid #60a5fa !important; box-shadow: 0 10px 30px rgba(26,108,240,0.65); }
    .char-layer { position: absolute; bottom: -150px; left: 0; width: 1080px; height: 1920px; pointer-events: none; z-index: 15; }
    #peterImg, #stewieImg { position: absolute; left: 0; bottom: 0; width: 1080px; height: 1920px; object-fit: contain; transform-origin: bottom center; filter: drop-shadow(0 25px 35px rgba(0,0,0,0.5)); }
    #peterImg { transform: translateX(-1200px); }
    #stewieImg { transform: translateX(1200px); }
  </style>
</head>
<body>
  <div id="stage">
    <img id="minecraftBg" src="__BG_REL__/frame_00001.jpg" alt="Minecraft">
    <div id="topArea">
      <div id="progressBar"></div>
      <div id="pillTag">__PILL_TAG__</div>
      <div id="stepLabel"></div>
      <div id="sceneTitle"></div>
      <div id="breadcrumb"></div>
    </div>
    <div id="showcaseContainer">
      <div class="showcase-card">
        <div class="card-header">
          <div class="card-dots"><div class="card-dot" style="background:#ff5f56"></div><div class="card-dot" style="background:#ffbd2e"></div><div class="card-dot" style="background:#27c93f"></div></div>
          <div class="card-title-text" id="cardHeaderTitle">WINDOWS UI</div>
          <div class="card-badge badge-clean" id="cardSourceBadge">CLEAN</div>
        </div>
        <div class="card-body" id="cardBody"></div>
      </div>
    </div>
    <div id="motionBadge"></div>
    <div id="captions"></div>
    <div class="char-layer">
      <img id="peterImg" src="../assets/peter.png" alt="Peter">
      <img id="stewieImg" src="../assets/stewie.png" alt="Stewie">
    </div>
  </div>
  <script>
    const CAPTIONS_DATA = __CAPTIONS_JSON__;
    const SCENES = __SCENES_JSON__;
    const TOTAL_DURATION = __TOTAL_DURATION__;
    const TOTAL_BG_FRAMES = __TOTAL_BG_FRAMES__;
    const RENDER_FPS = __RENDER_FPS__;
    const SCREENS_REL = "__SCREENS_REL__";
    function easeOutCubic(x) { return 1 - Math.pow(1 - x, 3); }
    function easeInOut(x) { return x < 0.5 ? 4*x*x*x : 1 - Math.pow(-2*x+2, 3)/2; }
    document.getElementById('progressBar').innerHTML = SCENES.map(() => `<div class="prog-seg"><div class="prog-fill"></div></div>`).join('');

    function renderHookStage(icon, headline, sub, tRel) {
      const p1 = (tRel * 1.8) % 1, p2 = (tRel * 1.8 + 0.5) % 1;
      const shake = Math.sin(tRel * 36) * 7;
      const zoom = 0.88 + 0.16 * easeOutCubic(Math.min(1, tRel * 1.6));
      return `<div class="hook-stage"><div class="shock-ring" style="width:${140+p1*440}px;height:${140+p1*440}px;opacity:${1-p1};"></div><div class="shock-ring" style="width:${140+p2*440}px;height:${140+p2*440}px;opacity:${1-p2};"></div><div class="hook-card" style="transform:translateX(${shake}px) scale(${zoom});"><div style="font-size:74px;margin-bottom:10px;">${icon}</div><div style="font-size:40px;font-weight:900;color:#fff;">${headline}</div><div style="font-size:22px;font-weight:800;color:#fca5a5;margin-top:8px;">${sub}</div></div></div>`;
    }

    function renderParallelKeys(sc, activeWordText, tRel) {
      if (!sc.parallel_keys) return '';
      const wLower = (activeWordText || '').toLowerCase();
      const isKeyWord = sc.key_words && sc.key_words.some(kw => wLower.includes(kw));
      const pressed = isKeyWord || (tRel >= 0.25 && tRel <= 1.35);
      return `<div class="floating-keys">` + sc.parallel_keys.map((k, idx) =>
        `<div class="mini-key ${pressed ? 'pressed' : ''}">${k}</div>` + (idx < sc.parallel_keys.length - 1 ? `<span style="color:#94a3b8;font-size:26px;font-weight:900;">+</span>` : '')
      ).join('') + `</div>`;
    }

    function springOut(x) {
      const c4 = (2 * Math.PI) / 3;
      return x <= 0 ? 0 : x >= 1 ? 1 : Math.pow(2, -10 * x) * Math.sin((x * 10 - 0.75) * c4) + 1;
    }

    function cursorSvg(x, y, clicking) {
      return `<svg class="ui-cursor" style="left:${x}px;top:${y}px;" viewBox="0 0 24 24" fill="none"><path d="M5.5 3.2L18.5 14.5L12.5 15.2L16 21.5L13.5 22.8L10 16.5L5.5 20.8V3.2Z" fill="#0f172a" stroke="#fff" stroke-width="2"/></svg><div class="ui-ripple" style="left:${x}px;top:${y}px;transform:translate(-50%,-50%) scale(${clicking?1.45:0});opacity:${clicking?1:0};"></div>`;
    }

    function renderMock(sc, tRel, activeWordText) {
      const keysHtml = renderParallelKeys(sc, activeWordText, tRel);
      if (sc.hook_headline) return renderHookStage(sc.hook_icon || '⚡', sc.hook_headline, sc.hook_sub || '', tRel) + keysHtml;
      if (sc.remotion_ui === 'explorer_ext') {
        const showExt = tRel >= 2.2;
        const menuOpen = tRel >= 0.7 && tRel < 2.4;
        const clickP = Math.min(1, Math.max(0, tRel / 1.4));
        const curX = 240 + 430 * easeInOut(clickP), curY = 440 - 240 * easeInOut(clickP);
        const clicking = (tRel >= 1.9 && tRel <= 2.3);
        const files = [
          {name: showExt ? 'Budget.xlsx' : 'Budget', icon: '📊', warn: false},
          {name: showExt ? 'invoice.pdf.exe' : 'invoice.pdf', icon: '📄', warn: true},
          {name: showExt ? 'Notes.txt' : 'Notes', icon: '📝', warn: false},
          {name: showExt ? 'Vacation.jpg' : 'Vacation', icon: '🖼️', warn: false}
        ];
        const rows = files.map(f => `<div style="display:flex;align-items:center;justify-content:space-between;padding:14px 20px;border-radius:14px;background:${(showExt&&f.warn)?'#fef2f2':'#f8fafc'};border:2px solid ${(showExt&&f.warn)?'#ef4444':'#e2e8f0'};"><div style="font-size:24px;font-weight:800;color:${(showExt&&f.warn)?'#b91c1c':'#0f172a'};">${f.icon} ${f.name}</div>${(showExt&&f.warn)?`<span style="background:#ef4444;color:#fff;padding:4px 12px;border-radius:10px;font-size:16px;font-weight:900;">TRAP! NOT A PDF</span>`:''}</div>`).join('');
        const menu = menuOpen ? `<div style="position:absolute;top:110px;right:60px;width:330px;background:#fff;border-radius:18px;padding:14px;border:2px solid #cbd5e1;box-shadow:0 20px 40px rgba(15,23,42,0.2);z-index:20;"><div style="padding:10px 14px;font-size:18px;font-weight:700;color:#64748b;">View › Show ›</div><div style="padding:12px 14px;border-radius:12px;background:${tRel>=1.5?'#eef2ff':'#f8fafc'};border:2px solid ${tRel>=1.5?'#4f46e5':'transparent'};font-size:20px;font-weight:900;color:#4f46e5;">${showExt?'☑':'☐'} File name extensions</div></div>` : '';
        return `<div class="panel" style="position:relative;height:560px;justify-content:flex-start;"><div style="display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #e2e8f0;padding-bottom:14px;"><div style="font-size:24px;font-weight:900;color:#0f172a;">📁 File Explorer · Documents</div><div style="background:#eef2ff;color:#4f46e5;padding:6px 16px;border-radius:10px;font-size:18px;font-weight:900;">View › Show</div></div>${rows}${menu}${cursorSvg(curX,curY,clicking)}</div>${keysHtml}`;
      }
      if (sc.remotion_ui === 'clipboard_win_v') {
        const pop = springOut(Math.min(1, Math.max(0, (tRel - 1.1) / 0.7)));
        const items = ['🔑 API_KEY_2026_PROD', '🔗 https://microsoft.com/setup', '📋 Running 5 min late, sorry!'];
        const cards = items.map((it, i) => `<div style="padding:16px 20px;border-radius:16px;background:${i===0?'#eef2ff':'#f8fafc'};border:2px solid ${i===0?'#4f46e5':'#e2e8f0'};font-size:22px;font-weight:800;color:#0f172a;">${it}</div>`).join('');
        return `<div class="panel" style="width:760px;transform:scale(${0.82+0.18*pop});opacity:${0.3+0.7*pop};"><div style="display:flex;justify-content:space-between;align-items:center;"><div style="font-size:28px;font-weight:900;color:#4f46e5;">📋 Clipboard History</div><span style="background:#dcfce7;color:#15803d;padding:5px 14px;border-radius:12px;font-size:16px;font-weight:900;">SAVED</span></div>${cards}</div>${keysHtml}`;
      }
      if (sc.remotion_ui === 'start_ads_toggle') {
        const off = tRel >= 1.8;
        const curP = easeInOut(Math.min(1, Math.max(0, tRel / 1.5)));
        const curX = 200 + 570 * curP, curY = 460 - 165 * curP;
        const clicking = (tRel >= 1.55 && tRel <= 1.95);
        const toggleBg = off ? '#cbd5e1' : '#4f46e5';
        const knobX = off ? 4 : 36;
        return `<div class="panel" style="position:relative;gap:24px;"><div style="font-size:26px;font-weight:900;color:#0f172a;">⚙️ Settings › Personalization › Start</div><div style="display:flex;align-items:center;justify-content:space-between;padding:24px;border-radius:18px;background:${off?'#ecfdf5':'#fef2f2'};border:2px solid ${off?'#10b981':'#fca5a5'};"><div><div style="font-size:23px;font-weight:900;color:#0f172a;">Show recommendations for tips, shortcuts &amp; ads</div><div style="font-size:18px;font-weight:700;color:${off?'#059669':'#dc2626'};margin-top:4px;">${off?'✅ ADS &amp; BLOAT OFF':'⚠️ SPONSORED ADS ON'}</div></div><div style="width:72px;height:40px;border-radius:20px;background:${toggleBg};position:relative;flex-shrink:0;"><div style="width:32px;height:32px;border-radius:50%;background:#fff;position:absolute;top:4px;left:${knobX}px;box-shadow:0 2px 6px rgba(0,0,0,0.25);"></div></div></div>${cursorSvg(curX,curY,clicking)}</div>${keysHtml}`;
      }
      if (sc.remotion_ui === 'taskbar_end_task') {
        const killed = tRel >= 2.4;
        const menuOpen = tRel >= 0.8 && !killed;
        const curP = easeInOut(Math.min(1, Math.max(0, (tRel - 0.5) / 1.5)));
        const curX = 280 + 180 * curP, curY = 470 - 110 * curP;
        const clicking = (tRel >= 2.1 && tRel <= 2.45);
        return `<div class="panel" style="position:relative;height:560px;justify-content:space-between;"><div style="padding:26px;border-radius:18px;background:${killed?'#ecfdf5':'#fef2f2'};border:2px solid ${killed?'#10b981':'#ef4444'};text-align:center;"><div style="font-size:32px;font-weight:900;color:${killed?'#059669':'#b91c1c'};">${killed?'✅ FROZEN APP KILLED INSTANTLY':'🥶 FROZEN APP (NOT RESPONDING)'}</div><div style="font-size:20px;font-weight:700;color:#475569;margin-top:8px;">${killed?'Zero Task Manager needed':'Right-click taskbar icon → End task'}</div></div>${menuOpen?`<div style="align-self:center;width:300px;background:#fff;border-radius:16px;padding:12px;border:2px solid #cbd5e1;box-shadow:0 18px 36px rgba(0,0,0,0.18);"><div style="padding:10px 14px;font-size:19px;font-weight:700;color:#475569;">📌 Pin to taskbar</div><div style="padding:12px 14px;border-radius:10px;background:#fee2e2;color:#b91c1c;font-size:21px;font-weight:900;">❌ End task</div></div>`:'<div></div>'}<div style="height:64px;background:#0f172a;border-radius:16px;display:flex;align-items:center;justify-content:center;gap:28px;color:#fff;font-size:24px;font-weight:900;"><span>⊞</span><span>📁</span><span style="padding:6px 14px;border-radius:10px;background:${killed?'#334155':'#ef4444'};">🧊 FrozenApp</span></div>${cursorSvg(curX,curY,clicking)}</div>${keysHtml}`;
      }
      if (sc.remotion_ui === 'god_mode_folder') {
        const renamed = tRel >= 1.7;
        const unlocked = tRel >= 2.5;
        const curP = easeInOut(Math.min(1, Math.max(0, tRel / 1.4)));
        const curX = 180 + 280 * curP, curY = 440 - 210 * curP;
        const clicking = (tRel >= 1.5 && tRel <= 1.85);
        const icon = unlocked ? '⚡' : '📁';
        const folderName = renamed ? 'GodMode.{ED7BA470-8E54-465E-825C-99712043E01C}' : 'New folder';
        const tools = ['Power & Sleep (24)', 'Device Manager (18)', 'Network & Sharing (31)', 'Performance & Tools (42)'];
        const grid = unlocked ? `<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:8px;">` + tools.map(tl => `<div style="padding:14px 18px;border-radius:14px;background:#ecfdf5;border:2px solid #10b981;font-size:19px;font-weight:800;color:#065f46;">✅ ${tl}</div>`).join('') + `</div>` : '';
        return `<div class="panel" style="position:relative;height:560px;justify-content:center;gap:22px;"><div style="display:flex;flex-direction:column;align-items:center;gap:14px;padding:28px;border-radius:22px;background:${unlocked?'#eef2ff':'#f8fafc'};border:2.5px solid ${unlocked?'#4f46e5':'#cbd5e1'};"><div style="font-size:76px;line-height:1;">${icon}</div><div style="padding:10px 18px;border-radius:12px;background:${renamed?'#1e293b':'#fff'};color:${renamed?'#38bdf8':'#0f172a'};border:2px solid ${renamed?'#38bdf8':'#94a3b8'};font-family:'JetBrains Mono',Consolas,monospace;font-size:18px;font-weight:800;word-break:break-all;text-align:center;">${folderName}</div><div style="font-size:18px;font-weight:800;color:${unlocked?'#4338ca':'#64748b'};">${unlocked?'🔓 200+ HIDDEN SETTINGS UNLOCKED':'Right-click Desktop → New → Folder → Rename'}</div></div>${grid}${cursorSvg(curX,curY,clicking)}</div>${keysHtml}`;
      }
      if (sc.remotion_ui === 'fps_toggles') {
        const items = [
          {label: 'Game Mode', sub: 'Prioritize game frame pacing', target: 'ON', at: 0.4},
          {label: 'Hardware GPU Scheduling', sub: 'Lower render queue latency', target: 'ON', at: 1.1},
          {label: 'Enhance Pointer Precision', sub: 'Disable mouse acceleration', target: 'OFF', at: 1.8},
          {label: 'High Performance Power', sub: 'Lock max CPU boost clocks', target: 'ON', at: 2.5}
        ];
        const rows = items.map(it => {
          const active = tRel >= it.at;
          const isOffTarget = it.target === 'OFF';
          const pillBg = active ? '#10b981' : '#ef4444';
          const pillText = active ? `✅ ${it.target}` : (isOffTarget ? '⚠️ ON' : '⚠️ OFF');
          return `<div style="display:flex;align-items:center;justify-content:space-between;padding:16px 20px;border-radius:16px;background:${active?'#ecfdf5':'#fef2f2'};border:2px solid ${active?'#10b981':'#fca5a5'};"><div><div style="font-size:22px;font-weight:900;color:#0f172a;">${it.label}</div><div style="font-size:16px;font-weight:700;color:#475569;">${it.sub}</div></div><div style="padding:8px 18px;border-radius:12px;background:${pillBg};color:#fff;font-size:18px;font-weight:900;">${pillText}</div></div>`;
        }).join('');
        return `<div class="panel" style="gap:14px;"><div style="font-size:26px;font-weight:900;color:#4f46e5;">🎮 Windows Gaming FPS Tuning</div>${rows}</div>${keysHtml}`;
      }
      if (sc.remotion_ui === 'setup_checklist') {
        const items = sc.bullets || [];
        const rows = items.map((b, i) => {
          const done = tRel >= (i * 0.55 + 0.3);
          return `<div style="display:flex;align-items:center;gap:16px;padding:16px 20px;border-radius:16px;background:${done?'#ecfdf5':'#f8fafc'};border:2px solid ${done?'#10b981':'#e2e8f0'};font-size:23px;font-weight:900;color:${done?'#065f46':'#475569'};"><span>${done?'✅':'⬜'}</span><span>${b}</span></div>`;
        }).join('');
        return `<div class="panel"><div style="font-size:30px;font-weight:900;color:#4f46e5;">${sc.scene_title}</div>${rows}</div>${keysHtml}`;
      }
      if (sc.terminal_cmd) {
        const cps = Math.max(18, Math.ceil(sc.terminal_cmd.length / 2.2));
        const typed = sc.terminal_cmd.substring(0, Math.min(sc.terminal_cmd.length, Math.floor(tRel * cps)));
        const formatted = typed.split('\\n').join('<br><span style="color:#94a3b8;">C:\\\\Windows\\\\System32&gt;</span> ');
        return `<div class="term"><div style="color:#38bdf8;font-weight:700;">Administrator: Command Prompt</div><br><div><span style="color:#94a3b8;">C:\\\\Windows\\\\System32&gt;</span> <span style="color:#fff;font-weight:700;">${formatted}</span><span style="background:#38bdf8;color:#38bdf8;">_</span></div></div>${keysHtml}`;
      }
      const bullets = (sc.bullets || sc.breadcrumbs || []).map((b, i) => `<div style="font-size:24px;font-weight:800;color:#0f172a;">${i+1}. ${b}</div>`).join('');
      return `<div class="panel"><div style="font-size:30px;font-weight:900;color:#4f46e5;">${sc.scene_title}</div>${bullets}</div>${keysHtml}`;
    }

    function renderScreenshot(sc, tRel, activeWordText) {
      const scaleX = 920.0 / sc.w, scaleY = 580.0 / sc.h;
      const scaleF = Math.min(scaleX, scaleY);
      const offX = (920 - sc.w * scaleF) / 2, offY = (580 - sc.h * scaleF) / 2;
      const zoomProg = easeInOut(Math.min(1, Math.max(0, (tRel - 0.2) / 0.85)));
      const zoomScale = sc.rect ? (1.0 + 0.42 * zoomProg) : 1.08;
      let panX = 0, panY = 0, overlay = '', cursorHtml = '';
      if (sc.rect) {
        const tx = offX + sc.rect.x * scaleF, ty = offY + sc.rect.y * scaleF;
        const tw = sc.rect.w * scaleF, th = sc.rect.h * scaleF;
        const cx = tx + tw / 2, cy = ty + th / 2;
        panX = (460 - cx) * 0.48 * zoomProg; panY = (290 - cy) * 0.48 * zoomProg;
        const ringOp = Math.min(1, Math.max(0, (tRel - 0.3) * 2.5));
        overlay = `<div class="hl-ring" style="left:${tx-8}px;top:${ty-8}px;width:${tw+16}px;height:${th+16}px;opacity:${ringOp};"></div>`;
        const moveP = easeInOut(Math.min(1, Math.max(0, tRel / 0.9)));
        const curX = 120 + (cx - 120) * moveP, curY = 480 + (cy - 480) * moveP;
        const clicking = (tRel >= 0.95 && tRel <= 1.35);
        cursorHtml = `<svg class="ui-cursor" style="left:${curX}px;top:${curY}px;" viewBox="0 0 24 24" fill="none"><path d="M5.5 3.2L18.5 14.5L12.5 15.2L16 21.5L13.5 22.8L10 16.5L5.5 20.8V3.2Z" fill="#0f172a" stroke="#fff" stroke-width="2"/></svg><div class="ui-ripple" style="left:${curX}px;top:${curY}px;transform:translate(-50%,-50%) scale(${clicking?1.4:0});opacity:${clicking?1:0};"></div>`;
      }
      const badgeHtml = (sc.badge && tRel >= 0.8) ? `<div class="status-pill">${sc.badge}</div>` : '';
      const keysHtml = renderParallelKeys(sc, activeWordText, tRel);
      return `<div style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;overflow:hidden;position:relative;"><div class="ss-wrap" style="transform:translate(${panX}px,${panY}px) scale(${zoomScale});"><img class="ss-img" src="${SCREENS_REL}/${sc.file}" />${overlay}${cursorHtml}</div>${badgeHtml}${keysHtml}</div>`;
    }

    function renderWebMedia(sc, tRel, activeWordText) {
      const wm = sc.web_media;
      const keysHtml = renderParallelKeys(sc, activeWordText, tRel);
      const pill = `<div class="status-pill" style="background:#0f172a;border-color:#38bdf8;">🔍 ${(wm.query || 'WEB').toUpperCase()}</div>`;
      if (wm.type === 'video') {
        const fIdx = (Math.floor(tRel * (wm.fps || RENDER_FPS)) % wm.total_frames) + 1;
        const src = `${wm.frames_uri}/frame_${String(fIdx).padStart(5,'0')}.jpg`;
        return `<div style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;overflow:hidden;position:relative;"><div class="ss-wrap"><img class="ss-img" style="object-fit:cover;" src="${src}" /></div>${pill}${keysHtml}</div>`;
      }
      const zoom = 1.0 + 0.12 * easeInOut(Math.min(1, tRel / 3.0));
      return `<div style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;overflow:hidden;position:relative;"><div class="ss-wrap" style="transform:scale(${zoom});"><img class="ss-img" style="object-fit:cover;" src="${wm.uri}" /></div>${pill}${keysHtml}</div>`;
    }

    window.renderAt = function(t) {
      const bgIdx = (Math.floor(t * RENDER_FPS) % TOTAL_BG_FRAMES) + 1;
      document.getElementById('minecraftBg').src = `__BG_REL__/frame_${String(bgIdx).padStart(5,'0')}.jpg`;
      let sc = SCENES[0];
      for (const s of SCENES) { if (t >= s.start && t < s.end) { sc = s; break; } }
      if (t >= TOTAL_DURATION) sc = SCENES[SCENES.length - 1];
      const tRel = Math.max(0, t - sc.start);
      const segs = document.querySelectorAll('.prog-fill');
      SCENES.forEach((s, i) => {
        if (t >= s.end) segs[i].style.width = '100%';
        else if (t <= s.start) segs[i].style.width = '0%';
        else segs[i].style.width = `${((t - s.start) / (s.end - s.start)) * 100}%`;
      });
      let activeChunk = null, activeWordText = '';
      for (const ch of CAPTIONS_DATA.chunks) { if (t >= ch.start && t <= ch.display_end) { activeChunk = ch; break; } }
      if (activeChunk) { for (const w of activeChunk.words) { if (t >= w.global_start && t <= w.global_end) { activeWordText = w.text; break; } } }
      document.getElementById('captions').innerHTML = activeChunk ? activeChunk.words.map(w => `<span class="caption-word ${(t >= w.global_start && t <= w.global_end) ? 'word-active' : ''}">${w.text}</span>`).join('') : '';
      document.getElementById('stepLabel').innerText = sc.step_label || '';
      document.getElementById('sceneTitle').innerText = sc.scene_title || '';
      document.getElementById('motionBadge').innerText = sc.motion || '';
      document.getElementById('breadcrumb').innerHTML = (sc.breadcrumbs || []).map((b, i) => {
        const last = i === sc.breadcrumbs.length - 1;
        return `<span class="${last ? 'path-action' : 'path-token'}">${b}</span>` + (!last ? `<span class="path-arrow">›</span>` : '');
      }).join('');
      const badge = document.getElementById('cardSourceBadge');
      if (sc.web_media) {
        document.getElementById('cardHeaderTitle').innerText = (sc.web_media.query || 'WEB MEDIA').toUpperCase();
        badge.innerText = sc.web_media.type === 'video' ? 'WEB CLIP' : 'WEB IMAGE';
        badge.className = 'card-badge badge-clean';
        document.getElementById('cardBody').innerHTML = renderWebMedia(sc, tRel, activeWordText);
      } else if (sc.mode === 'screenshot') {
        document.getElementById('cardHeaderTitle').innerText = sc.file;
        badge.innerText = 'CLEAN SCREENSHOT'; badge.className = 'card-badge badge-clean';
        document.getElementById('cardBody').innerHTML = renderScreenshot(sc, tRel, activeWordText);
      } else {
        document.getElementById('cardHeaderTitle').innerText = 'MOTION GRAPHIC';
        badge.innerText = 'CUSTOM EFFECT'; badge.className = 'card-badge badge-mock';
        document.getElementById('cardBody').innerHTML = renderMock(sc, tRel, activeWordText);
      }
      const peterEl = document.getElementById('peterImg'), stewieEl = document.getElementById('stewieImg');
      const slideIn = easeOutCubic(Math.min(1, tRel / 0.2)), bob = Math.sin(t * 7) * 8;
      if (sc.speaker === 'peter') {
        peterEl.style.transform = `translateX(${-1200*(1-slideIn)}px) translateY(${bob}px)`;
        stewieEl.style.transform = `translateX(1200px)`;
      } else {
        stewieEl.style.transform = `translateX(${1200*(1-slideIn)}px) translateY(${bob}px)`;
        peterEl.style.transform = `translateX(-1200px)`;
      }
    };
  </script>
</body>
</html>"""

    html_str = (
        template
        .replace("__TITLE__", title)
        .replace("__PILL_TAG__", pill_tag)
        .replace("__CAPTIONS_JSON__", json.dumps(cap))
        .replace("__SCENES_JSON__", json.dumps(scenes_out))
        .replace("__TOTAL_DURATION__", str(total_dur))
        .replace("__TOTAL_BG_FRAMES__", str(total_bg_frames))
        .replace("__RENDER_FPS__", str(fps))
        .replace("__BG_REL__", bg_rel)
        .replace("__SCREENS_REL__", screens_rel)
    )
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html_str, encoding="utf-8")
    return out_html


def mock_timings(scenes: list) -> dict:
    """Build deterministic mock timings for --html-only preview checks."""
    turn_ranges, chunks = [], []
    cur, c_idx = 0.0, 0
    for idx, sc in enumerate(scenes):
        spk = sc["speaker"].lower()
        words_raw = sc["line"].split()
        s_dur = max(2.8, len(words_raw) * 0.25)
        t_start, t_end = round(cur, 3), round(cur + s_dur + 0.11, 3)
        turn_ranges.append({"line_index": idx, "speaker": spk, "start": t_start, "speech_end": round(cur + s_dur, 3), "end": t_end})
        total_chars = sum(len(w) for w in words_raw) or 1
        w_cur, word_objs = t_start, []
        for w in words_raw:
            w_dur = s_dur * (len(w) / total_chars)
            word_objs.append({"text": w, "global_start": round(w_cur, 3), "global_end": round(w_cur + w_dur, 3)})
            w_cur += w_dur
        i = 0
        while i < len(word_objs):
            grp = word_objs[i:i + 3]
            disp_end = word_objs[i + 3]["global_start"] if (i + 3) < len(word_objs) else t_end
            chunks.append({"chunk_index": c_idx, "turn_index": idx, "speaker": spk, "start": grp[0]["global_start"], "end": grp[-1]["global_end"], "display_end": disp_end, "words": grp})
            c_idx += 1
            i += 3
        cur = t_end
    return {"total_duration": round(cur, 3), "turn_ranges": turn_ranges, "chunks": chunks}


async def _render_batch(render_tasks: list, fps: int, use_amf: bool):
    """Render a list of (html_path, wav_path, total_dur, out_mp4, bg_dir) using one shared Chromium browser."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, args=["--disable-background-timer-throttling", "--no-sandbox"])
        try:
            for html_path, wav_path, total_dur, out_mp4, bg_dir in render_tasks:
                total_frames = int(round(total_dur * fps))
                frames_dir = Path(f"E:/Ez_peter/frames_tmp_{html_path.stem}")
                shutil.rmtree(frames_dir, ignore_errors=True)
                frames_dir.mkdir(parents=True, exist_ok=True)
                await _render_frames_with_browser(browser, html_path, frames_dir, total_frames, fps)
                _encode_mp4(frames_dir, wav_path, out_mp4, fps, use_amf)
                shutil.rmtree(frames_dir, ignore_errors=True)
                shutil.rmtree(bg_dir, ignore_errors=True)
                print(f"OK: {out_mp4} ({total_dur:.2f}s, {total_frames}f @ {fps}fps)")
        finally:
            await browser.close()


def main():
    parser = argparse.ArgumentParser(description="Low-Token All-in-One Video Factory")
    parser.add_argument("--job", required=True, help="Path to job JSON spec")
    parser.add_argument("--html-only", action="store_true", help="Build preview HTMLs without TTS or MP4 rendering")
    parser.add_argument("--only", default="", help="Optional comma-separated list of video slugs to process")
    parser.add_argument("--fps", type=int, default=0, help="Override render FPS (e.g. 30 for faster renders, default 60)")
    args = parser.parse_args()

    only_slugs = {s.strip() for s in args.only.split(",") if s.strip()}
    job = json.loads(Path(args.job).read_text(encoding="utf-8"))
    fps = args.fps or int(job.get("fps", FPS))
    out_dir = Path(job.get("output_dir", "E:/Ez_peter/final_output"))
    audio_dir = Path("E:/Ez_peter/audio/factory")
    video_engine_dir = Path("E:/Ez_peter/video-engine")
    use_amf = _has_amf_encoder()

    render_tasks = []
    for vid in job["videos"]:
        slug = vid["slug"]
        if only_slugs and slug not in only_slugs:
            continue
        if args.html_only:
            wav_path, cap = None, mock_timings(vid["scenes"])
        else:
            wav_path, cap = synthesize_audio(slug, vid["scenes"], audio_dir)

        gameplay_src = vid.get("gameplay", job.get("gameplay", DEFAULT_GAMEPLAY))
        if not Path(gameplay_src).exists() and Path(DEFAULT_GAMEPLAY).exists():
            gameplay_src = DEFAULT_GAMEPLAY
        start_sec = float(vid.get("gameplay_start_sec", job.get("gameplay_start_sec", 20.0)))
        bg_rel = f"assets/bg_frames_{slug}"
        bg_dir = video_engine_dir / bg_rel
        shutil.rmtree(bg_dir, ignore_errors=True)
        bg_dir.mkdir(parents=True, exist_ok=True)

        bg_extract_dur = 1.0 if args.html_only else (cap["total_duration"] + 0.5)
        subprocess.run([
            "ffmpeg", "-y", "-ss", f"{start_sec:.2f}", "-t", f"{bg_extract_dur:.2f}",
            "-i", gameplay_src,
            "-r", str(fps), "-q:v", "3", str(bg_dir / "frame_%05d.jpg")
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        total_bg_frames = len(list(bg_dir.glob("frame_*.jpg"))) or 1

        if vid.get("html_path"):
            html_path = Path(vid["html_path"])
        else:
            html_path = build_html(vid, cap, total_bg_frames, video_engine_dir / f"factory_{slug}.html", bg_rel=bg_rel, fps=fps)

        if not args.html_only:
            suffix = f"{fps}fps"
            render_tasks.append((html_path, wav_path, cap["total_duration"], out_dir / f"{slug}_{suffix}.mp4", bg_dir))

    if not args.html_only:
        asyncio.run(_render_batch(render_tasks, fps=fps, use_amf=use_amf))
        print("DONE: All videos rendered and temp frames cleaned.")
    else:
        print("DONE: HTML previews built.")


if __name__ == "__main__":
    main()
