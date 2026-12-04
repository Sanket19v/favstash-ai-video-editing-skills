"""
mascot_3d_factory.py — Mascot 3D Tech Explainer Factory (1080x1920 @ 30 FPS)

Implements the Mascot Explainer Reels architecture:
  1. Pure black / near-black stage (#0B0C10) with subtle 60px technical grid
  2. Word-by-word captions (y ~ 300-420px): spoken grey, current white bold,
     plus signature #3D77D1 blue selection box with corner handles on key words
  3. Real Three.js 3D hardware & analogy stage (y ~ 430-1350px) with studio lighting,
     thin 1px leader lines, labels, and tiny grey source lines
  4. Original SVG part-rigged mascot ("Byte", bottom ~27%) with 6 poses,
     eye blinks, and 4-viseme lip-sync driven by spoken word timings
  5. Fish Audio VO + FavStash synthesized SFX + -16 LUFS mastering via FFmpeg

Usage:
  py -3.14 mascot_3d_factory.py --job jobs/mascot_ram_demo.json
"""

import argparse
import asyncio
import base64
from concurrent.futures import ThreadPoolExecutor
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from playwright.async_api import async_playwright
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
from pydub import AudioSegment, silence
import requests

import web_media

ROOT = Path(__file__).resolve().parent
THREE_DIR = ROOT / ".favstash-studio" / "runtime" / "node_modules" / "three"
THREE_URI = (THREE_DIR / "build" / "three.module.min.js").resolve().as_uri()
ROOM_ENV_URI = (THREE_DIR / "examples" / "jsm" / "environments" / "RoomEnvironment.js").resolve().as_uri()
ROUNDED_BOX_URI = (THREE_DIR / "examples" / "jsm" / "geometries" / "RoundedBoxGeometry.js").resolve().as_uri()
FONT_URI = (ROOT / "video-engine" / "assets" / "fonts" / "Rubik.ttf").resolve().as_uri()
SFX_CACHE = ROOT / "cache" / "sfx"
FPS = 30
NUM_WORKERS = 8

VOICE_IDS = {
    "narrator": "08311ef33d5243ef9d8cdd87234e5982",
    "stewie": "08311ef33d5243ef9d8cdd87234e5982",
    "peter": "b1d36a18f8d84bd59dead30474cbe3d7",
}


def resolve_api_key(job: dict) -> str:
    """Resolve Fish Audio API key from env, .env, job JSON, or ez_factory.py."""
    if os.environ.get("FISH_API_KEY"):
        return os.environ["FISH_API_KEY"].strip()
    env_file = ROOT / ".env"
    if env_file.exists():
        for ln in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            if ln.strip().startswith("FISH_API_KEY="):
                val = ln.split("=", 1)[1].strip().strip('"').strip("'")
                if val:
                    return val
    if job.get("api_key"):
        return str(job["api_key"]).strip()
    ez = ROOT / "ez_factory.py"
    if ez.exists():
        m = re.search(r'^API_KEY\s*=\s*"([^"]+)"', ez.read_text(encoding="utf-8"), re.M)
        if m:
            return m.group(1)
    raise RuntimeError("Missing FISH_API_KEY (set FISH_API_KEY env var or .env)")


def ensure_sfx(sfx_ids: list[str]) -> dict[str, Path]:
    """Synthesize requested FavStash SFX WAVs into cache/sfx without modifying skills/."""
    SFX_CACHE.mkdir(parents=True, exist_ok=True)
    missing = [sid for sid in sorted(set(sfx_ids)) if not (SFX_CACHE / f"{sid}.wav").exists()]
    if missing:
        js = """
import fs from 'node:fs/promises';
import path from 'node:path';
import { SOUND_DEFINITIONS, wavBuffer } from './skills/3-editing/edit-video/lib/sfx.mjs';
const outDir = process.argv[1];
const ids = new Set(JSON.parse(process.argv[2]));
for (const def of SOUND_DEFINITIONS) {
  if (!ids.has(def.id)) continue;
  await fs.writeFile(path.join(outDir, def.id + '.wav'), wavBuffer(def));
}
"""
        subprocess.run(["node", "--input-type=module", "-e", js, str(SFX_CACHE), json.dumps(missing)], cwd=str(ROOT), check=True)
    return {sid: SFX_CACHE / f"{sid}.wav" for sid in set(sfx_ids)}


def trim_silence(seg: AudioSegment, thresh_db: float = -40.0, pad_ms: int = 55) -> AudioSegment:
    """Tightly trim leading/trailing silence for brisk ~200 WPM tech-explainer pacing."""
    step = 10
    s_ms, e_ms = 0, len(seg)
    for ms in range(0, len(seg), step):
        if seg[ms:ms + step].dBFS > thresh_db:
            s_ms = max(0, ms - pad_ms)
            break
    for ms in range(len(seg) - step, 0, -step):
        if seg[ms:ms + step].dBFS > thresh_db:
            e_ms = min(len(seg), ms + step + pad_ms)
            break
    return seg[s_ms:e_ms]


def tighten_voice_clip(
    seg: AudioSegment,
    turn_dir: Path,
    idx: int,
    thresh_db: float = -40.0,
    pad_ms: int = 55,
    cut_dead_air: bool = False,
    tempo: float = 1.0,
) -> AudioSegment:
    """Trim outer silence, optionally strip internal dead-air gaps, and apply FFmpeg tempo."""
    if cut_dead_air:
        chunks = silence.split_on_silence(seg, min_silence_len=130, silence_thresh=thresh_db, keep_silence=18)
        if chunks:
            tight = AudioSegment.empty()
            gap = AudioSegment.silent(duration=15, frame_rate=48000).set_channels(2)
            for ci, ch in enumerate(chunks):
                tight += ch + (gap if ci < len(chunks) - 1 else AudioSegment.empty())
            seg = tight
    seg = trim_silence(seg, thresh_db=thresh_db, pad_ms=pad_ms)
    if abs(tempo - 1.0) > 0.02:
        raw_wav = turn_dir / f"raw_{idx:02d}.wav"
        fast_wav = turn_dir / f"fast_{idx:02d}.wav"
        seg.export(raw_wav, format="wav")
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(raw_wav), "-af", f"atempo={tempo:.3f}", str(fast_wav)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        seg = AudioSegment.from_wav(fast_wav).set_frame_rate(48000).set_channels(2)
    return seg


def _prep_hd_photo_card(src_path: Path) -> str:
    """Crop web photo sharply to 920x480 HD without blur for foreground visual cards."""
    out_dir = ROOT / "cache" / "web_media" / "hd_cards"
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / f"{src_path.stem}_hd920.jpg"
    if not dst.exists():
        with Image.open(src_path) as im:
            im = ImageOps.fit(im.convert("RGB"), (920, 480), method=Image.Resampling.LANCZOS)
            im = ImageEnhance.Sharpness(im).enhance(1.18)
            im.save(dst, "JPEG", quality=94)
    return dst.resolve().as_uri()


def _prep_studio_bg(src_path: Path) -> str:
    """Pre-crop, blur, and darken web photo once so Chromium never blurs per-frame."""
    out_dir = ROOT / "cache" / "web_media" / "studio_bg"
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / f"{src_path.stem}_studio1080.jpg"
    if not dst.exists():
        with Image.open(src_path) as im:
            im = ImageOps.fit(im.convert("RGB"), (1080, 1920), method=Image.Resampling.LANCZOS)
            im = im.filter(ImageFilter.GaussianBlur(8))
            im = ImageEnhance.Brightness(im).enhance(0.42)
            im.save(dst, "JPEG", quality=88)
    return dst.resolve().as_uri()


def synthesize_vo_and_timeline(
    slug: str,
    beats: list,
    voice_id: str,
    api_key: str,
    audio_dir: Path,
    hold_tail: float = 2.0,
    trim_thresh_db: float = -40.0,
    trim_pad_ms: int = 55,
    default_pause_ms: int = 90,
    cut_dead_air: bool = False,
    voice_tempo: float = 1.0,
):
    """Synthesize per-beat TTS concurrently, tighten pauses, and emit word/caption/SFX timings."""
    turn_dir = audio_dir / slug
    turn_dir.mkdir(parents=True, exist_ok=True)
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json", "model": "s2.1-pro-free"}

    def _fetch(item):
        idx, beat = item
        mp3 = turn_dir / f"beat_{idx:02d}.mp3"
        spk = str(beat.get("speaker", "")).lower().strip()
        ref_id = beat.get("voice_id") or VOICE_IDS.get(spk, voice_id)
        if not mp3.exists() or mp3.stat().st_size < 1000:
            r = requests.post(
                "https://api.fish.audio/v1/tts",
                headers=headers,
                json={"text": beat["vo"], "reference_id": ref_id, "format": "mp3", "model": "s2.1-pro-free"},
                timeout=60,
            )
            r.raise_for_status()
            mp3.write_bytes(r.content)

    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(_fetch, enumerate(beats)))

    master = AudioSegment.empty()
    beats_out, pages, sfx_events = [], [], []
    cur = 0.0

    for idx, beat in enumerate(beats):
        mp3 = turn_dir / f"beat_{idx:02d}.mp3"
        raw_seg = AudioSegment.from_mp3(mp3).set_frame_rate(48000).set_channels(2)
        seg = tighten_voice_clip(
            raw_seg, turn_dir, idx,
            thresh_db=trim_thresh_db, pad_ms=trim_pad_ms,
            cut_dead_air=cut_dead_air, tempo=voice_tempo,
        )
        gap_ms = int(beat.get("pause_ms", default_pause_ms))
        pause = AudioSegment.silent(duration=gap_ms, frame_rate=48000).set_channels(2)
        s_dur = len(seg) / 1000.0
        t_dur = (len(seg) + len(pause)) / 1000.0
        t_start, t_end = round(cur, 3), round(cur + t_dur, 3)
        master += seg + pause

        words_raw = beat["vo"].split()
        total_chars = sum(max(1, len(re.sub(r"[^A-Za-z0-9]", "", w))) for w in words_raw) or 1
        w_cur, word_objs = t_start, []
        for w in words_raw:
            w_len = max(1, len(re.sub(r"[^A-Za-z0-9]", "", w)))
            w_dur = s_dur * (w_len / total_chars)
            word_objs.append({"text": w, "start": round(w_cur, 3), "end": round(w_cur + w_dur, 3)})
            w_cur += w_dur

        kw_target = (beat.get("keyword") or "").lower().strip()
        page_size = int(beat.get("page_words", 5))
        i = 0
        while i < len(word_objs):
            grp = word_objs[i:i + page_size]
            page_end = word_objs[i + page_size]["start"] if (i + page_size) < len(word_objs) else t_end
            kw_idx = -1
            if kw_target:
                for gi, w in enumerate(grp):
                    if kw_target in w["text"].lower():
                        kw_idx = gi
                        break
            if kw_idx == -1:
                kw_idx = max(range(len(grp)), key=lambda gi: len(re.sub(r"[^A-Za-z0-9]", "", grp[gi]["text"])))
            pages.append({
                "start": grp[0]["start"],
                "end": round(page_end, 3),
                "keyword_index": kw_idx,
                "words": grp,
            })
            i += page_size

        for sfx_item in beat.get("sfx", []):
            if isinstance(sfx_item, str):
                sfx_events.append({"id": sfx_item, "t": t_start, "db": -11})
            else:
                sfx_events.append({
                    "id": sfx_item["id"],
                    "t": round(t_start + float(sfx_item.get("offset", 0.0)), 3),
                    "db": float(sfx_item.get("db", -11)),
                })

        b_copy = dict(beat)
        b_copy["start"] = t_start
        b_copy["end"] = t_end
        b_copy["words"] = word_objs
        beats_out.append(b_copy)
        cur = t_end

    if hold_tail > 0:
        master += AudioSegment.silent(duration=int(hold_tail * 1000), frame_rate=48000).set_channels(2)
        if beats_out:
            beats_out[-1]["end"] = round(beats_out[-1]["end"] + hold_tail, 3)
        if pages:
            pages[-1]["end"] = round(pages[-1]["end"] + hold_tail, 3)
        cur += hold_tail

    vo_wav = audio_dir / f"vo_{slug}.wav"
    master.export(vo_wav, format="wav")
    return vo_wav, round(cur, 3), beats_out, pages, sfx_events


def mock_timeline(beats: list, hold_tail: float = 2.0):
    """Build deterministic mock timing for --html-only preview checks."""
    beats_out, pages = [], []
    cur = 0.0
    for idx, beat in enumerate(beats):
        words_raw = beat["vo"].split()
        s_dur = max(1.6, len(words_raw) * 0.28)
        t_start, t_end = round(cur, 3), round(cur + s_dur + 0.09, 3)
        w_cur, word_objs = t_start, []
        for w in words_raw:
            w_dur = s_dur / max(1, len(words_raw))
            word_objs.append({"text": w, "start": round(w_cur, 3), "end": round(w_cur + w_dur, 3)})
            w_cur += w_dur
        kw_target = (beat.get("keyword") or "").lower().strip()
        page_size = int(beat.get("page_words", 5))
        i = 0
        while i < len(word_objs):
            grp = word_objs[i:i + page_size]
            page_end = word_objs[i + page_size]["start"] if (i + page_size) < len(word_objs) else t_end
            kw_idx = next((gi for gi, w in enumerate(grp) if kw_target and kw_target in w["text"].lower()), len(grp) - 1)
            pages.append({"start": grp[0]["start"], "end": round(page_end, 3), "keyword_index": kw_idx, "words": grp})
            i += page_size
        b_copy = dict(beat)
        b_copy["start"] = t_start
        b_copy["end"] = t_end
        b_copy["words"] = word_objs
        beats_out.append(b_copy)
        cur = t_end
    if hold_tail > 0 and beats_out:
        beats_out[-1]["end"] = round(beats_out[-1]["end"] + hold_tail, 3)
        pages[-1]["end"] = round(pages[-1]["end"] + hold_tail, 3)
        cur += hold_tail
    return round(cur, 3), beats_out, pages


def master_audio(vo_wav: Path, sfx_events: list, total_dur: float, out_wav: Path):
    """Mix VO + timed SFX WAVs and normalize to -16 LUFS."""
    sfx_map = ensure_sfx([e["id"] for e in sfx_events]) if sfx_events else {}
    inputs = ["-i", str(vo_wav)]
    af = ["[0:a]aformat=sample_rates=48000:channel_layouts=stereo,apad[vo]"]
    mix = ["[vo]"]
    for idx, ev in enumerate(sfx_events):
        inputs += ["-i", str(sfx_map[ev["id"]])]
        ms = max(0, int(round(ev["t"] * 1000)))
        af.append(f"[{idx + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={ev['db']}dB,adelay={ms}|{ms}[s{idx}]")
        mix.append(f"[s{idx}]")
    af.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0,atrim=0:{total_dur:.3f},loudnorm=I=-16:TP=-1.5:LRA=5[aout]")
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        *inputs,
        "-filter_complex", ";".join(af),
        "-map", "[aout]",
        "-t", f"{total_dur:.3f}",
        str(out_wav),
    ], check=True)


def build_html(
    title: str,
    total_dur: float,
    beats: list,
    pages: list,
    out_html: Path,
    bg_uri: str = "",
    total_bg_frames: int = 1,
    fps: int = FPS,
    left_char_uri: str = "",
    right_char_uri: str = "",
) -> Path:
    """Build self-contained Three.js + Mascot (SVG or Peter/Stewie) + Selection-Box Caption HTML engine."""
    has_gameplay = bool(bg_uri)
    has_web_bg = any(bool(b.get("bg_uri") or b.get("fg_uri") or b.get("mid_fg_uri")) for b in beats)
    has_any_bg = has_gameplay or has_web_bg
    has_duo = bool(left_char_uri and right_char_uri)
    template = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>__TITLE__</title>
  <script type="importmap">{"imports":{"three":"__THREE_URI__"}}</script>
  <style>
    @font-face {
      font-family: 'RubikLocal';
      src: url('__FONT_URI__') format('truetype');
      font-weight: 400 900;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; -webkit-font-smoothing: antialiased; }
    body { background: #000; display: flex; justify-content: center; align-items: center; min-height: 100vh; overflow: hidden; font-family: 'RubikLocal', 'Segoe UI', Inter, sans-serif; }
    #stage {
      position: relative; width: 1080px; height: 1920px; overflow: hidden;
      background-color: #0B0C10;
      background-image:
        linear-gradient(to right, rgba(255,255,255,0.035) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(255,255,255,0.035) 1px, transparent 1px);
      background-size: 60px 60px;
    }
    #gameplayBg {
      position: absolute; inset: 0; width: 1080px; height: 1920px;
      object-fit: cover; z-index: 1; filter: __BG_FILTER__;
      display: __BG_DISPLAY__;
    }
    #bgScrim {
      position: absolute; inset: 0; z-index: 2; pointer-events: none;
      background: __BG_SCRIM_GRAD__;
      display: __BG_DISPLAY__;
    }
    #failTint {
      position: absolute; inset: 0; background: radial-gradient(circle at 50% 48%, rgba(239,68,68,0.22), rgba(127,29,29,0.34));
      opacity: 0; pointer-events: none; z-index: 4;
    }
    #captionZone {
      position: absolute; top: 215px; left: 70px; width: 940px; height: 170px;
      display: flex; align-items: center; justify-content: center; text-align: center; z-index: 30;
    }
    #captionInner {
      display: inline-flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 10px 16px;
      font-size: 48px; line-height: 66px; letter-spacing: -0.5px;
      __CAP_BOX_STYLE__
    }
    .cap-word { display: inline-block; color: __SPOKEN_COLOR__; font-weight: 500; position: relative; padding: 0 4px; }
    .cap-word.is-current { color: #FFFFFF; font-weight: 800; }
    .cap-word.is-boxed {
      color: #FFFFFF; font-weight: 800;
      border: 2px solid #3D77D1; background: rgba(61,119,209,0.22);
      padding: 0 10px; border-radius: 2px;
    }
    .sel-handle {
      position: absolute; width: 14px; height: 14px; border-radius: 50%;
      background: #3D77D1; border: 2px solid #FFFFFF; pointer-events: none;
    }
    .sel-tl { top: -8px; left: -8px; }
    .sel-br { bottom: -8px; right: -8px; }

    #threeStage { position: absolute; top: 380px; left: 0; width: 1080px; height: 920px; z-index: 10; }
    #threeCanvas { width: 1080px; height: 920px; display: block; }
    #hudLayer { position: absolute; top: 380px; left: 0; width: 1080px; height: 920px; pointer-events: none; z-index: 18; }
    .leader-svg { position: absolute; inset: 0; width: 1080px; height: 920px; }
    .hud-label {
      position: absolute; font-family: 'JetBrains Mono', Consolas, monospace;
      font-size: 20px; font-weight: 700; letter-spacing: 1px; color: #E5E7EB;
      background: rgba(15,23,42,0.78); padding: 6px 14px; border-radius: 8px;
      border: 1px solid rgba(255,255,255,0.15);
    }
    .hud-label.gold { color: #E9B23A; border-color: rgba(233,178,58,0.55); }
    .hud-label.red { color: #FCA5A5; border-color: rgba(239,68,68,0.65); background: rgba(127,29,29,0.72); }
    .hud-source {
      position: absolute; __HUD_SRC_POS__ left: 0; width: 1080px; text-align: center;
      font-size: 18px; font-weight: 600; color: __HUD_SRC_COLOR__; letter-spacing: 0.4px;
    }
    .hero-ratio {
      position: absolute; top: 24px; left: 0; width: 1080px; text-align: center;
      font-size: 116px; font-weight: 900; color: #FFFFFF; letter-spacing: -3px;
      text-shadow: 0 12px 45px rgba(233,178,58,0.35);
    }
    .ratio-sub {
      position: absolute; top: 156px; left: 0; width: 1080px; text-align: center;
      font-family: 'JetBrains Mono', Consolas, monospace; font-size: 22px; color: #9CA3AF;
    }
    .cta-card {
      position: absolute; top: 96px; left: 165px; width: 750px;
      background: #141824; border: 2px solid #2A324B; border-radius: 28px;
      padding: 36px; box-shadow: 0 30px 70px rgba(0,0,0,0.7);
    }
    .cta-row {
      display: flex; align-items: center; justify-content: space-between;
      padding: 20px 24px; border-radius: 18px; margin-bottom: 16px;
      background: #1B2133; border: 1.5px solid #2E3754;
    }
    .cta-btn {
      margin-top: 14px; display: inline-flex; align-items: center; gap: 12px;
      padding: 16px 34px; border-radius: 18px; font-size: 26px; font-weight: 800;
      background: #3D77D1; color: #fff; box-shadow: 0 10px 30px rgba(61,119,209,0.45);
    }
    #mascotWrap {
      position: absolute; bottom: -10px; left: 50%; width: 580px; height: 550px;
      transform: translateX(-50%); pointer-events: none; z-index: 25;
      filter: drop-shadow(0 18px 36px rgba(0,0,0,0.75));
      display: __SVG_MASCOT_DISPLAY__;
    }
    .duo-layer {
      position: absolute; bottom: -75px; left: 0; width: 1080px; height: 1920px;
      pointer-events: none; z-index: 25; display: __DUO_DISPLAY__;
    }
    #leftDuoImg, #rightDuoImg {
      position: absolute; left: 0; bottom: 0; width: 1080px; height: 1920px;
      object-fit: contain; transform-origin: bottom center;
      filter: drop-shadow(0 25px 35px rgba(0,0,0,0.6));
    }
    #leftDuoImg { transform: translateX(-1200px); }
    #rightDuoImg { transform: translateX(1200px); }
  </style>
</head>
<body>
  <div id="stage">
    <img id="gameplayBg" src="__INIT_BG_URI__" alt="Gameplay">
    <img id="earthTexImg" src="__EARTH_URI__" style="display:none" alt="Earth">
    <div id="bgScrim"></div>
    <div id="failTint"></div>
    <div id="captionZone"><div id="captionInner"></div></div>
    <div id="threeStage"><canvas id="threeCanvas" width="1080" height="920"></canvas></div>
    <div id="hudLayer"></div>
    <div class="duo-layer">
      <img id="leftDuoImg" src="__LEFT_CHAR_URI__" alt="Peter">
      <img id="rightDuoImg" src="__RIGHT_CHAR_URI__" alt="Stewie">
    </div>
    <div id="mascotWrap">
      <svg id="mascotSvg" viewBox="0 0 420 400" width="580" height="550" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id="skinGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#FFD8B8"/>
            <stop offset="100%" stop-color="#F2B88E"/>
          </linearGradient>
          <linearGradient id="hoodieGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#273449"/>
            <stop offset="100%" stop-color="#131B29"/>
          </linearGradient>
          <linearGradient id="hairGrad" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#2E1F1B"/>
            <stop offset="100%" stop-color="#1A110E"/>
          </linearGradient>
        </defs>
        <!-- Shoulders & Hoodie -->
        <path d="M90 400 C95 305, 130 272, 210 272 C290 272, 325 305, 330 400 Z" fill="url(#hoodieGrad)" stroke="#0B0F19" stroke-width="4"/>
        <path d="M168 274 L210 318 L252 274" fill="none" stroke="#38BDF8" stroke-width="4" stroke-linecap="round"/>
        <line x1="188" y1="296" x2="184" y2="352" stroke="#E2E8F0" stroke-width="4" stroke-linecap="round"/>
        <line x1="232" y1="296" x2="236" y2="352" stroke="#E2E8F0" stroke-width="4" stroke-linecap="round"/>
        <!-- Neck & Head -->
        <rect x="188" y="238" width="44" height="46" rx="18" fill="#E8AE84"/>
        <g id="headGroup" transform="translate(0,0)">
          <!-- Ears -->
          <circle cx="122" cy="176" r="18" fill="#F2B88E" stroke="#1E1B18" stroke-width="3"/>
          <circle cx="298" cy="176" r="18" fill="#F2B88E" stroke="#1E1B18" stroke-width="3"/>
          <!-- Head -->
          <rect x="124" y="72" width="172" height="184" rx="76" fill="url(#skinGrad)" stroke="#1E1B18" stroke-width="4"/>
          <!-- Hair (curly side-swept silhouette) -->
          <path d="M122 145 C118 82, 162 46, 214 48 C270 50, 304 86, 298 145 C284 114, 246 98, 206 104 C166 110, 140 120, 122 145 Z" fill="url(#hairGrad)" stroke="#110B09" stroke-width="3"/>
          <!-- Signature Headphones -->
          <path d="M114 168 C112 72, 165 40, 210 40 C255 40, 308 72, 306 168" fill="none" stroke="#0F172A" stroke-width="14" stroke-linecap="round"/>
          <path d="M114 168 C112 72, 165 40, 210 40 C255 40, 308 72, 306 168" fill="none" stroke="#38BDF8" stroke-width="4" stroke-linecap="round"/>
          <rect x="96" y="146" width="32" height="58" rx="14" fill="#0F172A" stroke="#38BDF8" stroke-width="3.5"/>
          <rect x="292" y="146" width="32" height="58" rx="14" fill="#0F172A" stroke="#38BDF8" stroke-width="3.5"/>
          <!-- Brows -->
          <path id="browL" d="M156 142 Q174 134 190 142" fill="none" stroke="#1E1B18" stroke-width="5" stroke-linecap="round"/>
          <path id="browR" d="M230 142 Q246 134 264 142" fill="none" stroke="#1E1B18" stroke-width="5" stroke-linecap="round"/>
          <!-- Eyes -->
          <g id="eyesOpen">
            <ellipse cx="174" cy="164" rx="13" ry="15" fill="#FFFFFF" stroke="#1E1B18" stroke-width="2.5"/>
            <circle cx="176" cy="165" r="7" fill="#1E293B"/>
            <circle cx="179" cy="161" r="2.5" fill="#FFFFFF"/>
            <ellipse cx="246" cy="164" rx="13" ry="15" fill="#FFFFFF" stroke="#1E1B18" stroke-width="2.5"/>
            <circle cx="244" cy="165" r="7" fill="#1E293B"/>
            <circle cx="247" cy="161" r="2.5" fill="#FFFFFF"/>
          </g>
          <g id="eyesClosed" style="display:none">
            <path d="M161 165 Q174 173 187 165" fill="none" stroke="#1E1B18" stroke-width="4" stroke-linecap="round"/>
            <path d="M233 165 Q246 173 259 165" fill="none" stroke="#1E1B18" stroke-width="4" stroke-linecap="round"/>
          </g>
          <!-- Nose & Blush -->
          <path d="M210 166 L204 190 L216 193" fill="none" stroke="#D18E62" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
          <ellipse cx="152" cy="194" rx="12" ry="6" fill="#F87171" opacity="0.28"/>
          <ellipse cx="268" cy="194" rx="12" ry="6" fill="#F87171" opacity="0.28"/>
          <!-- Mouth Visemes -->
          <g id="mouthRest"><path d="M190 218 Q210 230 230 218" fill="none" stroke="#1E1B18" stroke-width="4.5" stroke-linecap="round"/></g>
          <g id="mouthOpen" style="display:none"><ellipse cx="210" cy="222" rx="16" ry="11" fill="#7F1D1D" stroke="#1E1B18" stroke-width="3.5"/><path d="M198 216 L222 216" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round"/></g>
          <g id="mouthWide" style="display:none"><path d="M188 214 Q210 238 232 214 Z" fill="#7F1D1D" stroke="#1E1B18" stroke-width="3.5"/><path d="M194 216 L226 216" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round"/></g>
          <g id="mouthO" style="display:none"><ellipse cx="210" cy="222" rx="10" ry="12" fill="#7F1D1D" stroke="#1E1B18" stroke-width="3.5"/></g>
        </g>
        <!-- Dynamic Pose Arms/Hands -->
        <g id="pose_point_up" class="pose-group">
          <path d="M292 365 L322 282" stroke="#273449" stroke-width="34" stroke-linecap="round"/>
          <circle cx="326" cy="264" r="18" fill="#FFD8B8" stroke="#1E1B18" stroke-width="3"/>
          <rect x="320" y="218" width="12" height="36" rx="6" fill="#FFD8B8" stroke="#1E1B18" stroke-width="3"/>
          <ellipse cx="337" cy="262" rx="7" ry="5" fill="#F2B88E" stroke="#1E1B18" stroke-width="2"/>
          <ellipse cx="337" cy="271" rx="7" ry="5" fill="#F2B88E" stroke="#1E1B18" stroke-width="2"/>
        </g>
        <g id="pose_shock" class="pose-group" style="display:none">
          <path d="M108 355 L118 242" stroke="#273449" stroke-width="30" stroke-linecap="round"/>
          <path d="M312 355 L302 242" stroke="#273449" stroke-width="30" stroke-linecap="round"/>
          <ellipse cx="122" cy="226" rx="16" ry="22" fill="#FFD8B8" stroke="#1E1B18" stroke-width="3"/>
          <ellipse cx="298" cy="226" rx="16" ry="22" fill="#FFD8B8" stroke="#1E1B18" stroke-width="3"/>
        </g>
        <g id="pose_hold_ram" class="pose-group" style="display:none">
          <path d="M114 358 L150 302" stroke="#273449" stroke-width="32" stroke-linecap="round"/>
          <rect x="78" y="258" width="118" height="46" rx="5" fill="#15803D" stroke="#052E16" stroke-width="3"/>
          <rect x="90" y="268" width="22" height="20" rx="2" fill="#1E293B"/>
          <rect x="122" y="268" width="22" height="20" rx="2" fill="#1E293B"/>
          <rect x="154" y="268" width="22" height="20" rx="2" fill="#1E293B"/>
          <rect x="86" y="299" width="102" height="6" fill="#FACC15"/>
          <circle cx="152" cy="296" r="16" fill="#FFD8B8" stroke="#1E1B18" stroke-width="3"/>
        </g>
        <g id="pose_count_two" class="pose-group" style="display:none">
          <path d="M294 366 L326 290" stroke="#273449" stroke-width="32" stroke-linecap="round"/>
          <circle cx="328" cy="272" r="18" fill="#FFD8B8" stroke="#1E1B18" stroke-width="3"/>
          <rect x="315" y="226" width="11" height="36" rx="5" transform="rotate(-10 320 245)" fill="#FFD8B8" stroke="#1E1B18" stroke-width="3"/>
          <rect x="331" y="226" width="11" height="36" rx="5" transform="rotate(10 336 245)" fill="#FFD8B8" stroke="#1E1B18" stroke-width="3"/>
        </g>
        <g id="pose_thumbs_up" class="pose-group" style="display:none">
          <path d="M116 364 L96 294" stroke="#273449" stroke-width="32" stroke-linecap="round"/>
          <rect x="76" y="262" width="38" height="34" rx="14" fill="#FFD8B8" stroke="#1E1B18" stroke-width="3"/>
          <path d="M92 262 C92 232, 108 232, 108 262" fill="#FFD8B8" stroke="#1E1B18" stroke-width="3"/>
          <line x1="80" y1="274" x2="96" y2="274" stroke="#D18E62" stroke-width="2.5" stroke-linecap="round"/>
          <line x1="80" y1="284" x2="96" y2="284" stroke="#D18E62" stroke-width="2.5" stroke-linecap="round"/>
        </g>
        <g id="pose_wave" class="pose-group" style="display:none">
          <path d="M298 364 L344 282" stroke="#273449" stroke-width="32" stroke-linecap="round"/>
          <ellipse cx="348" cy="260" rx="20" ry="24" fill="#FFD8B8" stroke="#1E1B18" stroke-width="3"/>
        </g>
      </svg>
    </div>
  </div>

  <script type="module">
    import * as THREE from "three";
    import { RoomEnvironment } from "__ROOM_ENV_URI__";
    import { RoundedBoxGeometry } from "__ROUNDED_BOX_URI__";

    const BEATS = __BEATS_JSON__;
    const PAGES = __PAGES_JSON__;
    const TOTAL_DURATION = __TOTAL_DURATION__;
    const HAS_BG = __HAS_BG_BOOL__;
    const HAS_DUO = __HAS_DUO_BOOL__;
    const BG_BASE_URI = "__BG_BASE_URI__";
    const TOTAL_BG_FRAMES = __TOTAL_BG_FRAMES__;
    const RENDER_FPS = __RENDER_FPS__;

    function easeOutBack(x) {
      const c1 = 1.70158, c3 = c1 + 1;
      return x <= 0 ? 0 : x >= 1 ? 1 : 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
    }
    function easeOutCubic(x) { return 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3); }

    // --- THREE.JS PBR STUDIO STAGE ---
    const canvas = document.getElementById('threeCanvas');
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
    renderer.setSize(1080, 920, false);
    renderer.setPixelRatio(1);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.18;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    const scene = new THREE.Scene();
    const pmrem = new THREE.PMREMGenerator(renderer);
    scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

    const camera = new THREE.PerspectiveCamera(35, 1080 / 920, 0.1, 100);
    camera.position.set(0, 2.35, 7.6);
    camera.lookAt(0, 0.25, 0);

    scene.add(new THREE.AmbientLight(0xffffff, 0.35));
    const keyLight = new THREE.DirectionalLight(0xfff4e0, 2.2);
    keyLight.position.set(-4.5, 7.5, 5.5);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.set(512, 512);
    scene.add(keyLight);
    const rimLight = new THREE.DirectionalLight(0x60a5fa, 1.4);
    rimLight.position.set(5, 3.5, -4.5);
    scene.add(rimLight);

    // --- PROCEDURAL PBR TEXTURES ---
    function makeWoodTexture() {
      const c = document.createElement('canvas'); c.width = 512; c.height = 512;
      const g = c.getContext('2d');
      g.fillStyle = '#a47148'; g.fillRect(0, 0, 512, 512);
      for (let i = 0; i < 180; i++) {
        const y = (i / 180) * 512;
        g.strokeStyle = i % 3 === 0 ? 'rgba(72,42,20,0.22)' : 'rgba(218,175,132,0.16)';
        g.lineWidth = 1.5 + (i % 4);
        g.beginPath(); g.moveTo(0, y);
        for (let x = 0; x <= 512; x += 32) g.lineTo(x, y + Math.sin(x * 0.02 + i) * 5);
        g.stroke();
      }
      const tex = new THREE.CanvasTexture(c);
      tex.colorSpace = THREE.SRGBColorSpace;
      return tex;
    }

    function makeAluminumTexture() {
      const c = document.createElement('canvas'); c.width = 256; c.height = 256;
      const g = c.getContext('2d');
      g.fillStyle = '#cbd5e1'; g.fillRect(0, 0, 256, 256);
      for (let y = 0; y < 256; y += 2) {
        g.fillStyle = y % 4 === 0 ? 'rgba(255,255,255,0.06)' : 'rgba(15,23,42,0.05)';
        g.fillRect(0, y, 256, 1);
      }
      const tex = new THREE.CanvasTexture(c);
      tex.colorSpace = THREE.SRGBColorSpace;
      return tex;
    }

    function makeAppCardTexture(title, memText, accent) {
      const c = document.createElement('canvas'); c.width = 384; c.height = 288;
      const g = c.getContext('2d');
      g.fillStyle = '#0f172a'; g.fillRect(0, 0, 384, 288);
      g.fillStyle = accent; g.fillRect(0, 0, 384, 54);
      // macOS/Win window dots
      ['#fca5a5', '#fde047', '#86efac'].forEach((dot, i) => {
        g.fillStyle = dot; g.beginPath(); g.arc(24 + i * 22, 27, 7, 0, Math.PI * 2); g.fill();
      });
      g.fillStyle = '#ffffff'; g.font = 'bold 28px Segoe UI, sans-serif';
      g.fillText(title, 92, 36);
      // App skeleton lines + memory usage badge
      g.fillStyle = 'rgba(255,255,255,0.08)';
      g.beginPath(); g.roundRect(22, 78, 340, 110, 12); g.fill();
      g.fillStyle = '#e2e8f0'; g.font = 'bold 34px Consolas, monospace';
      g.fillText(memText, 38, 146);
      g.fillStyle = accent;
      g.beginPath(); g.roundRect(22, 210, 240, 18, 9); g.fill();
      g.fillStyle = 'rgba(255,255,255,0.16)';
      g.beginPath(); g.roundRect(22, 242, 300, 14, 7); g.fill();
      const tex = new THREE.CanvasTexture(c);
      tex.colorSpace = THREE.SRGBColorSpace;
      return tex;
    }

    function makeSsdTexture() {
      const c = document.createElement('canvas'); c.width = 512; c.height = 176;
      const g = c.getContext('2d');
      g.fillStyle = '#090d16'; g.fillRect(0, 0, 512, 176);
      // Brushed copper/gold edge pins on left
      g.fillStyle = '#eab308';
      for (let i = 0; i < 12; i++) {
        if (i === 8) continue;
        g.fillRect(6, 16 + i * 12, 28, 8);
      }
      // Label sticker
      g.fillStyle = '#1e293b'; g.fillRect(68, 20, 355, 136);
      g.fillStyle = '#ef4444'; g.fillRect(68, 20, 14, 136);
      g.fillStyle = '#ffffff'; g.font = 'bold 30px Segoe UI, sans-serif';
      g.fillText('NVMe M.2 SSD', 102, 70);
      g.fillStyle = '#94a3b8'; g.font = 'bold 22px Consolas, monospace';
      g.fillText('1 TB · GEN4 ARCHIVE', 102, 112);
      g.fillStyle = '#cbd5e1'; g.font = '18px Consolas, monospace';
      g.fillText('SLOW STORAGE DRAWER', 102, 140);
      const tex = new THREE.CanvasTexture(c);
      tex.colorSpace = THREE.SRGBColorSpace;
      return tex;
    }

    function makeRamStickMesh() {
      const grp = new THREE.Group();
      const pcb = new THREE.Mesh(
        new RoundedBoxGeometry(2.5, 0.72, 0.07, 2, 0.015),
        new THREE.MeshStandardMaterial({ color: 0x0f3b26, roughness: 0.42, metalness: 0.25 })
      );
      pcb.castShadow = true; grp.add(pcb);
      // Brushed metal heat-spreader strip + gold silkscreen
      const spreader = new THREE.Mesh(
        new RoundedBoxGeometry(2.38, 0.46, 0.11, 2, 0.02),
        new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.28, metalness: 0.82 })
      );
      spreader.position.y = 0.09; grp.add(spreader);
      // Gold DDR5 contact pins along bottom
      const pinMat = new THREE.MeshStandardMaterial({ color: 0xfacc15, metalness: 0.95, roughness: 0.18 });
      for (let i = 0; i < 14; i++) {
        if (i === 7) continue; // notch
        const pin = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.12, 0.08), pinMat);
        pin.position.set(-1.05 + i * 0.16, -0.34, 0);
        grp.add(pin);
      }
      // 4 visible DRAM ICs on top edge
      const icMat = new THREE.MeshStandardMaterial({ color: 0x090d16, roughness: 0.3, metalness: 0.4 });
      for (let k = 0; k < 4; k++) {
        const ic = new THREE.Mesh(new RoundedBoxGeometry(0.42, 0.28, 0.12, 2, 0.01), icMat);
        ic.position.set(-0.78 + k * 0.52, 0.08, 0);
        grp.add(ic);
      }
      return grp;
    }

    const woodTex = makeWoodTexture();
    const alumTex = makeAluminumTexture();

    // 1) REALISTIC PBR LAPTOP + RAM METER GROUP (Scenes 0-1)
    const laptopGroup = new THREE.Group();
    const alumMat = new THREE.MeshStandardMaterial({ map: alumTex, color: 0x94a3b8, metalness: 0.85, roughness: 0.25 });
    const darkKeyMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.55, metalness: 0.15 });
    const glassMat = new THREE.MeshStandardMaterial({ color: 0x0b0f19, roughness: 0.08, metalness: 0.2 });

    const lapBase = new THREE.Mesh(new RoundedBoxGeometry(3.35, 0.14, 2.25, 4, 0.045), alumMat);
    lapBase.castShadow = true; lapBase.receiveShadow = true;
    laptopGroup.add(lapBase);

    // Trackpad + individual Chiclet keys
    const trackpad = new THREE.Mesh(new RoundedBoxGeometry(1.05, 0.02, 0.68, 2, 0.01), new THREE.MeshStandardMaterial({ color: 0x64748b, roughness: 0.18, metalness: 0.7 }));
    trackpad.position.set(0, 0.072, 0.66); laptopGroup.add(trackpad);
    const kbWell = new THREE.Mesh(new RoundedBoxGeometry(2.75, 0.02, 1.08, 2, 0.01), new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.7 }));
    kbWell.position.set(0, 0.071, -0.32); laptopGroup.add(kbWell);
    const keyGeo = new RoundedBoxGeometry(0.18, 0.025, 0.17, 2, 0.008);
    for (let r = 0; r < 4; r++) {
      for (let c = 0; c < 11; c++) {
        const k = new THREE.Mesh(keyGeo, darkKeyMat);
        k.position.set(-1.12 + c * 0.224, 0.086, -0.68 + r * 0.22);
        laptopGroup.add(k);
      }
    }

    const screenCanvas = document.createElement('canvas');
    screenCanvas.width = 960; screenCanvas.height = 600;
    const sctx = screenCanvas.getContext('2d');
    const screenTex = new THREE.CanvasTexture(screenCanvas);
    screenTex.colorSpace = THREE.SRGBColorSpace;
    const lidPivot = new THREE.Group();
    lidPivot.position.set(0, 0.07, -1.08);
    lidPivot.rotation.x = -0.22;
    const lidShell = new THREE.Mesh(new RoundedBoxGeometry(3.35, 2.12, 0.08, 4, 0.03), alumMat);
    lidShell.position.set(0, 1.06, 0); lidPivot.add(lidShell);
    const bezel = new THREE.Mesh(new RoundedBoxGeometry(3.22, 2.00, 0.02, 2, 0.02), glassMat);
    bezel.position.set(0, 1.06, 0.042); lidPivot.add(bezel);
    const screenPlane = new THREE.Mesh(new THREE.PlaneGeometry(3.04, 1.84), new THREE.MeshBasicMaterial({ map: screenTex }));
    screenPlane.position.set(0, 1.06, 0.056); lidPivot.add(screenPlane);
    laptopGroup.add(lidPivot);

    // Glass-and-aluminum RAM pressure column with calibrated ticks
    const meterGroup = new THREE.Group();
    const meterHousing = new THREE.Mesh(new RoundedBoxGeometry(0.48, 2.26, 0.28, 3, 0.04), new THREE.MeshStandardMaterial({ color: 0x0f172a, metalness: 0.85, roughness: 0.22 }));
    meterHousing.position.set(2.38, 1.13, 0.08); meterGroup.add(meterHousing);
    const meterMat = new THREE.MeshStandardMaterial({ color: 0x22c55e, emissive: 0x166534, emissiveIntensity: 0.55, roughness: 0.16, metalness: 0.15 });
    const meterFill = new THREE.Mesh(new RoundedBoxGeometry(0.30, 1.0, 0.30, 2, 0.03), meterMat);
    meterFill.position.set(2.38, 0.14, 0.10); meterGroup.add(meterFill);
    [-0.55, 0.0, 0.55].forEach((ty) => {
      const tick = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.025, 0.31), new THREE.MeshStandardMaterial({ color: 0x94a3b8, metalness: 0.9, roughness: 0.2 }));
      tick.position.set(2.38, 1.13 + ty, 0.09); meterGroup.add(tick);
    });
    laptopGroup.add(meterGroup);
    laptopGroup.position.x = -0.18;
    scene.add(laptopGroup);

    // 2) REAL-WORLD OAK WOOD DESK + FELT MAT + REAL PROPS + SLIDING DRAWER (Scenes 2-3)
    const deskGroup = new THREE.Group();
    const oakMat = new THREE.MeshStandardMaterial({ map: woodTex, bumpMap: woodTex, bumpScale: 0.018, roughness: 0.42, metalness: 0.05 });
    const deskTop = new THREE.Mesh(new RoundedBoxGeometry(4.15, 0.20, 2.65, 3, 0.04), oakMat);
    deskTop.position.set(0, 0.56, 0); deskTop.castShadow = true; deskTop.receiveShadow = true;
    deskGroup.add(deskTop);
    // Steel under-frame apron rail
    const deskApron = new THREE.Mesh(new RoundedBoxGeometry(3.85, 0.09, 2.38, 2, 0.02), new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.85, roughness: 0.3 }));
    deskApron.position.set(0, 0.43, 0); deskGroup.add(deskApron);

    // Dark charcoal felt desk mat
    const deskMatMesh = new THREE.Mesh(
      new RoundedBoxGeometry(3.55, 0.028, 2.05, 2, 0.02),
      new THREE.MeshStandardMaterial({ color: 0x18212f, roughness: 0.94, metalness: 0.02 })
    );
    deskMatMesh.position.set(-0.08, 0.675, 0.05); deskMatMesh.receiveShadow = true;
    deskGroup.add(deskMatMesh);

    // Brushed steel desk legs with floor pads
    const legMat = new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.85, roughness: 0.28 });
    [[-1.82, -1.08], [1.82, -1.08], [-1.82, 1.08], [1.82, 1.08]].forEach(([x, z]) => {
      const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.055, 1.38, 16), legMat);
      leg.position.set(x, -0.22, z); deskGroup.add(leg);
      const pad = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.04, 16), darkKeyMat);
      pad.position.set(x, -0.90, z); deskGroup.add(pad);
    });

    // Real-world glass/slate app window cards on desk
    const appTiles = [];
    const appSpecs = [
      ['Chrome', '3.8 GB RAM', '#2563eb'],
      ['Premiere', '4.4 GB RAM', '#7c3aed'],
      ['VS Code', '1.9 GB RAM', '#0891b2'],
      ['Discord', '1.1 GB RAM', '#4f46e5'],
      ['Spotify', '0.7 GB RAM', '#059669'],
      ['Docker', '2.6 GB RAM', '#d97706'],
    ];
    const slateSideMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.55, roughness: 0.25 });
    for (let idx = 0; idx < appSpecs.length; idx++) {
      const [title, memText, accent] = appSpecs[idx];
      const colIdx = idx % 3, rowIdx = Math.floor(idx / 3);
      const card = new THREE.Group();
      const slab = new THREE.Mesh(new RoundedBoxGeometry(0.90, 0.045, 0.68, 2, 0.015), slateSideMat);
      const faceTex = makeAppCardTexture(title, memText, accent);
      const facePlane = new THREE.Mesh(new THREE.PlaneGeometry(0.84, 0.62), new THREE.MeshBasicMaterial({ map: faceTex }));
      facePlane.rotation.x = -Math.PI / 2;
      facePlane.position.y = 0.024;
      card.add(slab); card.add(facePlane);
      card.position.set(-1.12 + colIdx * 0.98, 0.72, -0.40 + rowIdx * 0.84);
      deskGroup.add(card);
      appTiles.push(card);
    }

    // Real-world ceramic coffee mug + handle + cork coaster
    const mugGrp = new THREE.Group();
    const coaster = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.26, 0.02, 24), new THREE.MeshStandardMaterial({ color: 0x8b5a2b, roughness: 0.85 }));
    coaster.position.y = -0.17;
    const mugMat = new THREE.MeshStandardMaterial({ color: 0xf1f5f9, roughness: 0.16, metalness: 0.05 });
    const mugBody = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.17, 0.34, 24), mugMat);
    const mugHandle = new THREE.Mesh(new THREE.TorusGeometry(0.10, 0.025, 10, 20, Math.PI), mugMat);
    mugHandle.rotation.z = -Math.PI / 2;
    mugHandle.position.set(0.18, 0.0, 0);
    const coffeeTop = new THREE.Mesh(new THREE.CylinderGeometry(0.165, 0.165, 0.015, 22), new THREE.MeshStandardMaterial({ color: 0x3b2112, roughness: 0.08 }));
    coffeeTop.position.y = 0.168;
    mugGrp.add(coaster); mugGrp.add(mugBody); mugGrp.add(mugHandle); mugGrp.add(coffeeTop);
    mugGrp.position.set(1.66, 0.86, -0.78);
    deskGroup.add(mugGrp);

    // Walnut Sliding Storage Drawer underneath (SSD = Drawer)
    const drawerGroup = new THREE.Group();
    const drawerBox = new THREE.Mesh(
      new RoundedBoxGeometry(2.75, 0.44, 1.95, 3, 0.03),
      new THREE.MeshStandardMaterial({ map: woodTex, color: 0x5c3d28, roughness: 0.5, metalness: 0.1 })
    );
    drawerGroup.add(drawerBox);
    const drawerCavity = new THREE.Mesh(
      new RoundedBoxGeometry(2.45, 0.06, 1.65, 2, 0.01),
      new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.7 })
    );
    drawerCavity.position.y = 0.20; drawerGroup.add(drawerCavity);
    const drawerHandle = new THREE.Mesh(
      new RoundedBoxGeometry(0.75, 0.08, 0.14, 2, 0.02),
      new THREE.MeshStandardMaterial({ color: 0xe9b23a, metalness: 0.9, roughness: 0.2 })
    );
    drawerHandle.position.set(0, 0, 1.02); drawerGroup.add(drawerHandle);
    // Realistic labeled M.2 NVMe SSD resting inside drawer
    const ssdBody = new THREE.Mesh(
      new RoundedBoxGeometry(1.42, 0.045, 0.48, 2, 0.01),
      new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.32, metalness: 0.55 })
    );
    const ssdLabel = new THREE.Mesh(
      new THREE.PlaneGeometry(1.36, 0.44),
      new THREE.MeshBasicMaterial({ map: makeSsdTexture() })
    );
    ssdLabel.rotation.x = -Math.PI / 2;
    ssdLabel.position.y = 0.024;
    const ssdMesh = new THREE.Group();
    ssdMesh.add(ssdBody); ssdMesh.add(ssdLabel);
    ssdMesh.position.set(-0.1, 0.25, 0.42); drawerGroup.add(ssdMesh);
    drawerGroup.position.set(0, 0.07, 0.15);
    deskGroup.add(drawerGroup);
    deskGroup.position.y = 0.28;
    scene.add(deskGroup);

    // 3) SPEED RATIO GROUP (Realistic DDR5 RAM stack vs M.2 Drive)
    const ratioGroup = new THREE.Group();
    const ramPillar = new THREE.Mesh(
      new RoundedBoxGeometry(1.15, 2.05, 0.95, 3, 0.04),
      new THREE.MeshStandardMaterial({ color: 0xe9b23a, emissive: 0x854d0e, emissiveIntensity: 0.35, metalness: 0.78, roughness: 0.2 })
    );
    ramPillar.position.set(-1.15, -0.25, 0); ratioGroup.add(ramPillar);
    const diskPillar = new THREE.Mesh(
      new RoundedBoxGeometry(1.15, 0.22, 0.95, 2, 0.03),
      new THREE.MeshStandardMaterial({ color: 0x475569, metalness: 0.65, roughness: 0.35 })
    );
    diskPillar.position.set(1.15, -1.16, 0); ratioGroup.add(diskPillar);
    scene.add(ratioGroup);

    // 4) REALISTIC DDR5 RAM STICK (Scenes 5-6)
    const fixGroup = new THREE.Group();
    const greenChip = makeRamStickMesh();
    greenChip.scale.setScalar(1.15);
    greenChip.position.set(0, -0.95, 0.4);
    fixGroup.add(greenChip);
    scene.add(fixGroup);

    // 5) REAL-WORLD WIRELESS PC-TO-PC FILE TRANSFER PROPS
    function makeWinFolderMesh(scale = 1.0) {
      const fg = new THREE.Group();
      const foldMat = new THREE.MeshStandardMaterial({ color: 0xf59e0b, roughness: 0.3, metalness: 0.22 });
      const tabMat = new THREE.MeshStandardMaterial({ color: 0xd97706, roughness: 0.32, metalness: 0.25 });
      const body = new THREE.Mesh(new RoundedBoxGeometry(0.68, 0.46, 0.10, 2, 0.02), foldMat);
      const tab = new THREE.Mesh(new RoundedBoxGeometry(0.28, 0.12, 0.11, 2, 0.015), tabMat);
      tab.position.set(-0.18, 0.25, -0.005);
      const doc = new THREE.Mesh(new RoundedBoxGeometry(0.56, 0.38, 0.04, 2, 0.01), new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.4 }));
      doc.position.set(0, 0.04, 0.04);
      fg.add(body); fg.add(tab); fg.add(doc);
      fg.scale.setScalar(scale);
      return fg;
    }

    function makeMiniPcScreenTex(name, accent) {
      const c = document.createElement('canvas'); c.width = 480; c.height = 300;
      const g = c.getContext('2d');
      const grad = g.createLinearGradient(0, 0, 480, 300);
      grad.addColorStop(0, '#0f172a'); grad.addColorStop(1, '#1e3a8a');
      g.fillStyle = grad; g.fillRect(0, 0, 480, 300);
      g.fillStyle = 'rgba(255,255,255,0.12)';
      g.beginPath(); g.roundRect(36, 36, 408, 200, 14); g.fill();
      g.fillStyle = accent; g.fillRect(36, 36, 408, 42);
      g.fillStyle = '#ffffff'; g.font = 'bold 24px Segoe UI, sans-serif';
      g.fillText(name, 54, 65);
      g.fillStyle = '#f59e0b';
      g.beginPath(); g.roundRect(62, 102, 76, 56, 8); g.fill();
      g.fillStyle = '#e2e8f0'; g.font = 'bold 22px Consolas, monospace';
      g.fillText('Shared Files', 156, 132);
      g.fillStyle = '#38bdf8'; g.font = '18px Consolas, monospace';
      g.fillText('40.2 GB · LAN SYNC', 156, 162);
      const tex = new THREE.CanvasTexture(c);
      tex.colorSpace = THREE.SRGBColorSpace;
      return tex;
    }

    function makeDeskPcUnit(label, accent) {
      const g = new THREE.Group();
      const pad = new THREE.Mesh(new RoundedBoxGeometry(2.15, 0.10, 1.55, 2, 0.03), oakMat);
      pad.position.set(0, -0.05, 0); g.add(pad);
      const base = new THREE.Mesh(new RoundedBoxGeometry(1.75, 0.08, 1.18, 3, 0.025), alumMat);
      base.position.set(0, 0.04, 0.04); g.add(base);
      const kb = new THREE.Mesh(new RoundedBoxGeometry(1.42, 0.02, 0.56, 2, 0.01), darkKeyMat);
      kb.position.set(0, 0.085, -0.14); g.add(kb);
      const lid = new THREE.Group();
      lid.position.set(0, 0.08, -0.52); lid.rotation.x = -0.18;
      const shell = new THREE.Mesh(new RoundedBoxGeometry(1.75, 1.12, 0.05, 3, 0.02), alumMat);
      shell.position.set(0, 0.56, 0); lid.add(shell);
      const bezel = new THREE.Mesh(new RoundedBoxGeometry(1.66, 1.04, 0.02, 2, 0.015), glassMat);
      bezel.position.set(0, 0.56, 0.024); lid.add(bezel);
      const scr = new THREE.Mesh(new THREE.PlaneGeometry(1.56, 0.96), new THREE.MeshBasicMaterial({ map: makeMiniPcScreenTex(label, accent) }));
      scr.position.set(0, 0.56, 0.038); lid.add(scr);
      g.add(lid);
      return g;
    }

    const transferGroup = new THREE.Group();
    const pc1 = makeDeskPcUnit('PC 1 · OFFICE-PC', '#2563eb');
    pc1.position.set(-1.55, 0.15, 0.15); pc1.rotation.y = 0.28;
    const pc2 = makeDeskPcUnit('PC 2 · WORKSTATION', '#059669');
    pc2.position.set(1.55, 0.15, 0.15); pc2.rotation.y = -0.28;
    transferGroup.add(pc1); transferGroup.add(pc2);
    const arcCurve = new THREE.QuadraticBezierCurve3(
      new THREE.Vector3(-1.35, 0.95, 0.1),
      new THREE.Vector3(0, 2.15, 0.25),
      new THREE.Vector3(1.35, 0.95, 0.1)
    );
    const arcMesh = new THREE.Mesh(
      new THREE.TubeGeometry(arcCurve, 40, 0.032, 10, false),
      new THREE.MeshStandardMaterial({ color: 0x38bdf8, emissive: 0x0284c7, emissiveIntensity: 0.85, roughness: 0.2 })
    );
    transferGroup.add(arcMesh);
    const flyingFolders = [0, 1, 2].map(() => {
      const f = makeWinFolderMesh(0.78);
      transferGroup.add(f);
      return f;
    });
    // Physical USB stick discarded in foreground (NO USB)
    const usbGroup = new THREE.Group();
    const usbBody = new THREE.Mesh(new RoundedBoxGeometry(0.68, 0.12, 0.26, 2, 0.02), new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.45, roughness: 0.35 }));
    const usbPlug = new THREE.Mesh(new RoundedBoxGeometry(0.24, 0.07, 0.20, 2, 0.01), alumMat);
    usbPlug.position.x = 0.44;
    const noRing = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.055, 12, 32), new THREE.MeshStandardMaterial({ color: 0xef4444, emissive: 0x991b1b, emissiveIntensity: 0.6 }));
    const noSlash = new THREE.Mesh(new THREE.BoxGeometry(1.06, 0.09, 0.06), new THREE.MeshStandardMaterial({ color: 0xef4444, emissive: 0x991b1b, emissiveIntensity: 0.6 }));
    noSlash.rotation.z = Math.PI / 4;
    usbGroup.add(usbBody); usbGroup.add(usbPlug); usbGroup.add(noRing); usbGroup.add(noSlash);
    usbGroup.position.set(0, 0.34, 1.0);
    usbGroup.scale.setScalar(0.65);
    transferGroup.add(usbGroup);
    scene.add(transferGroup);

    // 6) STUDIO WI-FI ROUTER + NETWORK SETTINGS GROUP
    const routerGroup = new THREE.Group();
    const routerBase = new THREE.Mesh(new RoundedBoxGeometry(2.35, 0.12, 1.45, 2, 0.03), oakMat);
    routerBase.position.y = -0.35; routerGroup.add(routerBase);
    const routerBody = new THREE.Mesh(
      new RoundedBoxGeometry(1.95, 0.32, 1.12, 3, 0.05),
      new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.28, metalness: 0.55 })
    );
    routerBody.position.y = -0.13; routerGroup.add(routerBody);
    const routerStrip = new THREE.Mesh(
      new RoundedBoxGeometry(1.75, 0.05, 0.08, 2, 0.01),
      new THREE.MeshStandardMaterial({ color: 0x38bdf8, emissive: 0x0ea5e9, emissiveIntensity: 0.9 })
    );
    routerStrip.position.set(0, -0.13, 0.55); routerGroup.add(routerStrip);
    const ledMats = [0, 1, 2, 3].map((li) => {
      const m = new THREE.MeshStandardMaterial({ color: 0x22c55e, emissive: 0x16a34a, emissiveIntensity: 1.0 });
      const led = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 10), m);
      led.position.set(-0.55 + li * 0.24, -0.02, 0.55);
      routerGroup.add(led);
      return m;
    });
    [[-0.78, -0.45, 0.14], [-0.28, -0.48, 0.05], [0.28, -0.48, -0.05], [0.78, -0.45, -0.14]].forEach(([ax, az, rz]) => {
      const ant = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.052, 1.25, 14), new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.7, roughness: 0.25 }));
      ant.position.set(ax, 0.52, az); ant.rotation.z = rz; ant.rotation.x = -0.14;
      routerGroup.add(ant);
    });
    routerGroup.position.set(0, -0.16, 0.1);
    routerGroup.scale.setScalar(0.92);
    scene.add(routerGroup);

    // 6B) 3D EARTH GLOBE + ORBITING SATELLITE RING + GPS PIN
    const globeGroup = new THREE.Group();
    const earthImgEl = document.getElementById('earthTexImg');
    const earthMat = new THREE.MeshStandardMaterial({ roughness: 0.48, metalness: 0.08 });
    if (earthImgEl && earthImgEl.getAttribute('src')) {
      const etex = new THREE.Texture(earthImgEl);
      etex.colorSpace = THREE.SRGBColorSpace;
      etex.needsUpdate = true;
      earthMat.map = etex;
    } else {
      earthMat.color.setHex(0x1d4ed8);
    }
    const globeMesh = new THREE.Mesh(new THREE.SphereGeometry(1.18, 42, 32), earthMat);
    globeGroup.add(globeMesh);
    const orbitRing = new THREE.Mesh(
      new THREE.TorusGeometry(1.65, 0.032, 12, 64),
      new THREE.MeshStandardMaterial({ color: 0x38bdf8, emissive: 0x0284c7, emissiveIntensity: 0.9 })
    );
    orbitRing.rotation.x = 1.15; orbitRing.rotation.y = 0.35;
    globeGroup.add(orbitRing);
    const gpsPin = new THREE.Group();
    const pinHead = new THREE.Mesh(new THREE.SphereGeometry(0.22, 20, 20), new THREE.MeshStandardMaterial({ color: 0xef4444, emissive: 0x991b1b, emissiveIntensity: 0.7, roughness: 0.2 }));
    const pinTip = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.42, 18), new THREE.MeshStandardMaterial({ color: 0xef4444, emissive: 0x991b1b, emissiveIntensity: 0.6 }));
    pinTip.rotation.x = Math.PI; pinTip.position.y = -0.26;
    gpsPin.add(pinHead); gpsPin.add(pinTip);
    gpsPin.position.set(0.32, 1.38, 0.72);
    globeGroup.add(gpsPin);
    globeGroup.position.set(0, 0.40, 0.1);
    scene.add(globeGroup);

    // 6C) 3D CHROMIUM PADLOCK + SAPPHIRE PRIVACY SHIELD
    const lockGroup = new THREE.Group();
    const lockPlinth = new THREE.Mesh(new RoundedBoxGeometry(2.45, 0.14, 1.55, 3, 0.04), oakMat);
    lockPlinth.position.y = -0.78; lockGroup.add(lockPlinth);
    const lockBody = new THREE.Mesh(
      new RoundedBoxGeometry(1.45, 1.18, 0.56, 4, 0.08),
      new THREE.MeshStandardMaterial({ color: 0x1e40af, metalness: 0.65, roughness: 0.22 })
    );
    lockBody.position.y = -0.10; lockGroup.add(lockBody);
    const lockBand = new THREE.Mesh(
      new RoundedBoxGeometry(1.50, 0.28, 0.58, 2, 0.03),
      new THREE.MeshStandardMaterial({ color: 0xe9b23a, metalness: 0.9, roughness: 0.2 })
    );
    lockBand.position.y = -0.35; lockGroup.add(lockBand);
    const lockShackle = new THREE.Mesh(
      new THREE.TorusGeometry(0.46, 0.11, 14, 32, Math.PI),
      alumMat
    );
    lockShackle.position.y = 0.48; lockGroup.add(lockShackle);
    const lockLed = new THREE.Mesh(
      new THREE.CircleGeometry(0.16, 20),
      new THREE.MeshStandardMaterial({ color: 0x22c55e, emissive: 0x16a34a, emissiveIntensity: 1.0 })
    );
    lockLed.position.set(0, 0.02, 0.29); lockGroup.add(lockLed);
    lockGroup.position.set(0, 0.44, 0.1);
    scene.add(lockGroup);

    // 7) REAL-WORLD 3D MECHANICAL KEYCAPS (WIN + R) + FLOATING RUN DIALOG
    const winRGroup = new THREE.Group();
    const keyTray = new THREE.Mesh(new RoundedBoxGeometry(3.25, 0.14, 1.45, 3, 0.04), oakMat);
    keyTray.position.y = -0.68; winRGroup.add(keyTray);
    const keyPad = new THREE.Mesh(new RoundedBoxGeometry(2.85, 0.04, 1.15, 2, 0.02), alumMat);
    keyPad.position.y = -0.59; winRGroup.add(keyPad);

    function makeKeycapTex(label, width, accent = false) {
      const cw = Math.round(width * 240), ch = 200;
      const c = document.createElement('canvas'); c.width = cw; c.height = ch;
      const g = c.getContext('2d');
      g.fillStyle = accent ? '#1d4ed8' : '#1e293b'; g.fillRect(0, 0, cw, ch);
      g.strokeStyle = 'rgba(255,255,255,0.22)'; g.lineWidth = 8; g.strokeRect(8, 8, cw - 16, ch - 16);
      g.fillStyle = '#ffffff'; g.font = 'bold 74px Segoe UI, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText(label, cw / 2, ch / 2 + 4);
      const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
      return tex;
    }

    function makeKeycapMesh(label, width, accent) {
      const g = new THREE.Group();
      const cap = new THREE.Mesh(new RoundedBoxGeometry(width, 0.34, 0.82, 3, 0.06), new THREE.MeshStandardMaterial({ color: accent ? 0x1e40af : 0x0f172a, roughness: 0.35, metalness: 0.2 }));
      const top = new THREE.Mesh(new THREE.PlaneGeometry(width * 0.82, 0.66), new THREE.MeshBasicMaterial({ map: makeKeycapTex(label, width, accent) }));
      top.rotation.x = -Math.PI / 2; top.position.y = 0.175;
      g.add(cap); g.add(top);
      return g;
    }
    const winKey = makeKeycapMesh('⊞ Win', 1.24, true);
    winKey.position.set(-0.68, -0.38, 0); winRGroup.add(winKey);
    const rKey = makeKeycapMesh('R', 0.86, false);
    rKey.position.set(0.58, -0.38, 0); winRGroup.add(rKey);

    const runCanvas = document.createElement('canvas'); runCanvas.width = 760; runCanvas.height = 380;
    const rctx = runCanvas.getContext('2d');
    const runTex = new THREE.CanvasTexture(runCanvas); runTex.colorSpace = THREE.SRGBColorSpace;
    const runCard = new THREE.Mesh(new RoundedBoxGeometry(3.45, 1.72, 0.08, 3, 0.03), new THREE.MeshStandardMaterial({ color: 0x0f172a, metalness: 0.6, roughness: 0.25 }));
    const runFace = new THREE.Mesh(new THREE.PlaneGeometry(3.32, 1.62), new THREE.MeshBasicMaterial({ map: runTex }));
    runFace.position.z = 0.044; runCard.add(runFace);
    runCard.position.set(0, 1.02, -0.15); winRGroup.add(runCard);
    winRGroup.position.y = 0.26;
    winRGroup.scale.setScalar(0.92);
    scene.add(winRGroup);

    function drawRunDialog(typedLen, okPressed, cmdStr = '\\\\OFFICE-PC', titleTxt = 'Run  —  Connect to PC-1', hintTxt = 'Type exact Windows path or URI command below:') {
      rctx.fillStyle = '#1f2937'; rctx.fillRect(0, 0, 760, 380);
      rctx.fillStyle = '#111827'; rctx.fillRect(0, 0, 760, 56);
      rctx.fillStyle = '#ffffff'; rctx.font = 'bold 26px Segoe UI, sans-serif';
      rctx.fillText(titleTxt, 28, 37);
      rctx.fillStyle = '#94a3b8'; rctx.font = '21px Segoe UI, sans-serif';
      rctx.fillText(hintTxt, 28, 102);
      rctx.fillStyle = '#ffffff'; rctx.font = 'bold 26px Segoe UI, sans-serif';
      rctx.fillText('Open:', 28, 178);
      rctx.fillStyle = '#0b1120'; rctx.beginPath(); rctx.roundRect(122, 138, 606, 62, 10); rctx.fill();
      rctx.strokeStyle = '#38bdf8'; rctx.lineWidth = 3; rctx.stroke();
      const shown = cmdStr.slice(0, Math.min(cmdStr.length, typedLen));
      const fontSz = cmdStr.length > 26 ? 22 : (cmdStr.length > 18 ? 27 : 33);
      rctx.fillStyle = '#38bdf8'; rctx.font = `bold ${fontSz}px Consolas, monospace`;
      rctx.fillText(shown + (typedLen < cmdStr.length ? '|' : ''), 140, 178);
      rctx.fillStyle = okPressed ? '#16a34a' : '#2563eb';
      rctx.beginPath(); rctx.roundRect(430, 265, 152, 56, 10); rctx.fill();
      rctx.fillStyle = '#ffffff'; rctx.font = 'bold 25px Segoe UI, sans-serif';
      rctx.textAlign = 'center';
      rctx.fillText(okPressed ? 'OPENED ✓' : 'OK', 506, 302);
      rctx.fillStyle = '#334155'; rctx.beginPath(); rctx.roundRect(596, 265, 132, 56, 10); rctx.fill();
      rctx.fillStyle = '#cbd5e1'; rctx.fillText('Cancel', 662, 302);
      rctx.textAlign = 'left';
      runTex.needsUpdate = true;
    }

    function drawExplorerScreen(addrPath, liveCopy, copyPct) {
      const bg = sctx.createLinearGradient(0, 0, 960, 600);
      bg.addColorStop(0, '#0f172a'); bg.addColorStop(1, '#1e293b');
      sctx.fillStyle = bg; sctx.fillRect(0, 0, 960, 600);
      sctx.fillStyle = '#f8fafc'; sctx.beginPath(); sctx.roundRect(40, 28, 880, 544, 16); sctx.fill();
      sctx.fillStyle = '#e2e8f0'; sctx.fillRect(40, 28, 880, 106);
      sctx.fillStyle = '#0f172a'; sctx.font = 'bold 24px Segoe UI, sans-serif';
      sctx.fillText('File Explorer', 68, 66);
      sctx.fillStyle = '#ffffff'; sctx.beginPath(); sctx.roundRect(68, 80, 824, 42, 8); sctx.fill();
      sctx.strokeStyle = '#3b82f6'; sctx.lineWidth = 2.5; sctx.stroke();
      sctx.fillStyle = '#1d4ed8'; sctx.font = 'bold 24px Consolas, monospace';
      sctx.fillText('📂  ' + addrPath, 86, 109);
      sctx.fillStyle = '#0f172a'; sctx.font = 'bold 26px Segoe UI, sans-serif';
      sctx.fillText(liveCopy ? 'Copying 42.6 GB from PC 1 over Wi-Fi...' : 'New Shared Folder Ready:', 72, 188);
      ['Project_Assets.zip (18.4 GB)', '4K_Raw_Footage.mov (16.2 GB)', 'Edit_Workspace (8.0 GB)'].forEach((fn, idx) => {
        sctx.fillStyle = '#f1f5f9'; sctx.beginPath(); sctx.roundRect(72, 214 + idx * 72, 816, 56, 10); sctx.fill();
        sctx.fillStyle = '#f59e0b'; sctx.fillRect(92, 228 + idx * 72, 34, 26);
        sctx.fillStyle = '#0f172a'; sctx.font = 'bold 22px Consolas, monospace';
        sctx.fillText(fn, 146, 250 + idx * 72);
      });
      if (liveCopy) {
        sctx.fillStyle = '#e2e8f0'; sctx.beginPath(); sctx.roundRect(72, 456, 816, 44, 10); sctx.fill();
        sctx.fillStyle = '#16a34a'; sctx.beginPath(); sctx.roundRect(72, 456, Math.max(40, 816 * copyPct), 44, 10); sctx.fill();
        sctx.fillStyle = '#0f172a'; sctx.font = 'bold 24px Segoe UI, sans-serif';
        sctx.fillText(`Speed: 112 MB/s · ${Math.round(copyPct * 100)}% Complete · Zero USB`, 96, 534);
      } else {
        sctx.fillStyle = '#1d4ed8'; sctx.font = 'bold 22px Consolas, monospace';
        sctx.fillText('PATH: ' + addrPath + '  (Accessible over LAN)', 72, 488);
      }
      screenTex.needsUpdate = true;
    }

    function drawTerminalScreen(tRel) {
      sctx.fillStyle = '#090d16'; sctx.fillRect(0, 0, 960, 600);
      sctx.fillStyle = '#1e293b'; sctx.fillRect(0, 0, 960, 56);
      sctx.fillStyle = '#e2e8f0'; sctx.font = 'bold 24px Segoe UI, sans-serif';
      sctx.fillText('Command Prompt  —  C:\\Windows\\System32\\cmd.exe', 28, 36);
      const showIp = tRel >= 0.25;
      const showShare = tRel >= 1.1;
      sctx.fillStyle = '#94a3b8'; sctx.font = 'bold 24px Consolas, monospace';
      sctx.fillText('C:\\Users\\Public> ipconfig | findstr IPv4', 36, 122);
      if (showIp) {
        sctx.fillStyle = '#22c55e'; sctx.font = 'bold 30px Consolas, monospace';
        sctx.fillText('IPv4 Address . . . . : 192.168.1.50  (Use your PC IP)', 36, 172);
      }
      if (showShare) {
        sctx.fillStyle = '#94a3b8'; sctx.font = 'bold 24px Consolas, monospace';
        sctx.fillText('C:\\Users\\Public> net share', 36, 258);
        sctx.fillStyle = '#38bdf8'; sctx.font = 'bold 26px Consolas, monospace';
        sctx.fillText('SharedFiles   C:\\Users\\Public\\SharedFiles', 36, 308);
        sctx.fillStyle = '#facc15'; sctx.font = 'bold 25px Consolas, monospace';
        sctx.fillText('AVOID 0x80070035:  OPEN BY IP  \\\\192.168.1.50\\SharedFiles', 36, 404);
        sctx.fillStyle = '#cbd5e1'; sctx.font = '21px Consolas, monospace';
        sctx.fillText('Fallback Discovery Fix: services.msc -> FD Resource Publication', 36, 448);
      }
      screenTex.needsUpdate = true;
    }

    function drawFirewallScreen(enabled) {
      sctx.fillStyle = '#0f172a'; sctx.fillRect(0, 0, 960, 600);
      sctx.fillStyle = '#f8fafc'; sctx.beginPath(); sctx.roundRect(64, 34, 832, 532, 16); sctx.fill();
      sctx.fillStyle = '#1e293b'; sctx.fillRect(64, 34, 832, 64);
      sctx.fillStyle = '#ffffff'; sctx.font = 'bold 24px Consolas, monospace';
      sctx.fillText('control /name Microsoft.WindowsFirewall', 94, 74);
      sctx.fillStyle = '#0f172a'; sctx.font = 'bold 28px Segoe UI, sans-serif';
      sctx.fillText('Allow an app or feature through Windows Defender Firewall', 94, 152);
      ['Remote Desktop', 'File and Printer Sharing', 'Network Discovery'].forEach((item, idx) => {
        const active = idx >= 1 && enabled;
        sctx.fillStyle = active ? '#dcfce7' : '#f1f5f9';
        sctx.beginPath(); sctx.roundRect(94, 198 + idx * 96, 772, 74, 12); sctx.fill();
        sctx.fillStyle = active ? '#16a34a' : '#cbd5e1';
        sctx.beginPath(); sctx.roundRect(118, 215 + idx * 96, 40, 40, 8); sctx.fill();
        if (active) { sctx.fillStyle = '#fff'; sctx.font = 'bold 28px Segoe UI'; sctx.fillText('✓', 127, 245 + idx * 96); }
        sctx.fillStyle = '#0f172a'; sctx.font = 'bold 26px Segoe UI, sans-serif';
        sctx.fillText(item, 178, 244 + idx * 96);
        sctx.fillStyle = active ? '#15803d' : '#64748b'; sctx.font = 'bold 22px Consolas, monospace';
        sctx.fillText(active ? 'PRIVATE ☑' : 'PRIVATE', 690, 244 + idx * 96);
      });
      screenTex.needsUpdate = true;
    }

    function drawServicesLfsvcScreen(tRel, disabled) {
      const bg = sctx.createLinearGradient(0, 0, 960, 600);
      bg.addColorStop(0, '#0f172a'); bg.addColorStop(1, '#1e293b');
      sctx.fillStyle = bg; sctx.fillRect(0, 0, 960, 600);
      sctx.fillStyle = '#f8fafc'; sctx.beginPath(); sctx.roundRect(76, 26, 808, 548, 16); sctx.fill();
      sctx.fillStyle = '#1e293b'; sctx.fillRect(76, 26, 808, 60);
      sctx.fillStyle = '#ffffff'; sctx.font = 'bold 23px Segoe UI, sans-serif';
      sctx.fillText('Geolocation Service Properties (Local Computer)', 106, 65);
      sctx.fillStyle = '#475569'; sctx.font = '20px Consolas, monospace';
      sctx.fillText('Service name:  lfsvc   |   Display name: Geolocation Service', 106, 134);
      sctx.fillText('Binary: C:\\WINDOWS\\system32\\svchost.exe -k netsvcsRedirectionGuard -p', 106, 174);
      // Startup type box
      sctx.fillStyle = '#e2e8f0'; sctx.beginPath(); sctx.roundRect(106, 214, 748, 92, 12); sctx.fill();
      sctx.fillStyle = '#0f172a'; sctx.font = 'bold 24px Segoe UI, sans-serif';
      sctx.fillText('Startup type:', 130, 268);
      sctx.fillStyle = disabled ? '#dc2626' : '#2563eb';
      sctx.beginPath(); sctx.roundRect(330, 232, 290, 56, 10); sctx.fill();
      sctx.fillStyle = '#ffffff'; sctx.font = 'bold 24px Segoe UI, sans-serif';
      sctx.fillText(disabled ? 'Disabled ✓' : 'Manual (Active)', 365, 268);
      // Service status row
      sctx.fillStyle = disabled ? '#fee2e2' : '#dcfce7';
      sctx.beginPath(); sctx.roundRect(106, 336, 748, 118, 12); sctx.fill();
      sctx.fillStyle = disabled ? '#991b1b' : '#166534'; sctx.font = 'bold 26px Segoe UI, sans-serif';
      sctx.fillText('Service status:  ' + (disabled ? 'Stopped (0x0)' : 'Running (Background)'), 130, 386);
      sctx.fillStyle = disabled ? '#94a3b8' : '#ef4444';
      sctx.beginPath(); sctx.roundRect(130, 402, 160, 40, 8); sctx.fill();
      sctx.fillStyle = '#ffffff'; sctx.font = 'bold 20px Segoe UI, sans-serif';
      sctx.fillText('Stop Service', 148, 429);
      sctx.fillStyle = '#0f172a'; sctx.font = 'bold 20px Consolas, monospace';
      sctx.fillText('CMD: sc stop lfsvc && sc config lfsvc start= disabled', 106, 514);
      screenTex.needsUpdate = true;
    }

    function drawLocationPrivacyPathsScreen(privacyOff) {
      sctx.fillStyle = '#090d16'; sctx.fillRect(0, 0, 960, 600);
      sctx.fillStyle = '#1e293b'; sctx.fillRect(0, 0, 960, 56);
      sctx.fillStyle = '#e2e8f0'; sctx.font = 'bold 24px Consolas, monospace';
      sctx.fillText('ms-settings:privacy-location   &   sc.exe lfsvc', 28, 36);
      sctx.fillStyle = '#94a3b8'; sctx.font = 'bold 22px Consolas, monospace';
      sctx.fillText('C:\\Windows\\System32> sc qc lfsvc', 36, 118);
      sctx.fillStyle = '#38bdf8'; sctx.font = 'bold 24px Consolas, monospace';
      sctx.fillText('SERVICE_NAME: lfsvc  (Geolocation Service)', 36, 162);
      sctx.fillStyle = '#94a3b8';
      sctx.fillText('C:\\Windows\\System32> sc config lfsvc start= disabled', 36, 236);
      sctx.fillStyle = privacyOff ? '#22c55e' : '#facc15'; sctx.font = 'bold 28px Consolas, monospace';
      sctx.fillText(privacyOff ? '[SC] ChangeServiceConfig SUCCESS (DISABLED)' : '[SC] Stopping background location tracking...', 36, 286);
      sctx.fillStyle = '#1e293b'; sctx.beginPath(); sctx.roundRect(36, 344, 888, 180, 14); sctx.fill();
      sctx.fillStyle = '#ffffff'; sctx.font = 'bold 24px Segoe UI, sans-serif';
      sctx.fillText('1. Open Services GUI:     Win + R → services.msc → Geolocation Service', 62, 398);
      sctx.fillText('2. Location Privacy URI:  Win + R → ms-settings:privacy-location', 62, 446);
      sctx.fillText('3. Instant CLI Disable:   sc stop lfsvc && sc config lfsvc start= disabled', 62, 494);
      screenTex.needsUpdate = true;
    }

    function drawSharePropertiesScreen(advClicked, shareChecked) {
      const bg = sctx.createLinearGradient(0, 0, 960, 600);
      bg.addColorStop(0, '#0f172a'); bg.addColorStop(1, '#1e3a8a');
      sctx.fillStyle = bg; sctx.fillRect(0, 0, 960, 600);
      // Properties modal
      sctx.fillStyle = '#f8fafc'; sctx.beginPath(); sctx.roundRect(140, 28, 680, 544, 18); sctx.fill();
      sctx.fillStyle = '#0f172a'; sctx.font = 'bold 28px Segoe UI, sans-serif';
      sctx.fillText('Shared Files Properties', 176, 76);
      // Tabs
      ['General', 'Sharing', 'Security', 'Customize'].forEach((tb, ti) => {
        sctx.fillStyle = ti === 1 ? '#2563eb' : '#e2e8f0';
        sctx.beginPath(); sctx.roundRect(176 + ti * 145, 98, 135, 42, 8); sctx.fill();
        sctx.fillStyle = ti === 1 ? '#ffffff' : '#334155';
        sctx.font = 'bold 20px Segoe UI, sans-serif';
        sctx.fillText(tb, 196 + ti * 145, 126);
      });
      // Main card + Advanced Sharing card
      sctx.fillStyle = '#e2e8f0'; sctx.beginPath(); sctx.roundRect(176, 162, 608, 165, 12); sctx.fill();
      sctx.fillStyle = '#0f172a'; sctx.font = 'bold 24px Segoe UI, sans-serif';
      sctx.fillText('📁  Shared Files', 204, 206);
      sctx.fillStyle = advClicked ? '#16a34a' : '#2563eb';
      sctx.beginPath(); sctx.roundRect(204, 240, 275, 54, 10); sctx.fill();
      sctx.fillStyle = '#ffffff'; sctx.font = 'bold 22px Segoe UI, sans-serif';
      sctx.fillText('Advanced Sharing...', 228, 275);
      // Share this folder box
      sctx.fillStyle = shareChecked ? '#dcfce7' : '#ffffff';
      sctx.beginPath(); sctx.roundRect(176, 352, 608, 160, 14); sctx.fill();
      sctx.strokeStyle = shareChecked ? '#16a34a' : '#94a3b8'; sctx.lineWidth = 4; sctx.stroke();
      sctx.fillStyle = shareChecked ? '#16a34a' : '#ffffff';
      sctx.beginPath(); sctx.roundRect(210, 405, 46, 46, 8); sctx.fill();
      sctx.strokeStyle = shareChecked ? '#16a34a' : '#475569'; sctx.stroke();
      if (shareChecked) {
        sctx.fillStyle = '#ffffff'; sctx.font = 'bold 34px Segoe UI, sans-serif';
        sctx.fillText('✓', 219, 441);
      }
      sctx.fillStyle = '#0f172a'; sctx.font = 'bold 30px Segoe UI, sans-serif';
      sctx.fillText('Share this folder', 278, 439);
      sctx.fillStyle = shareChecked ? '#15803d' : '#64748b'; sctx.font = 'bold 20px Consolas, monospace';
      sctx.fillText(shareChecked ? 'STATUS: SHARED ON LOCAL NETWORK' : 'Click Advanced Sharing -> Enable', 278, 478);
      screenTex.needsUpdate = true;
    }

    const shareFolderProp = makeWinFolderMesh(1.35);
    shareFolderProp.position.set(2.35, 1.05, 0.45);
    laptopGroup.add(shareFolderProp);
    shareFolderProp.visible = false;

    function drawLaptopScreen(tabs, frozen) {
      // Realistic Windows 11 desktop + Chrome UI
      const bg = sctx.createLinearGradient(0, 0, 960, 600);
      bg.addColorStop(0, frozen ? '#3b0a0e' : '#0f172a');
      bg.addColorStop(1, frozen ? '#1c0507' : '#1e293b');
      sctx.fillStyle = bg; sctx.fillRect(0, 0, 960, 600);

      // Chrome tab strip
      sctx.fillStyle = '#0f172a'; sctx.fillRect(0, 0, 960, 64);
      for (let i = 0; i < tabs; i++) {
        sctx.fillStyle = i === tabs - 1 ? '#334155' : '#1e293b';
        sctx.beginPath(); sctx.roundRect(18 + i * 148, 12, 138, 44, 10); sctx.fill();
        sctx.fillStyle = i === tabs - 1 ? '#ffffff' : '#94a3b8';
        sctx.font = 'bold 20px Segoe UI, sans-serif';
        sctx.fillText('Chrome Tab ' + (i + 1), 30 + i * 148, 41);
      }
      // Address bar
      sctx.fillStyle = '#1e293b'; sctx.fillRect(0, 64, 960, 48);
      sctx.fillStyle = '#0b1120'; sctx.beginPath(); sctx.roundRect(24, 72, 912, 32, 16); sctx.fill();
      sctx.fillStyle = '#94a3b8'; sctx.font = '18px Segoe UI, sans-serif';
      sctx.fillText('🔒  youtube.com/watch?v=4k-stream-hd', 46, 94);

      // Video + background memory cards
      sctx.fillStyle = frozen ? 'rgba(239,68,68,0.22)' : 'rgba(56,189,248,0.14)';
      sctx.beginPath(); sctx.roundRect(36, 134, 560, 340, 14); sctx.fill();
      sctx.fillStyle = 'rgba(255,255,255,0.08)';
      sctx.beginPath(); sctx.roundRect(618, 134, 306, 340, 14); sctx.fill();
      sctx.fillStyle = '#cbd5e1'; sctx.font = 'bold 22px Consolas, monospace';
      sctx.fillText('MEMORY: ' + (frozen ? '15.8 / 16.0 GB' : (4 + tabs * 1.9).toFixed(1) + ' / 16.0 GB'), 636, 178);

      // Windows 11 taskbar
      sctx.fillStyle = 'rgba(15,23,42,0.92)'; sctx.fillRect(0, 540, 960, 60);
      if (frozen) {
        sctx.fillStyle = 'rgba(127,29,29,0.92)';
        sctx.beginPath(); sctx.roundRect(210, 230, 540, 120, 18); sctx.fill();
        sctx.strokeStyle = '#ef4444'; sctx.lineWidth = 4; sctx.stroke();
        sctx.fillStyle = '#ffffff'; sctx.font = 'bold 34px Segoe UI, sans-serif';
        sctx.fillText('Page Unresponsive · Out of RAM', 248, 302);
      }
      screenTex.needsUpdate = true;
    }

    function updateCaptions(t) {
      let pg = null;
      for (const p of PAGES) {
        if (t >= p.start && t < p.end) { pg = p; break; }
      }
      if (!pg) { document.getElementById('captionInner').innerHTML = ''; return; }
      const html = pg.words.map((w, idx) => {
        if (t < w.start) return '';
        const isCurr = (t >= w.start && t <= w.end);
        const isBox = idx === pg.keyword_index;
        const cls = ['cap-word', isCurr ? 'is-current' : '', isBox ? 'is-boxed' : ''].filter(Boolean).join(' ');
        const handles = isBox ? '<span class="sel-handle sel-tl"></span><span class="sel-handle sel-br"></span>' : '';
        return `<span class="${cls}">${w.text}${handles}</span>`;
      }).join('');
      document.getElementById('captionInner').innerHTML = html;
    }

    function updateMascot(t, beat, tRel) {
      if (HAS_DUO) {
        const leftEl = document.getElementById('leftDuoImg');
        const rightEl = document.getElementById('rightDuoImg');
        const slideIn = easeOutCubic(Math.min(1, tRel / 0.2));
        const bob = Math.sin(t * 7) * 8;
        const spk = (beat.speaker || 'stewie').toLowerCase();
        if (spk === 'peter' || spk === 'left') {
          leftEl.style.transform = `translateX(${-1200 * (1 - slideIn)}px) translateY(${bob}px)`;
          rightEl.style.transform = 'translateX(1200px)';
        } else {
          rightEl.style.transform = `translateX(${1200 * (1 - slideIn)}px) translateY(${bob}px)`;
          leftEl.style.transform = 'translateX(-1200px)';
        }
        return;
      }
      const activeWord = (beat.words || []).find(w => t >= w.start && t <= w.end);
      const vIdx = activeWord ? (Math.floor(t * 14) % 4) : 0;
      const mouths = ['mouthRest', 'mouthOpen', 'mouthWide', 'mouthO'];
      mouths.forEach((id, i) => {
        document.getElementById(id).style.display = (i === vIdx) ? 'block' : 'none';
      });
      const blinkCycle = t % 3.1;
      const blinking = blinkCycle > 2.94;
      document.getElementById('eyesOpen').style.display = blinking ? 'none' : 'block';
      document.getElementById('eyesClosed').style.display = blinking ? 'block' : 'none';

      const pose = beat.pose || 'point_up';
      document.querySelectorAll('.pose-group').forEach(el => {
        el.style.display = (el.id === 'pose_' + pose) ? 'block' : 'none';
      });
      const driftX = beat.mascot_x || 0;
      const bob = Math.sin(t * 5.5) * 4;
      const pop = easeOutCubic(Math.min(1, tRel / 0.14));
      document.getElementById('mascotWrap').style.transform = `translateX(calc(-50% + ${driftX * pop}px)) translateY(${bob}px)`;
      document.getElementById('headGroup').setAttribute('transform', `translate(0, ${activeWord ? Math.sin(t * 16) * 2.2 : 0})`);
    }

    window.renderAt = function(t) {
      let beat = BEATS[0];
      for (const b of BEATS) {
        if (t >= b.start && t < b.end) { beat = b; break; }
      }
      if (t >= TOTAL_DURATION) beat = BEATS[BEATS.length - 1];
      const tRel = Math.max(0, t - beat.start);
      const bDur = Math.max(0.5, beat.end - beat.start);
      const midCut = tRel >= (bDur * 0.50);
      const sceneType = (midCut && beat.mid_visual) ? beat.mid_visual : beat.visual;
      const poseBeat = (midCut && beat.mid_pose) ? { ...beat, pose: beat.mid_pose } : beat;
      const activeBg = midCut ? (beat.mid_bg_uri || '') : (beat.bg_uri || '');

      if (HAS_BG) {
        const bgIdx = (Math.floor(t * RENDER_FPS) % TOTAL_BG_FRAMES) + 1;
        document.getElementById('gameplayBg').src = `${BG_BASE_URI}/frame_${String(bgIdx).padStart(5, '0')}.jpg`;
      } else {
        const bgEl = document.getElementById('gameplayBg');
        const scrimEl = document.getElementById('bgScrim');
        if (activeBg) {
          bgEl.style.display = 'block';
          scrimEl.style.display = 'block';
          if (bgEl.getAttribute('data-cur') !== activeBg) {
            bgEl.src = activeBg;
            bgEl.setAttribute('data-cur', activeBg);
          }
          const zoom = 1.02 + Math.min(0.08, tRel * 0.025);
          bgEl.style.transform = `scale(${zoom.toFixed(4)})`;
        } else {
          bgEl.style.display = 'none';
          scrimEl.style.display = 'none';
        }
      }

      updateCaptions(t);
      updateMascot(t, poseBeat, tRel);

      laptopGroup.visible = false;
      meterGroup.visible = true;
      shareFolderProp.visible = false;
      deskGroup.visible = false;
      ratioGroup.visible = false;
      fixGroup.visible = false;
      transferGroup.visible = false;
      routerGroup.visible = false;
      routerGroup.position.set(0, -0.16, 0.1);
      routerGroup.scale.setScalar(0.92);
      globeGroup.visible = false;
      lockGroup.visible = false;
      winRGroup.visible = false;
      document.getElementById('failTint').style.opacity = '0';
      let hudHtml = '';

      if (sceneType === 'LAPTOP_OVERLOAD') {
        laptopGroup.visible = true;
        const p = Math.min(1, tRel / 3.4);
        const tabs = 1 + Math.min(5, Math.floor(p * 6));
        const frozen = p > 0.72;
        drawLaptopScreen(tabs, frozen);
        const level = Math.min(1.0, 0.22 + 0.78 * p);
        meterFill.scale.y = Math.max(0.15, level * 1.95);
        meterFill.position.y = 0.08 + meterFill.scale.y * 0.5;
        if (level < 0.55) { meterMat.color.setHex(0x22c55e); meterMat.emissive.setHex(0x166534); }
        else if (level < 0.8) { meterMat.color.setHex(0xeab308); meterMat.emissive.setHex(0x854d0e); }
        else { meterMat.color.setHex(0xef4444); meterMat.emissive.setHex(0x991b1b); }
        laptopGroup.rotation.y = -0.25 + Math.sin(t * 0.7) * 0.14;
        if (frozen) document.getElementById('failTint').style.opacity = '0.85';
        hudHtml = `
          <svg class="leader-svg">
            <line x1="948" y1="215" x2="905" y2="122" stroke="#9CA3AF" stroke-width="2"/><circle cx="948" cy="215" r="5" fill="#fff"/>
            <line x1="300" y1="265" x2="240" y2="265" stroke="#9CA3AF" stroke-width="2"/><circle cx="300" cy="265" r="5" fill="#fff"/>
          </svg>
          <div class="hud-label ${frozen ? 'red' : 'gold'}" style="left:780px;top:72px;">RAM ${Math.round(level * 100)}%${frozen ? ' · FULL' : ''}</div>
          <div class="hud-label" style="left:65px;top:245px;">${tabs} CHROME TABS</div>
          <div class="hud-source">Simulated 16 GB Windows 11 memory pressure</div>`;
      } else if (sceneType === 'TRANSFER_PC_PAIR' || sceneType === 'LAN_TRANSFER_DONE') {
        transferGroup.visible = true;
        const pop = easeOutBack(Math.min(1, tRel / 0.35));
        transferGroup.scale.setScalar(0.75 + 0.25 * pop);
        transferGroup.rotation.y = Math.sin(t * 0.6) * 0.10;
        const speedMul = sceneType === 'LAN_TRANSFER_DONE' ? 1.15 : 0.65;
        flyingFolders.forEach((f, fi) => {
          const u = ((t * speedMul) + fi * 0.33) % 1.0;
          const pt = arcCurve.getPoint(u);
          f.position.copy(pt);
          f.rotation.y = Math.sin(u * Math.PI * 2) * 0.35;
        });
        const isDone = sceneType === 'LAN_TRANSFER_DONE';
        usbGroup.visible = !isDone;
        hudHtml = isDone ? `
          <div class="cta-card" style="top:40px;padding:24px 32px;text-align:center;">
            <div style="font-size:28px;font-weight:900;color:#fff;margin-bottom:10px;">⚡ ZERO USB · LOCAL NETWORK TRANSFER</div>
            <div style="font-size:22px;color:#38BDF8;font-weight:700;">Shared directly over Wi-Fi / LAN · Save & Follow</div>
          </div>
          <div class="hud-source">Built into Windows 10 & Windows 11 · No third-party apps</div>` : `
          <svg class="leader-svg">
            <line x1="255" y1="430" x2="205" y2="175" stroke="#9CA3AF" stroke-width="2"/><circle cx="255" cy="430" r="5" fill="#fff"/>
            <line x1="825" y1="430" x2="875" y2="175" stroke="#9CA3AF" stroke-width="2"/><circle cx="825" cy="430" r="5" fill="#fff"/>
          </svg>
          <div class="hud-label" style="left:85px;top:120px;">PC 1 · OFFICE-PC</div>
          <div class="hud-label gold" style="left:710px;top:120px;">PC 2 · SAME WI-FI</div>
          <div class="hud-label red" style="left:415px;top:415px;">NO USB DRIVE NEEDED</div>
          <div class="hud-source">Windows SMB Local Network File Sharing</div>`;
      } else if (sceneType === 'SHARE_PROPERTIES') {
        laptopGroup.visible = true;
        meterGroup.visible = false;
        shareFolderProp.visible = true;
        const adv = tRel >= 0.7;
        const chk = tRel >= 1.5;
        drawSharePropertiesScreen(adv, chk);
        laptopGroup.rotation.y = -0.18 + Math.sin(t * 0.55) * 0.10;
        shareFolderProp.rotation.y = t * 0.9;
        shareFolderProp.position.y = 0.95 + Math.sin(t * 2.2) * 0.08;
        hudHtml = `
          <svg class="leader-svg">
            <line x1="340" y1="220" x2="210" y2="130" stroke="#9CA3AF" stroke-width="2"/><circle cx="340" cy="220" r="5" fill="#fff"/>
            <line x1="925" y1="335" x2="885" y2="180" stroke="#E9B23A" stroke-width="2"/><circle cx="925" cy="335" r="5" fill="#E9B23A"/>
          </svg>
          <div class="hud-label gold" style="left:70px;top:78px;">PROPERTIES → SHARING</div>
          <div class="hud-label ${chk ? 'gold' : ''}" style="left:760px;top:125px;">${chk ? '✓ FOLDER SHARED' : 'ADVANCED SHARING'}</div>
          <div class="hud-source">Right-click folder → Properties → Sharing → Advanced Sharing</div>`;
      } else if (sceneType === 'NETWORK_DISCOVERY') {
        routerGroup.visible = true;
        routerGroup.rotation.y = Math.sin(t * 0.7) * 0.22;
        const blink = Math.floor(t * 6) % 2;
        ledMats.forEach((m, i) => m.emissiveIntensity = (i % 2 === blink) ? 1.4 : 0.35);
        const on1 = tRel >= 0.55, on2 = tRel >= 1.25;
        hudHtml = `
          <div class="cta-card" style="top:34px;padding:26px 32px;">
            <div style="font-size:22px;font-weight:800;color:#38BDF8;margin-bottom:16px;">🌐 BOTH PCs · ADVANCED SHARING SETTINGS</div>
            <div class="cta-row"><span style="font-size:24px;font-weight:800;color:#fff;">Network discovery</span><span style="padding:8px 20px;border-radius:10px;font-weight:800;font-size:20px;background:${on1 ? '#2563EB' : '#475569'};color:#fff;">${on1 ? 'ON' : 'OFF'}</span></div>
            <div class="cta-row" style="margin-bottom:0;"><span style="font-size:24px;font-weight:800;color:#fff;">File & printer sharing</span><span style="padding:8px 20px;border-radius:10px;font-weight:800;font-size:20px;background:${on2 ? '#2563EB' : '#475569'};color:#fff;">${on2 ? 'ON' : 'OFF'}</span></div>
          </div>
          <div class="hud-source">Settings → Network & internet → Private networks</div>`;
      } else if (sceneType === 'REAL_EXPLORER_PATH' || sceneType === 'UNC_EXPLORER_LIVE') {
        laptopGroup.visible = true;
        meterGroup.visible = false;
        shareFolderProp.visible = sceneType === 'REAL_EXPLORER_PATH';
        const isLive = sceneType === 'UNC_EXPLORER_LIVE';
        const addrPath = beat.pc_path || (isLive ? '\\\\DESKTOP-94K2P\\SharedFiles' : 'C:\\SharedFiles');
        drawExplorerScreen(addrPath, isLive, Math.min(1, 0.25 + tRel * 0.3));
        laptopGroup.rotation.y = (isLive ? 0.16 : -0.16) + Math.sin(t * 0.7) * 0.10;
        shareFolderProp.rotation.y = t * 1.1;
        hudHtml = `
          <div class="hud-label gold" style="left:46px;top:44px;">${addrPath}</div>
          <div class="hud-label ${isLive ? 'gold' : ''}" style="right:46px;top:44px;">${isLive ? '112 MB/s LAN TRANSFER' : 'STEP 1 · CREATE SHARE'}</div>
          <div class="hud-source">File Explorer Address Bar → ${addrPath}</div>`;
      } else if (sceneType === 'CMD_REAL_PATHS') {
        laptopGroup.visible = true;
        meterGroup.visible = false;
        drawTerminalScreen(tRel);
        laptopGroup.rotation.y = -0.14 + Math.sin(t * 0.65) * 0.12;
        hudHtml = `
          <div class="hud-label gold" style="left:46px;top:44px;">CMD: ipconfig &amp; net share</div>
          <div class="hud-label" style="right:46px;top:44px;">\\\\&lt;HOST-IPv4&gt;\\SharedFiles</div>
          <div class="hud-source">Win + R → cmd → ipconfig (Bypasses "network path not found")</div>`;
      } else if (sceneType === 'FIREWALL_REAL_PATH') {
        laptopGroup.visible = true;
        meterGroup.visible = false;
        const enabled = tRel >= 0.75;
        drawFirewallScreen(enabled);
        laptopGroup.rotation.y = 0.14 + Math.sin(t * 0.65) * 0.10;
        hudHtml = `
          <div class="hud-label gold" style="left:46px;top:44px;">FIREWALL &amp; SERVICES.MSC</div>
          <div class="hud-label ${enabled ? 'gold' : 'red'}" style="right:46px;top:44px;">${enabled ? '✓ PORT 445 / FD ON' : 'ALLOW FILE SHARING'}</div>
          <div class="hud-source">Win + R → control /name Microsoft.WindowsFirewall &amp; services.msc</div>`;
      } else if (sceneType === 'GPS_GLOBE_3D') {
        globeGroup.visible = true;
        globeMesh.rotation.y = t * 0.42;
        orbitRing.rotation.z = t * 0.65;
        gpsPin.position.y = 1.38 + Math.sin(t * 4.5) * 0.10;
        hudHtml = `
          <div class="hud-label red" style="left:55px;top:38px;">📍 LOCATION SERVICE ACTIVE</div>
          <div class="hud-label gold" style="right:55px;top:38px;">SVCHOST · LFSVC</div>
          <div class="hud-source">Background telemetry running on C:\\WINDOWS\\system32\\svchost.exe</div>`;
      } else if (sceneType === 'PRIVACY_LOCK_3D') {
        lockGroup.visible = true;
        lockGroup.rotation.y = Math.sin(t * 0.7) * 0.25;
        hudHtml = `
          <div class="hud-label gold" style="left:55px;top:38px;">🔒 TELEMETRY BLOCKED</div>
          <div class="hud-label" style="right:55px;top:38px;">STARTUP: DISABLED</div>
          <div class="hud-source">Geolocation Service (lfsvc) stopped cleanly with zero bloatware</div>`;
      } else if (sceneType === 'WEB_PHOTO_CARD') {
        const photoUrl = (midCut && beat.mid_fg_uri) ? beat.mid_fg_uri : (beat.fg_uri || beat.bg_uri || '');
        const pTitle = (midCut && beat.mid_card_title) ? beat.mid_card_title : (beat.card_title || 'WINDOWS SYSTEM DETAIL');
        const pSub = (midCut && beat.mid_card_sub) ? beat.mid_card_sub : (beat.card_sub || 'Built-in Windows 10 & Windows 11');
        hudHtml = `
          <div style="position:absolute;top:24px;left:80px;width:920px;border-radius:24px;overflow:hidden;background:#0f172a;border:2px solid rgba(56,189,248,0.45);box-shadow:0 28px 65px rgba(0,0,0,0.75);">
            <img src="${photoUrl}" style="width:920px;height:445px;object-fit:cover;display:block;transform:scale(${(1.0 + Math.min(0.06, tRel * 0.02)).toFixed(3)});"/>
            <div style="padding:18px 26px;background:linear-gradient(90deg,#0f172a,#1e293b);display:flex;justify-content:space-between;align-items:center;">
              <span style="font-size:24px;font-weight:900;color:#fff;">${pTitle}</span>
              <span style="font-family:Consolas,monospace;font-size:18px;font-weight:800;color:#38BDF8;background:rgba(56,189,248,0.14);padding:6px 14px;border-radius:10px;">${pSub}</span>
            </div>
          </div>
          <div class="hud-source">${pSub}</div>`;
      } else if (sceneType === 'HD_SERVICES_PANEL') {
        const hl = tRel >= 0.65;
        hudHtml = `
          <div style="position:absolute;top:24px;left:70px;width:940px;background:#f8fafc;border-radius:22px;overflow:hidden;box-shadow:0 28px 70px rgba(0,0,0,0.72);border:2px solid #cbd5e1;color:#0f172a;">
            <div style="background:#1e293b;padding:16px 26px;display:flex;justify-content:space-between;align-items:center;color:#fff;">
              <span style="font-size:22px;font-weight:800;">⚙️ Services (Local) — services.msc</span>
              <span style="font-family:Consolas,monospace;font-size:18px;color:#38BDF8;">FILTER: G...</span>
            </div>
            <div style="padding:20px 26px;font-size:21px;font-weight:700;">
              <div style="padding:12px 18px;border-radius:12px;color:#64748b;display:flex;justify-content:space-between;margin-bottom:10px;"><span>GameInput Service</span><span>Manual</span></div>
              <div style="padding:16px 20px;border-radius:14px;background:${hl ? '#dbeafe' : '#e2e8f0'};border:2.5px solid ${hl ? '#2563eb' : '#94a3b8'};display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
                <div><div style="font-size:25px;font-weight:900;color:#0f172a;">📍 Geolocation Service (lfsvc)</div><div style="font-size:17px;color:#334155;font-family:Consolas,monospace;">C:\\WINDOWS\\system32\\svchost.exe -k netsvcsRedirectionGuard</div></div>
                <span style="padding:6px 16px;border-radius:8px;background:#dcfce7;color:#15803d;font-weight:900;">Running</span>
              </div>
              <div style="padding:12px 18px;border-radius:12px;color:#64748b;display:flex;justify-content:space-between;"><span>GraphicsPerfSvc</span><span>Manual</span></div>
            </div>
          </div>
          <div class="hud-source">Double-click Geolocation Service inside services.msc</div>`;
      } else if (sceneType === 'HD_PROPS_TOGGLE') {
        const stopped = tRel >= 0.7;
        const disabled = tRel >= 1.4;
        hudHtml = `
          <div style="position:absolute;top:24px;left:80px;width:920px;background:#ffffff;border-radius:22px;overflow:hidden;box-shadow:0 28px 70px rgba(0,0,0,0.72);border:2px solid #cbd5e1;color:#0f172a;">
            <div style="background:#0f172a;padding:16px 26px;color:#fff;font-size:22px;font-weight:800;">Geolocation Service Properties (lfsvc)</div>
            <div style="padding:24px 28px;">
              <div style="display:flex;justify-content:space-between;align-items:center;padding:16px 22px;background:#f1f5f9;border-radius:14px;margin-bottom:16px;">
                <span style="font-size:24px;font-weight:800;">1. Service status:</span>
                <span style="padding:8px 22px;border-radius:10px;font-size:22px;font-weight:900;background:${stopped ? '#fee2e2' : '#dcfce7'};color:${stopped ? '#b91c1c' : '#15803d'};">${stopped ? '■ Stopped' : '● Running → Hit Stop'}</span>
              </div>
              <div style="display:flex;justify-content:space-between;align-items:center;padding:16px 22px;background:#f1f5f9;border-radius:14px;margin-bottom:16px;">
                <span style="font-size:24px;font-weight:800;">2. Startup type:</span>
                <span style="padding:8px 22px;border-radius:10px;font-size:22px;font-weight:900;background:${disabled ? '#dc2626' : '#2563eb'};color:#fff;">${disabled ? 'Disabled ✓' : 'Manual ▾'}</span>
              </div>
              <div style="display:flex;justify-content:flex-end;gap:14px;">
                <span style="padding:10px 26px;border-radius:10px;background:${disabled ? '#16a34a' : '#cbd5e1'};color:${disabled ? '#fff' : '#334155'};font-weight:900;font-size:21px;">${disabled ? 'Apply & OK ✓' : 'Apply'}</span>
              </div>
            </div>
          </div>
          <div class="hud-source">Stop → Startup type: Disabled → Apply → OK</div>`;
      } else if (sceneType === 'HD_CLI_CONSOLE') {
        const done = tRel >= 0.85;
        hudHtml = `
          <div style="position:absolute;top:24px;left:80px;width:920px;background:#090d16;border-radius:22px;overflow:hidden;box-shadow:0 28px 70px rgba(0,0,0,0.78);border:2px solid rgba(56,189,248,0.45);">
            <div style="background:#1e293b;padding:15px 26px;color:#e2e8f0;font-family:Consolas,monospace;font-size:20px;font-weight:800;">Administrator: Command Prompt (cmd.exe)</div>
            <div style="padding:26px 30px;font-family:Consolas,monospace;font-size:24px;line-height:42px;color:#cbd5e1;">
              <div><span style="color:#64748b;">C:\\Windows\\System32&gt;</span> <span style="color:#fff;font-weight:800;">sc stop lfsvc</span></div>
              <div style="color:#f87171;margin-bottom:16px;">STATE: STOPPED</div>
              <div><span style="color:#64748b;">C:\\Windows\\System32&gt;</span> <span style="color:#38bdf8;font-weight:800;">sc config lfsvc start= disabled</span></div>
              <div style="color:${done ? '#4ADE80' : '#facc15'};font-weight:800;">${done ? '[SC] ChangeServiceConfig SUCCESS' : '[SC] Updating service startup config...'}</div>
            </div>
          </div>
          <div class="hud-source">Or GUI URI: Win + R → ms-settings:privacy-location</div>`;
      } else if (sceneType === 'SERVICES_LFSVC') {
        laptopGroup.visible = true;
        meterGroup.visible = false;
        const disabled = tRel >= 0.85;
        drawServicesLfsvcScreen(tRel, disabled);
        laptopGroup.rotation.y = -0.16 + Math.sin(t * 0.6) * 0.12;
        hudHtml = `
          <div class="hud-label gold" style="left:46px;top:44px;">SERVICES.MSC → LFSVC</div>
          <div class="hud-label ${disabled ? 'red' : 'gold'}" style="right:46px;top:44px;">${disabled ? 'STARTUP: DISABLED' : 'GEOLOCATION RUNNING'}</div>
          <div class="hud-source">Win + R → services.msc → Geolocation Service (lfsvc)</div>`;
      } else if (sceneType === 'LOCATION_PRIVACY_PATHS') {
        laptopGroup.visible = true;
        meterGroup.visible = false;
        const done = tRel >= 0.9;
        drawLocationPrivacyPathsScreen(done);
        laptopGroup.rotation.y = 0.16 + Math.sin(t * 0.6) * 0.10;
        hudHtml = `
          <div class="hud-label gold" style="left:46px;top:44px;">REAL PATHS: LFSVC</div>
          <div class="hud-label ${done ? 'gold' : ''}" style="right:46px;top:44px;">${done ? '✓ SC CONFIG DISABLED' : 'ADMIN CMD / RUN'}</div>
          <div class="hud-source">ms-settings:privacy-location &amp; C:\\Windows\\System32\\svchost.exe</div>`;
      } else if (sceneType === 'LFSVC_CHEATSHEET') {
        routerGroup.visible = true;
        routerGroup.position.y = -0.34;
        routerGroup.scale.setScalar(0.68);
        routerGroup.rotation.y = t * 0.55;
        hudHtml = `
          <div class="cta-card" style="top:22px;padding:24px 30px;">
            <div style="font-size:21px;font-weight:800;color:#38BDF8;margin-bottom:14px;">🛠️ REAL GEOLOCATION SERVICE COMMANDS</div>
            <div class="cta-row" style="padding:11px 18px;margin-bottom:10px;"><span style="font-family:Consolas,monospace;font-size:20px;font-weight:800;color:#fff;">Win + R → services.msc</span><span style="color:#4ADE80;font-weight:800;font-size:17px;">OPEN SERVICES</span></div>
            <div class="cta-row" style="padding:11px 18px;margin-bottom:10px;"><span style="font-family:Consolas,monospace;font-size:19px;font-weight:800;color:#fff;">Geolocation Service (lfsvc)</span><span style="color:#EF4444;font-weight:800;font-size:17px;">STOP + DISABLE</span></div>
            <div class="cta-row" style="padding:11px 18px;margin-bottom:10px;"><span style="font-family:Consolas,monospace;font-size:18px;font-weight:800;color:#fff;">sc config lfsvc start= disabled</span><span style="color:#E9B23A;font-weight:800;font-size:17px;">CLI ONE-LINER</span></div>
            <div class="cta-row" style="padding:11px 18px;margin-bottom:0;"><span style="font-family:Consolas,monospace;font-size:19px;font-weight:800;color:#fff;">ms-settings:privacy-location</span><span style="color:#38BDF8;font-weight:800;font-size:17px;">PRIVACY URI</span></div>
          </div>
          <div class="hud-source">Built-in Windows path: C:\\WINDOWS\\system32\\svchost.exe (lfsvc)</div>`;
      } else if (sceneType === 'PATHS_CHEATSHEET') {
        fixGroup.visible = false;
        routerGroup.visible = true;
        routerGroup.position.y = -0.34;
        routerGroup.scale.setScalar(0.68);
        routerGroup.rotation.y = t * 0.55;
        hudHtml = `
          <div class="cta-card" style="top:22px;padding:24px 30px;">
            <div style="font-size:21px;font-weight:800;color:#38BDF8;margin-bottom:14px;">📂 OFFICIAL MICROSOFT WINDOWS PATHS</div>
            <div class="cta-row" style="padding:11px 18px;margin-bottom:10px;"><span style="font-family:Consolas,monospace;font-size:20px;font-weight:800;color:#fff;">C:\\Users\\Public\\SharedFiles</span><span style="color:#4ADE80;font-weight:800;font-size:17px;">HOST SHARE</span></div>
            <div class="cta-row" style="padding:11px 18px;margin-bottom:10px;"><span style="font-family:Consolas,monospace;font-size:16px;font-weight:800;color:#fff;">control.exe /name Microsoft.NetworkAndSharingCenter /page Advanced</span><span style="color:#38BDF8;font-weight:800;font-size:17px;">SHARING ON</span></div>
            <div class="cta-row" style="padding:11px 18px;margin-bottom:10px;"><span style="font-family:Consolas,monospace;font-size:20px;font-weight:800;color:#fff;">cmd → ipconfig &amp; net share</span><span style="color:#E9B23A;font-weight:800;font-size:17px;">REAL HOST IP</span></div>
            <div class="cta-row" style="padding:11px 18px;margin-bottom:0;"><span style="font-family:Consolas,monospace;font-size:20px;font-weight:800;color:#fff;">\\\\&lt;Host-IPv4&gt;\\SharedFiles</span><span style="color:#4ADE80;font-weight:800;font-size:17px;">NO 0x80070035</span></div>
          </div>
          <div class="hud-source">Official Windows 10/11 paths (microsoft.com)</div>`;
      } else if (sceneType === 'WIN_R_UNC' || sceneType === 'WIN_R_SETTINGS_URI') {
        winRGroup.visible = true;
        const cmdStr = beat.run_cmd || (sceneType === 'WIN_R_SETTINGS_URI' ? 'control.exe /name Microsoft.NetworkAndSharingCenter /page Advanced' : '\\\\192.168.1.50\\SharedFiles');
        const pressWin = Math.sin(Math.min(1, tRel / 0.45) * Math.PI) * 0.14;
        const pressR = Math.sin(Math.min(1, Math.max(0, tRel - 0.10) / 0.45) * Math.PI) * 0.14;
        winKey.position.y = -0.38 - pressWin;
        rKey.position.y = -0.38 - pressR;
        const typedLen = Math.floor(Math.max(0, tRel - 0.25) * Math.max(10, cmdStr.length / 1.2));
        const okPressed = tRel >= 1.65;
        const runTitle = sceneType === 'WIN_R_SETTINGS_URI' ? 'Run  —  Open Advanced Sharing' : 'Run  —  Open Network Share';
        drawRunDialog(typedLen, okPressed, cmdStr, runTitle);
        winRGroup.rotation.y = Math.sin(t * 0.55) * 0.10;
        hudHtml = `
          <div class="hud-label gold" style="left:85px;top:92px;">WIN + R SHORTCUT</div>
          <div class="hud-label ${okPressed ? 'gold' : ''}" style="left:675px;top:92px;">${okPressed ? '✓ LAUNCHED' : 'RUN REAL PATH'}</div>
          <div class="hud-source">Win + R → ${cmdStr} → Enter</div>`;
      } else if (sceneType === 'DESK_ANALOGY' || sceneType === 'DRAWER_SPILL') {
        deskGroup.visible = true;
        const pop = easeOutBack(Math.min(1, tRel / 0.35));
        deskGroup.scale.setScalar((0.6 + 0.4 * pop) * 0.94);
        deskGroup.rotation.y = -0.32 + Math.sin(t * 0.55) * 0.12;
        appTiles.forEach((tile, idx) => {
          const ap = easeOutBack(Math.min(1, Math.max(0, (tRel - idx * 0.18) / 0.25)));
          tile.scale.setScalar(Math.max(0.001, ap));
        });
        const drawerOpen = (sceneType === 'DRAWER_SPILL') ? easeOutCubic(Math.min(1, tRel / 0.55)) : 0;
        drawerGroup.position.z = 0.15 + drawerOpen * 1.15;
        hudHtml = `
          <svg class="leader-svg">
            <line x1="405" y1="290" x2="280" y2="160" stroke="#9CA3AF" stroke-width="2"/><circle cx="405" cy="290" r="5" fill="#fff"/>
            ${drawerOpen > 0.2 ? '<line x1="560" y1="490" x2="700" y2="545" stroke="#E9B23A" stroke-width="2"/><circle cx="560" cy="490" r="5" fill="#E9B23A"/>' : ''}
          </svg>
          <div class="hud-label gold" style="left:155px;top:110px;">RAM = WORK DESK</div>
          ${drawerOpen > 0.2 ? '<div class="hud-label red" style="left:695px;top:525px;">SSD / DISK = DRAWER</div>' : ''}
          <div class="hud-source">1 desk card = 1 active workspace app in RAM</div>`;
      } else if (sceneType === 'SPEED_RATIO') {
        ratioGroup.visible = true;
        const pop = easeOutBack(Math.min(1, tRel / 0.4));
        ramPillar.scale.y = Math.max(0.05, pop);
        ratioGroup.rotation.y = Math.sin(t * 0.8) * 0.18;
        hudHtml = `
          <div class="hero-ratio">×450</div>
          <div class="ratio-sub">51,200 MB/s RAM  vs  110 MB/s PAGEFILE</div>
          <div class="hud-label gold" style="left:285px;top:690px;">DDR5 RAM</div>
          <div class="hud-label" style="left:650px;top:690px;">DISK DRAWER</div>
          <div class="hud-source">Illustration: typical DDR5 dual-channel vs SATA random read</div>`;
      } else if (sceneType === 'FIX_UI') {
        fixGroup.visible = true;
        fixGroup.rotation.y = Math.sin(t * 0.9) * 0.22;
        const off1 = tRel >= 0.4, off2 = tRel >= 1.1;
        hudHtml = `
          <div class="cta-card">
            <div style="font-size:24px;font-weight:800;color:#38BDF8;margin-bottom:20px;">⚡ STARTUP MEMORY HOGS</div>
            <div class="cta-row"><span style="font-size:26px;font-weight:800;color:#fff;">Background Updaters</span><span style="padding:8px 18px;border-radius:10px;font-weight:800;font-size:20px;background:${off1 ? '#16A34A' : '#EF4444'};color:#fff;">${off1 ? 'OFF · SAVED 1.8 GB' : 'RUNNING'}</span></div>
            <div class="cta-row"><span style="font-size:26px;font-weight:800;color:#fff;">Auto-Launch Chat Apps</span><span style="padding:8px 18px;border-radius:10px;font-weight:800;font-size:20px;background:${off2 ? '#16A34A' : '#EF4444'};color:#fff;">${off2 ? 'OFF · SAVED 1.4 GB' : 'RUNNING'}</span></div>
          </div>
          <div class="hud-source">Task Manager → Startup apps</div>`;
      } else {
        fixGroup.visible = true;
        fixGroup.rotation.y = t * 0.35;
        const tapped = tRel >= 0.9;
        hudHtml = `
          <div class="cta-card" style="text-align:center;">
            <div style="font-size:32px;font-weight:900;color:#fff;margin-bottom:14px;">Know someone with 40 Chrome tabs?</div>
            <div style="font-size:24px;color:#9CA3AF;margin-bottom:24px;">Send this before their laptop catches fire.</div>
            <div class="cta-btn" style="transform:scale(${tapped ? 0.94 : 1});background:${tapped ? '#22C55E' : '#3D77D1'};">${tapped ? '✓ SENT TO FRIEND' : '➤ SHARE REEL'}</div>
          </div>`;
      }

      if (window.__lastHudHtml !== hudHtml) {
        document.getElementById('hudLayer').innerHTML = hudHtml;
        window.__lastHudHtml = hudHtml;
      }
      renderer.render(scene, camera);
    };
  </script>
</body>
</html>"""

    cap_box_style = (
        "background: rgba(10,12,20,0.86); padding: 14px 28px; "
        "border-radius: 22px; border: 1px solid rgba(255,255,255,0.18); box-shadow: 0 12px 32px rgba(0,0,0,0.45);"
        if has_any_bg else ""
    )
    init_bg = f"{bg_uri}/frame_00001.jpg" if has_gameplay else next((b["bg_uri"] for b in beats if b.get("bg_uri")), "")
    bg_filter = "none" if (has_web_bg and not has_gameplay) else "brightness(0.72) contrast(1.06)"
    bg_scrim = (
        "linear-gradient(180deg, rgba(8,10,16,0.40) 0%, rgba(8,10,16,0.22) 55%, rgba(8,10,16,0.48) 100%)"
        if (has_web_bg and not has_gameplay)
        else "linear-gradient(180deg, rgba(8,10,16,0.52) 0%, rgba(8,10,16,0.34) 48%, rgba(8,10,16,0.18) 100%)"
    )
    html_str = (
        template
        .replace("__TITLE__", title)
        .replace("__THREE_URI__", THREE_URI)
        .replace("__ROOM_ENV_URI__", ROOM_ENV_URI)
        .replace("__ROUNDED_BOX_URI__", ROUNDED_BOX_URI)
        .replace("__FONT_URI__", FONT_URI)
        .replace("__BG_DISPLAY__", "block" if has_any_bg else "none")
        .replace("__BG_FILTER__", bg_filter)
        .replace("__BG_SCRIM_GRAD__", bg_scrim)
        .replace("__HUD_SRC_POS__", "top: 660px;" if has_duo else ("top: 785px;" if has_web_bg else "bottom: 26px;"))
        .replace("__HUD_SRC_COLOR__", "#94A3B8" if has_any_bg else "#737373")
        .replace("__CAP_BOX_STYLE__", cap_box_style)
        .replace("__SPOKEN_COLOR__", "#CBD5E1" if has_any_bg else "#6E6E6E")
        .replace("__SVG_MASCOT_DISPLAY__", "none" if has_duo else "block")
        .replace("__DUO_DISPLAY__", "block" if has_duo else "none")
        .replace("__INIT_BG_URI__", init_bg)
        .replace("__EARTH_URI__", next((b["earth_uri"] for b in beats if b.get("earth_uri")), ""))
        .replace("__LEFT_CHAR_URI__", left_char_uri)
        .replace("__RIGHT_CHAR_URI__", right_char_uri)
        .replace("__BEATS_JSON__", json.dumps(beats))
        .replace("__PAGES_JSON__", json.dumps(pages))
        .replace("__TOTAL_DURATION__", str(total_dur))
        .replace("__HAS_BG_BOOL__", "true" if has_gameplay else "false")
        .replace("__HAS_DUO_BOOL__", "true" if has_duo else "false")
        .replace("__BG_BASE_URI__", bg_uri)
        .replace("__TOTAL_BG_FRAMES__", str(total_bg_frames))
        .replace("__RENDER_FPS__", str(fps))
    )
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html_str, encoding="utf-8")
    return out_html


async def _cdp_worker(browser, indices, uri: str, frames_dir: Path, fps: int):
    ctx = await browser.new_context(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    page = await ctx.new_page()
    cdp = await ctx.new_cdp_session(page)
    await page.goto(uri, wait_until="load")
    await page.wait_for_function("() => typeof window.renderAt === 'function'", timeout=60000)
    for idx in indices:
        await page.evaluate(f"window.renderAt({idx / float(fps):.4f})")
        shot = await cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 95, "optimizeForSpeed": True})
        (frames_dir / f"frame_{idx:05d}.jpg").write_bytes(base64.b64decode(shot["data"]))
    await ctx.close()


async def render_frames(html_path: Path, frames_dir: Path, total_frames: int, fps: int):
    shutil.rmtree(frames_dir, ignore_errors=True)
    frames_dir.mkdir(parents=True, exist_ok=True)
    uri = html_path.resolve().as_uri()
    all_idx = list(range(total_frames))
    chunk = (total_frames + NUM_WORKERS - 1) // NUM_WORKERS
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--allow-file-access-from-files",
                "--disable-background-timer-throttling",
                "--no-sandbox",
                "--use-gl=angle",
                "--use-angle=d3d11",
                "--enable-webgl",
                "--ignore-gpu-blocklist",
                "--disable-dev-shm-usage",
                "--disable-gpu-vsync",
            ],
        )
        try:
            await asyncio.gather(*[
                _cdp_worker(browser, all_idx[w * chunk:(w + 1) * chunk], uri, frames_dir, fps)
                for w in range(NUM_WORKERS) if all_idx[w * chunk:(w + 1) * chunk]
            ])
        finally:
            await browser.close()


def encode_mp4(frames_dir: Path, wav_path: Path, out_mp4: Path, fps: int):
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    encoders = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    vcodec = (
        ["-c:v", "h264_amf", "-quality", "quality", "-rc", "cqp", "-qp_i", "14", "-qp_p", "14", "-pix_fmt", "yuv420p"]
        if "h264_amf" in encoders
        else ["-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p"]
    )
    subprocess.run([
        "ffmpeg", "-y", "-r", str(fps),
        "-i", str(frames_dir / "frame_%05d.jpg"),
        "-i", str(wav_path),
        *vcodec,
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", str(out_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    parser = argparse.ArgumentParser(description="Mascot 3D Tech Explainer Factory")
    parser.add_argument("--job", required=True, help="Path to mascot job JSON")
    parser.add_argument("--html-only", action="store_true", help="Build preview HTML only")
    args = parser.parse_args()

    job = json.loads(Path(args.job).read_text(encoding="utf-8"))
    slug = job["slug"]
    fps = int(job.get("fps", FPS))
    voice_id = VOICE_IDS.get(job.get("voice", "narrator"), job.get("voice_id", VOICE_IDS["narrator"]))
    out_dir = Path(job.get("output_dir", str(ROOT / "final_output")))
    audio_dir = ROOT / "audio" / "mascot"
    html_path = ROOT / "video-engine" / f"mascot_{slug}.html"

    chars = job.get("characters", {})
    left_char_uri = Path(chars["left"]).resolve().as_uri() if chars.get("left") else ""
    right_char_uri = Path(chars["right"]).resolve().as_uri() if chars.get("right") else ""
    gameplay_src = job.get("gameplay", "")
    start_sec = float(job.get("gameplay_start_sec", 20.0))

    if args.html_only:
        total_dur, beats_out, pages = mock_timeline(job["beats"], hold_tail=float(job.get("hold_tail", 2.0)))
    else:
        api_key = resolve_api_key(job)
        vo_wav, total_dur, beats_out, pages, sfx_events = synthesize_vo_and_timeline(
            slug,
            job["beats"],
            voice_id,
            api_key,
            audio_dir,
            hold_tail=float(job.get("hold_tail", 2.0)),
            trim_thresh_db=float(job.get("trim_thresh_db", -40.0)),
            trim_pad_ms=int(job.get("trim_pad_ms", 55)),
            default_pause_ms=int(job.get("default_pause_ms", 90)),
            cut_dead_air=bool(job.get("cut_dead_air", False)),
            voice_tempo=float(job.get("voice_tempo", 1.0)),
        )
        master_wav = audio_dir / f"master_{slug}.wav"
        master_audio(vo_wav, sfx_events, total_dur, master_wav)

    if any(b.get("web_query") or b.get("mid_web_query") or b.get("fg_query") or b.get("mid_fg_query") or b.get("visual") == "GPS_GLOBE_3D" for b in beats_out):
        earth_res = web_media.fetch_web_image("earth satellite orbit")
        earth_uri = Path(earth_res["path"]).resolve().as_uri() if (earth_res and Path(earth_res["path"]).exists()) else ""
        def _resolve_bg(b):
            if earth_uri:
                b["earth_uri"] = earth_uri
            for qk, uk, prep in (
                ("web_query", "bg_uri", _prep_studio_bg),
                ("mid_web_query", "mid_bg_uri", _prep_studio_bg),
                ("fg_query", "fg_uri", _prep_hd_photo_card),
                ("mid_fg_query", "mid_fg_uri", _prep_hd_photo_card),
            ):
                q = b.get(qk)
                if q and not b.get(uk):
                    res = web_media.fetch_web_image(str(q))
                    if res and Path(res["path"]).exists():
                        b[uk] = prep(Path(res["path"]))
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(_resolve_bg, beats_out))

    bg_uri, total_bg_frames, bg_dir = "", 1, None
    if gameplay_src:
        bg_dir = ROOT / "video-engine" / "assets" / f"bg_frames_mascot_{slug}"
        shutil.rmtree(bg_dir, ignore_errors=True)
        bg_dir.mkdir(parents=True, exist_ok=True)
        bg_dur = 1.0 if args.html_only else (total_dur + 0.5)
        subprocess.run([
            "ffmpeg", "-y", "-ss", f"{start_sec:.2f}", "-t", f"{bg_dur:.2f}",
            "-i", gameplay_src, "-r", str(fps), "-q:v", "3", str(bg_dir / "frame_%05d.jpg"),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        total_bg_frames = len(list(bg_dir.glob("frame_*.jpg"))) or 1
        bg_uri = bg_dir.resolve().as_uri()

    build_html(
        job.get("title", slug), total_dur, beats_out, pages, html_path,
        bg_uri=bg_uri, total_bg_frames=total_bg_frames, fps=fps,
        left_char_uri=left_char_uri, right_char_uri=right_char_uri,
    )

    if args.html_only:
        print(f"DONE: HTML preview built at {html_path}")
        return

    total_frames = int(round(total_dur * fps))
    frames_dir = ROOT / f"frames_tmp_mascot_{slug}"
    asyncio.run(render_frames(html_path, frames_dir, total_frames, fps))
    out_mp4 = out_dir / f"{slug}_{fps}fps.mp4"
    encode_mp4(frames_dir, master_wav, out_mp4, fps)
    shutil.rmtree(frames_dir, ignore_errors=True)
    if bg_dir:
        shutil.rmtree(bg_dir, ignore_errors=True)
    print(f"OK: {out_mp4} ({total_dur:.2f}s, {total_frames}f @ {fps}fps)")


if __name__ == "__main__":
    main()
