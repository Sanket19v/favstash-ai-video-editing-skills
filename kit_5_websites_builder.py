"""
kit_5_websites_builder.py — Full-Page 1080x1920 @ 60 FPS Explainer Builder
"5 free websites that feel like cheat codes for your PC"

Follows approved peter_stewie_5_websites_plan.md & PeterStewie-3D-Kit aesthetic:
  - Flat #101010 dark full-page stage (no cramped bottom frame box)
  - Mono bold ALL-CAPS 2-4 word headlines with #f5c542 active keyword pill
  - Tilted 3D UI recreations, cursor clicks, toggles & #3ddc97 5-node flow strip
  - Full-page Peter (right slide) & Stewie (left slide) overlay (1 at a time)
  - Fish Audio VO + FavStash SFX mastered to -16 LUFS + 1080x1920 @ 60fps MP4

Usage:
  py -3.14 kit_5_websites_builder.py [--html-only]
"""

import argparse
import asyncio
import base64
from concurrent.futures import ThreadPoolExecutor
import json
import re
import shutil
import subprocess
from pathlib import Path

from playwright.async_api import async_playwright
from pydub import AudioSegment
import requests

import mascot_3d_factory as m3d

ROOT = Path(__file__).resolve().parent
FPS = 60
NUM_WORKERS = 10
SLUG = "5_free_pc_websites"

TURNS = [
    {
        "speaker": "peter",
        "vo": "Stewie, I just reset my PC and it's going to take me four hours clicking installers and dodging sketchy toolbars.",
        "phrases": [
            {"words": ["FOUR", "HOURS", "INSTALLING?"], "kw": 1, "scene": "POPUPS", "step": "SETUP PAIN · MANUAL INSTALLS", "src": "typical bundled installer popups", "flow": 0, "sub": 0},
            {"words": ["DODGING", "SKETCHY", "TOOLBARS"], "kw": 1, "scene": "POPUPS", "step": "SETUP PAIN · ADWARE CHECKBOXES", "src": "watch out for pre-checked add-ons", "flow": 0, "sub": 1},
        ],
        "sfx": [{"id": "hook-impact", "offset": 0.0, "db": -11}, {"id": "ui-pop", "offset": 2.1, "db": -10}],
    },
    {
        "speaker": "stewie",
        "vo": "Stop clicking Next like it's two thousand nine, Peter. Here are five free websites that feel like real PC cheat codes.",
        "phrases": [
            {"words": ["FIVE", "CHEAT", "CODE", "SITES"], "kw": 1, "scene": "INTRO_CHAIN", "step": "OVERVIEW · 5 BROWSER TOOLS", "src": "zero bloatware · all 5 verified 2026", "flow": 0, "sub": 0},
        ],
        "sfx": [{"id": "zoom-swish", "offset": 0.0, "db": -11}],
    },
    {
        "speaker": "stewie",
        "vo": "Number one: Ninite dot com. Check every essential app you want, download one tiny installer, and it sets them all up silently with zero bloatware. Run it again anytime to update.",
        "phrases": [
            {"words": ["INSTALL", "ZERO", "BLOATWARE"], "kw": 1, "scene": "NINITE", "step": "01 · SITE 01 · NINITE.COM", "src": "ninite.com · verified 2026", "flow": 1, "sub": 0},
            {"words": ["ONE", "SILENT", "INSTALLER"], "kw": 2, "scene": "NINITE", "step": "01 · BULK INSTALLER · NO TOOLBARS", "src": "ninite.com · re-run installer to update apps", "flow": 1, "sub": 1},
            {"words": ["RUN", "AGAIN", "TO", "UPDATE"], "kw": 3, "scene": "NINITE", "step": "01 · 100% CLEAN FINISH", "src": "ninite.com · skips Next clicks automatically", "flow": 1, "sub": 2},
        ],
        "sfx": [{"id": "ui-click", "offset": 1.2, "db": -9}, {"id": "ui-click", "offset": 2.8, "db": -9}, {"id": "latch", "offset": 5.2, "db": -10}],
    },
    {
        "speaker": "peter",
        "vo": "Wait, what about getting giant photos off my phone without digging for a USB cable?",
        "phrases": [
            {"words": ["LOST", "USB", "CABLE", "AGAIN"], "kw": 1, "scene": "USB_LOST", "step": "TRANSFER PAIN · CABLES", "src": "no more hunting adapters or logins", "flow": 1, "sub": 0},
        ],
        "sfx": [{"id": "ui-pop", "offset": 0.0, "db": -11}],
    },
    {
        "speaker": "stewie",
        "vo": "Number two: PairDrop dot net. Open it on both devices and drop files straight across Wi-Fi like browser AirDrop. Zero logins, zero apps.",
        "phrases": [
            {"words": ["BROWSER", "AIRDROP", "TRANSFER"], "kw": 1, "scene": "PAIRDROP", "step": "02 · SITE 02 · PAIRDROP.NET", "src": "pairdrop.net · open-source WebRTC P2P", "flow": 2, "sub": 0},
            {"words": ["ZERO", "LOGINS", "REQUIRED"], "kw": 0, "scene": "PAIRDROP", "step": "02 · WI-FI LOCAL P2P", "src": "pairdrop.net · works on PC, iOS & Android", "flow": 2, "sub": 1},
        ],
        "sfx": [{"id": "zoom-swish", "offset": 0.1, "db": -11}, {"id": "clean-ding", "offset": 3.4, "db": -11}],
    },
    {
        "speaker": "peter",
        "vo": "Nice! Now how do I edit a Photoshop P S D file without paying thirty bucks a month?",
        "phrases": [
            {"words": ["PAY", "THIRTY", "BUCKS", "MONTHLY?"], "kw": 1, "scene": "SUB_COST", "step": "SUBSCRIPTION TRAP", "src": "illustrative monthly creative suite pricing", "flow": 2, "sub": 0},
        ],
        "sfx": [{"id": "ui-pop", "offset": 0.0, "db": -11}],
    },
    {
        "speaker": "stewie",
        "vo": "Number three: Photopea dot com. It opens real layers, masks, and P S D files right inside Chrome for free. And number four, AlternativeTo dot net, finds free open-source swaps for any pricey software.",
        "phrases": [
            {"words": ["OPEN", "PHOTOPEA", "FOR", "FREE"], "kw": 1, "scene": "PHOTOPEA", "step": "03 · SITE 03 · PHOTOPEA.COM", "src": "photopea.com · .psd .ai .xd .pdf in browser", "flow": 3, "sub": 0},
            {"words": ["FIND", "FREE", "ALTERNATIVES"], "kw": 1, "scene": "ALT_TO", "step": "04 · SITE 04 · ALTERNATIVETO.NET", "src": "alternativeto.net · filter Free & Open Source", "flow": 4, "sub": 0},
        ],
        "sfx": [{"id": "typing-tick", "offset": 0.8, "db": -11}, {"id": "ui-click", "offset": 6.2, "db": -9}],
    },
    {
        "speaker": "stewie",
        "vo": "And number five: Squoosh dot app from Google Chrome Labs. Drop in a giant image, drag the slider, and shrink file sizes right inside your browser without uploading to any server.",
        "phrases": [
            {"words": ["SHRINK", "GIANT", "IMAGE", "FILES"], "kw": 0, "scene": "SQUOOSH", "step": "05 · SITE 05 · SQUOOSH.APP", "src": "github.com/GoogleChromeLabs/squoosh", "flow": 5, "sub": 0},
            {"words": ["RUNS", "LOCALLY", "OFFLINE", "TOO"], "kw": 1, "scene": "SQUOOSH", "step": "05 · WEBASSEMBLY · 0 MB UPLOADED", "src": "squoosh.app · PWA local compression", "flow": 5, "sub": 1},
        ],
        "sfx": [{"id": "zoom-swish", "offset": 0.2, "db": -11}, {"id": "latch", "offset": 5.5, "db": -10}],
    },
    {
        "speaker": "peter",
        "vo": "Five websites, zero downloads, and no paid trials?!",
        "phrases": [
            {"words": ["ZERO", "PAID", "TRIALS", "NEEDED?!"], "kw": 1, "scene": "BOOKMARKS", "step": "FULL STACK VERIFIED · $0/MO", "src": "ninite · pairdrop · photopea · alternativeto · squoosh", "flow": 5, "sub": 0},
        ],
        "sfx": [{"id": "clean-ding", "offset": 0.2, "db": -10}],
    },
    {
        "speaker": "stewie",
        "vo": "Bookmark all five on your browser bar today. Follow for the next one.",
        "phrases": [
            {"words": ["BOOKMARK", "ALL", "FIVE", "TODAY"], "kw": 0, "scene": "PAYOFF", "step": "ALL 5 CHEAT-CODE WEBSITES READY", "src": "follow for the next one", "flow": 5, "sub": 0},
        ],
        "sfx": [{"id": "sparkle", "offset": 0.15, "db": -10}],
    },
]


def synthesize_or_mock(html_only: bool):
    audio_dir = ROOT / "audio" / "kit_5_websites"
    audio_dir.mkdir(parents=True, exist_ok=True)
    master = AudioSegment.empty()
    timeline = []
    sfx_events = []
    cur = 0.0

    if not html_only:
        api_key = m3d.resolve_api_key({})
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json", "model": "s2.1-pro-free"}

        def _fetch(item):
            idx, turn = item
            mp3 = audio_dir / f"turn_{idx:02d}.mp3"
            ref_id = m3d.VOICE_IDS[turn["speaker"]]
            if not mp3.exists() or mp3.stat().st_size < 1000:
                r = requests.post(
                    "https://api.fish.audio/v1/tts",
                    headers=headers,
                    json={"text": turn["vo"], "reference_id": ref_id, "format": "mp3", "model": "s2.1-pro-free"},
                    timeout=60,
                )
                r.raise_for_status()
                mp3.write_bytes(r.content)

        with ThreadPoolExecutor(max_workers=6) as pool:
            list(pool.map(_fetch, enumerate(TURNS)))

    for idx, turn in enumerate(TURNS):
        if html_only:
            s_dur = max(2.2, len(turn["vo"].split()) * 0.40)
            pause_dur = 0.11
        else:
            mp3 = audio_dir / f"turn_{idx:02d}.mp3"
            seg = m3d.trim_silence(
                AudioSegment.from_mp3(mp3).set_frame_rate(48000).set_channels(2),
                thresh_db=-40.0,
                pad_ms=42,
            )
            pause = AudioSegment.silent(duration=110, frame_rate=48000).set_channels(2)
            s_dur = len(seg) / 1000.0
            pause_dur = 0.11
            master += seg + pause

        t_start = round(cur, 3)
        t_end = round(cur + s_dur + pause_dur, 3)
        n_ph = len(turn["phrases"])
        total_w = sum(len(ph["words"]) for ph in turn["phrases"]) or 1
        p_cur = t_start
        phrases_out = []
        for pi, ph in enumerate(turn["phrases"]):
            p_dur = s_dur * (len(ph["words"]) / total_w)
            p_end = t_end if pi == n_ph - 1 else round(p_cur + p_dur, 3)
            phrases_out.append({
                "start": round(p_cur, 3),
                "end": p_end,
                **ph,
            })
            p_cur = p_end

        for ev in turn.get("sfx", []):
            sfx_events.append({"id": ev["id"], "t": round(t_start + float(ev.get("offset", 0.0)), 3), "db": float(ev.get("db", -10))})

        timeline.append({
            "speaker": turn["speaker"],
            "vo": turn["vo"],
            "start": t_start,
            "end": t_end,
            "phrases": phrases_out,
        })
        cur = t_end

    hold_tail = 1.0
    if not html_only:
        master += AudioSegment.silent(duration=int(hold_tail * 1000), frame_rate=48000).set_channels(2)
        vo_wav = audio_dir / f"vo_{SLUG}.wav"
        master.export(vo_wav, format="wav")
        master_wav = audio_dir / f"master_{SLUG}.wav"
        m3d.master_audio(vo_wav, sfx_events, round(cur + hold_tail, 3), master_wav)
    else:
        master_wav = None

    timeline[-1]["end"] = round(timeline[-1]["end"] + hold_tail, 3)
    timeline[-1]["phrases"][-1]["end"] = timeline[-1]["end"]
    return round(cur + hold_tail, 3), timeline, master_wav


def write_exports_meta(timeline: list, out_dir: Path):
    def fmt_srt(sec: float) -> str:
        ms = int(round(sec * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    srt_lines = []
    for i, turn in enumerate(timeline, 1):
        srt_lines.append(f"{i}\n{fmt_srt(turn['start'])} --> {fmt_srt(turn['end'])}\n{turn['speaker'].title()}: {turn['vo']}\n")
    (out_dir / f"{SLUG}_captions.srt").write_text("\n".join(srt_lines), encoding="utf-8")

    sources_md = """# Sources: 5 Free Websites That Feel Like Cheat Codes for Your PC

1. **Ninite** — Bulk Windows installer/updater with zero bundled toolbars: https://ninite.com/
2. **PairDrop** — Open-source WebRTC browser peer-to-peer file sharing: https://pairdrop.net/
3. **Photopea** — Free browser image & PSD editor: https://www.photopea.com/
4. **AlternativeTo** — Crowdsourced free/open-source software directory: https://alternativeto.net/
5. **Squoosh (Google Chrome Labs)** — Local offline WebAssembly image compressor: https://github.com/GoogleChromeLabs/squoosh
"""
    (out_dir / f"{SLUG}_sources.md").write_text(sources_md, encoding="utf-8")


def _resolve_asset(*candidates: Path) -> Path:
    for p in candidates:
        if p.exists():
            return p
    return candidates[0]


def build_html(total_dur: float, timeline: list, out_html: Path) -> Path:
    peter_uri = _resolve_asset(
        ROOT / "assets" / "left.png",
        Path("E:/ez_peter_p1/assets/left.png"),
        ROOT / "assets" / "peter.png",
    ).resolve().as_uri()
    stewie_uri = _resolve_asset(
        ROOT / "assets" / "right.png",
        Path("E:/ez_peter_p1/assets/right.png"),
        ROOT / "assets" / "stewie.png",
    ).resolve().as_uri()
    font_uri = (ROOT / "video-engine" / "assets" / "fonts" / "Rubik.ttf").resolve().as_uri()

    html = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>5 Free PC Cheat-Code Websites</title>
<style>
  @font-face { font-family: 'RubikLocal'; src: url('__FONT_URI__') format('truetype'); font-weight: 400 900; }
  * { box-sizing: border-box; margin: 0; padding: 0; -webkit-font-smoothing: antialiased; }
  body { background: #101010; width: 1080px; height: 1920px; overflow: hidden; font-family: 'RubikLocal', 'Segoe UI', Inter, sans-serif; color: #fff; }
  #stage { position: relative; width: 1080px; height: 1920px; background: #101010; overflow: hidden; }

  /* Headline zone: top 205px */
  #headlineZone {
    position: absolute; top: 205px; left: 60px; width: 960px; height: 155px;
    display: flex; align-items: center; justify-content: center; text-align: center; z-index: 30;
  }
  #headlineInner {
    font-family: 'Cascadia Mono', 'JetBrains Mono', Consolas, monospace;
    font-size: 62px; font-weight: 900; line-height: 76px; letter-spacing: 0.04em;
    text-transform: uppercase; text-shadow: 0 6px 26px rgba(0,0,0,0.9);
  }
  .hw { display: inline-block; margin: 0 9px; padding: 2px 6px; }
  .hw.kw { background: #f5c542; color: #101010; padding: 2px 18px; border-radius: 12px; }

  #stepTag {
    position: absolute; top: 378px; left: 84px; width: 912px;
    font-family: Consolas, monospace; font-size: 22px; font-weight: 800; letter-spacing: 2px; color: #94a3b8; z-index: 20;
  }
  #stepTag b { color: #f5c542; }

  /* Tilted 3D UI Stage */
  #cardStage {
    position: absolute; top: 420px; left: 70px; width: 940px; height: 530px;
    perspective: 1250px; display: flex; align-items: center; justify-content: center; z-index: 18;
  }
  .ui-card {
    width: 890px; background: #181a20; border: 1.5px solid #2b303c; border-radius: 24px;
    box-shadow: 0 36px 85px rgba(0,0,0,0.88), 0 0 0 1px rgba(255,255,255,0.06);
    overflow: hidden; transform-origin: center center; position: relative;
  }
  .win-bar {
    background: #20242d; padding: 16px 26px; display: flex; align-items: center; justify-content: space-between;
    font-family: Consolas, monospace; font-size: 20px; color: #cbd5e1; border-bottom: 1px solid #2e3442;
  }
  .pill-url { background: #101217; padding: 6px 18px; border-radius: 10px; color: #3ddc97; font-weight: 800; }

  /* Cursor pointer */
  .cursor {
    position: absolute; width: 32px; height: 32px; pointer-events: none; z-index: 50;
    filter: drop-shadow(0 6px 10px rgba(0,0,0,0.85));
  }

  /* Flow Strip + Footnote well above Peter & Stewie overlay */
  #sourceLine {
    position: absolute; top: 968px; left: 0; width: 1080px; text-align: center;
    font-family: Consolas, monospace; font-size: 20px; color: #6b7280; z-index: 20;
  }
  #flowStrip {
    position: absolute; top: 1012px; left: 75px; width: 930px; height: 84px;
    display: flex; align-items: flex-start; justify-content: space-between; z-index: 22;
  }
  .flow-line { position: absolute; left: 55px; right: 55px; top: 64px; height: 4px; background: #262626; z-index: 1; }
  .flow-fill { position: absolute; left: 55px; top: 64px; height: 4px; background: #3ddc97; box-shadow: 0 0 16px #3ddc97; z-index: 2; }
  .flow-dot { position: absolute; top: 58px; width: 16px; height: 16px; border-radius: 50%; background: #ffffff; box-shadow: 0 0 18px #3ddc97; z-index: 4; }
  .fnode {
    position: relative; z-index: 3; background: #16181f; border: 2px solid #2e323d; border-radius: 14px;
    padding: 9px 17px; font-family: Consolas, monospace; font-size: 18px; font-weight: 800; color: #9ca3af;
  }
  .fnode.lit { border-color: #3ddc97; color: #3ddc97; background: #10251c; box-shadow: 0 0 18px rgba(61,220,151,0.35); }
  .fnode.cur { border-color: #f5c542; color: #f5c542; background: #26200d; box-shadow: 0 0 22px rgba(245,197,66,0.45); }

  /* Full-page bottom Peter & Stewie overlay (no boxed webcam crop!) */
  .duo-layer {
    position: absolute; bottom: -115px; left: 0; width: 1080px; height: 1920px;
    pointer-events: none; z-index: 25;
  }
  #leftCharImg, #rightCharImg {
    position: absolute; left: 0; bottom: 0; width: 1080px; height: 1920px;
    object-fit: contain; transform-origin: bottom center;
    filter: drop-shadow(0 28px 42px rgba(0,0,0,0.75));
  }
  #leftCharImg { transform: translateX(1200px); }
  #rightCharImg { transform: translateX(-1200px); }
</style>
</head>
<body>
<div id="stage">
  <div id="headlineZone"><div id="headlineInner"></div></div>
  <div id="stepTag"></div>
  <div id="cardStage"></div>
  <div id="sourceLine"></div>
  <div id="flowStrip">
    <div class="flow-line"></div>
    <div class="flow-fill" id="flowFill"></div>
    <div class="flow-dot" id="flowDot"></div>
    <div class="fnode" id="fn1">1 Ninite</div>
    <div class="fnode" id="fn2">2 PairDrop</div>
    <div class="fnode" id="fn3">3 Photopea</div>
    <div class="fnode" id="fn4">4 AltTo</div>
    <div class="fnode" id="fn5">5 Squoosh</div>
  </div>
  <div class="duo-layer">
    <img id="leftCharImg" src="__PETER_URI__" alt="Peter">
    <img id="rightCharImg" src="__STEWIE_URI__" alt="Stewie">
  </div>
</div>

<script>
  const TIMELINE = __TIMELINE_JSON__;
  const TOTAL_DUR = __TOTAL_DUR__;

  function easeOutCubic(x) { return 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3); }
  function easeOutBack(x) { const c1 = 1.70158, c3 = c1 + 1; return x <= 0 ? 0 : x >= 1 ? 1 : 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); }

  const CURSOR_SVG = `<svg class="cursor" viewBox="0 0 24 24"><path d="M4 2 L4 20 L9.5 15 L13.5 22 L16.2 20.6 L12.2 13.8 L19 13.8 Z" fill="#ffffff" stroke="#101010" stroke-width="1.8"/></svg>`;

  function buildSceneHtml(scene, sub, pRel, t) {
    const enter = easeOutCubic(Math.min(1, pRel / 0.32));
    const drift = 1.0 + Math.min(0.055, pRel * 0.015);
    const tiltX = (6 - Math.sin(t * 0.9) * 1.6).toFixed(2);
    const tiltY = (-5 + Math.cos(t * 0.7) * 2.2).toFixed(2);
    const cardTransform = `scale(${(0.92 + 0.08 * enter) * drift}) rotateX(${tiltX}deg) rotateY(${tiltY}deg)`;

    if (scene === 'POPUPS') {
      const warn = sub >= 1;
      const cx = Math.round(580 - 300 * Math.min(1, pRel / 1.1));
      const cy = Math.round(280 + 80 * Math.min(1, pRel / 1.1));
      return `<div class="ui-card" style="transform:${cardTransform};">
        <div class="win-bar"><span>AppSetup_v2.4.exe — Wizard (Step 4 of 11)</span><span style="color:#ff6b6b;font-weight:800;">14 POPUPS DETECTED</span></div>
        <div style="padding:28px;">
          <div style="background:#212530;border-radius:14px;padding:18px 22px;margin-bottom:16px;font-size:22px;">✓ Agree to License Terms</div>
          <div style="background:${warn ? 'rgba(255,107,107,0.18)' : '#212530'};border:2px solid ${warn ? '#ff6b6b' : '#32394a'};border-radius:14px;padding:20px 22px;display:flex;justify-content:space-between;align-items:center;">
            <span style="font-size:23px;font-weight:800;color:${warn ? '#fca5a5' : '#fff'};">☑ Install Sketchy Browser Toolbar + Updater</span>
            <span style="background:#ff6b6b;color:#101010;font-weight:900;font-size:18px;padding:6px 14px;border-radius:8px;">AVOID</span>
          </div>
          <div style="display:flex;justify-content:flex-end;gap:14px;margin-top:24px;">
            <span style="padding:12px 28px;border-radius:10px;background:#2563eb;font-weight:900;font-size:21px;">Next &gt; Next &gt;</span>
          </div>
        </div>
        <div style="left:${cx}px;top:${cy}px;position:absolute;">${CURSOR_SVG}</div>
      </div>`;
    }
    if (scene === 'INTRO_CHAIN') {
      const cards = ['1. Ninite', '2. PairDrop', '3. Photopea', '4. AlternativeTo', '5. Squoosh'];
      return `<div class="ui-card" style="transform:${cardTransform};padding:30px;">
        <div style="font-family:Consolas,monospace;font-size:24px;color:#3ddc97;font-weight:900;margin-bottom:20px;">⚡ 5 FREE PC CHEAT-CODE WEBSITES</div>
        <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:12px;">
          ${cards.map((c, i) => {
            const pop = easeOutBack(Math.min(1, Math.max(0, (pRel - i * 0.25) / 0.3)));
            return `<div style="transform:scale(${pop});background:#212530;border:2px solid ${pop > 0.8 ? '#f5c542' : '#32394a'};border-radius:16px;padding:26px 10px;text-align:center;font-size:19px;font-weight:800;">${c}</div>`;
          }).join('')}
        </div>
      </div>`;
    }
    if (scene === 'NINITE') {
      const pct = sub >= 2 ? 100 : (sub === 1 ? Math.min(100, Math.round(35 + pRel * 32)) : 0);
      const clickPos = sub === 0 ? { x: 240 + Math.sin(pRel * 4) * 140, y: 170 + Math.cos(pRel * 3) * 40 } : { x: 680, y: 310 };
      return `<div class="ui-card" style="transform:${cardTransform};">
        <div class="win-bar"><span class="pill-url">https://ninite.com</span><span>ZERO TOOLBARS · NO NEXT CLICKS</span></div>
        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px;padding:24px;">
          ${[['Chrome', true], ['7-Zip', true], ['VLC Player', true], ['Zoom', pRel > 0.5 || sub > 0], ['Discord', true], ['Spotify', sub >= 1]].map(([nm, on]) =>
            `<div style="background:${on ? 'rgba(61,220,151,0.14)' : '#212530'};border:2px solid ${on ? '#3ddc97' : '#32394a'};border-radius:14px;padding:16px;display:flex;justify-content:space-between;align-items:center;font-size:22px;font-weight:800;">
              <span>${nm}</span><span style="width:28px;height:28px;border-radius:7px;background:${on ? '#3ddc97' : '#334155'};color:#101010;text-align:center;line-height:28px;font-weight:900;">${on ? '✓' : ''}</span>
            </div>`
          ).join('')}
        </div>
        <div style="padding:0 24px 24px;">
          ${sub === 0 ? `<div style="display:flex;justify-content:space-between;align-items:center;"><span style="font-family:Consolas,monospace;color:#94a3b8;font-size:19px;">Clean bundled installer ready</span><span style="background:#3ddc97;color:#101010;padding:12px 26px;border-radius:12px;font-weight:900;font-size:22px;">Get Your Ninite ▸</span></div>`
          : `<div style="background:#101217;border-radius:12px;overflow:hidden;border:1px solid #3ddc97;padding:12px 18px;">
              <div style="display:flex;justify-content:space-between;font-family:Consolas,monospace;font-size:19px;margin-bottom:8px;"><span>Ninite_Installer.exe</span><span style="color:#3ddc97;font-weight:900;">${pct}% · AUTO-UPDATING SILENTLY</span></div>
              <div style="height:14px;background:#262626;border-radius:7px;overflow:hidden;"><div style="width:${pct}%;height:100%;background:#3ddc97;"></div></div>
            </div>`}
        </div>
        <div style="left:${Math.round(clickPos.x)}px;top:${Math.round(clickPos.y)}px;position:absolute;">${CURSOR_SVG}</div>
      </div>`;
    }
    if (scene === 'USB_LOST') {
      return `<div class="ui-card" style="transform:${cardTransform};padding:44px;text-align:center;">
        <div style="display:flex;align-items:center;justify-content:center;gap:48px;opacity:0.45;">
          <div style="font-size:74px;">📱</div>
          <div style="font-family:Consolas,monospace;font-size:26px;color:#ff6b6b;font-weight:900;border-bottom:4px dashed #ff6b6b;padding-bottom:8px;">✖ MISSING USB CABLE</div>
          <div style="font-size:74px;">💻</div>
        </div>
        <div style="margin-top:26px;font-family:Consolas,monospace;font-size:24px;color:#f5c542;font-weight:800;">WHY DIG FOR CABLES OR FLASH DRIVES?</div>
      </div>`;
    }
    if (scene === 'PAIRDROP') {
      const pulseX = 140 + ((t * 170) % 340);
      return `<div class="ui-card" style="transform:${cardTransform};">
        <div class="win-bar"><span class="pill-url">https://pairdrop.net</span><span>P2P WEBRTC · ZERO APP INSTALL</span></div>
        <div style="padding:46px 36px;display:flex;align-items:center;justify-content:space-between;position:relative;">
          <div style="background:#212530;border:2px solid #38bdf8;border-radius:18px;padding:24px 34px;text-align:center;">
            <div style="font-size:52px;">📱</div><div style="font-size:22px;font-weight:800;margin-top:8px;">Your Phone</div>
          </div>
          <div style="flex:1;margin:0 24px;position:relative;text-align:center;">
            <div style="height:4px;background:#2e3442;position:relative;"><div style="position:absolute;left:0;width:${Math.min(100, (pulseX / 340) * 100)}%;height:100%;background:#3ddc97;box-shadow:0 0 12px #3ddc97;"></div></div>
            <div style="margin-top:16px;font-family:Consolas,monospace;font-size:21px;color:#3ddc97;font-weight:900;">4.2 GB PHOTOS ➔ WI-FI LAN</div>
            <div style="margin-top:6px;font-size:18px;color:#94a3b8;">${sub >= 1 ? 'ZERO LOGINS · INSTANT ACCEPT' : 'BROWSER AIRDROP'}</div>
          </div>
          <div style="background:#212530;border:2px solid #3ddc97;border-radius:18px;padding:24px 34px;text-align:center;">
            <div style="font-size:52px;">💻</div><div style="font-size:22px;font-weight:800;margin-top:8px;">Desktop PC</div>
          </div>
        </div>
      </div>`;
    }
    if (scene === 'SUB_COST') {
      const amt = Math.min(29.99, pRel * 18).toFixed(2);
      return `<div class="ui-card" style="transform:${cardTransform};padding:34px;text-align:center;">
        <div style="font-family:Consolas,monospace;font-size:22px;color:#94a3b8;">MONTHLY EDITOR SUBSCRIPTION</div>
        <div style="font-size:96px;font-weight:900;margin:16px 0;color:#fff;">$${amt}<span style="font-size:34px;color:#94a3b8;"> / mo</span></div>
        <div style="display:inline-block;padding:10px 26px;border:3px solid #ff6b6b;border-radius:12px;color:#ff6b6b;font-family:Consolas,monospace;font-weight:900;font-size:24px;transform:rotate(-3deg);">NO THANKS · USE FREE IN CHROME</div>
      </div>`;
    }
    if (scene === 'PHOTOPEA') {
      return `<div class="ui-card" style="transform:${cardTransform};">
        <div class="win-bar"><span class="pill-url">https://www.photopea.com</span><span>HERO_BANNER.PSD · 100% BROWSER</span></div>
        <div style="display:grid;grid-template-columns:1fr 290px;gap:18px;padding:24px;">
          <div style="background:#0f172a;border:1px solid #334155;border-radius:14px;height:250px;display:flex;align-items:center;justify-content:center;flex-direction:column;">
            <div style="font-size:44px;font-weight:900;color:#38bdf8;">.PSD OPENED LIVE</div>
            <div style="font-family:Consolas,monospace;font-size:20px;color:#94a3b8;margin-top:8px;">Layers · Masks · Smart Objects · $0/mo</div>
          </div>
          <div style="background:#212530;border-radius:14px;padding:16px;">
            <div style="font-family:Consolas,monospace;font-size:17px;color:#f5c542;margin-bottom:10px;">LAYERS PANEL</div>
            ${['Text_Headline', 'Vector_Mask', 'Color_Grade_LUT', 'Background_Raw'].map((ly, li) =>
              `<div style="padding:10px 12px;border-radius:8px;margin-bottom:8px;background:${li === 1 ? 'rgba(61,220,151,0.16)' : '#171920'};border:1px solid ${li === 1 ? '#3ddc97' : '#2e3442'};font-size:18px;font-weight:700;">👁 ${ly}</div>`
            ).join('')}
          </div>
        </div>
      </div>`;
    }
    if (scene === 'ALT_TO') {
      return `<div class="ui-card" style="transform:${cardTransform};">
        <div class="win-bar"><span class="pill-url">https://alternativeto.net</span><span>OPEN-SOURCE SWAPS</span></div>
        <div style="padding:24px;">
          <div style="background:#101217;border:2px solid #3ddc97;border-radius:12px;padding:14px 20px;font-family:Consolas,monospace;font-size:22px;display:flex;justify-content:space-between;margin-bottom:18px;">
            <span>🔍 Alternatives to: <b style="color:#f5c542;">Paid Video / Design Suites</b></span>
            <span style="background:#3ddc97;color:#101010;padding:4px 14px;border-radius:8px;font-weight:900;font-size:18px;">Filter: FREE ✓</span>
          </div>
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px;">
            ${[['Photopea', 'Photoshop Swap'], ['DaVinci / Kdenlive', 'Premiere Swap'], ['LibreOffice', 'Office 365 Swap']].map(([nm, sw]) =>
              `<div style="background:#212530;border-radius:14px;padding:18px;border:1.5px solid #32394a;"><div style="font-size:22px;font-weight:900;color:#3ddc97;">${nm}</div><div style="font-size:17px;color:#94a3b8;margin-top:6px;">${sw}</div></div>`
            ).join('')}
          </div>
        </div>
      </div>`;
    }
    if (scene === 'SQUOOSH') {
      const split = Math.round(25 + (Math.sin(t * 2.2) * 0.5 + 0.5) * 55);
      return `<div class="ui-card" style="transform:${cardTransform};">
        <div class="win-bar"><span class="pill-url">https://squoosh.app</span><span>${sub >= 1 ? 'OFFLINE WASM · 0 MB UPLOADED' : 'GOOGLE CHROME LABS'}</span></div>
        <div style="padding:24px;">
          <div style="position:relative;height:210px;border-radius:16px;overflow:hidden;border:2px solid #2e3442;background:linear-gradient(120deg,#1e3a8a,#0f172a);">
            <div style="position:absolute;left:0;top:0;bottom:0;width:${split}%;background:rgba(255,107,107,0.22);border-right:4px solid #f5c542;padding:24px;">
              <div style="font-size:20px;color:#fca5a5;font-weight:800;">ORIGINAL PNG</div>
              <div style="font-size:46px;font-weight:900;">18.4 MB</div>
            </div>
            <div style="position:absolute;right:24px;top:24px;text-align:right;">
              <div style="font-size:20px;color:#3ddc97;font-weight:800;">WEBP / AVIF SLIDER</div>
              <div style="font-size:46px;font-weight:900;color:#3ddc97;">420 KB</div>
            </div>
          </div>
          <div style="margin-top:16px;font-family:Consolas,monospace;font-size:20px;color:${sub >= 1 ? '#3ddc97' : '#cbd5e1'};font-weight:800;text-align:center;">
            ${sub >= 1 ? '🔒 RUNS 100% LOCALLY IN BROWSER (WORKS OFFLINE)' : '97% SMALLER · IDENTICAL VISUAL CLARITY'}
          </div>
        </div>
      </div>`;
    }
    // BOOKMARKS or PAYOFF
    return `<div class="ui-card" style="transform:${cardTransform};padding:26px 30px;text-align:center;">
      <div style="font-family:Consolas,monospace;font-size:22px;color:#f5c542;font-weight:900;margin-bottom:16px;">⭐ BOOKMARK BAR · TOTAL COST: $0.00 / MO</div>
      <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-bottom:22px;">
        ${['ninite.com', 'pairdrop.net', 'photopea.com', 'alternativeto.net', 'squoosh.app'].map(u =>
          `<div style="background:#10251c;border:2px solid #3ddc97;border-radius:12px;padding:16px 8px;font-family:Consolas,monospace;font-size:17px;font-weight:900;color:#3ddc97;">${u}</div>`
        ).join('')}
      </div>
      <div style="display:inline-block;padding:14px 36px;border-radius:14px;background:${scene === 'PAYOFF' ? '#f5c542' : '#3ddc97'};color:#101010;font-weight:900;font-size:24px;">
        ${scene === 'PAYOFF' ? 'FOLLOW FOR THE NEXT ONE ▸' : 'ZERO DOWNLOADS · ZERO PAID TRIALS'}
      </div>
    </div>`;
  }

  window.renderAt = function(t) {
    let turn = TIMELINE[0];
    for (const tr of TIMELINE) { if (t >= tr.start && t < tr.end) { turn = tr; break; } }
    if (t >= TOTAL_DUR) turn = TIMELINE[TIMELINE.length - 1];

    let ph = turn.phrases[0];
    for (const p of turn.phrases) { if (t >= p.start && t < p.end) { ph = p; break; } }
    if (t >= turn.end) ph = turn.phrases[turn.phrases.length - 1];

    const tRel = Math.max(0, t - turn.start);
    const pRel = Math.max(0, t - ph.start);

    // 1. Headline (2-4 mono ALL-CAPS words + active yellow box)
    const words = ph.words;
    const mid = words.length > 2 ? 2 : words.length;
    const mkSpan = (w, i) => `<span class="hw ${i === ph.kw ? 'kw' : ''}">${w}</span>`;
    const hlHtml = words.length > 2
      ? `<div>${words.slice(0, mid).map((w, i) => mkSpan(w, i)).join('')}</div><div>${words.slice(mid).map((w, i) => mkSpan(w, i + mid)).join('')}</div>`
      : `<div>${words.map((w, i) => mkSpan(w, i)).join('')}</div>`;
    if (window.__lastHl !== hlHtml) {
      document.getElementById('headlineInner').innerHTML = hlHtml;
      window.__lastHl = hlHtml;
    }

    // 2. Step + Source
    const stepEl = document.getElementById('stepTag');
    const stepTxt = `<b>${ph.step.split(' · ')[0]}</b>` + (ph.step.includes(' · ') ? ' · ' + ph.step.split(' · ').slice(1).join(' · ') : '');
    if (window.__lastStep !== stepTxt) { stepEl.innerHTML = stepTxt; window.__lastStep = stepTxt; }
    if (window.__lastSrc !== ph.src) { document.getElementById('sourceLine').innerText = ph.src; window.__lastSrc = ph.src; }

    // 3. Stage
    document.getElementById('cardStage').innerHTML = buildSceneHtml(ph.scene, ph.sub || 0, pRel, t);

    // 4. Flow strip (5 nodes lit up cleanly along bottom track)
    const flowIdx = ph.flow || 0;
    const nodePos = [55, 65, 260, 465, 670, 865];
    const targetW = Math.max(0, nodePos[flowIdx] - 55);
    document.getElementById('flowFill').style.width = targetW + 'px';
    const dot = document.getElementById('flowDot');
    dot.style.left = (55 + targetW - 8) + 'px';
    dot.style.display = flowIdx > 0 ? 'block' : 'none';
    for (let n = 1; n <= 5; n++) {
      const el = document.getElementById('fn' + n);
      el.className = 'fnode' + (n < flowIdx ? ' lit' : (n === flowIdx ? ' cur' : ''));
    }

    // 5. Full-page Peter & Stewie overlay (1 character visible at a time, left=Stewie / right=Peter)
    const leftEl = document.getElementById('leftCharImg');   // Peter
    const rightEl = document.getElementById('rightCharImg'); // Stewie
    const slide = easeOutCubic(Math.min(1, tRel / 0.22));
    const bob = Math.sin(t * 7.2) * 8;
    const tilt = Math.sin(t * 5.0) * 1.1;
    if (turn.speaker === 'peter') {
      leftEl.style.transform = `translateX(${1200 * (1 - slide)}px) translateY(${bob}px) scale(0.92) rotate(${tilt}deg)`;
      rightEl.style.transform = 'translateX(-1200px)';
    } else {
      rightEl.style.transform = `translateX(${-1200 * (1 - slide)}px) translateY(${bob}px) scale(0.96) rotate(${tilt}deg)`;
      leftEl.style.transform = 'translateX(1200px)';
    }
  };
</script>
</body>
</html>"""

    html = (
        html.replace("__FONT_URI__", font_uri)
        .replace("__PETER_URI__", peter_uri)
        .replace("__STEWIE_URI__", stewie_uri)
        .replace("__TIMELINE_JSON__", json.dumps(timeline))
        .replace("__TOTAL_DUR__", str(total_dur))
    )
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html, encoding="utf-8")
    return out_html


async def _worker(browser, indices, uri: str, frames_dir: Path, fps: int):
    ctx = await browser.new_context(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    page = await ctx.new_page()
    cdp = await ctx.new_cdp_session(page)
    await page.goto(uri, wait_until="load")
    await page.wait_for_function("() => typeof window.renderAt === 'function'", timeout=30000)
    for idx in indices:
        await page.evaluate(f"window.renderAt({idx / float(fps):.4f})")
        shot = await cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 94, "optimizeForSpeed": True})
        (frames_dir / f"frame_{idx:05d}.jpg").write_bytes(base64.b64decode(shot["data"]))
    await ctx.close()


async def render_all_frames(html_path: Path, frames_dir: Path, total_frames: int, fps: int):
    shutil.rmtree(frames_dir, ignore_errors=True)
    frames_dir.mkdir(parents=True, exist_ok=True)
    uri = html_path.resolve().as_uri()
    all_idx = list(range(total_frames))
    chunk = (total_frames + NUM_WORKERS - 1) // NUM_WORKERS
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=["--allow-file-access-from-files", "--disable-background-timer-throttling", "--no-sandbox", "--disable-dev-shm-usage"],
        )
        try:
            await asyncio.gather(*[
                _worker(browser, all_idx[w * chunk:(w + 1) * chunk], uri, frames_dir, fps)
                for w in range(NUM_WORKERS) if all_idx[w * chunk:(w + 1) * chunk]
            ])
        finally:
            await browser.close()


def main():
    parser = argparse.ArgumentParser(description="5 Free PC Cheat-Code Websites 60fps Video Builder")
    parser.add_argument("--html-only", action="store_true")
    args = parser.parse_args()

    out_dir = ROOT / "final_output"
    out_dir.mkdir(parents=True, exist_ok=True)
    html_path = ROOT / "video-engine" / f"kit_{SLUG}_{FPS}fps.html"

    total_dur, timeline, master_wav = synthesize_or_mock(args.html_only)
    write_exports_meta(timeline, out_dir)
    build_html(total_dur, timeline, html_path)

    if args.html_only:
        print(f"DONE HTML: {html_path} ({total_dur:.2f}s mock)")
        return

    total_frames = int(round(total_dur * FPS))
    frames_dir = ROOT / f"frames_tmp_kit_{SLUG}"
    asyncio.run(render_all_frames(html_path, frames_dir, total_frames, FPS))
    out_mp4 = out_dir / f"{SLUG}_{FPS}fps.mp4"
    m3d.encode_mp4(frames_dir, master_wav, out_mp4, FPS)
    shutil.rmtree(frames_dir, ignore_errors=True)
    print(f"OK: {out_mp4} ({total_dur:.2f}s, {total_frames}f @ {FPS}fps)")


if __name__ == "__main__":
    main()
