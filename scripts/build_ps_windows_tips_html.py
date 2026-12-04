import json
import os
from pathlib import Path
from build_peter_stewie_windows_tips import SCENES, lookup_target

CAPTIONS_PATH = Path("E:/Ez_peter/video-engine/ps_windows_tips_captions.json")
OUT_HTML = Path("E:/Ez_peter/video-engine/peter_stewie_windows_tips.html")

def build_html():
    with open(CAPTIONS_PATH, "r", encoding="utf-8") as f:
        captions_data = json.load(f)

    total_duration = captions_data["total_duration"]
    turn_ranges = captions_data["turn_ranges"]

    # Build enriched scene configs synced to exact Fish Audio turn timings
    scene_configs = []
    for idx, sc in enumerate(SCENES):
        tr = turn_ranges[idx]
        screen_file = sc["screen_used"]
        is_mock = screen_file.startswith("MOCK")
        target_rect, target_found = (None, False) if is_mock else lookup_target(screen_file, sc["target_keyword"])

        mock_kind = "checklist"
        if sc["id"] == "tip1_stewie_menu":
            mock_kind = "explorer_menu"
        elif sc["id"] == "tip2_stewie_keys":
            mock_kind = "win_v_keycaps"
        elif sc["id"] == "tip3_peter":
            mock_kind = "start_ads"
        elif sc["id"] == "outro_peter":
            mock_kind = "outro"

        scene_configs.append({
            "id": sc["id"],
            "index": idx,
            "speaker": sc["speaker"],
            "start": tr["start"],
            "speech_end": tr["speech_end"],
            "end": tr["end"],
            "step_label": sc["step_label"],
            "scene_title": sc["scene_title"],
            "breadcrumbs": sc["breadcrumbs"],
            "motion_graphic": sc["motion_graphic"],
            "mode": "mock" if is_mock else "screenshot",
            "mock_kind": mock_kind,
            "screen_file": None if is_mock else screen_file,
            "target_rect": target_rect,
            "has_toggle": "TOGGLE" in sc["motion_graphic"],
            "toggle_target_off": "OFF" in sc["scene_title"] or "RECOMMENDATIONS OFF" in sc["motion_graphic"],
            "alert_banner": "NOT A PDF" if "EXE TRAP" in sc["motion_graphic"] else ("TASK KILLED!" if "TASK KILL" in sc["motion_graphic"] else None)
        })

    captions_json_str = json.dumps(captions_data)
    scenes_json_str = json.dumps(scene_configs)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Windows Tips - Peter & Stewie 60FPS</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-font-smoothing: antialiased; }}
    body {{
      background: #000;
      display: flex; justify-content: center; align-items: center;
      min-height: 100vh;
      font-family: 'Segoe UI Variable Display', 'Segoe UI', Inter, system-ui, sans-serif;
      overflow: hidden;
    }}
    #stage {{
      position: relative; width: 1080px; height: 1920px;
      background: #000; overflow: hidden;
    }}
    #minecraftBg {{
      position: absolute; top: 0; left: 0; width: 1080px; height: 1920px;
      object-fit: cover; z-index: 1; filter: brightness(0.86);
    }}

    /* TOP AREA */
    #topArea {{
      position: absolute; top: 40px; left: 40px; width: 1000px;
      display: flex; flex-direction: column; align-items: center; z-index: 20;
    }}
    #progressBar {{
      width: 100%; height: 9px; display: flex; gap: 4px; margin-bottom: 16px;
    }}
    .prog-seg {{
      flex: 1; height: 100%; background: rgba(255, 255, 255, 0.25);
      border-radius: 4px; overflow: hidden;
    }}
    .prog-fill {{
      width: 0%; height: 100%; background: #38bdf8; box-shadow: 0 0 10px #38bdf8;
    }}
    #pillTag {{
      background: rgba(0, 0, 0, 0.78); backdrop-filter: blur(14px);
      color: #fff; font-size: 18px; font-weight: 800; letter-spacing: 2px;
      padding: 5px 22px; border-radius: 20px; margin-bottom: 8px;
      border: 1px solid rgba(255, 255, 255, 0.2);
    }}
    #stepLabel {{
      color: #38bdf8; font-size: 24px; font-weight: 900; letter-spacing: 3px;
      text-transform: uppercase; margin-bottom: 4px;
      text-shadow: 0 2px 12px rgba(0, 0, 0, 0.95);
    }}
    #sceneTitle {{
      font-size: 46px; font-weight: 900; text-align: center; line-height: 1.1;
      margin-bottom: 10px; color: #fff;
      text-shadow: 0 4px 18px rgba(0, 0, 0, 0.95);
    }}
    #breadcrumb {{
      font-size: 20px; font-weight: 800; color: #f1f5f9;
      display: flex; align-items: center; justify-content: center; gap: 8px;
      background: rgba(15, 23, 42, 0.85); backdrop-filter: blur(12px);
      padding: 6px 20px; border-radius: 20px;
      border: 1px solid rgba(255, 255, 255, 0.2);
    }}
    .path-token {{
      background: rgba(255, 255, 255, 0.18); color: #fff;
      padding: 2px 12px; border-radius: 8px; font-size: 18px; font-weight: 800;
    }}
    .path-arrow {{ color: #38bdf8; font-size: 18px; }}
    .path-action {{
      background: #4f46e5; color: #fff; padding: 2px 14px; border-radius: 8px;
      font-size: 18px; font-weight: 800; box-shadow: 0 2px 12px rgba(79, 70, 229, 0.7);
    }}

    /* HUGE CENTER SHOWCASE (1000 x 700) */
    #showcaseContainer {{
      position: absolute; top: 245px; left: 40px; width: 1000px; height: 700px;
      z-index: 10; display: flex; align-items: center; justify-content: center;
    }}
    .showcase-card {{
      width: 100%; height: 100%;
      background: rgba(248, 250, 252, 0.95);
      border-radius: 30px;
      border: 2.5px solid rgba(255, 255, 255, 0.9);
      box-shadow: 0 30px 70px rgba(0, 0, 0, 0.65), 0 0 40px rgba(79, 70, 229, 0.25);
      position: relative; overflow: hidden; display: flex; flex-direction: column;
    }}
    .card-header {{
      height: 52px; background: #ffffff; border-bottom: 1.5px solid #e2e8f0;
      display: flex; align-items: center; justify-content: space-between; padding: 0 24px;
      flex-shrink: 0;
    }}
    .card-dots {{ display: flex; gap: 9px; }}
    .card-dot {{ width: 13px; height: 13px; border-radius: 50%; }}
    .card-title-text {{
      color: #475569; font-size: 16px; font-weight: 800; letter-spacing: 1.2px; text-transform: uppercase;
    }}
    .card-badge {{
      padding: 4px 14px; border-radius: 10px; font-size: 13px; font-weight: 900;
      text-transform: uppercase; letter-spacing: 0.8px;
    }}
    .badge-clean {{ background: #dcfce7; color: #15803d; }}
    .badge-mock {{ background: #e0e7ff; color: #4338ca; }}

    .card-body {{
      flex: 1; position: relative; overflow: hidden;
      display: flex; align-items: center; justify-content: center;
      background: radial-gradient(circle at 50% 30%, #ffffff 0%, #edf2f7 100%);
    }}

    /* SCREENSHOT BASE & OVERLAYS */
    .ss-wrap {{
      position: relative; width: 940px; height: 586px;
      display: flex; align-items: center; justify-content: center;
      transform-origin: center center;
    }}
    .ss-img {{
      width: 940px; height: 586px; object-fit: contain;
      border-radius: 16px; box-shadow: 0 18px 40px rgba(15, 23, 42, 0.16);
    }}
    .hl-ring {{
      position: absolute; border: 4px solid #4f46e5; border-radius: 14px;
      background: rgba(79, 70, 229, 0.14);
      box-shadow: 0 0 28px rgba(79, 70, 229, 0.55);
      pointer-events: none;
    }}
    .alert-pill {{
      position: absolute; top: 24px; right: 24px;
      background: #ef4444; color: #fff; font-size: 22px; font-weight: 900;
      padding: 10px 22px; border-radius: 16px;
      box-shadow: 0 12px 28px rgba(239, 68, 68, 0.5);
      border: 2px solid #fff; z-index: 30;
    }}
    .toggle-pill {{
      position: absolute; display: flex; align-items: center; gap: 10px;
      background: #fff; padding: 8px 16px; border-radius: 999px;
      border: 2px solid #818cf8; box-shadow: 0 10px 26px rgba(15, 23, 42, 0.22);
      z-index: 30;
    }}
    .t-track {{
      width: 60px; height: 32px; border-radius: 16px; background: #cbd5e1; position: relative;
    }}
    .t-track.on {{ background: #4f46e5; }}
    .t-knob {{
      width: 24px; height: 24px; border-radius: 50%; background: #fff;
      position: absolute; top: 4px; left: 4px;
    }}
    .t-track.on .t-knob {{ left: 32px; }}

    /* ANIMATED CURSOR */
    .ui-cursor {{
      position: absolute; width: 40px; height: 40px; z-index: 50; pointer-events: none;
      filter: drop-shadow(0 4px 10px rgba(0, 0, 0, 0.35));
    }}
    .ui-ripple {{
      position: absolute; width: 64px; height: 64px; border-radius: 50%;
      border: 4px solid #4f46e5; background: rgba(79, 70, 229, 0.25);
      z-index: 49; pointer-events: none; transform: translate(-50%, -50%) scale(0); opacity: 0;
    }}

    /* MOCK GRAPHICS */
    .mock-grid {{
      display: grid; grid-template-columns: 1fr 1fr; gap: 22px; width: 880px;
    }}
    .mock-tile {{
      background: #fff; border-radius: 22px; padding: 28px;
      border: 2px solid #e2e8f0; box-shadow: 0 14px 30px rgba(15, 23, 42, 0.08);
      display: flex; align-items: center; gap: 18px;
    }}
    .mock-tile.active {{ border-color: #4f46e5; background: #eef2ff; transform: scale(1.03); }}
    .mock-icon {{
      width: 64px; height: 64px; border-radius: 18px; background: #4f46e5; color: #fff;
      display: flex; align-items: center; justify-content: center; font-size: 30px; font-weight: 900;
    }}
    .keycap-3d {{
      width: 170px; height: 170px; background: #fff; border-radius: 28px;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      font-size: 46px; font-weight: 900; color: #0f172a;
      border: 2px solid #e2e8f0;
      box-shadow: 0 16px 0 #cbd5e1, 0 26px 40px rgba(15, 23, 42, 0.16);
    }}
    .keycap-3d.pressed {{
      transform: translateY(12px);
      box-shadow: 0 4px 0 #94a3b8, 0 10px 24px rgba(79, 70, 229, 0.4);
      background: #eef2ff; border-color: #6366f1; color: #4f46e5;
    }}

    /* MOTION BADGE */
    #motionBadge {{
      position: absolute; top: 960px; left: 50%; transform: translateX(-50%);
      z-index: 25; padding: 8px 28px; border-radius: 32px;
      font-size: 22px; font-weight: 900; letter-spacing: 1.5px; text-transform: uppercase;
      background: #4f46e5; color: #fff; border: 2px solid rgba(255, 255, 255, 0.4);
      box-shadow: 0 12px 30px rgba(0, 0, 0, 0.65); white-space: nowrap;
    }}

    /* CAPTIONS */
    #captions {{
      position: absolute; top: 1020px; left: 40px; width: 1000px; height: 160px;
      display: flex; align-items: center; justify-content: center; flex-wrap: wrap;
      gap: 12px 16px; text-align: center; z-index: 30;
    }}
    .caption-word {{
      font-size: 58px; font-weight: 900; color: #fff; letter-spacing: -1px; line-height: 1.1;
      padding: 6px 18px; border-radius: 20px; display: inline-block;
      background: rgba(10, 10, 10, 0.8); backdrop-filter: blur(10px);
      border: 1px solid rgba(255, 255, 255, 0.18);
    }}
    .caption-word.word-active {{
      background: #1a6cf0 !important; color: #fff !important;
      transform: scale(1.08); border: 2px solid #60a5fa !important;
      box-shadow: 0 10px 30px rgba(26, 108, 240, 0.65);
    }}

    /* CHARACTERS */
    .char-layer {{
      position: absolute; bottom: -150px; left: 0; width: 1080px; height: 1920px;
      pointer-events: none; z-index: 15;
    }}
    #peterImg, #stewieImg {{
      position: absolute; left: 0; bottom: 0; width: 1080px; height: 1920px;
      object-fit: contain; transform-origin: bottom center;
      filter: drop-shadow(0 25px 35px rgba(0, 0, 0, 0.5));
    }}
    #peterImg {{ transform: translateX(-1200px); }}
    #stewieImg {{ transform: translateX(1200px); }}
  </style>
</head>
<body>
  <div id="stage">
    <img id="minecraftBg" src="assets/bg_frames_ps_win/frame_00001.jpg" alt="Minecraft">

    <div id="topArea">
      <div id="progressBar"></div>
      <div id="pillTag">PC TIPS BY EZ_PETER</div>
      <div id="stepLabel">WINDOWS 11</div>
      <div id="sceneTitle">New Windows PC?</div>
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
          <div class="card-title-text" id="cardHeaderTitle">WINDOWS UI</div>
          <div class="card-badge badge-clean" id="cardSourceBadge">CLEAN SCREEN</div>
        </div>
        <div class="card-body" id="cardBody"></div>
      </div>
    </div>

    <div id="motionBadge">⚡ WINDOWS TIPS</div>
    <div id="captions"></div>

    <div class="char-layer">
      <img id="peterImg" src="../assets/peter.png" alt="Peter">
      <img id="stewieImg" src="../assets/stewie.png" alt="Stewie">
    </div>
  </div>

  <script>
    const CAPTIONS_DATA = {captions_json_str};
    const SCENES = {scenes_json_str};
    const TOTAL_DURATION = {total_duration};
    const TOTAL_BG_FRAMES = Math.ceil({total_duration} * 60);

    function easeOutCubic(x) {{ return 1 - Math.pow(1 - x, 3); }}
    function easeInOut(x) {{ return x < 0.5 ? 4*x*x*x : 1 - Math.pow(-2*x+2, 3)/2; }}

    // Build progress bar segments
    const progBar = document.getElementById('progressBar');
    progBar.innerHTML = SCENES.map(() => `<div class="prog-seg"><div class="prog-fill"></div></div>`).join('');

    function renderMockBody(sc, tRel) {{
      if (sc.mock_kind === 'checklist') {{
        const activeIdx = Math.floor(tRel) % 4;
        const items = [
          ['01', 'File Extensions', 'Spot fake .exe traps'],
          ['02', 'Clipboard Win + V', 'Save every copy'],
          ['03', 'Block Start Ads', 'Clean up Start Menu'],
          ['04', 'Taskbar End Task', 'Kill frozen apps']
        ];
        return `<div class="mock-grid">` + items.map((it, i) => `
          <div class="mock-tile ${{i === activeIdx ? 'active' : ''}}">
            <div class="mock-icon">${{it[0]}}</div>
            <div>
              <div style="font-size:24px;font-weight:900;color:#0f172a;">${{it[1]}}</div>
              <div style="font-size:17px;color:#64748b;font-weight:600;">${{it[2]}}</div>
            </div>
          </div>
        `).join('') + `</div>`;
      }}

      if (sc.mock_kind === 'explorer_menu') {{
        const checked = tRel >= 2.0;
        return `
          <div style="width:760px;background:#fff;border-radius:22px;padding:28px;border:2px solid #cbd5e1;box-shadow:0 20px 45px rgba(0,0,0,0.12);">
            <div style="font-size:22px;font-weight:800;color:#4f46e5;margin-bottom:16px;">File Explorer › View › Show</div>
            <div style="display:flex;flex-direction:column;gap:12px;">
              <div style="padding:14px 20px;border-radius:12px;background:#f8fafc;font-size:22px;font-weight:600;color:#475569;">✓ Navigation pane</div>
              <div style="padding:14px 20px;border-radius:12px;background:#f8fafc;font-size:22px;font-weight:600;color:#475569;">Item check boxes</div>
              <div style="padding:16px 20px;border-radius:12px;background:${{checked ? '#eef2ff' : '#f1f5f9'}};border:2px solid ${{checked ? '#4f46e5' : '#cbd5e1'}};font-size:24px;font-weight:900;color:#0f172a;display:flex;justify-content:space-between;">
                <span>File name extensions</span>
                <span style="color:#4f46e5;">${{checked ? '☑ ON' : '☐ OFF'}}</span>
              </div>
              <div style="padding:14px 20px;border-radius:12px;background:#f8fafc;font-size:22px;font-weight:600;color:#475569;">Hidden items</div>
            </div>
          </div>
        `;
      }}

      if (sc.mock_kind === 'win_v_keycaps') {{
        const pressed = (tRel >= 0.5 && tRel <= 1.6);
        return `
          <div style="display:flex;align-items:center;gap:36px;">
            <div class="keycap-3d ${{pressed ? 'pressed' : ''}}">⊞<span style="font-size:18px;color:#64748b;margin-top:6px;">WIN</span></div>
            <div style="font-size:48px;font-weight:900;color:#94a3b8;">+</div>
            <div class="keycap-3d ${{pressed ? 'pressed' : ''}}">V<span style="font-size:18px;color:#64748b;margin-top:6px;">CLIPBOARD</span></div>
          </div>
        `;
      }}

      if (sc.mock_kind === 'start_ads') {{
        const blocked = tRel >= 1.5;
        return `
          <div style="width:760px;background:#fff;border-radius:24px;padding:30px;border:2px solid ${{blocked ? '#10b981' : '#ef4444'}};box-shadow:0 20px 45px rgba(0,0,0,0.12);">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;">
              <span style="font-size:26px;font-weight:900;color:#0f172a;">Start Menu › Recommended</span>
              <span style="padding:6px 16px;border-radius:12px;font-size:16px;font-weight:900;color:#fff;background:${{blocked ? '#10b981' : '#ef4444'}};">
                ${{blocked ? '🛡️ ADS BLOCKED' : '⚠️ PROMOTED ADS'}}
              </span>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;opacity:${{blocked ? 0.35 : 1}};">
              <div style="padding:18px;border-radius:14px;background:#fef2f2;border:1.5px solid #fecaca;font-size:20px;font-weight:800;color:#b91c1c;">🎮 Puzzle Kingdom (Ad)</div>
              <div style="padding:18px;border-radius:14px;background:#fef2f2;border:1.5px solid #fecaca;font-size:20px;font-weight:800;color:#b91c1c;">🎵 Streamline Music (Ad)</div>
            </div>
          </div>
        `;
      }}

      // outro
      return `
        <div style="width:820px;background:#fff;border-radius:26px;padding:34px;border:3px solid #10b981;box-shadow:0 24px 50px rgba(16,185,129,0.2);text-align:center;">
          <div style="font-size:34px;font-weight:900;color:#0f172a;margin-bottom:22px;">✅ ALL 4 SETTINGS FIXED!</div>
          <div class="mock-grid" style="width:100%;gap:14px;">
            <div class="mock-tile" style="padding:18px;"><span style="font-size:26px;">✅</span><span style="font-size:21px;font-weight:800;">File Extensions</span></div>
            <div class="mock-tile" style="padding:18px;"><span style="font-size:26px;">✅</span><span style="font-size:21px;font-weight:800;">Win + V History</span></div>
            <div class="mock-tile" style="padding:18px;"><span style="font-size:26px;">✅</span><span style="font-size:21px;font-weight:800;">Start Ads OFF</span></div>
            <div class="mock-tile" style="padding:18px;"><span style="font-size:26px;">✅</span><span style="font-size:21px;font-weight:800;">Taskbar End Task</span></div>
          </div>
        </div>
      `;
    }}

    function renderScreenshotBody(sc, tRel) {{
      // Source screenshots are 651x406; display container .ss-wrap is 940x586 (scale ~ 1.4439)
      const scaleF = 940.0 / 651.0;
      const zoomProg = easeInOut(Math.min(1, Math.max(0, (tRel - 0.25) / 1.0)));
      const zoomScale = sc.target_rect ? (1.0 + 0.42 * zoomProg) : (1.0 + 0.08 * zoomProg);

      let panX = 0, panY = 0;
      let overlayHtml = '';
      let cursorHtml = '';

      if (sc.target_rect) {{
        const tx = sc.target_rect.x * scaleF;
        const ty = sc.target_rect.y * scaleF;
        const tw = sc.target_rect.w * scaleF;
        const th = sc.target_rect.h * scaleF;
        const cx = tx + tw / 2;
        const cy = ty + th / 2;

        panX = (470 - cx) * 0.45 * zoomProg;
        panY = (293 - cy) * 0.45 * zoomProg;

        const ringOp = Math.min(1, Math.max(0, (tRel - 0.4) * 2.5));
        overlayHtml += `<div class="hl-ring" style="left:${{tx-8}}px;top:${{ty-8}}px;width:${{tw+16}}px;height:${{th+16}}px;opacity:${{ringOp}};"></div>`;

        if (sc.has_toggle) {{
          const flipped = tRel >= 1.4;
          const isOn = sc.toggle_target_off ? !flipped : flipped;
          overlayHtml += `
            <div class="toggle-pill" style="left:${{Math.min(720, tx + tw + 14)}}px;top:${{Math.max(12, ty - 6)}}px;opacity:${{ringOp}};">
              <div class="t-track ${{isOn ? 'on' : ''}}"><div class="t-knob"></div></div>
              <span style="font-size:17px;font-weight:900;color:${{isOn ? '#4f46e5' : '#64748b'}};">${{isOn ? 'ON' : 'OFF'}}</span>
            </div>
          `;
        }}

        const moveP = easeInOut(Math.min(1, Math.max(0, tRel / 1.1)));
        const curX = 120 + (cx - 120) * moveP;
        const curY = 480 + (cy - 480) * moveP;
        const clicking = (tRel >= 1.15 && tRel <= 1.55);
        cursorHtml = `
          <svg class="ui-cursor" style="left:${{curX}}px;top:${{curY}}px;" viewBox="0 0 24 24" fill="none">
            <path d="M5.5 3.2L18.5 14.5L12.5 15.2L16 21.5L13.5 22.8L10 16.5L5.5 20.8V3.2Z" fill="#0f172a" stroke="#fff" stroke-width="2"/>
          </svg>
          <div class="ui-ripple" style="left:${{curX}}px;top:${{curY}}px;transform:translate(-50%,-50%) scale(${{clicking ? 1.4 : 0}});opacity:${{clicking ? 1 : 0}};"></div>
        `;
      }}

      const alertHtml = sc.alert_banner ? `<div class="alert-pill">${{sc.alert_banner}}</div>` : '';

      return `
        <div class="ss-wrap" style="transform: translate(${{panX}}px, ${{panY}}px) scale(${{zoomScale}});">
          <img class="ss-img" src="../screens/${{sc.screen_file}}" />
          ${{overlayHtml}}
          ${{cursorHtml}}
        </div>
        ${{alertHtml}}
      `;
    }}

    window.renderAt = function(t) {{
      // 1. Update Minecraft 60 FPS background frame
      const bgIdx = (Math.floor(t * 60) % TOTAL_BG_FRAMES) + 1;
      document.getElementById('minecraftBg').src = `assets/bg_frames_ps_win/frame_${{String(bgIdx).padStart(5, '0')}}.jpg`;

      // 2. Active scene
      let sc = SCENES[0];
      for (const s of SCENES) {{
        if (t >= s.start && t < s.end) {{ sc = s; break; }}
      }}
      if (t >= TOTAL_DURATION) sc = SCENES[SCENES.length - 1];
      const tRel = Math.max(0, t - sc.start);

      // 3. Progress bar
      const segs = document.querySelectorAll('.prog-fill');
      SCENES.forEach((s, i) => {{
        if (t >= s.end) segs[i].style.width = '100%';
        else if (t <= s.start) segs[i].style.width = '0%';
        else segs[i].style.width = `${{((t - s.start) / (s.end - s.start)) * 100}}%`;
      }});

      // 4. Headers & Breadcrumbs
      document.getElementById('stepLabel').innerText = sc.step_label;
      document.getElementById('sceneTitle').innerText = sc.scene_title;
      document.getElementById('motionBadge').innerText = sc.motion_graphic;

      const bcHtml = sc.breadcrumbs.map((b, i) => {{
        const last = i === sc.breadcrumbs.length - 1;
        return `<span class="${{last ? 'path-action' : 'path-token'}}">${{b}}</span>` + (!last ? `<span class="path-arrow">›</span>` : '');
      }}).join('');
      document.getElementById('breadcrumb').innerHTML = bcHtml;

      // 5. Card Header & Body
      const badge = document.getElementById('cardSourceBadge');
      if (sc.mode === 'screenshot') {{
        document.getElementById('cardHeaderTitle').innerText = sc.screen_file;
        badge.innerText = 'CLEAN SCREENSHOT';
        badge.className = 'card-badge badge-clean';
        document.getElementById('cardBody').innerHTML = renderScreenshotBody(sc, tRel);
      }} else {{
        document.getElementById('cardHeaderTitle').innerText = 'UI MOTION MOCK';
        badge.innerText = 'MOCK GRAPHIC';
        badge.className = 'card-badge badge-mock';
        document.getElementById('cardBody').innerHTML = renderMockBody(sc, tRel);
      }}

      // 6. Captions (word-by-word highlight)
      let activeChunk = null;
      for (const ch of CAPTIONS_DATA.chunks) {{
        if (t >= ch.start && t <= ch.display_end) {{ activeChunk = ch; break; }}
      }}
      const capEl = document.getElementById('captions');
      if (activeChunk) {{
        capEl.innerHTML = activeChunk.words.map(w => {{
          const act = (t >= w.global_start && t <= w.global_end);
          return `<span class="caption-word ${{act ? 'word-active' : ''}}">${{w.text}}</span>`;
        }}).join('');
      }} else {{
        capEl.innerHTML = '';
      }}

      // 7. Peter & Stewie (ONE character on screen at a time)
      const peterEl = document.getElementById('peterImg');
      const stewieEl = document.getElementById('stewieImg');
      const slideIn = easeOutCubic(Math.min(1, tRel / 0.25));
      const bob = Math.sin(t * 7) * 8;

      if (sc.speaker === 'peter') {{
        peterEl.style.transform = `translateX(${{-1200 * (1 - slideIn)}}px) translateY(${{bob}}px)`;
        stewieEl.style.transform = `translateX(1200px)`;
      }} else {{
        stewieEl.style.transform = `translateX(${{1200 * (1 - slideIn)}}px) translateY(${{bob}}px)`;
        peterEl.style.transform = `translateX(-1200px)`;
      }}
    }};
  </script>
</body>
</html>
"""
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Generated {OUT_HTML}")

if __name__ == "__main__":
    build_html()
