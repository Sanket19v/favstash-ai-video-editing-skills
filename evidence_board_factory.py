"""
evidence_board_factory.py — Netflix/Fern-style Evidence Board Mini-Documentary (1920x1080 @ 30 FPS)

Implements the documentary-evidence-board architecture:
  - Single continuous 3840x2160 dark-teal case-file board (#1f3634) with faded topographic map
  - Virtual 2D camera flying between fixed pinned exhibits (push-in, whip-pan + blur, glide, wide NETWORK_REVEAL)
  - Asset kit: YEAR_CARD (odometer roll + warm flash), CONNECT (pins + dashed red route),
    VINTAGE_2D_INSERT (iris wipe + sepia film + silhouettes + scratches), REVEAL_PHOTO + DATA_OVERLAY,
    DOC_FOCUS (typewriter memo + wobble circle + underline + rubber STAMP slam + shake),
    THESIS (strikethrough + red full stop), TITLE_GLITCH (RGB split)
  - Drifting warm desk lamp pool, moving shadow band, vignette, fine film grain, subtle flicker
  - Fish Audio narrator VO + synthesized documentary sub-drone bed + subtle SFX mastered at -14 LUFS

Usage:
  py -3.14 evidence_board_factory.py --job jobs/evidence_morris_worm.json
"""

import argparse
import asyncio
import base64
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
import re
import shutil
import struct
import subprocess
import wave
from pathlib import Path

from playwright.async_api import async_playwright
from pydub import AudioSegment
import requests

ROOT = Path(__file__).resolve().parent
SFX_CACHE = ROOT / "cache" / "sfx"
FPS = 30
NUM_WORKERS = 8
NARRATOR_VOICE = "08311ef33d5243ef9d8cdd87234e5982"


def resolve_api_key(job: dict) -> str:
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


def ensure_sfx_and_drone(sfx_ids: list[str], dur: float) -> tuple[dict[str, Path], Path]:
    """Ensure FavStash SFX WAVs and a tense low-frequency documentary pulse bed exist in cache/sfx."""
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

    drone_path = SFX_CACHE / f"doc_drone_{int(math.ceil(dur))}s.wav"
    if not drone_path.exists():
        sr = 48000
        n = int(math.ceil(dur) * sr)
        frames = bytearray()
        for i in range(n):
            t = i / sr
            pulse = 0.55 + 0.45 * math.sin(2 * math.pi * 0.5 * t)
            sub = math.sin(2 * math.pi * 55.0 * t) * 0.42 + math.sin(2 * math.pi * 82.41 * t) * 0.18
            tick = math.exp(-((t % 1.0) * 35.0)) * math.sin(2 * math.pi * 920.0 * t) * 0.09
            val = max(-0.95, min(0.95, (sub * pulse + tick) * 0.38))
            s16 = int(val * 32767)
            frames += struct.pack("<hh", s16, s16)
        with wave.open(str(drone_path), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(frames)

    return {sid: SFX_CACHE / f"{sid}.wav" for sid in set(sfx_ids)}, drone_path


def trim_silence(seg: AudioSegment, thresh_db: float = -42.0, pad_ms: int = 75) -> AudioSegment:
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


def synthesize_vo(slug: str, beats: list, api_key: str, audio_dir: Path, tail_sec: float = 2.6):
    """Synthesize calm documentary narration and build word-aligned beat schedule."""
    turn_dir = audio_dir / slug
    turn_dir.mkdir(parents=True, exist_ok=True)
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json", "model": "s2.1-pro-free"}

    def _fetch(item):
        idx, b = item
        if not b.get("vo"):
            return
        mp3 = turn_dir / f"beat_{idx:02d}.mp3"
        if not mp3.exists() or mp3.stat().st_size < 1000:
            r = requests.post(
                "https://api.fish.audio/v1/tts",
                headers=headers,
                json={"text": b["vo"], "reference_id": NARRATOR_VOICE, "format": "mp3", "model": "s2.1-pro-free"},
                timeout=60,
            )
            r.raise_for_status()
            mp3.write_bytes(r.content)

    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(_fetch, enumerate(beats)))

    master = AudioSegment.empty()
    beats_out, sfx_events = [], []
    cur = 0.0

    for idx, b in enumerate(beats):
        if b.get("vo"):
            mp3 = turn_dir / f"beat_{idx:02d}.mp3"
            seg = trim_silence(AudioSegment.from_mp3(mp3).set_frame_rate(48000).set_channels(2))
            pause_ms = int(b.get("pause_ms", 260))
            pause = AudioSegment.silent(duration=pause_ms, frame_rate=48000).set_channels(2)
            dur = (len(seg) + len(pause)) / 1000.0
            master += seg + pause
        else:
            dur = float(b.get("duration", 2.5))
            master += AudioSegment.silent(duration=int(dur * 1000), frame_rate=48000).set_channels(2)

        t0, t1 = round(cur, 3), round(cur + dur, 3)
        b_copy = dict(b)
        b_copy["start"], b_copy["end"] = t0, t1
        beats_out.append(b_copy)

        for ev in b.get("sfx", []):
            if isinstance(ev, str):
                sfx_events.append({"id": ev, "t": t0, "db": -18})
            else:
                sfx_events.append({
                    "id": ev["id"],
                    "t": round(t0 + float(ev.get("offset", 0.0)), 3),
                    "db": float(ev.get("db", -18)),
                })
        cur = t1

    if tail_sec > 0:
        master += AudioSegment.silent(duration=int(tail_sec * 1000), frame_rate=48000).set_channels(2)
        if beats_out:
            beats_out[-1]["end"] = round(beats_out[-1]["end"] + tail_sec, 3)
        cur += tail_sec

    vo_wav = audio_dir / f"vo_{slug}.wav"
    master.export(vo_wav, format="wav")
    return vo_wav, round(cur, 3), beats_out, sfx_events


def mock_timeline(beats: list, tail_sec: float = 2.6):
    beats_out = []
    cur = 0.0
    for b in beats:
        dur = float(b.get("duration") or max(2.8, len((b.get("vo") or "").split()) * 0.36))
        b_copy = dict(b)
        b_copy["start"], b_copy["end"] = round(cur, 3), round(cur + dur, 3)
        beats_out.append(b_copy)
        cur += dur
    if tail_sec > 0 and beats_out:
        beats_out[-1]["end"] = round(beats_out[-1]["end"] + tail_sec, 3)
        cur += tail_sec
    return round(cur, 3), beats_out


def master_audio(vo_wav: Path, sfx_events: list, total_dur: float, out_wav: Path):
    sfx_map, drone_wav = ensure_sfx_and_drone([e["id"] for e in sfx_events], total_dur)
    inputs = ["-i", str(vo_wav), "-i", str(drone_wav)]
    af = [
        "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,apad[vo]",
        f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{total_dur:.3f},volume=-20dB,afade=t=in:d=0.6,afade=t=out:st={max(0, total_dur - 1.2):.3f}:d=1.2[bed]",
    ]
    mix = ["[vo]", "[bed]"]
    for idx, ev in enumerate(sfx_events):
        inputs += ["-i", str(sfx_map[ev["id"]])]
        ms = max(0, int(round(ev["t"] * 1000)))
        af.append(f"[{idx + 2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={ev['db']}dB,adelay={ms}|{ms}[s{idx}]")
        mix.append(f"[s{idx}]")
    af.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0,atrim=0:{total_dur:.3f},loudnorm=I=-14:TP=-1.0:LRA=6[aout]")
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        *inputs,
        "-filter_complex", ";".join(af),
        "-map", "[aout]",
        "-t", f"{total_dur:.3f}",
        str(out_wav),
    ], check=True)


def resolve_item_times(doc: dict, beats_out: list) -> dict:
    """Resolve optional beat+offset item timestamps against actual synthesized beat starts."""
    out = json.loads(json.dumps(doc))
    def _fix(obj):
        if not isinstance(obj, dict):
            return
        for k_beat, k_off, k_at in [
            ("beat", "offset", "at"),
            ("chart_beat", "chart_offset", "chart_at"),
            ("type_beat", "type_offset", "type_at"),
            ("underline_beat", "underline_offset", "underline_at"),
            ("circle_beat", "circle_offset", "circle_at"),
            ("stamp_beat", "stamp_offset", "stamp_at"),
        ]:
            if k_beat in obj and 0 <= obj[k_beat] < len(beats_out):
                obj[k_at] = round(beats_out[obj[k_beat]]["start"] + float(obj.get(k_off, 0.0)), 3)

    _fix(out.get("city_circle"))
    for lst in ("pins", "routes", "photos", "memos"):
        for item in out.get(lst, []):
            _fix(item)
    return out


def build_html(doc: dict, total_dur: float, beats: list, out_html: Path) -> Path:
    """Build self-contained 1920x1080 Evidence Board HTML5 Canvas renderer."""
    doc = resolve_item_times(doc, beats)
    template = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>__TITLE__</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: #000; display: flex; justify-content: center; align-items: center; min-height: 100vh; overflow: hidden; }
    canvas { width: 1920px; height: 1080px; display: block; }
  </style>
</head>
<body>
  <canvas id="c" width="1920" height="1080"></canvas>
  <script>
    const DOC = __DOC_JSON__;
    const BEATS = __BEATS_JSON__;
    const TOTAL_DURATION = __TOTAL_DURATION__;

    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const W = 1920, H = 1080;

    function clamp01(x) { return Math.max(0, Math.min(1, x)); }
    function easeOutCubic(x) { const t = clamp01(x); return 1 - Math.pow(1 - t, 3); }
    function easeInOutCubic(x) { const t = clamp01(x); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
    function easeInOutSine(x) { return -(Math.cos(Math.PI * clamp01(x)) - 1) / 2; }
    function hash(n) { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }

    // Pre-render 3840x2160 static teal board + topographic map texture once for speed & deterministic grain
    const BW = 3840, BH = 2160;
    const boardCanvas = document.createElement('canvas');
    boardCanvas.width = BW; boardCanvas.height = BH;
    const bctx = boardCanvas.getContext('2d');

    (function buildBoardTexture() {
      bctx.fillStyle = '#1f3634';
      bctx.fillRect(0, 0, BW, BH);
      // Soft cloudy mottles
      for (let i = 0; i < 160; i++) {
        const x = hash(i * 3 + 1) * BW, y = hash(i * 3 + 2) * BH;
        const r = 180 + hash(i * 3 + 3) * 420;
        const g = bctx.createRadialGradient(x, y, 0, x, y, r);
        g.addColorStop(0, i % 2 === 0 ? 'rgba(44,74,71,0.22)' : 'rgba(20,36,34,0.28)');
        g.addColorStop(1, 'rgba(31,54,52,0)');
        bctx.fillStyle = g;
        bctx.fillRect(x - r, y - r, r * 2, r * 2);
      }
      // Subtle grid + faded road/contour lines
      bctx.strokeStyle = 'rgba(95,138,134,0.18)';
      bctx.lineWidth = 2;
      for (let x = 0; x < BW; x += 240) { bctx.beginPath(); bctx.moveTo(x, 0); bctx.lineTo(x, BH); bctx.stroke(); }
      for (let y = 0; y < BH; y += 240) { bctx.beginPath(); bctx.moveTo(0, y); bctx.lineTo(BW, y); bctx.stroke(); }

      bctx.strokeStyle = 'rgba(95,138,134,0.42)';
      bctx.lineWidth = 3;
      for (let i = 0; i < 42; i++) {
        bctx.beginPath();
        let px = hash(i * 11) * BW, py = hash(i * 13) * BH;
        bctx.moveTo(px, py);
        for (let s = 0; s < 5; s++) {
          px += (hash(i * 23 + s * 2) - 0.45) * 520;
          py += (hash(i * 29 + s * 3) - 0.45) * 340;
          bctx.lineTo(px, py);
        }
        bctx.stroke();
      }
      // Faint place labels from mapPoints
      bctx.fillStyle = 'rgba(143,179,174,0.45)';
      bctx.font = 'bold 28px Consolas, "Courier New", monospace';
      (DOC.map_labels || []).forEach(lbl => bctx.fillText(lbl.text, lbl.x, lbl.y));
    })();

    function drawPin(g, x, y, s = 1) {
      g.save();
      g.fillStyle = 'rgba(0,0,0,0.45)';
      g.beginPath(); g.arc(x + 3, y + 4, 11 * s, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#8b1118';
      g.beginPath(); g.arc(x, y, 11 * s, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#c8202a';
      g.beginPath(); g.arc(x, y, 8.5 * s, 0, Math.PI * 2); g.fill();
      g.fillStyle = 'rgba(255,255,255,0.45)';
      g.beginPath(); g.arc(x - 2.5 * s, y - 2.5 * s, 2.5 * s, 0, Math.PI * 2); g.fill();
      g.restore();
    }

    function drawWobbleCircle(g, cx, cy, rx, ry, prog) {
      if (prog <= 0) return;
      g.save();
      g.strokeStyle = 'rgba(200,32,42,0.92)';
      g.lineWidth = 5;
      g.lineCap = 'round';
      g.beginPath();
      const maxA = Math.PI * 2.08 * prog;
      for (let a = 0; a <= maxA; a += 0.08) {
        const w = 1 + 0.03 * Math.sin(a * 5 + 1.3);
        const px = cx + Math.cos(a) * rx * w;
        const py = cy + Math.sin(a) * ry * w;
        if (a === 0) g.moveTo(px, py); else g.lineTo(px, py);
      }
      g.stroke();
      g.restore();
    }

    function drawNameTag(g, x, y, text, prog, cursorBlink) {
      if (prog <= 0) return;
      const chars = Math.min(text.length, Math.floor(prog * text.length + 1));
      const shown = text.slice(0, chars) + (chars < text.length || cursorBlink ? '_' : '');
      g.save();
      g.textAlign = 'left';
      g.font = 'bold 30px Consolas, "Courier New", monospace';
      const tw = g.measureText(text + '_').width;
      const bw = tw + 36, bh = 52;
      g.fillStyle = 'rgba(14,20,19,0.90)';
      g.fillRect(x, y, bw, bh);
      g.fillStyle = '#e9e6dc';
      g.textBaseline = 'middle';
      g.fillText(shown, x + 18, y + bh / 2);
      g.restore();
    }

    function drawRedString(g, p1, p2, prog, dashed = false) {
      if (prog <= 0) return;
      g.save();
      g.strokeStyle = 'rgba(200,32,42,0.88)';
      g.lineWidth = dashed ? 4 : 3;
      if (dashed) g.setLineDash([18, 12]);
      const midX = (p1[0] + p2[0]) / 2;
      const midY = (p1[1] + p2[1]) / 2 + (dashed ? 0 : 28);
      g.beginPath();
      const steps = Math.max(2, Math.floor(32 * prog));
      for (let i = 0; i <= steps; i++) {
        const u = (i / 32);
        const omt = 1 - u;
        const x = omt * omt * p1[0] + 2 * omt * u * midX + u * u * p2[0];
        const y = omt * omt * p1[1] + 2 * omt * u * midY + u * u * p2[1];
        if (i === 0) g.moveTo(x, y); else g.lineTo(x, y);
      }
      g.stroke();
      g.restore();
    }

    function drawPaperBase(g, x, y, w, h, rotDeg, exhibitLabel) {
      g.save();
      g.translate(x, y);
      g.rotate(rotDeg * Math.PI / 180);
      g.shadowColor = 'rgba(0,0,0,0.55)';
      g.shadowBlur = 24; g.shadowOffsetX = 10; g.shadowOffsetY = 16;
      g.fillStyle = '#ebe4d0';
      g.fillRect(-w / 2, -h / 2, w, h);
      g.shadowColor = 'transparent';
      // Subtle paper edge darkening
      g.strokeStyle = '#c9bfa5';
      g.lineWidth = 4;
      g.strokeRect(-w / 2 + 2, -h / 2 + 2, w - 4, h - 4);
      if (exhibitLabel) {
        g.fillStyle = 'rgba(29,27,24,0.45)';
        g.font = 'bold 18px Consolas, "Courier New", monospace';
        g.fillText(exhibitLabel, w / 2 - 90, -h / 2 + 26);
      }
      g.restore();
    }

    function drawPhotoCard(g, item, dropProg, t) {
      if (dropProg <= 0) return;
      const e = easeOutCubic(dropProg);
      const scale = 1.12 - 0.12 * e;
      const liftY = -30 * (1 - e);
      g.save();
      g.globalAlpha = clamp01(dropProg * 2);
      g.translate(item.pos[0], item.pos[1] + liftY);
      g.scale(scale, scale);
      const w = 540, h = 400;
      drawPaperBase(g, 0, 0, w, h, item.rot || -2.5, item.exhibit);
      g.rotate((item.rot || -2.5) * Math.PI / 180);
      // Archival monochrome graphic inside cream border
      const pad = 22;
      g.fillStyle = '#1b201e';
      g.fillRect(-w / 2 + pad, -h / 2 + pad, w - pad * 2, h - pad * 2);
      // Draw procedural archival illustration (terminal / server rack / network wave)
      g.strokeStyle = '#9aa89f';
      g.lineWidth = 2.5;
      for (let r = 0; r < 5; r++) {
        g.strokeRect(-180, -120 + r * 48, 360, 36);
        g.fillStyle = r === 2 ? '#c8202a' : 'rgba(235,228,208,0.45)';
        g.fillRect(-162, -108 + r * 48, 12, 12);
      }
      // Animated data overlay white line chart
      if (item.chartProg > 0) {
        g.strokeStyle = '#f2eee3';
        g.lineWidth = 4;
        const pts = [[-200, 95], [-130, 82], [-60, 74], [10, 48], [80, -10], [150, -78], [210, -110]];
        const maxSeg = Math.floor(item.chartProg * (pts.length - 1));
        g.beginPath();
        g.moveTo(pts[0][0], pts[0][1]);
        for (let i = 1; i <= maxSeg; i++) g.lineTo(pts[i][0], pts[i][1]);
        g.stroke();
      }
      g.restore();
    }

    function drawMemoCard(g, item, dropProg, typeProg, underlineProg, circleProg, stampProg) {
      if (dropProg <= 0) return;
      const e = easeOutCubic(dropProg);
      g.save();
      g.textAlign = 'left';
      g.textBaseline = 'alphabetic';
      g.globalAlpha = clamp01(dropProg * 2);
      g.translate(item.pos[0], item.pos[1] - 25 * (1 - e));
      const w = 700, h = 440;
      drawPaperBase(g, 0, 0, w, h, item.rot || 1.5, item.exhibit);
      g.rotate((item.rot || 1.5) * Math.PI / 180);

      // Ruled lines
      g.strokeStyle = '#d6ccb2';
      g.lineWidth = 1.5;
      for (let ly = -120; ly <= 170; ly += 42) {
        g.beginPath(); g.moveTo(-w / 2 + 28, ly); g.lineTo(w / 2 - 28, ly); g.stroke();
      }
      // Header
      g.fillStyle = '#1d1b18';
      g.font = 'bold 23px Consolas, "Courier New", monospace';
      g.fillText(item.header, -w / 2 + 34, -162);
      g.fillStyle = 'rgba(29,27,24,0.68)';
      g.font = 'bold 19px Consolas, "Courier New", monospace';
      g.fillText(item.sub, -w / 2 + 34, -132);

      // Typed body lines
      g.fillStyle = '#1d1b18';
      g.font = 'bold 24px Consolas, "Courier New", monospace';
      const allText = item.lines.join('\n');
      const visibleCount = Math.floor(typeProg * allText.length);
      let consumed = 0;
      item.lines.forEach((ln, li) => {
        const showLen = Math.max(0, Math.min(ln.length, visibleCount - consumed));
        const ly = -56 + li * 48;
        if (showLen > 0) g.fillText(ln.slice(0, showLen), -w / 2 + 34, ly);
        consumed += ln.length + 1;
      });

      // Red underline on target line
      if (underlineProg > 0 && item.underlineLine !== undefined) {
        const ly = -56 + item.underlineLine * 48 + 10;
        g.strokeStyle = 'rgba(200,32,42,0.92)';
        g.lineWidth = 5;
        g.beginPath();
        g.moveTo(-w / 2 + 34, ly);
        g.lineTo(-w / 2 + 34 + 490 * easeOutCubic(underlineProg), ly);
        g.stroke();
      }
      // Red wobble circle
      if (circleProg > 0 && item.circleLine !== undefined) {
        drawWobbleCircle(g, -30, -64 + item.circleLine * 48, 280, 30, circleProg);
      }
      // Verdict rubber stamp slam
      if (stampProg > 0 && item.stamp) {
        const sScale = stampProg < 0.55 ? (1.6 - 0.64 * (stampProg / 0.55)) : (0.96 + 0.04 * ((stampProg - 0.55) / 0.45));
        g.save();
        g.translate(110, 95);
        g.rotate(-11 * Math.PI / 180);
        g.scale(sScale, sScale);
        g.globalAlpha = 0.86;
        g.strokeStyle = '#c8202a';
        g.lineWidth = 6;
        g.strokeRect(-145, -42, 290, 84);
        g.lineWidth = 2;
        g.strokeRect(-137, -34, 274, 68);
        g.fillStyle = '#c8202a';
        g.font = 'bold 42px Georgia, "Times New Roman", serif';
        g.textAlign = 'center'; g.textBaseline = 'middle';
        g.fillText(item.stamp, 0, 2);
        g.restore();
      }
      g.restore();
    }

    function drawVintageInsert(tRel, dur) {
      const irisIn = clamp01(tRel / 0.45);
      const irisOut = clamp01((dur - tRel) / 0.45);
      const iris = Math.min(irisIn, irisOut);
      if (iris <= 0) return;

      ctx.save();
      ctx.beginPath();
      ctx.arc(W / 2, H / 2, iris * 1250, 0, Math.PI * 2);
      ctx.clip();

      // Sepia paper gradient + jitter
      const weaveX = (hash(Math.floor(tRel * 24)) - 0.5) * 4;
      const weaveY = (hash(Math.floor(tRel * 24) + 7) - 0.5) * 4;
      const g = ctx.createRadialGradient(W / 2, H / 2, 100, W / 2, H / 2, 1050);
      g.addColorStop(0, '#cfc2a0');
      g.addColorStop(1, '#8c7d5c');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, W, H);

      ctx.save();
      ctx.translate(weaveX, weaveY);
      // Minimalist 2D silhouette terminal room
      ctx.fillStyle = '#1d1b18';
      ctx.fillRect(0, 790, W, 300); // ground
      ctx.strokeStyle = '#2d2418'; ctx.lineWidth = 4;
      ctx.fillStyle = '#3d3324';
      ctx.fillRect(360, 420, 420, 370); // building
      ctx.fillRect(1120, 360, 440, 430);
      // Glowing terminal windows
      ctx.fillStyle = '#ebe4d0';
      for (let wx = 410; wx < 740; wx += 90) {
        ctx.fillRect(wx, 480, 48, 48);
        ctx.fillRect(wx, 570, 48, 48);
      }
      // Silhouette figures
      [[900, 680], [990, 690]].forEach(([sx, sy]) => {
        ctx.fillStyle = '#14110e';
        ctx.beginPath(); ctx.arc(sx, sy - 60, 22, 0, Math.PI * 2); ctx.fill();
        ctx.fillRect(sx - 18, sy - 34, 36, 92);
      });
      // Red dashed packet link jumping across buildings
      drawRedString(ctx, [780, 520], [1120, 480], clamp01(tRel / 1.8), true);
      ctx.fillStyle = '#c8202a';
      ctx.font = 'bold 34px Consolas, "Courier New", monospace';
      ctx.textAlign = 'center';
      ctx.fillText('99 LINES OF C · SELF-REPLICATING PACKET', W / 2, 230);
      ctx.restore();

      // Film scratches
      ctx.strokeStyle = 'rgba(29,27,24,0.35)';
      ctx.lineWidth = 2;
      const sx1 = hash(Math.floor(tRel * 18)) * W;
      ctx.beginPath(); ctx.moveTo(sx1, 0); ctx.lineTo(sx1 + 4, H); ctx.stroke();
      ctx.restore();
    }

    function getCameraAt(t) {
      let idx = 0;
      for (let i = 0; i < BEATS.length; i++) {
        if (t >= BEATS[i].start) idx = i;
      }
      const b = BEATS[idx];
      const prev = idx > 0 ? BEATS[idx - 1] : b;
      const tRel = Math.max(0, t - b.start);
      const dur = Math.max(0.5, b.end - b.start);
      const p = clamp01(tRel / dur);

      const target = b.cam || [1920, 1080, 1.0, 0];
      const from = prev.cam || target;
      const moveSec = b.move === 'whip' ? 0.36 : b.move === 'pullout' ? 2.4 : 0.85;
      const mp = easeInOutCubic(clamp01(tRel / moveSec));
      const x = from[0] + (target[0] - from[0]) * mp + 24 * easeInOutSine(p);
      const y = from[1] + (target[1] - from[1]) * mp - 12 * easeInOutSine(p);
      const zoom = (from[2] + (target[2] - from[2]) * mp) * (1 + 0.05 * easeInOutSine(p));
      const rot = (from[3] || 0) + ((target[3] || 0) - (from[3] || 0)) * mp;
      return { x, y, zoom, rot, beat: b, tRel, dur, whipBlur: (b.move === 'whip' && tRel < 0.36) ? (1 - tRel / 0.36) : 0 };
    }

    window.renderAt = function(t) {
      const cam = getCameraAt(t);
      const beat = cam.beat;

      // Board transform
      ctx.save();
      ctx.fillStyle = '#0d0c0b';
      ctx.fillRect(0, 0, W, H);

      // Shake on stamp slam
      let shakeX = 0, shakeY = 0;
      if (beat.stamp_at !== undefined && cam.tRel >= beat.stamp_at && cam.tRel <= beat.stamp_at + 0.12) {
        shakeX = (hash(t * 100) - 0.5) * 14;
        shakeY = (hash(t * 100 + 3) - 0.5) * 14;
      }

      ctx.translate(W / 2 + shakeX, H / 2 + shakeY);
      ctx.rotate(cam.rot * Math.PI / 180);
      ctx.scale(cam.zoom, cam.zoom);
      ctx.translate(-cam.x, -cam.y);

      // 1) Base Teal Map Board
      ctx.drawImage(boardCanvas, 0, 0);

      // 2) Progressive Map Pins & Strings
      (DOC.routes || []).forEach(rt => {
        if (t >= rt.at) {
          const p = clamp01((t - rt.at) / (rt.dur || 0.7));
          drawRedString(ctx, rt.from, rt.to, p, rt.dashed !== false);
        }
      });
      (DOC.pins || []).forEach(pin => {
        if (t >= pin.at) {
          const s = easeOutCubic(clamp01((t - pin.at) / 0.2));
          drawPin(ctx, pin.pos[0], pin.pos[1], s);
          if (pin.tag) {
            drawNameTag(ctx, pin.pos[0] + 24, pin.pos[1] - 26, pin.tag, clamp01((t - pin.at) / 0.5), ((t - pin.at) < 1.0 && Math.floor(t * 4) % 2 === 0));
          }
        }
      });
      if (DOC.city_circle && t >= DOC.city_circle.at) {
        drawWobbleCircle(ctx, DOC.city_circle.pos[0], DOC.city_circle.pos[1], 110, 75, clamp01((t - DOC.city_circle.at) / 0.45));
      }

      // 3) Cards (Photos + Memos) stay pinned in original spots for final NETWORK_REVEAL
      (DOC.photos || []).forEach(ph => {
        if (t >= ph.at) {
          ph.chartProg = ph.chart_at ? clamp01((t - ph.chart_at) / 1.2) : 0;
          drawPhotoCard(ctx, ph, clamp01((t - ph.at) / 0.35), t);
          drawPin(ctx, ph.pos[0], ph.pos[1] - 180, 1);
          if (ph.tag && t >= ph.at + 0.25) {
            drawNameTag(ctx, ph.pos[0] - 220, ph.pos[1] + 150, ph.tag, clamp01((t - ph.at - 0.25) / 0.5), false);
          }
        }
      });
      (DOC.memos || []).forEach(mm => {
        if (t >= mm.at) {
          const dropP = clamp01((t - mm.at) / 0.35);
          const typeP = clamp01((t - (mm.type_at || mm.at + 0.2)) / 2.2);
          const ulP = mm.underline_at ? clamp01((t - mm.underline_at) / 0.3) : 0;
          const circP = mm.circle_at ? clamp01((t - mm.circle_at) / 0.4) : 0;
          const stampP = mm.stamp_at ? clamp01((t - mm.stamp_at) / 0.24) : 0;
          drawMemoCard(ctx, mm, dropP, typeP, ulP, circP, stampP);
          drawPin(ctx, mm.pos[0], mm.pos[1] - 195, 1);
        }
      });
      ctx.restore();

      // 4) Special Full-Frame Beats (YEAR_CARD, VINTAGE_2D_INSERT, THESIS, TITLE_GLITCH)
      if (beat.type === 'YEAR_CARD') {
        ctx.save();
        ctx.fillStyle = 'rgba(13,12,11,0.68)';
        ctx.fillRect(0, 0, W, H);
        const flash = Math.max(0, 1 - cam.tRel / 0.4) * 0.35;
        if (flash > 0) { ctx.fillStyle = `rgba(242,238,227,${flash})`; ctx.fillRect(0, 0, W, H); }
        ctx.fillStyle = '#e9e6dc';
        ctx.font = 'bold 34px Consolas, "Courier New", monospace';
        ctx.textAlign = 'center';
        ctx.fillText(beat.small || 'NOVEMBER', W / 2, 390);
        const yr = Math.round(beat.from + (beat.to - beat.from) * easeOutCubic(clamp01(cam.tRel / 0.7)));
        ctx.fillStyle = '#f2eee3';
        ctx.font = 'bold 168px Georgia, "Times New Roman", serif';
        ctx.textBaseline = 'middle';
        ctx.fillText(String(yr), W / 2, H / 2);
        ctx.strokeStyle = 'rgba(242,238,227,0.6)'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(220, H / 2); ctx.lineTo(680, H / 2); ctx.moveTo(1240, H / 2); ctx.lineTo(1700, H / 2); ctx.stroke();
        ctx.restore();
      } else if (beat.type === 'VINTAGE_2D_INSERT') {
        drawVintageInsert(cam.tRel, cam.dur);
      } else if (beat.type === 'THESIS') {
        ctx.save();
        ctx.fillStyle = 'rgba(13,12,11,0.72)';
        ctx.fillRect(0, 0, W, H);
        ctx.textAlign = 'center';
        ctx.fillStyle = '#e9e6dc';
        ctx.font = 'bold 38px Consolas, "Courier New", monospace';
        ctx.fillText(beat.strike, W / 2, 430);
        const stP = easeOutCubic(clamp01(cam.tRel / 0.35));
        if (stP > 0) {
          ctx.strokeStyle = '#c8202a'; ctx.lineWidth = 6;
          ctx.beginPath(); ctx.moveTo(W / 2 - 220, 420); ctx.lineTo(W / 2 - 220 + 440 * stP, 420); ctx.stroke();
        }
        if (cam.tRel > 0.55) {
          ctx.fillStyle = '#f2eee3';
          ctx.font = 'bold 88px Georgia, "Times New Roman", serif';
          ctx.fillText(beat.line, W / 2 - 14, 560);
          const tw = ctx.measureText(beat.line).width;
          ctx.fillStyle = '#c8202a';
          ctx.fillText('.', W / 2 - 14 + tw / 2 + 12, 560);
        }
        ctx.restore();
      } else if (beat.type === 'TITLE_GLITCH') {
        ctx.save();
        ctx.fillStyle = 'rgba(13,12,11,0.82)';
        ctx.fillRect(0, 0, W, H);
        const glitch = cam.tRel < 0.22;
        ctx.textAlign = 'center';
        ctx.font = 'bold 104px Georgia, "Times New Roman", serif';
        if (glitch) {
          ctx.fillStyle = 'rgba(0,255,255,0.65)'; ctx.fillText(beat.title, W / 2 - 12, H / 2 - 10);
          ctx.fillStyle = 'rgba(200,32,42,0.85)'; ctx.fillText(beat.title, W / 2 + 12, H / 2 - 10);
        } else {
          ctx.fillStyle = '#c8202a';
          ctx.fillText(beat.title, W / 2, H / 2 - 10);
          ctx.fillStyle = '#e9e6dc';
          ctx.font = 'bold 32px Consolas, "Courier New", monospace';
          ctx.fillText(beat.sub, W / 2, H / 2 + 80);
        }
        ctx.restore();
      }

      // 5) Drifting Warm Desk Lamp Pool + Moving Shadow Band + Heavy Vignette + Subtle Grain
      const lamp = ctx.createRadialGradient(W / 2 + Math.sin(t * 0.4) * 140, H / 2 + Math.cos(t * 0.3) * 80, 60, W / 2, H / 2, 1080);
      lamp.addColorStop(0, 'rgba(255,248,230,0.10)');
      lamp.addColorStop(0.55, 'rgba(0,0,0,0)');
      lamp.addColorStop(1, 'rgba(0,0,0,0.62)');
      ctx.fillStyle = lamp;
      ctx.fillRect(0, 0, W, H);

      // Slow ceiling-fan shadow sweep
      const bandX = ((t * 180) % (W + 600)) - 300;
      const sg = ctx.createLinearGradient(bandX - 180, 0, bandX + 180, 0);
      sg.addColorStop(0, 'rgba(0,0,0,0)');
      sg.addColorStop(0.5, 'rgba(0,0,0,0.12)');
      sg.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = sg;
      ctx.fillRect(0, 0, W, H);
    };
  </script>
</body>
</html>"""

    html_str = (
        template
        .replace("__TITLE__", doc.get("title", "Evidence Board"))
        .replace("__DOC_JSON__", json.dumps(doc))
        .replace("__BEATS_JSON__", json.dumps(beats))
        .replace("__TOTAL_DURATION__", str(total_dur))
    )
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html_str, encoding="utf-8")
    return out_html


async def _cdp_worker(browser, indices, uri: str, frames_dir: Path, fps: int):
    ctx = await browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
    page = await ctx.new_page()
    cdp = await ctx.new_cdp_session(page)
    await page.goto(uri, wait_until="load")
    for idx in indices:
        await page.evaluate(f"window.renderAt({idx / float(fps):.4f})")
        shot = await cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 90})
        (frames_dir / f"frame_{idx:05d}.jpg").write_bytes(base64.b64decode(shot["data"]))
    await ctx.close()


async def render_frames(html_path: Path, frames_dir: Path, total_frames: int, fps: int):
    shutil.rmtree(frames_dir, ignore_errors=True)
    frames_dir.mkdir(parents=True, exist_ok=True)
    uri = html_path.resolve().as_uri()
    all_idx = list(range(total_frames))
    chunk = (total_frames + NUM_WORKERS - 1) // NUM_WORKERS
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, args=["--disable-background-timer-throttling", "--no-sandbox"])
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
        ["-c:v", "h264_amf", "-quality", "speed", "-rc", "cqp", "-qp_i", "18", "-qp_p", "18", "-pix_fmt", "yuv420p"]
        if "h264_amf" in encoders
        else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"]
    )
    subprocess.run([
        "ffmpeg", "-y", "-r", str(fps),
        "-i", str(frames_dir / "frame_%05d.jpg"),
        "-i", str(wav_path),
        *vcodec,
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", str(out_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    parser = argparse.ArgumentParser(description="Evidence Board Documentary Factory")
    parser.add_argument("--job", required=True)
    parser.add_argument("--html-only", action="store_true")
    args = parser.parse_args()

    job = json.loads(Path(args.job).read_text(encoding="utf-8"))
    slug = job["slug"]
    fps = int(job.get("fps", FPS))
    out_dir = Path(job.get("output_dir", str(ROOT / "final_output")))
    audio_dir = ROOT / "audio" / "evidence"
    html_path = ROOT / "video-engine" / f"evidence_{slug}.html"

    if args.html_only:
        total_dur, beats_out = mock_timeline(job["beats"])
        build_html(job, total_dur, beats_out, html_path)
        print(f"DONE: HTML preview built at {html_path}")
        return

    api_key = resolve_api_key(job)
    vo_wav, total_dur, beats_out, sfx_events = synthesize_vo(slug, job["beats"], api_key, audio_dir)
    master_wav = audio_dir / f"master_{slug}.wav"
    master_audio(vo_wav, sfx_events, total_dur, master_wav)
    build_html(job, total_dur, beats_out, html_path)

    total_frames = int(round(total_dur * fps))
    frames_dir = ROOT / f"frames_tmp_ev_{slug}"
    asyncio.run(render_frames(html_path, frames_dir, total_frames, fps))
    out_mp4 = out_dir / f"{slug}_{fps}fps.mp4"
    encode_mp4(frames_dir, master_wav, out_mp4, fps)
    shutil.rmtree(frames_dir, ignore_errors=True)
    print(f"OK: {out_mp4} ({total_dur:.2f}s, {total_frames}f @ {fps}fps)")


if __name__ == "__main__":
    main()
