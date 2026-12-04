"""
pixel_3d_factory.py — Slow-Mo Pixel-3D Machine Teardown Reels (1080x1920 @ 60 FPS)

Implements the Slow-Mo Pixel Machine architecture:
  - Internal 270x480 Three.js render target -> 4-band toon lighting, 4x4 Bayer ordered dithering,
    WORKSHOP palette quantization, and 1-internal-pixel #0c0b22 outline pass -> exact 4x nearest upscale
  - 270x480 pixel-grid UI HUD (speed badge, 12-bar progress meter, green LCD RPM readout,
    hazard-stripe title plate, red chapter badges, 3D-tracked leader-line tags, x2 FASTER! event, REAL SPEED stamp)
  - 120 BPM upbeat chiptune-funk loop synthesized deterministically (zero VO, seamless loop back to frame 0)

Usage:
  py -3.14 pixel_3d_factory.py --job jobs/pixel_fan_demo.json
"""

import argparse
import asyncio
import base64
import json
import math
import shutil
import struct
import subprocess
import wave
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent
THREE_URI = (ROOT / ".favstash-studio" / "runtime" / "node_modules" / "three" / "build" / "three.module.min.js").resolve().as_uri()
FPS = 60
NUM_WORKERS = 10


def synthesize_120bpm_track(out_wav: Path, bpm: float = 120.0, bars: int = 12):
    """Synthesize a seamless 12-bar 120 BPM chiptune-funk instrumental with beat SFX."""
    sr = 48000
    beat_sec = 60.0 / bpm
    total_dur = bars * 4 * beat_sec
    n_samples = int(round(total_dur * sr))
    out_wav.parent.mkdir(parents=True, exist_ok=True)

    bass_notes = [110.0, 110.0, 130.81, 146.83, 110.0, 110.0, 164.81, 146.83]
    arp_notes = [440.0, 523.25, 659.25, 783.99, 659.25, 523.25, 440.0, 392.0]

    frames = bytearray()
    for i in range(n_samples):
        t = i / sr
        beat_f = t / beat_sec
        beat_idx = int(beat_f)
        beat_pos = beat_f - beat_idx
        sub_idx = int(t / (beat_sec * 0.5))
        sub_pos = (t / (beat_sec * 0.5)) - sub_idx

        # Punchy kick on every beat
        kick_f = 150.0 * math.exp(-beat_pos * 18.0) + 46.0
        kick = math.sin(2 * math.pi * kick_f * (beat_pos * beat_sec)) * math.exp(-beat_pos * 11.0) * 0.55

        # Crisp clap/snare on beats 2 & 4
        snare = 0.0
        if beat_idx % 2 == 1 and beat_pos < 0.35:
            noise = math.sin(i * 12.9898) * 43758.5453
            noise = (noise - math.floor(noise)) * 2 - 1
            snare = noise * math.exp(-beat_pos * 22.0) * 0.24

        # Tight hi-hat on off-beats
        hat = 0.0
        if sub_idx % 2 == 1 and sub_pos < 0.15:
            nz = math.sin(i * 78.233) * 19341.1
            hat = ((nz - math.floor(nz)) * 2 - 1) * math.exp(-sub_pos * 34.0) * 0.11

        # Funky bassline on 8th notes
        b_hz = bass_notes[sub_idx % len(bass_notes)]
        bass_wave = 1.0 if math.sin(2 * math.pi * b_hz * t) >= 0 else -1.0
        bass = bass_wave * math.exp(-sub_pos * 4.5) * 0.16

        # Bright chiptune arpeggio
        a_hz = arp_notes[(sub_idx + (beat_idx // 4)) % len(arp_notes)]
        arp_wave = math.sin(2 * math.pi * a_hz * t) + 0.35 * math.sin(4 * math.pi * a_hz * t)
        arp = arp_wave * math.exp(-sub_pos * 7.5) * 0.11

        # Subtle rising sweep on bar 10-11 before REAL SPEED slam (bar 10 b3 = beat 42)
        riser = 0.0
        if 38 <= beat_f < 42:
            rp = (beat_f - 38) / 4.0
            riser = math.sin(2 * math.pi * (240 + 780 * rp) * t) * 0.12 * rp

        val = max(-0.92, min(0.92, kick + snare + hat + bass + arp + riser))
        s16 = int(val * 32767)
        frames += struct.pack("<hh", s16, s16)

    raw_wav = out_wav.with_name(out_wav.stem + "_raw.wav")
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(frames)

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(raw_wav),
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=5",
        str(out_wav),
    ], check=True)
    raw_wav.unlink(missing_ok=True)
    return total_dur


def build_html(job: dict, total_dur: float, out_html: Path) -> Path:
    """Build self-contained 270x480->1080x1920 Pixel-3D PC Cooling Fan Teardown engine."""
    template = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>__TITLE__</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: #000; display: flex; justify-content: center; align-items: center; min-height: 100vh; overflow: hidden; }
    #outCanvas { width: 1080px; height: 1920px; display: block; image-rendering: pixelated; }
  </style>
</head>
<body>
  <canvas id="outCanvas" width="1080" height="1920"></canvas>
  <script type="module">
    import * as THREE from "__THREE_URI__";

    const JOB = __JOB_JSON__;
    const BPM = JOB.bpm || 120.0;
    const PW = 270, PH = 480;

    // Measured WORKSHOP palette (RGB triplets)
    const PALETTE = [
      [9, 17, 45],     // #09112d deep navy
      [17, 15, 41],    // #110f29 bg mid
      [27, 26, 51],    // #1b1a33 bg light
      [43, 42, 63],    // #2b2a3f dark slate
      [74, 76, 107],   // #4a4c6b mid slate
      [105, 113, 148], // #697194 steel
      [144, 166, 209], // #90a6d1 light steel
      [63, 73, 106],   // #3f496a dark steel
      [252, 193, 33],  // #fcc121 yellow
      [252, 219, 97],  // #fcdb61 light yellow
      [254, 245, 221], // #fef5dd cream
      [196, 82, 68],   // #c45244 red
      [253, 166, 106], // #fda66a copper light
      [219, 156, 104], // #db9c68 copper mid
      [86, 136, 179],  // #5688b3 blue
      [192, 215, 220], // #c0d7dc ice
      [143, 240, 201], // #8ff0c9 lcd green
      [12, 11, 34],    // #0c0b22 outline
    ];
    const BAYER4 = [
      0, 8, 2, 10,
      12, 4, 14, 6,
      3, 11, 1, 9,
      15, 7, 13, 5,
    ];

    function nearestColor(r, g, b) {
      let best = PALETTE[0], bestD = 1e9;
      for (let i = 0; i < PALETTE.length; i++) {
        const p = PALETTE[i];
        const d = (r - p[0]) * (r - p[0]) + (g - p[1]) * (g - p[1]) + (b - p[2]) * (b - p[2]);
        if (d < bestD) { bestD = d; best = p; }
      }
      return best;
    }

    function clamp01(x) { return Math.max(0, Math.min(1, x)); }
    function easeOutBack(x) { const t = clamp01(x), c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); }
    function easeInOutCubic(x) { const t = clamp01(x); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }

    // Offscreen 270x480 WebGL target + 2D pixel composition buffers
    const glCanvas = document.createElement('canvas');
    glCanvas.width = PW; glCanvas.height = PH;
    const renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: false, alpha: true, preserveDrawingBuffer: true });
    renderer.setSize(PW, PH, false);
    renderer.setPixelRatio(1);

    const pixCanvas = document.createElement('canvas');
    pixCanvas.width = PW; pixCanvas.height = PH;
    const pctx = pixCanvas.getContext('2d', { willReadFrequently: true });

    const glReadCanvas = document.createElement('canvas');
    glReadCanvas.width = PW; glReadCanvas.height = PH;
    const rctx = glReadCanvas.getContext('2d', { willReadFrequently: true });

    const outCanvas = document.getElementById('outCanvas');
    const octx = outCanvas.getContext('2d');
    octx.imageSmoothingEnabled = false;

    // --- THREE.JS PC COOLING FAN RIG ---
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(34, PW / PH, 0.1, 50);

    // 4-step cel/toon gradient map
    const gradData = new Uint8Array([70, 145, 210, 255]);
    const toonGrad = new THREE.DataTexture(gradData, 4, 1, THREE.RedFormat);
    toonGrad.minFilter = THREE.NearestFilter; toonGrad.magFilter = THREE.NearestFilter; toonGrad.needsUpdate = true;

    scene.add(new THREE.AmbientLight(0xffffff, 0.55));
    const key = new THREE.DirectionalLight(0xfff5dd, 1.9);
    key.position.set(-4, 6, 5);
    scene.add(key);

    function toonMat(hex, opts = {}) {
      return new THREE.MeshToonMaterial({ color: hex, gradientMap: toonGrad, ...opts });
    }

    const fanRoot = new THREE.Group();
    scene.add(fanRoot);

    // Outer Shroud Frame (4 bars forming square frame + cylindrical tunnel)
    const frameMat = toonMat(0x2b2a3f, { transparent: true, opacity: 1.0 });
    const frameGroup = new THREE.Group();
    const barGeoH = new THREE.BoxGeometry(2.5, 0.24, 0.72);
    const barGeoV = new THREE.BoxGeometry(0.24, 2.5, 0.72);
    [1.13, -1.13].forEach(y => { const m = new THREE.Mesh(barGeoH, frameMat); m.position.y = y; frameGroup.add(m); });
    [1.13, -1.13].forEach(x => { const m = new THREE.Mesh(barGeoV, frameMat); m.position.x = x; frameGroup.add(m); });
    const ringCasing = new THREE.Mesh(new THREE.CylinderGeometry(1.08, 1.08, 0.68, 20, 1, true), toonMat(0x3f496a, { side: THREE.DoubleSide, transparent: true, opacity: 1.0 }));
    ringCasing.rotation.x = Math.PI / 2;
    frameGroup.add(ringCasing);
    fanRoot.add(frameGroup);

    // Internal Stator: 4 copper coils + red/blue ring magnet
    const statorGroup = new THREE.Group();
    const coilMat = toonMat(0xfda66a);
    const coreMat = toonMat(0x90a6d1);
    for (let i = 0; i < 4; i++) {
      const a = (i * Math.PI) / 2;
      const coil = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.30, 10), coilMat);
      coil.rotation.x = Math.PI / 2;
      coil.position.set(Math.cos(a) * 0.26, Math.sin(a) * 0.26, -0.05);
      statorGroup.add(coil);
    }
    const magRed = new THREE.Mesh(new THREE.TorusGeometry(0.46, 0.08, 8, 18, Math.PI), toonMat(0xc45244));
    const magBlue = new THREE.Mesh(new THREE.TorusGeometry(0.46, 0.08, 8, 18, Math.PI), toonMat(0x5688b3));
    magBlue.rotation.z = Math.PI;
    statorGroup.add(magRed); statorGroup.add(magBlue);
    fanRoot.add(statorGroup);

    // Fluid Dynamic Bearing + Steel Shaft
    const bearingGroup = new THREE.Group();
    const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.95, 10), coreMat);
    shaft.rotation.x = Math.PI / 2;
    bearingGroup.add(shaft);
    const sleeve = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.42, 12), toonMat(0xfcc121));
    sleeve.rotation.x = Math.PI / 2;
    sleeve.position.z = -0.15;
    bearingGroup.add(sleeve);
    fanRoot.add(bearingGroup);

    // Rotor Hub + 7 Curved Yellow/Steel Blades
    const rotorGroup = new THREE.Group();
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.44, 14), toonMat(0xfcc121));
    hub.rotation.x = Math.PI / 2;
    rotorGroup.add(hub);
    const bladeGeo = new THREE.BoxGeometry(0.66, 0.18, 0.06);
    for (let b = 0; b < 7; b++) {
      const pivot = new THREE.Group();
      pivot.rotation.z = (b * Math.PI * 2) / 7;
      const blade = new THREE.Mesh(bladeGeo, toonMat(0xfcdb61));
      blade.position.set(0.68, 0, 0.04);
      blade.rotation.x = 0.55;
      pivot.add(blade);
      rotorGroup.add(pivot);
    }
    fanRoot.add(rotorGroup);

    // Anchors for 3D-tracked leader lines
    const anchorCoils = new THREE.Object3D(); anchorCoils.position.set(0.28, 0.28, 0.1); statorGroup.add(anchorCoils);
    const anchorMagnet = new THREE.Object3D(); anchorMagnet.position.set(-0.46, 0.0, 0.1); statorGroup.add(anchorMagnet);
    const anchorBlade = new THREE.Object3D(); anchorBlade.position.set(0.76, 0.35, 0.25); rotorGroup.add(anchorBlade);
    const anchorBearing = new THREE.Object3D(); anchorBearing.position.set(0.0, -0.15, -0.15); bearingGroup.add(anchorBearing);

    function project270(obj) {
      const v = new THREE.Vector3();
      obj.getWorldPosition(v);
      v.project(camera);
      return [Math.round((v.x * 0.5 + 0.5) * PW), Math.round((-v.y * 0.5 + 0.5) * PH)];
    }

    // --- PIXEL-PERFECT 270x480 UI HELPERS ---
    function drawBox(g, x, y, w, h, fill, border, lw = 1) {
      g.fillStyle = fill; g.fillRect(x, y, w, h);
      if (border) { g.strokeStyle = border; g.lineWidth = lw; g.strokeRect(x + 0.5, y + 0.5, w - 1, h - 1); }
    }
    function drawLabel(g, x, y, text, color = '#09112d', size = 8, align = 'left') {
      g.fillStyle = color;
      g.font = `bold ${size}px Consolas, "Courier New", monospace`;
      g.textAlign = align; g.textBaseline = 'middle';
      g.fillText(text, x, y);
    }
    function drawTagLeader(g, ax, ay, tx, ty, label) {
      g.strokeStyle = '#fef5dd'; g.lineWidth = 1;
      g.beginPath(); g.moveTo(ax, ay); g.lineTo(tx, ty); g.stroke();
      g.fillStyle = '#fcc121'; g.fillRect(ax - 1, ay - 1, 3, 3);
      const w = Math.max(36, label.length * 5 + 8);
      const bx = tx < ax ? tx - w : tx;
      drawBox(g, bx, ty - 6, w, 12, '#fef5dd', '#0c0b22');
      drawLabel(g, bx + w / 2, ty + 0.5, label, '#09112d', 7, 'center');
    }

    // Deterministic machineTime integral so every speed doubling is physically smooth and loops cleanly
    const SEGMENTS = [
      { b0: 0,  b1: 4,  slow: 1,   label: 'REAL SPEED',  meter: 12 }, // Bar 1
      { b0: 4,  b1: 5,  slow: 2,   label: '2x SLOWER',   meter: 10 },
      { b0: 5,  b1: 6,  slow: 4,   label: '4x SLOWER',   meter: 8 },
      { b0: 6,  b1: 7,  slow: 16,  label: '16x SLOWER',  meter: 5 },
      { b0: 7,  b1: 8,  slow: 64,  label: '64x SLOW',    meter: 2 },
      { b0: 8,  b1: 16, slow: 64,  label: '64x SLOW',    meter: 2 }, // Ch 1
      { b0: 16, b1: 24, slow: 32,  label: '32x SLOWER',  meter: 4 }, // Ch 2 (x2 faster)
      { b0: 24, b1: 32, slow: 16,  label: '16x SLOWER',  meter: 6 }, // Ch 3 (x2 faster)
      { b0: 32, b1: 36, slow: 8,   label: '8x SLOWER',   meter: 8 }, // All together
      { b0: 36, b1: 40, slow: 4,   label: '4x SLOWER',   meter: 10 }, // Payoff
      { b0: 40, b1: 42, slow: 2,   label: '2x SLOWER',   meter: 11 }, // Ramp
      { b0: 42, b1: 48, slow: 1,   label: 'REAL SPEED',  meter: 12 }, // Real speed + loop
    ];

    function getMachineAngle(beatF) {
      let angle = 0;
      const baseOmega = Math.PI * 2; // 1 rev per beat at 1x -> wraps exact 2*PI multiple over 48 beats!
      for (const s of SEGMENTS) {
        if (beatF <= s.b0) break;
        const db = Math.min(beatF, s.b1) - s.b0;
        angle += db * (baseOmega / s.slow);
      }
      return angle;
    }

    function getSegment(beatF) {
      for (const s of SEGMENTS) if (beatF >= s.b0 && beatF < s.b1) return s;
      return SEGMENTS[SEGMENTS.length - 1];
    }

    window.renderAt = function(t) {
      const beatF = (t * BPM) / 60.0;
      const seg = getSegment(beatF);
      const isX2Event = [16, 24, 32, 40].some(b => beatF >= b && beatF < b + 0.75);

      // 1) Background (Workshop deep navy + concentric rings at 270x480)
      const bg = pctx.createLinearGradient(0, 0, 0, PH);
      bg.addColorStop(0, '#09112d'); bg.addColorStop(1, '#110f29');
      pctx.fillStyle = bg; pctx.fillRect(0, 0, PW, PH);
      pctx.strokeStyle = '#1b1a33'; pctx.lineWidth = 1;
      [55, 92, 130].forEach(r => { pctx.beginPath(); pctx.arc(135, 260, r, 0, Math.PI * 2); pctx.stroke(); });

      // 2) Camera + Fan State driven by beatF
      let camZ = 4.9, camX = 0, camY = 0.25, rotY = -0.35 + Math.sin((beatF / 48) * Math.PI * 2) * 0.15;
      let explodeZ = 0, xray = false;
      if (beatF >= 4 && beatF < 8) {
        const p = easeInOutCubic((beatF - 4) / 4);
        camZ = 4.9 - 1.3 * p;
      } else if (beatF >= 8 && beatF < 16) {
        camZ = 3.6; xray = true; explodeZ = 0.65 * easeOutBack((beatF - 8) / 1.0);
      } else if (beatF >= 16 && beatF < 24) {
        camZ = 3.9; rotY = -0.58; xray = true; explodeZ = 0.95;
      } else if (beatF >= 24 && beatF < 32) {
        camZ = 3.5; rotY = 0.55; xray = true; explodeZ = 0.85;
      } else if (beatF >= 32 && beatF < 40) {
        camZ = 4.6; rotY = -0.42 + (beatF - 32) * 0.08; xray = true; explodeZ = 0.55;
      } else if (beatF >= 40) {
        const p = easeInOutCubic((beatF - 42) / 6);
        camZ = 4.6 + 0.3 * p;
        rotY = -0.35 + Math.sin((beatF / 48) * Math.PI * 2) * 0.15;
        xray = beatF < 42;
      }

      frameMat.opacity = xray ? 0.24 : 1.0;
      ringCasing.material.opacity = xray ? 0.22 : 1.0;
      rotorGroup.position.z = explodeZ;
      rotorGroup.position.x = -explodeZ * 0.72;
      bearingGroup.position.z = -explodeZ * 0.55;
      bearingGroup.position.x = explodeZ * 0.35;
      rotorGroup.rotation.z = -getMachineAngle(beatF);

      camera.position.set(camX, camY, camZ);
      camera.lookAt(0, 0.05, 0);
      fanRoot.rotation.y = rotY;
      fanRoot.rotation.x = 0.22;

      renderer.render(scene, camera);

      // 3) 4x4 Bayer Dither + Palette Quantize + 1px Dark Outline on 270x480 buffer
      rctx.clearRect(0, 0, PW, PH);
      rctx.drawImage(glCanvas, 0, 0);
      const glImg = rctx.getImageData(0, 0, PW, PH);
      const gd = glImg.data;
      const bgImg = pctx.getImageData(0, 0, PW, PH);
      const bd = bgImg.data;

      for (let y = 0; y < PH; y++) {
        for (let x = 0; x < PW; x++) {
          const i = (y * PW + x) * 4;
          const a = gd[i + 3];
          if (a < 32) continue;
          // 1px dark silhouette outline if neighbor is transparent
          const edge = (x === 0 || x === PW - 1 || y === 0 || y === PH - 1 ||
            gd[i - 4 + 3] < 32 || gd[i + 4 + 3] < 32 || gd[i - PW * 4 + 3] < 32 || gd[i + PW * 4 + 3] < 32);
          if (edge) {
            bd[i] = 12; bd[i + 1] = 11; bd[i + 2] = 34; bd[i + 3] = 255;
          } else {
            const dither = (BAYER4[(y & 3) * 4 + (x & 3)] - 7.5) * 2.2;
            const c = nearestColor(
              Math.max(0, Math.min(255, gd[i] + dither)),
              Math.max(0, Math.min(255, gd[i + 1] + dither)),
              Math.max(0, Math.min(255, gd[i + 2] + dither))
            );
            bd[i] = c[0]; bd[i + 1] = c[1]; bd[i + 2] = c[2]; bd[i + 3] = 255;
          }
        }
      }
      pctx.putImageData(bgImg, 0, 0);

      // Real-speed yellow motion ring arc around rotor when fast
      if (seg.slow <= 2) {
        pctx.strokeStyle = '#fcdb61'; pctx.lineWidth = 2;
        pctx.beginPath(); pctx.arc(135, 250, 56, beatF * 4, beatF * 4 + Math.PI * 1.1); pctx.stroke();
      }

      // 4) 270x480 Pixel UI HUD + Titles + Leader Tags
      // Top HUD
      if (isX2Event) {
        drawBox(pctx, 10, 16, 78, 16, '#fcdb61', '#0c0b22');
        drawLabel(pctx, 49, 24, 'x2 FASTER!', '#c45244', 8, 'center');
        pctx.strokeStyle = '#fef5dd'; pctx.lineWidth = 1;
        const ringR = 30 + ((beatF % 1) * 90);
        pctx.beginPath(); pctx.arc(135, 250, ringR, 0, Math.PI * 2); pctx.stroke();
      } else {
        drawBox(pctx, 10, 16, 78, 16, '#fcc121', '#0c0b22');
        drawBox(pctx, 10, 16, 8, 16, '#c45244', '#0c0b22');
        drawLabel(pctx, 52, 24, seg.label, '#09112d', 7, 'center');
      }
      // 12-bar progress meter
      drawBox(pctx, 94, 14, 72, 20, '#110f29', '#4a4c6b');
      for (let m = 0; m < 12; m++) {
        const mh = 4 + Math.floor((m / 11) * 10);
        drawBox(pctx, 98 + m * 5, 31 - mh, 3, mh, m < seg.meter ? '#fcc121' : '#3f496a', null);
      }
      // RPM LCD readout
      const rpm = Math.max(1, Math.round(2400 / seg.slow));
      drawLabel(pctx, 210, 11, 'FAN RPM', '#fef5dd', 6, 'center');
      drawBox(pctx, 174, 16, 76, 16, '#8ff0c9', '#0c0b22');
      drawLabel(pctx, 212, 24, String(rpm).padStart(5, '0'), '#09112d', 9, 'center');
      drawBox(pctx, 250, 16, 10, 16, '#fcc121', '#0c0b22');

      // Title / Chapter Banner (type-on)
      let titleText = '', subText = '', chapNum = 0;
      let tLocal = 0;
      if (beatF < 4 || beatF >= 44) {
        titleText = 'HOW DOES A PC FAN WORK?'; subText = '2,400 RPM · QUIET AIRFLOW';
        tLocal = beatF < 4 ? beatF : (beatF - 44);
      } else if (beatF < 8) {
        titleText = 'TOO FAST TO SEE'; subText = 'SLOWING DOWN TO 64X'; tLocal = beatF - 4;
      } else if (beatF < 16) {
        chapNum = 1; titleText = 'WHAT SPINS IT?'; subText = beatF >= 12 ? 'COILS PUSH A MAGNET' : ''; tLocal = beatF - 8;
      } else if (beatF < 24) {
        chapNum = 2; titleText = 'WHY CURVED BLADES?'; subText = beatF >= 20 ? 'SCOOPS & PRESSURIZES AIR' : ''; tLocal = beatF - 16;
      } else if (beatF < 32) {
        chapNum = 3; titleText = 'HOW SO QUIET?'; subText = beatF >= 28 ? 'FLUID FILM BEARING' : ''; tLocal = beatF - 24;
      } else if (beatF < 36) {
        titleText = 'ALL TOGETHER'; subText = 'MAGNET + COILS + FLUID'; tLocal = beatF - 32;
      } else if (beatF < 40) {
        titleText = 'NO AIRFLOW = OVERHEAT'; subText = 'CPU THROTTLES AT 100 C'; tLocal = beatF - 36;
      } else {
        titleText = '40 TURNS A SECOND'; subText = 'EZ_PETER HARDWARE'; tLocal = beatF - 40;
      }

      if (titleText) {
        drawBox(pctx, 22, 48, 226, 22, '#fef5dd', '#0c0b22');
        // Hazard stripes on ends
        drawBox(pctx, 22, 48, 8, 22, '#fcc121', '#0c0b22');
        drawBox(pctx, 240, 48, 8, 22, '#fcc121', '#0c0b22');
        const chars = Math.min(titleText.length, Math.floor(tLocal * 22) + 2);
        drawLabel(pctx, 135, 59, titleText.slice(0, chars), '#09112d', 8, 'center');
        if (chapNum > 0) {
          drawBox(pctx, 16, 44, 14, 14, '#c45244', '#0c0b22');
          drawLabel(pctx, 23, 51, String(chapNum), '#fef5dd', 8, 'center');
        }
      }
      if (subText) {
        drawBox(pctx, 42, 74, 186, 14, '#c45244', '#0c0b22');
        drawLabel(pctx, 135, 81, subText, '#fef5dd', 7, 'center');
      }

      // 3D-tracked leader labels per chapter
      if (beatF >= 9 && beatF < 16) {
        const [cx, cy] = project270(anchorCoils); drawTagLeader(pctx, cx, cy, 200, 150, 'COILS');
        const [mx, my] = project270(anchorMagnet); drawTagLeader(pctx, mx, my, 64, 345, 'MAGNET');
      } else if (beatF >= 17 && beatF < 24) {
        const [bx, by] = project270(anchorBlade); drawTagLeader(pctx, bx, by, 210, 170, 'BLADE');
      } else if (beatF >= 25 && beatF < 32) {
        const [rx, ry] = project270(anchorBearing); drawTagLeader(pctx, rx, ry, 72, 360, 'BEARING');
      } else if (beatF >= 32 && beatF < 36) {
        const [cx, cy] = project270(anchorCoils); drawTagLeader(pctx, cx, cy, 200, 150, 'COILS');
        const [bx, by] = project270(anchorBlade); drawTagLeader(pctx, bx, by, 210, 340, 'BLADE');
        const [rx, ry] = project270(anchorBearing); drawTagLeader(pctx, rx, ry, 65, 345, 'BEARING');
      }

      // REAL SPEED stamp + 2-frame flash at beat 42
      if (beatF >= 42 && beatF < 42.14) {
        pctx.fillStyle = '#fef5dd'; pctx.fillRect(0, 0, PW, PH);
      } else if (beatF >= 42.14 && beatF < 44) {
        drawBox(pctx, 78, 378, 114, 24, '#c45244', '#0c0b22');
        drawLabel(pctx, 135, 390, 'REAL SPEED', '#fef5dd', 10, 'center');
      }

      // 5) Exact 4x Nearest-Neighbour Upscale to 1080x1920
      octx.clearRect(0, 0, 1080, 1920);
      octx.drawImage(pixCanvas, 0, 0, 1080, 1920);
    };
  </script>
</body>
</html>"""

    html_str = (
        template
        .replace("__TITLE__", job.get("title", "Pixel 3D Explainer"))
        .replace("__THREE_URI__", THREE_URI)
        .replace("__JOB_JSON__", json.dumps(job))
    )
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html_str, encoding="utf-8")
    return out_html


async def _cdp_worker(browser, indices, uri: str, frames_dir: Path, fps: int):
    ctx = await browser.new_context(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    page = await ctx.new_page()
    cdp = await ctx.new_cdp_session(page)
    await page.goto(uri, wait_until="load")
    for idx in indices:
        await page.evaluate(f"window.renderAt({idx / float(fps):.4f})")
        shot = await cdp.send("Page.captureScreenshot", {"format": "png"})
        (frames_dir / f"frame_{idx:05d}.png").write_bytes(base64.b64decode(shot["data"]))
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
            args=["--allow-file-access-from-files", "--disable-background-timer-throttling", "--no-sandbox"],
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
        ["-c:v", "h264_amf", "-quality", "speed", "-rc", "cqp", "-qp_i", "18", "-qp_p", "18", "-pix_fmt", "yuv420p"]
        if "h264_amf" in encoders
        else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p"]
    )
    subprocess.run([
        "ffmpeg", "-y", "-r", str(fps),
        "-i", str(frames_dir / "frame_%05d.png"),
        "-i", str(wav_path),
        *vcodec,
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", str(out_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    parser = argparse.ArgumentParser(description="Pixel-3D Hardware Teardown Factory")
    parser.add_argument("--job", required=True)
    parser.add_argument("--html-only", action="store_true")
    args = parser.parse_args()

    job = json.loads(Path(args.job).read_text(encoding="utf-8"))
    slug = job["slug"]
    bpm = float(job.get("bpm", 120.0))
    bars = int(job.get("bars", 12))
    fps = int(job.get("fps", FPS))
    total_dur = bars * 4 * (60.0 / bpm)

    out_dir = Path(job.get("output_dir", str(ROOT / "final_output")))
    audio_dir = ROOT / "audio" / "pixel3d"
    html_path = ROOT / "video-engine" / f"pixel_{slug}.html"
    build_html(job, total_dur, html_path)

    if args.html_only:
        print(f"DONE: HTML preview built at {html_path}")
        return

    music_wav = audio_dir / f"music_{slug}.wav"
    synthesize_120bpm_track(music_wav, bpm=bpm, bars=bars)

    total_frames = int(round(total_dur * fps))
    frames_dir = ROOT / f"frames_tmp_px_{slug}"
    asyncio.run(render_frames(html_path, frames_dir, total_frames, fps))
    out_mp4 = out_dir / f"{slug}_{fps}fps.mp4"
    encode_mp4(frames_dir, music_wav, out_mp4, fps)
    shutil.rmtree(frames_dir, ignore_errors=True)
    print(f"OK: {out_mp4} ({total_dur:.2f}s, {total_frames}f @ {fps}fps)")


if __name__ == "__main__":
    main()
