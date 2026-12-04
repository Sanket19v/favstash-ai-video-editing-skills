import json
from pathlib import Path

CAPTIONS_PATH = Path("E:/Ez_peter/video-engine/ps_geo_captions.json")
INDEX_PATH = Path("E:/Ez_peter/screens_v2/index.json")
OUT_HTML = Path("E:/Ez_peter/video-engine/peter_stewie_geolocation_v2.html")

with open(INDEX_PATH, "r", encoding="utf-8") as f:
    screens_v2 = {s["filename"]: s for s in json.load(f).get("screens", [])}

SCENE_META = [
    {"id": "hook_radar", "step_label": "🚨 PRIVACY ALERT", "scene_title": "Windows Tracks Your GPS 24/7?!", "breadcrumbs": ["Windows 11", "lfsvc", "Live GPS Tracking"], "motion_graphic": "📡 LIVE GPS RADAR SWEEP", "mode": "mock", "mock_kind": "gps_radar", "screen_file": None, "target_kw": None, "badge": None},
    {"id": "stewie_threat", "step_label": "HIDDEN SERVICE: LFSVC", "scene_title": "Kill Geolocation Service Now", "breadcrumbs": ["Geolocation Service", "Background", "Kill Switch"], "motion_graphic": "🛡️ PRIVACY THREAT METER", "mode": "mock", "mock_kind": "threat_meter", "screen_file": None, "target_kw": None, "badge": None},
    {"id": "peter_keycaps", "step_label": "STEP 01 · SHORTCUT", "scene_title": "Press Win + R", "breadcrumbs": ["Keyboard", "Win + R", "Run Dialog"], "motion_graphic": "⌨️ 3D KEYCAP PRESS: WIN + R", "mode": "mock", "mock_kind": "win_r_keycaps", "screen_file": None, "target_kw": None, "badge": None},
    {"id": "stewie_run", "step_label": "STEP 01 · RUN COMMAND", "scene_title": "Open services.msc", "breadcrumbs": ["Win + R", "services.msc", "OK"], "motion_graphic": "⚡ RUN DIALOG · 1.45× ZOOM", "mode": "screenshot", "mock_kind": None, "screen_file": "run__services-msc.png", "target_kw": "services.msc", "badge": None},
    {"id": "stewie_find", "step_label": "STEP 02 · LOCATE SERVICE", "scene_title": "Find Geolocation Service", "breadcrumbs": ["Services", "Geolocation Service", "Running"], "motion_graphic": "🔍 TARGET LOCKED · DOUBLE-CLICK", "mode": "screenshot", "mock_kind": None, "screen_file": "services__geolocation-running.png", "target_kw": "Geolocation", "badge": None},
    {"id": "stewie_stop", "step_label": "STEP 03 · STOP PROCESS", "scene_title": "Click Stop Immediately", "breadcrumbs": ["Properties", "Service status", "Stop"], "motion_graphic": "🛑 RUNNING → STOPPED", "mode": "screenshot", "mock_kind": None, "screen_file": "services__geolocation-properties-stop.png", "target_kw": "Stop", "badge": "🛑 STATUS: STOPPED"},
    {"id": "stewie_disable", "step_label": "STEP 04 · DISABLE STARTUP", "scene_title": "Set Startup Type to Disabled", "breadcrumbs": ["Startup type", "Disabled", "Apply & OK"], "motion_graphic": "🔒 MANUAL → DISABLED", "mode": "screenshot", "mock_kind": None, "screen_file": "services__geolocation-startup-disabled.png", "target_kw": "Disabled", "badge": "🔒 STARTUP: DISABLED"},
    {"id": "outro_peter", "step_label": "PRIVACY LOCKED", "scene_title": "Tracking Officially Dead!", "breadcrumbs": ["Geolocation Service", "Disabled", "Follow for More"], "motion_graphic": "✅ PRIVACY LOCKED · FOLLOW", "mode": "screenshot", "mock_kind": None, "screen_file": "services__geolocation-disabled.png", "target_kw": "Geolocation", "badge": "✅ PRIVACY LOCKED"}
]

def find_rect(filename, kw):
    if not filename or not kw or filename not in screens_v2:
        return None
    for el in screens_v2[filename].get("ui_elements", []):
        if kw.lower() in el.get("text", "").lower():
            return {"x": el["x"], "y": el["y"], "w": el["w"], "h": el["h"]}
    return None

def build():
    with open(CAPTIONS_PATH, "r", encoding="utf-8") as f:
        cap = json.load(f)

    scenes = []
    for idx, meta in enumerate(SCENE_META):
        tr = cap["turn_ranges"][idx]
        scenes.append({
            **meta,
            "index": idx,
            "speaker": tr["speaker"],
            "start": tr["start"],
            "end": tr["end"],
            "target_rect": find_rect(meta["screen_file"], meta["target_kw"])
        })

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Geolocation Privacy - Peter & Stewie 60FPS</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-font-smoothing: antialiased; }}
    body {{
      background: #000; display: flex; justify-content: center; align-items: center;
      min-height: 100vh; font-family: 'Segoe UI Variable Display', 'Segoe UI', Inter, sans-serif; overflow: hidden;
    }}
    #stage {{ position: relative; width: 1080px; height: 1920px; background: #000; overflow: hidden; }}
    #minecraftBg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 1; filter: brightness(0.84); }}

    #topArea {{ position: absolute; top: 40px; left: 40px; width: 1000px; display: flex; flex-direction: column; align-items: center; z-index: 20; }}
    #progressBar {{ width: 100%; height: 9px; display: flex; gap: 4px; margin-bottom: 16px; }}
    .prog-seg {{ flex: 1; height: 100%; background: rgba(255,255,255,0.25); border-radius: 4px; overflow: hidden; }}
    .prog-fill {{ width: 0%; height: 100%; background: #38bdf8; box-shadow: 0 0 10px #38bdf8; }}
    #pillTag {{ background: rgba(0,0,0,0.8); backdrop-filter: blur(14px); color: #fff; font-size: 18px; font-weight: 800; letter-spacing: 2px; padding: 5px 22px; border-radius: 20px; margin-bottom: 8px; border: 1px solid rgba(255,255,255,0.2); }}
    #stepLabel {{ color: #38bdf8; font-size: 24px; font-weight: 900; letter-spacing: 3px; text-transform: uppercase; margin-bottom: 4px; text-shadow: 0 2px 12px rgba(0,0,0,0.95); }}
    #sceneTitle {{ font-size: 44px; font-weight: 900; text-align: center; line-height: 1.1; margin-bottom: 10px; color: #fff; text-shadow: 0 4px 18px rgba(0,0,0,0.95); }}
    #breadcrumb {{ display: flex; align-items: center; justify-content: center; gap: 8px; background: rgba(15,23,42,0.85); backdrop-filter: blur(12px); padding: 6px 20px; border-radius: 20px; border: 1px solid rgba(255,255,255,0.2); }}
    .path-token {{ background: rgba(255,255,255,0.18); color: #fff; padding: 2px 12px; border-radius: 8px; font-size: 18px; font-weight: 800; }}
    .path-arrow {{ color: #38bdf8; font-size: 18px; }}
    .path-action {{ background: #4f46e5; color: #fff; padding: 2px 14px; border-radius: 8px; font-size: 18px; font-weight: 800; box-shadow: 0 2px 12px rgba(79,70,229,0.7); }}

    #showcaseContainer {{ position: absolute; top: 245px; left: 40px; width: 1000px; height: 700px; z-index: 10; display: flex; align-items: center; justify-content: center; }}
    .showcase-card {{ width: 100%; height: 100%; background: rgba(248,250,252,0.96); border-radius: 30px; border: 2.5px solid rgba(255,255,255,0.9); box-shadow: 0 30px 70px rgba(0,0,0,0.68), 0 0 40px rgba(79,70,229,0.28); overflow: hidden; display: flex; flex-direction: column; }}
    .card-header {{ height: 52px; background: #fff; border-bottom: 1.5px solid #e2e8f0; display: flex; align-items: center; justify-content: space-between; padding: 0 24px; flex-shrink: 0; }}
    .card-dots {{ display: flex; gap: 9px; }}
    .card-dot {{ width: 13px; height: 13px; border-radius: 50%; }}
    .card-title-text {{ color: #475569; font-size: 16px; font-weight: 800; letter-spacing: 1.2px; text-transform: uppercase; }}
    .card-badge {{ padding: 4px 14px; border-radius: 10px; font-size: 13px; font-weight: 900; text-transform: uppercase; }}
    .badge-clean {{ background: #dcfce7; color: #15803d; }}
    .badge-mock {{ background: #e0e7ff; color: #4338ca; }}
    .card-body {{ flex: 1; position: relative; overflow: hidden; display: flex; align-items: center; justify-content: center; background: #0b1120; }}

    /* RADAR HOOK */
    .radar-stage {{ position: relative; width: 100%; height: 100%; background: radial-gradient(circle at 50% 50%, #1e1b4b 0%, #090d16 75%); display: flex; flex-direction: column; align-items: center; justify-content: center; overflow: hidden; }}
    .radar-circle {{ position: absolute; border-radius: 50%; border: 2px solid rgba(239, 68, 68, 0.35); }}
    .radar-sweep {{ position: absolute; width: 420px; height: 420px; border-radius: 50%; background: conic-gradient(from 0deg, rgba(239,68,68,0.55) 0deg, rgba(239,68,68,0) 75deg); }}
    .gps-pin {{ position: relative; z-index: 10; font-size: 72px; filter: drop-shadow(0 0 24px rgba(239,68,68,0.9)); }}
    .gps-hud {{ position: relative; z-index: 10; margin-top: 20px; padding: 12px 28px; border-radius: 16px; background: rgba(239,68,68,0.18); border: 2px solid #ef4444; color: #fca5a5; font-family: monospace; font-size: 24px; font-weight: 900; letter-spacing: 1.5px; }}

    /* THREAT METER */
    .threat-stage {{ width: 100%; height: 100%; background: radial-gradient(circle at 50% 30%, #1e293b 0%, #0f172a 100%); display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 26px; padding: 40px; }}
    .meter-card {{ width: 820px; background: rgba(255,255,255,0.06); border: 2px solid rgba(255,255,255,0.15); border-radius: 24px; padding: 30px; }}
    .meter-bar-bg {{ width: 100%; height: 32px; background: rgba(255,255,255,0.12); border-radius: 16px; overflow: hidden; margin-top: 16px; }}
    .meter-bar-fill {{ height: 100%; background: linear-gradient(90deg, #f59e0b, #ef4444); border-radius: 16px; box-shadow: 0 0 24px rgba(239,68,68,0.7); }}

    /* 3D KEYCAPS */
    .keycap-stage {{ width: 100%; height: 100%; background: radial-gradient(circle at 50% 40%, #ffffff 0%, #e2e8f0 100%); display: flex; align-items: center; justify-content: center; gap: 36px; }}
    .keycap-3d {{ width: 175px; height: 175px; background: #fff; border-radius: 28px; display: flex; flex-direction: column; align-items: center; justify-content: center; font-size: 48px; font-weight: 900; color: #0f172a; border: 2px solid #e2e8f0; box-shadow: 0 16px 0 #cbd5e1, 0 26px 40px rgba(15,23,42,0.16); }}
    .keycap-3d.pressed {{ transform: translateY(12px); box-shadow: 0 4px 0 #94a3b8, 0 10px 26px rgba(79,70,229,0.45); background: #eef2ff; border-color: #6366f1; color: #4f46e5; }}

    /* SCREENSHOTS */
    .ss-stage {{ width: 100%; height: 100%; background: radial-gradient(circle at 50% 30%, #ffffff 0%, #edf2f7 100%); display: flex; align-items: center; justify-content: center; position: relative; overflow: hidden; }}
    .ss-wrap {{ position: relative; width: 620px; height: 620px; display: flex; align-items: center; justify-content: center; transform-origin: center center; }}
    .ss-img {{ width: 620px; height: 620px; object-fit: contain; border-radius: 18px; box-shadow: 0 20px 45px rgba(15,23,42,0.18); }}
    .hl-ring {{ position: absolute; border: 4px solid #4f46e5; border-radius: 12px; background: rgba(79,70,229,0.14); box-shadow: 0 0 28px rgba(79,70,229,0.6); pointer-events: none; }}
    .status-pill {{ position: absolute; top: 22px; right: 22px; background: #10b981; color: #fff; font-size: 20px; font-weight: 900; padding: 10px 22px; border-radius: 16px; border: 2px solid #fff; box-shadow: 0 12px 28px rgba(16,185,129,0.45); z-index: 30; }}
    .ui-cursor {{ position: absolute; width: 40px; height: 40px; z-index: 50; pointer-events: none; filter: drop-shadow(0 4px 10px rgba(0,0,0,0.35)); }}
    .ui-ripple {{ position: absolute; width: 64px; height: 64px; border-radius: 50%; border: 4px solid #4f46e5; background: rgba(79,70,229,0.25); z-index: 49; pointer-events: none; }}

    #motionBadge {{ position: absolute; top: 960px; left: 50%; transform: translateX(-50%); z-index: 25; padding: 8px 28px; border-radius: 32px; font-size: 22px; font-weight: 900; letter-spacing: 1.5px; text-transform: uppercase; background: #4f46e5; color: #fff; border: 2px solid rgba(255,255,255,0.4); box-shadow: 0 12px 30px rgba(0,0,0,0.65); white-space: nowrap; }}
    #captions {{ position: absolute; top: 1020px; left: 40px; width: 1000px; height: 160px; display: flex; align-items: center; justify-content: center; flex-wrap: wrap; gap: 12px 16px; text-align: center; z-index: 30; }}
    .caption-word {{ font-size: 58px; font-weight: 900; color: #fff; letter-spacing: -1px; line-height: 1.1; padding: 6px 18px; border-radius: 20px; display: inline-block; background: rgba(10,10,10,0.8); backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.18); }}
    .caption-word.word-active {{ background: #1a6cf0 !important; color: #fff !important; transform: scale(1.08); border: 2px solid #60a5fa !important; box-shadow: 0 10px 30px rgba(26,108,240,0.65); }}

    .char-layer {{ position: absolute; bottom: -150px; left: 0; width: 1080px; height: 1920px; pointer-events: none; z-index: 15; }}
    #peterImg, #stewieImg {{ position: absolute; left: 0; bottom: 0; width: 1080px; height: 1920px; object-fit: contain; transform-origin: bottom center; filter: drop-shadow(0 25px 35px rgba(0,0,0,0.5)); }}
    #peterImg {{ transform: translateX(-1200px); }}
    #stewieImg {{ transform: translateX(1200px); }}
  </style>
</head>
<body>
  <div id="stage">
    <img id="minecraftBg" src="assets/bg_frames_ps_win/frame_00001.jpg" alt="Minecraft">
    <div id="topArea">
      <div id="progressBar"></div>
      <div id="pillTag">PC PRIVACY BY EZ_PETER</div>
      <div id="stepLabel">PRIVACY ALERT</div>
      <div id="sceneTitle">Windows Tracks Your GPS?!</div>
      <div id="breadcrumb"></div>
    </div>
    <div id="showcaseContainer">
      <div class="showcase-card">
        <div class="card-header">
          <div class="card-dots">
            <div class="card-dot" style="background:#ff5f56"></div>
            <div class="card-dot" style="background:#ffbd2e"></div>
            <div class="card-dot" style="background:#27c93f"></div>
          </div>
          <div class="card-title-text" id="cardHeaderTitle">GEOLOCATION MONITOR</div>
          <div class="card-badge badge-mock" id="cardSourceBadge">MOTION GRAPHIC</div>
        </div>
        <div class="card-body" id="cardBody"></div>
      </div>
    </div>
    <div id="motionBadge">📡 LIVE GPS RADAR</div>
    <div id="captions"></div>
    <div class="char-layer">
      <img id="peterImg" src="../assets/peter.png" alt="Peter">
      <img id="stewieImg" src="../assets/stewie.png" alt="Stewie">
    </div>
  </div>
  <script>
    const CAPTIONS_DATA = {json.dumps(cap)};
    const SCENES = {json.dumps(scenes)};
    const TOTAL_DURATION = {cap["total_duration"]};
    const TOTAL_BG_FRAMES = 3221;
    function easeOutCubic(x) {{ return 1 - Math.pow(1 - x, 3); }}
    function easeInOut(x) {{ return x < 0.5 ? 4*x*x*x : 1 - Math.pow(-2*x+2, 3)/2; }}

    document.getElementById('progressBar').innerHTML = SCENES.map(() => `<div class="prog-seg"><div class="prog-fill"></div></div>`).join('');

    function renderMock(sc, tRel) {{
      if (sc.mock_kind === 'gps_radar') {{
        const pulse1 = ((tRel * 1.2) % 1);
        const pulse2 = (((tRel * 1.2) + 0.5) % 1);
        const rot = tRel * 220;
        return `
          <div class="radar-stage">
            <div class="radar-circle" style="width:${{140 + pulse1*360}}px;height:${{140 + pulse1*360}}px;opacity:${{1 - pulse1}};"></div>
            <div class="radar-circle" style="width:${{140 + pulse2*360}}px;height:${{140 + pulse2*360}}px;opacity:${{1 - pulse2}};"></div>
            <div class="radar-circle" style="width:420px;height:420px;border-color:rgba(239,68,68,0.25);"></div>
            <div class="radar-sweep" style="transform:rotate(${{rot}}deg);"></div>
            <div class="gps-pin" style="transform:scale(${{1 + Math.sin(tRel*8)*0.08}});">📍</div>
            <div class="gps-hud">⚠️ LIVE TRACKING: lfsvc.exe · ACTIVE</div>
          </div>
        `;
      }}
      if (sc.mock_kind === 'threat_meter') {{
        const pct = Math.min(94, Math.floor(20 + tRel * 45));
        return `
          <div class="threat-stage">
            <div class="meter-card">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <span style="font-size:28px;font-weight:900;color:#fff;">🛡️ Background Location Exposure</span>
                <span style="font-size:34px;font-weight:900;color:#ef4444;">${{pct}}%</span>
              </div>
              <div class="meter-bar-bg"><div class="meter-bar-fill" style="width:${{pct}}%;"></div></div>
              <div style="margin-top:22px;display:flex;gap:14px;">
                <span style="padding:8px 16px;border-radius:10px;background:rgba(239,68,68,0.2);color:#fca5a5;font-weight:800;font-size:18px;">Service: lfsvc</span>
                <span style="padding:8px 16px;border-radius:10px;background:rgba(56,189,248,0.2);color:#7dd3fc;font-weight:800;font-size:18px;">Geofence Monitor: ON</span>
              </div>
            </div>
          </div>
        `;
      }}
      const pressed = (tRel >= 0.5 && tRel <= 1.6);
      return `
        <div class="keycap-stage">
          <div class="keycap-3d ${{pressed ? 'pressed' : ''}}">⊞<span style="font-size:18px;color:#64748b;margin-top:6px;">WIN</span></div>
          <div style="font-size:48px;font-weight:900;color:#94a3b8;">+</div>
          <div class="keycap-3d ${{pressed ? 'pressed' : ''}}">R<span style="font-size:18px;color:#64748b;margin-top:6px;">RUN</span></div>
        </div>
      `;
    }}

    function renderScreenshot(sc, tRel) {{
      // Source screens_v2 are 720x720; .ss-wrap is 620x620
      const scaleF = 620.0 / 720.0;
      const zoomProg = easeInOut(Math.min(1, Math.max(0, (tRel - 0.2) / 0.9)));
      const zoomScale = sc.target_rect ? (1.0 + 0.42 * zoomProg) : 1.1;

      let panX = 0, panY = 0, overlay = '', cursorHtml = '';
      if (sc.target_rect) {{
        const tx = sc.target_rect.x * scaleF;
        const ty = sc.target_rect.y * scaleF;
        const tw = sc.target_rect.w * scaleF;
        const th = sc.target_rect.h * scaleF;
        const cx = tx + tw / 2, cy = ty + th / 2;
        panX = (310 - cx) * 0.5 * zoomProg;
        panY = (310 - cy) * 0.5 * zoomProg;

        const ringOp = Math.min(1, Math.max(0, (tRel - 0.35) * 2.5));
        overlay = `<div class="hl-ring" style="left:${{tx-8}}px;top:${{ty-8}}px;width:${{tw+16}}px;height:${{th+16}}px;opacity:${{ringOp}};"></div>`;

        const moveP = easeInOut(Math.min(1, Math.max(0, tRel / 1.0)));
        const curX = 100 + (cx - 100) * moveP;
        const curY = 520 + (cy - 520) * moveP;
        const clicking = (tRel >= 1.05 && tRel <= 1.45);
        cursorHtml = `
          <svg class="ui-cursor" style="left:${{curX}}px;top:${{curY}}px;" viewBox="0 0 24 24" fill="none">
            <path d="M5.5 3.2L18.5 14.5L12.5 15.2L16 21.5L13.5 22.8L10 16.5L5.5 20.8V3.2Z" fill="#0f172a" stroke="#fff" stroke-width="2"/>
          </svg>
          <div class="ui-ripple" style="left:${{curX}}px;top:${{curY}}px;transform:translate(-50%,-50%) scale(${{clicking ? 1.4 : 0}});opacity:${{clicking ? 1 : 0}};"></div>
        `;
      }}

      const badgeHtml = (sc.badge && tRel >= 1.2) ? `<div class="status-pill">${{sc.badge}}</div>` : '';
      return `
        <div class="ss-stage">
          <div class="ss-wrap" style="transform:translate(${{panX}}px,${{panY}}px) scale(${{zoomScale}});">
            <img class="ss-img" src="../screens_v2/${{sc.screen_file}}" />
            ${{overlay}}
            ${{cursorHtml}}
          </div>
          ${{badgeHtml}}
        </div>
      `;
    }}

    window.renderAt = function(t) {{
      const bgIdx = (Math.floor(t * 60) % TOTAL_BG_FRAMES) + 1;
      document.getElementById('minecraftBg').src = `assets/bg_frames_ps_win/frame_${{String(bgIdx).padStart(5,'0')}}.jpg`;

      let sc = SCENES[0];
      for (const s of SCENES) {{ if (t >= s.start && t < s.end) {{ sc = s; break; }} }}
      if (t >= TOTAL_DURATION) sc = SCENES[SCENES.length - 1];
      const tRel = Math.max(0, t - sc.start);

      const segs = document.querySelectorAll('.prog-fill');
      SCENES.forEach((s, i) => {{
        if (t >= s.end) segs[i].style.width = '100%';
        else if (t <= s.start) segs[i].style.width = '0%';
        else segs[i].style.width = `${{((t - s.start) / (s.end - s.start)) * 100}}%`;
      }});

      document.getElementById('stepLabel').innerText = sc.step_label;
      document.getElementById('sceneTitle').innerText = sc.scene_title;
      document.getElementById('motionBadge').innerText = sc.motion_graphic;
      document.getElementById('breadcrumb').innerHTML = sc.breadcrumbs.map((b, i) => {{
        const last = i === sc.breadcrumbs.length - 1;
        return `<span class="${{last ? 'path-action' : 'path-token'}}">${{b}}</span>` + (!last ? `<span class="path-arrow">›</span>` : '');
      }}).join('');

      const badge = document.getElementById('cardSourceBadge');
      if (sc.mode === 'screenshot') {{
        document.getElementById('cardHeaderTitle').innerText = sc.screen_file;
        badge.innerText = 'CLEAN SCREENSHOT';
        badge.className = 'card-badge badge-clean';
        document.getElementById('cardBody').innerHTML = renderScreenshot(sc, tRel);
      }} else {{
        document.getElementById('cardHeaderTitle').innerText = 'MOTION GRAPHIC';
        badge.innerText = 'CUSTOM EFFECT';
        badge.className = 'card-badge badge-mock';
        document.getElementById('cardBody').innerHTML = renderMock(sc, tRel);
      }}

      let activeChunk = null;
      for (const ch of CAPTIONS_DATA.chunks) {{ if (t >= ch.start && t <= ch.display_end) {{ activeChunk = ch; break; }} }}
      const capEl = document.getElementById('captions');
      capEl.innerHTML = activeChunk ? activeChunk.words.map(w => `<span class="caption-word ${{(t >= w.global_start && t <= w.global_end) ? 'word-active' : ''}}">${{w.text}}</span>`).join('') : '';

      const peterEl = document.getElementById('peterImg');
      const stewieEl = document.getElementById('stewieImg');
      const slideIn = easeOutCubic(Math.min(1, tRel / 0.25));
      const bob = Math.sin(t * 7) * 8;
      if (sc.speaker === 'peter') {{
        peterEl.style.transform = `translateX(${{-1200*(1-slideIn)}}px) translateY(${{bob}}px)`;
        stewieEl.style.transform = `translateX(1200px)`;
      }} else {{
        stewieEl.style.transform = `translateX(${{1200*(1-slideIn)}}px) translateY(${{bob}}px)`;
        peterEl.style.transform = `translateX(-1200px)`;
      }}
    }};
  </script>
</body>
</html>
"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Built {OUT_HTML}")

if __name__ == "__main__":
    build()
