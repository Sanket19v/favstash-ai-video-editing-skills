import json
import os

with open("video-engine/four_ways_ram_captions.json", "r", encoding="utf-8") as f:
    captions_data = json.load(f)

captions_json_str = json.dumps(captions_data)
total_duration = captions_data["total_duration"]
total_secs = int(round(total_duration))

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>4 Easy Ways to Free Up RAM - Ez_peter</title>
  <style>
    :root {{
      --bg: #f8f4ee;
      --text: #0d0d0d;
      --accent: #1a6cf0;
      --accent-hover: #1557c0;
      --grey-light: #f0ede6;
      --grey-mid: #6b7280;
      --grey-border: #d1d5db;
      --red: #e53935;
      --green: #10b981;
      --win-bg: #f3f3f3;
      --win-card: #ffffff;
      --win-border: #e5e7eb;
    }}
    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      -webkit-font-smoothing: antialiased;
    }}
    body {{
      background: #111;
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 100vh;
      font-family: 'Segoe UI Variable Display', 'Segoe UI', Inter, system-ui, sans-serif;
      overflow: hidden;
    }}
    #stage {{
      position: relative;
      width: 1080px;
      height: 1920px;
      background: var(--bg);
      color: var(--text);
      overflow: hidden;
    }}

    /* TOP AREA */
    #topArea {{
      position: absolute;
      top: 60px;
      left: 60px;
      width: 960px;
      display: flex;
      flex-direction: column;
      align-items: center;
      z-index: 20;
    }}
    #progressBar {{
      width: 100%;
      height: 8px;
      display: flex;
      gap: 3px;
      margin-bottom: 24px;
    }}
    .prog-seg {{
      flex: 1;
      height: 100%;
      background: rgba(13, 13, 13, 0.12);
      border-radius: 4px;
      overflow: hidden;
    }}
    .prog-fill {{
      height: 100%;
      width: 0%;
      background: var(--accent);
      border-radius: 4px;
    }}
    #pillTag {{
      background: #0d0d0d;
      color: #ffffff;
      font-size: 20px;
      font-weight: 800;
      letter-spacing: 2px;
      padding: 6px 20px;
      border-radius: 20px;
      text-transform: uppercase;
      margin-bottom: 16px;
    }}
    #stepLabel {{
      color: var(--accent);
      font-size: 24px;
      font-weight: 800;
      letter-spacing: 3px;
      text-transform: uppercase;
      margin-bottom: 8px;
      height: 32px;
    }}
    #sceneTitle {{
      font-size: 52px;
      font-weight: 900;
      text-align: center;
      line-height: 1.1;
      margin-bottom: 8px;
      height: 64px;
      color: var(--text);
      letter-spacing: -0.5px;
    }}
    #breadcrumb {{
      font-size: 24px;
      font-weight: 700;
      color: var(--grey-mid);
      text-align: center;
      height: 34px;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
    }}
    .path-token {{
      background: #e5e7eb;
      color: #111827;
      padding: 2px 10px;
      border-radius: 6px;
      font-size: 20px;
      font-weight: 800;
    }}
    .path-arrow {{
      color: var(--accent);
      font-size: 18px;
    }}
    .path-action {{
      background: #1a6cf0;
      color: #ffffff;
      padding: 2px 12px;
      border-radius: 6px;
      font-size: 20px;
      font-weight: 800;
    }}

    /* LAPTOP FRAME */
    #laptopContainer {{
      position: absolute;
      top: 300px;
      left: 60px;
      width: 960px;
      height: 590px;
      z-index: 10;
    }}
    #laptopScreenBezel {{
      width: 960px;
      height: 550px;
      background: #18191c;
      border-radius: 20px 20px 4px 4px;
      padding: 14px;
      box-shadow: 0 25px 60px rgba(0, 0, 0, 0.22);
      position: relative;
    }}
    #laptopWebcam {{
      position: absolute;
      top: 6px;
      left: 50%;
      transform: translateX(-50%);
      width: 6px;
      height: 6px;
      background: #2d3035;
      border-radius: 50%;
    }}
    #screen {{
      width: 100%;
      height: 100%;
      background: #000000;
      border-radius: 10px;
      overflow: hidden;
      position: relative;
    }}
    #laptopBase {{
      width: 1040px;
      height: 24px;
      background: linear-gradient(to bottom, #d6d9de 0%, #b4b8bf 60%, #9ca0a8 100%);
      border-radius: 4px 4px 28px 28px;
      margin-left: -40px;
      margin-top: 2px;
      position: relative;
      box-shadow: 0 16px 30px rgba(0, 0, 0, 0.18);
    }}
    #laptopNotch {{
      position: absolute;
      top: 0;
      left: 50%;
      transform: translateX(-50%);
      width: 130px;
      height: 8px;
      background: #8b8e96;
      border-radius: 0 0 10px 10px;
    }}

    /* CAPTIONS */
    #captions {{
      position: absolute;
      top: 925px;
      left: 40px;
      width: 1000px;
      height: 155px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-wrap: wrap;
      gap: 12px 18px;
      text-align: center;
      z-index: 30;
    }}
    .caption-word {{
      font-size: 64px;
      font-weight: 900;
      color: #0d0d0d;
      letter-spacing: -1px;
      line-height: 1.1;
      padding: 6px 16px;
      border-radius: 20px;
      display: inline-block;
      text-shadow: 0 2px 8px rgba(255, 255, 255, 0.9);
      transition: transform 0.08s ease;
    }}
    .caption-word.word-active {{
      background: #1a6cf0;
      color: #ffffff !important;
      text-shadow: 0 2px 10px rgba(26, 108, 240, 0.4) !important;
      transform: scale(1.08);
      box-shadow: 0 8px 24px rgba(26, 108, 240, 0.35);
    }}

    /* CHARACTERS */
    .char-layer {{
      position: absolute;
      bottom: -150px;
      left: 0;
      width: 1080px;
      height: 1920px;
      pointer-events: none;
      z-index: 15;
      will-change: transform;
    }}
    #peterImg {{
      position: absolute;
      left: 0;
      bottom: 0;
      width: 1080px;
      height: 1920px;
      object-fit: contain;
      transform: translateX(-1200px);
      filter: drop-shadow(0 25px 35px rgba(0, 0, 0, 0.45)) drop-shadow(0 8px 16px rgba(0, 0, 0, 0.25));
      image-rendering: -webkit-optimize-contrast;
      transform-origin: bottom center;
    }}
    #stewieImg {{
      position: absolute;
      left: 0;
      bottom: 0;
      width: 1080px;
      height: 1920px;
      object-fit: contain;
      transform: translateX(1200px);
      filter: drop-shadow(0 25px 35px rgba(0, 0, 0, 0.45)) drop-shadow(0 8px 16px rgba(0, 0, 0, 0.25));
      image-rendering: -webkit-optimize-contrast;
      transform-origin: bottom center;
    }}

    /* WINDOWS UI ELEMENTS INSIDE LAPTOP */
    .win-desktop {{
      width: 100%;
      height: 100%;
      background: linear-gradient(135deg, #e0f2fe 0%, #ede9fe 50%, #fce7f3 100%);
      position: relative;
      display: flex;
      flex-direction: column;
      font-family: 'Segoe UI Variable Text', 'Segoe UI', system-ui, sans-serif;
      overflow: hidden;
    }}
    .win-taskbar {{
      position: absolute;
      bottom: 0;
      left: 0;
      width: 100%;
      height: 38px;
      background: rgba(243, 243, 243, 0.85);
      backdrop-filter: blur(20px);
      border-top: 1px solid rgba(255, 255, 255, 0.6);
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 12px;
      padding: 0 16px;
      z-index: 50;
    }}
    .win-taskbar-center {{
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .tb-btn {{
      width: 30px;
      height: 30px;
      display: flex;
      align-items: center;
      justify-content: center;
      border-radius: 6px;
      transition: background 0.15s;
    }}
    .tb-btn.active {{
      background: rgba(0, 120, 212, 0.15);
      border-bottom: 2px solid #0078d4;
    }}

    /* WINDOWS APP CONTAINER */
    .app-window {{
      position: absolute;
      top: 20px;
      left: 36px;
      width: 860px;
      height: 450px;
      background: #ffffff;
      border-radius: 12px;
      box-shadow: 0 20px 50px rgba(0,0,0,0.18), 0 0 0 1px rgba(0,0,0,0.06);
      display: flex;
      flex-direction: column;
      overflow: hidden;
      z-index: 10;
    }}
    .app-titlebar {{
      height: 38px;
      background: #f8fafc;
      border-bottom: 1px solid #e2e8f0;
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 16px;
      font-size: 13px;
      font-weight: 600;
      color: #334155;
    }}
    .app-controls {{
      display: flex;
      gap: 12px;
    }}
    .app-ctrl-dot {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
    }}

    /* TASK MANAGER STYLES */
    .tm-layout {{
      display: flex;
      flex: 1;
      height: calc(100% - 38px);
    }}
    .tm-sidebar {{
      width: 170px;
      background: #f8fafc;
      border-right: 1px solid #e2e8f0;
      padding: 12px 8px;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}
    .tm-tab {{
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 8px 12px;
      border-radius: 6px;
      font-size: 13px;
      font-weight: 600;
      color: #475569;
    }}
    .tm-tab.active {{
      background: #e0f2fe;
      color: #0284c7;
      border-left: 3px solid #0284c7;
    }}
    .tm-main {{
      flex: 1;
      padding: 16px;
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }}
    .tm-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }}
    .tm-table th {{
      text-align: left;
      padding: 8px 12px;
      border-bottom: 1px solid #e2e8f0;
      color: #64748b;
      font-weight: 600;
    }}
    .tm-table td {{
      padding: 10px 12px;
      border-bottom: 1px solid #f1f5f9;
      color: #1e293b;
    }}
    .tm-row.selected {{
      background: #eff6ff;
    }}

    /* CONTEXT MENU */
    .ctx-menu {{
      position: absolute;
      background: #ffffff;
      border-radius: 8px;
      box-shadow: 0 12px 30px rgba(0,0,0,0.18), 0 0 0 1px rgba(0,0,0,0.08);
      padding: 6px 0;
      width: 170px;
      z-index: 100;
      font-size: 13px;
      color: #1e293b;
    }}
    .ctx-item {{
      padding: 6px 14px;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }}
    .ctx-item.highlight {{
      background: #1a6cf0;
      color: #ffffff;
      font-weight: 700;
    }}

    /* TOGGLE SWITCH */
    .switch-ui {{
      width: 48px;
      height: 26px;
      background: #cbd5e1;
      border-radius: 14px;
      position: relative;
      transition: background 0.2s;
    }}
    .switch-ui.on {{
      background: #1a6cf0;
    }}
    .switch-knob {{
      width: 20px;
      height: 20px;
      background: #ffffff;
      border-radius: 50%;
      position: absolute;
      top: 3px;
      left: 3px;
      box-shadow: 0 2px 4px rgba(0,0,0,0.2);
      transition: transform 0.2s;
    }}
    .switch-ui.on .switch-knob {{
      transform: translateX(22px);
    }}

    /* CURSOR */
    .win-cursor {{
      position: absolute;
      width: 24px;
      height: 24px;
      pointer-events: none;
      z-index: 120;
      transition: transform 0.08s;
    }}
    .click-ripple {{
      position: absolute;
      width: 28px;
      height: 28px;
      border-radius: 50%;
      background: rgba(26, 108, 240, 0.4);
      transform: translate(-50%, -50%) scale(1);
      animation: rippleAnim 0.35s ease-out forwards;
      pointer-events: none;
      z-index: 119;
    }}
    @keyframes rippleAnim {{
      0% {{ transform: translate(-50%, -50%) scale(0.3); opacity: 1; }}
      100% {{ transform: translate(-50%, -50%) scale(2.2); opacity: 0; }}
    }}
  </style>
</head>
<body>
  <div id="stage">
    <!-- TOP AREA -->
    <div id="topArea">
      <div id="progressBar"></div>
      <div id="pillTag">PC TIPS BY EZ_PETER</div>
      <div id="stepLabel">RAM OPTIMIZATION</div>
      <div id="sceneTitle">4 Easy Ways to Free Up RAM</div>
      <div id="breadcrumb"></div>
    </div>

    <!-- LAPTOP FRAME -->
    <div id="laptopContainer">
      <div id="laptopScreenBezel">
        <div id="laptopWebcam"></div>
        <div id="screen"></div>
      </div>
      <div id="laptopBase">
        <div id="laptopNotch"></div>
      </div>
    </div>

    <!-- CAPTIONS -->
    <div id="captions"></div>

    <!-- CHARACTERS -->
    <div class="char-layer">
      <img id="peterImg" src="assets/peter.png" alt="Peter Griffin">
      <img id="stewieImg" src="assets/stewie.png" alt="Stewie Griffin">
    </div>
  </div>

  <script>
    const CAPTIONS_DATA = {captions_json_str};
    const TOTAL_DURATION = {total_duration};
    const TOTAL_SECS = {total_secs};

    const screenElem = document.getElementById("screen");
    const stepLabel = document.getElementById("stepLabel");
    const sceneTitle = document.getElementById("sceneTitle");
    const breadcrumb = document.getElementById("breadcrumb");
    const captionsElem = document.getElementById("captions");
    const peterImg = document.getElementById("peterImg");
    const stewieImg = document.getElementById("stewieImg");

    // Initialize progress bar
    const progBar = document.getElementById("progressBar");
    progBar.innerHTML = "";
    for (let i = 0; i < TOTAL_SECS; i++) {{
      const seg = document.createElement("div");
      seg.className = "prog-seg";
      seg.innerHTML = '<div class="prog-fill"></div>';
      progBar.appendChild(seg);
    }}
    const progFills = document.querySelectorAll(".prog-fill");

    // Easing helpers
    function easeOutCubic(x) {{ return 1 - Math.pow(1 - x, 3); }}
    function easeInOutQuad(x) {{ return x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2; }}
    function clamp(val, min, max) {{ return Math.max(min, Math.min(max, val)); }}

    // Section cues across the 71.44s timeline
    const SECTIONS = [
      {{ start: 0.00, end: 4.80, step: "RAM BOTTLENECK", title: "Is Your RAM Redlining?", path: ["Task Manager", "Memory: 94%", "ALERT"] }},
      {{ start: 4.80, end: 10.08, step: "WINDOWS OPTIMIZATION", title: "4 Ways To Free Up RAM", path: ["4 Proven Steps", "Instant Speed Boost"] }},
      {{ start: 10.08, end: 20.88, step: "METHOD 1 · CLOSE APPS", title: "Task Manager: End Task", path: ["Win + X", "Task Manager", "Processes", "End Task"] }},
      {{ start: 20.88, end: 28.96, step: "METHOD 2 · STARTUP APPS", title: "Disable Startup Hoggers", path: ["Task Manager", "Startup Apps", "Right-Click", "Disable"] }},
      {{ start: 28.96, end: 37.76, step: "METHOD 2 · BACKGROUND", title: "Save Background RAM", path: ["Startup Impact: High", "Disabled", "+1.8 GB RAM Saved"] }},
      {{ start: 37.76, end: 46.08, step: "METHOD 3 · CHROME", title: "Turn On Memory Saver", path: ["Google Chrome", "Settings", "Performance", "Memory Saver: ON"] }},
      {{ start: 46.08, end: 53.20, step: "METHOD 3 · SYSTEM", title: "Stop Background Chrome", path: ["Google Chrome", "Settings", "System", "Background Apps: OFF"] }},
      {{ start: 53.20, end: 60.00, step: "METHOD 4 · RESTART PC", title: "Clear The RAM Cache", path: ["Start", "Power", "Restart", "Flush Cache"] }},
      {{ start: 60.00, end: 63.60, step: "METHOD 4 · FRESH START", title: "RAM Restored & Fast", path: ["Memory Drops 94% ➔ 21%", "Clean State"] }},
      {{ start: 63.60, end: 68.08, step: "RECAP & SUMMARY", title: "4 Easy Ways Complete", path: ["Keep Your PC Running Fast", "Zero Cost"] }},
      {{ start: 68.08, end: 72.00, step: "SUBSCRIBE", title: "Follow @Ez_peter", path: ["Subscribe", "Daily Windows & PC Tips"] }}
    ];

    function renderBreadcrumb(pathList) {{
      return pathList.map((item, idx) => {{
        const isLast = idx === pathList.length - 1;
        const cls = isLast ? "path-action" : "path-token";
        const arrow = isLast ? "" : '<span class="path-arrow">➔</span>';
        return `<span class="${{cls}}">${{item}}</span>${{arrow}}`;
      }}).join("");
    }}

    function cursorSVG(x, y, clicking = false) {{
      return `
        <div class="win-cursor" style="left:${{x}}px; top:${{y}}px; transform:${{clicking ? 'scale(0.85)' : 'scale(1)'}};">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="#000000" stroke="#ffffff" stroke-width="1.5">
            <path d="M3 3l7 18 3-7 7-3L3 3z"/>
          </svg>
        </div>
        ${{clicking ? `<div class="click-ripple" style="left:${{x}}px; top:${{y}}px;"></div>` : ''}}
      `;
    }}

    const winTaskbarHTML = `
      <div class="win-taskbar">
        <div class="win-taskbar-center">
          <div class="tb-btn"><svg width="18" height="18" viewBox="0 0 24 24" fill="#0078d4"><path d="M3 3h8v8H3zM13 3h8v8h-8zM3 13h8v8H3zM13 13h8v8h-8z"/></svg></div>
          <div class="tb-btn"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#475569" stroke-width="2.5"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg></div>
          <div class="tb-btn active"><svg width="18" height="18" viewBox="0 0 24 24" fill="#0284c7"><rect x="3" y="3" width="18" height="18" rx="2" fill="none" stroke="#0284c7" stroke-width="2"/><line x1="3" y1="9" x2="21" y2="9" stroke="#0284c7" stroke-width="2"/><line x1="9" y1="21" x2="9" y2="9" stroke="#0284c7" stroke-width="2"/></svg></div>
          <div class="tb-btn"><svg width="18" height="18" viewBox="0 0 24 24" fill="#ea580c"><circle cx="12" cy="12" r="9" fill="none" stroke="#ea580c" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="#ea580c"/></svg></div>
        </div>
        <div style="position:absolute; right:16px; font-size:11px; color:#475569; text-align:right;">10:45 AM<br>11/25/2026</div>
      </div>
    `;

    function renderScreen(t) {{
      // SCENE 0: HOOK (0.00 - 4.80s)
      if (t < 4.80) {{
        const dialPct = Math.min(94.8, 88 + t * 1.5).toFixed(1);
        return `
          <div class="win-desktop" style="align-items:center; justify-content:center;">
            <div style="background:#ffffff; border-radius:18px; padding:32px 48px; text-align:center; box-shadow:0 25px 50px rgba(0,0,0,0.15); width:640px; border:2px solid #fee2e2;">
              <div style="background:#fee2e2; color:#dc2626; padding:6px 18px; border-radius:20px; font-weight:800; font-size:14px; display:inline-block; margin-bottom:12px;">⚠ CRITICAL MEMORY ALERT</div>
              <div style="font-size:36px; font-weight:900; color:#1e293b; margin-bottom:8px;">RAM Usage Redlining!</div>
              <div style="font-size:68px; font-weight:900; color:#dc2626; line-height:1.1; margin:8px 0;">${{dialPct}}%</div>
              <div style="font-size:18px; color:#64748b; font-weight:600; margin-bottom:16px;">15.1 GB of 16 GB Consumed by Background Apps</div>
              <div style="width:100%; height:14px; background:#f1f5f9; border-radius:7px; overflow:hidden;">
                <div style="width:${{dialPct}}%; height:100%; background:linear-gradient(90deg, #f59e0b, #ef4444); border-radius:7px;"></div>
              </div>
            </div>
            ${{winTaskbarHTML}}
          </div>
        `;
      }}

      // SCENE 1: 4 WAYS OVERVIEW (4.80 - 10.08s)
      if (t < 10.08) {{
        return `
          <div class="win-desktop" style="align-items:center; justify-content:center;">
            <div style="width:780px; background:#ffffff; border-radius:18px; padding:28px 36px; box-shadow:0 20px 45px rgba(0,0,0,0.12);">
              <div style="font-size:28px; font-weight:900; color:#0f172a; margin-bottom:18px; text-align:center;">4 Easy Ways to Free Up RAM</div>
              <div style="display:grid; grid-template-columns:1fr 1fr; gap:16px;">
                <div style="background:#eff6ff; border:2px solid #1a6cf0; border-radius:12px; padding:16px; display:flex; align-items:center; gap:14px;">
                  <div style="width:40px; height:40px; background:#1a6cf0; color:#fff; border-radius:10px; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:18px;">1</div>
                  <div><div style="font-weight:800; font-size:15px; color:#1e293b;">Close Heavy Tasks</div><div style="font-size:12px; color:#64748b;">Task Manager ➔ End Task</div></div>
                </div>
                <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px; padding:16px; display:flex; align-items:center; gap:14px;">
                  <div style="width:40px; height:40px; background:#64748b; color:#fff; border-radius:10px; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:18px;">2</div>
                  <div><div style="font-weight:800; font-size:15px; color:#1e293b;">Disable Startup Apps</div><div style="font-size:12px; color:#64748b;">Startup Apps ➔ Disable</div></div>
                </div>
                <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px; padding:16px; display:flex; align-items:center; gap:14px;">
                  <div style="width:40px; height:40px; background:#64748b; color:#fff; border-radius:10px; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:18px;">3</div>
                  <div><div style="font-weight:800; font-size:15px; color:#1e293b;">Browser Memory Saver</div><div style="font-size:12px; color:#64748b;">Chrome ➔ Performance</div></div>
                </div>
                <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px; padding:16px; display:flex; align-items:center; gap:14px;">
                  <div style="width:40px; height:40px; background:#64748b; color:#fff; border-radius:10px; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:18px;">4</div>
                  <div><div style="font-weight:800; font-size:15px; color:#1e293b;">Restart & Clear Cache</div><div style="font-size:12px; color:#64748b;">Power ➔ Restart PC</div></div>
                </div>
              </div>
            </div>
            ${{winTaskbarHTML}}
          </div>
        `;
      }}

      // SCENE 2: METHOD 1 - TASK MANAGER END TASK (10.08 - 20.88s)
      if (t < 20.88) {{
        const m1Elapsed = t - 10.08;
        const showMenu = m1Elapsed > 3.0 && m1Elapsed < 7.0;
        const ended = m1Elapsed >= 7.0;
        const curX = showMenu ? 380 : 340 + Math.sin(m1Elapsed * 2) * 20;
        const curY = showMenu ? 190 : 160;
        const clicking = (m1Elapsed >= 2.8 && m1Elapsed <= 3.2) || (m1Elapsed >= 6.8 && m1Elapsed <= 7.2);

        return `
          <div class="win-desktop">
            <div class="app-window">
              <div class="app-titlebar">
                <div style="display:flex; align-items:center; gap:8px;">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="#0284c7"><rect x="3" y="3" width="18" height="18" rx="2" fill="none" stroke="#0284c7" stroke-width="2"/><line x1="3" y1="9" x2="21" y2="9" stroke="#0284c7" stroke-width="2"/><line x1="9" y1="21" x2="9" y2="9" stroke="#0284c7" stroke-width="2"/></svg>
                  <span>Task Manager</span>
                </div>
                <div style="background:#fee2e2; color:#dc2626; padding:3px 10px; border-radius:12px; font-size:12px; font-weight:700;">
                  Memory: ${{ended ? '62%' : '94%'}}
                </div>
                <div class="app-controls">
                  <div class="app-ctrl-dot" style="background:#cbd5e1;"></div>
                  <div class="app-ctrl-dot" style="background:#cbd5e1;"></div>
                  <div class="app-ctrl-dot" style="background:#f87171;"></div>
                </div>
              </div>
              <div class="tm-layout">
                <div class="tm-sidebar">
                  <div class="tm-tab active">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>
                    <span>Processes</span>
                  </div>
                  <div class="tm-tab">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
                    <span>Performance</span>
                  </div>
                  <div class="tm-tab">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
                    <span>Startup apps</span>
                  </div>
                </div>
                <div class="tm-main">
                  <table class="tm-table">
                    <thead>
                      <tr><th>Name</th><th style="width:110px;">Status</th><th style="width:120px;">Memory</th><th style="width:90px;">CPU</th></tr>
                    </thead>
                    <tbody>
                      <tr class="tm-row ${{ended ? '' : 'selected'}}" style="${{ended ? 'opacity:0.35;' : ''}}">
                        <td style="font-weight:700; display:flex; align-items:center; gap:8px;">
                          <svg width="16" height="16" viewBox="0 0 24 24" fill="#ea580c"><circle cx="12" cy="12" r="8"/></svg>
                          Google Chrome (22 tabs)
                        </td>
                        <td>${{ended ? '<span style="color:#ef4444;font-weight:700;">Terminated</span>' : 'Running'}}</td>
                        <td style="font-weight:800; color:${{ended ? '#64748b' : '#dc2626'}};">${{ended ? '0 MB' : '3,850 MB'}}</td>
                        <td>${{ended ? '0%' : '14.2%'}}</td>
                      </tr>
                      <tr class="tm-row">
                        <td style="font-weight:600;">System Background Host</td>
                        <td>Running</td>
                        <td>620 MB</td>
                        <td>1.1%</td>
                      </tr>
                      <tr class="tm-row">
                        <td style="font-weight:600;">Windows Explorer</td>
                        <td>Running</td>
                        <td>480 MB</td>
                        <td>0.8%</td>
                      </tr>
                    </tbody>
                  </table>
                  ${{ended ? `
                    <div style="margin-top:16px; background:#ecfdf5; border:1px solid #6ee7b7; border-radius:10px; padding:12px 18px; display:flex; align-items:center; gap:12px;">
                      <div style="background:#10b981; color:#fff; border-radius:50%; width:28px; height:28px; display:flex; align-items:center; justify-content:center; font-weight:900;">✓</div>
                      <div><div style="font-weight:800; color:#065f46; font-size:15px;">Task Ended Successfully!</div><div style="font-size:13px; color:#047857;">Instant relief: +3.85 GB RAM returned to system</div></div>
                    </div>
                  ` : ''}}
                </div>
              </div>
              ${{showMenu ? `
                <div class="ctx-menu" style="left:260px; top:110px;">
                  <div class="ctx-item">Expand</div>
                  <div class="ctx-item">Restart</div>
                  <div class="ctx-item highlight">
                    <span>End task</span>
                    <span style="font-size:11px; opacity:0.8;">Del</span>
                  </div>
                  <div class="ctx-item">Resource values</div>
                  <div class="ctx-item">Open file location</div>
                </div>
              ` : ''}}
            </div>
            ${{cursorSVG(curX, curY, clicking)}}
            ${{winTaskbarHTML}}
          </div>
        `;
      }}

      // SCENE 3: METHOD 2 - STARTUP APPS (20.88 - 37.76s)
      if (t < 37.76) {{
        const m2Elapsed = t - 20.88;
        const disabledApps = m2Elapsed > 4.5;
        const showCtx = m2Elapsed > 2.0 && m2Elapsed < 4.5;
        const curX = showCtx ? 440 : 420;
        const curY = showCtx ? 180 : 140;
        const clicking = (m2Elapsed >= 1.8 && m2Elapsed <= 2.2) || (m2Elapsed >= 4.3 && m2Elapsed <= 4.7);

        return `
          <div class="win-desktop">
            <div class="app-window">
              <div class="app-titlebar">
                <div style="display:flex; align-items:center; gap:8px;">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="#0284c7"><rect x="3" y="3" width="18" height="18" rx="2" fill="none" stroke="#0284c7" stroke-width="2"/><line x1="3" y1="9" x2="21" y2="9" stroke="#0284c7" stroke-width="2"/><line x1="9" y1="21" x2="9" y2="9" stroke="#0284c7" stroke-width="2"/></svg>
                  <span>Task Manager · Startup apps</span>
                </div>
                <div class="app-controls">
                  <div class="app-ctrl-dot" style="background:#cbd5e1;"></div>
                  <div class="app-ctrl-dot" style="background:#cbd5e1;"></div>
                  <div class="app-ctrl-dot" style="background:#f87171;"></div>
                </div>
              </div>
              <div class="tm-layout">
                <div class="tm-sidebar">
                  <div class="tm-tab">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>
                    <span>Processes</span>
                  </div>
                  <div class="tm-tab">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
                    <span>Performance</span>
                  </div>
                  <div class="tm-tab active">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
                    <span>Startup apps</span>
                  </div>
                </div>
                <div class="tm-main">
                  <table class="tm-table">
                    <thead>
                      <tr><th>Name</th><th style="width:140px;">Status</th><th style="width:130px;">Startup Impact</th></tr>
                    </thead>
                    <tbody>
                      <tr class="tm-row ${{showCtx ? 'selected' : ''}}">
                        <td style="font-weight:700;">Discord</td>
                        <td>
                          <span style="background:${{disabledApps ? '#f1f5f9' : '#dcfce7'}}; color:${{disabledApps ? '#64748b' : '#15803d'}}; padding:3px 10px; border-radius:12px; font-weight:700; font-size:12px;">
                            ${{disabledApps ? 'Disabled' : 'Enabled'}}
                          </span>
                        </td>
                        <td style="color:#ef4444; font-weight:700;">High</td>
                      </tr>
                      <tr class="tm-row">
                        <td style="font-weight:700;">Spotify</td>
                        <td>
                          <span style="background:${{disabledApps ? '#f1f5f9' : '#dcfce7'}}; color:${{disabledApps ? '#64748b' : '#15803d'}}; padding:3px 10px; border-radius:12px; font-weight:700; font-size:12px;">
                            ${{disabledApps ? 'Disabled' : 'Enabled'}}
                          </span>
                        </td>
                        <td style="color:#ef4444; font-weight:700;">High</td>
                      </tr>
                      <tr class="tm-row">
                        <td style="font-weight:600;">Epic Games Launcher</td>
                        <td>
                          <span style="background:${{disabledApps ? '#f1f5f9' : '#dcfce7'}}; color:${{disabledApps ? '#64748b' : '#15803d'}}; padding:3px 10px; border-radius:12px; font-weight:700; font-size:12px;">
                            ${{disabledApps ? 'Disabled' : 'Enabled'}}
                          </span>
                        </td>
                        <td style="color:#f59e0b; font-weight:700;">Medium</td>
                      </tr>
                    </tbody>
                  </table>
                  ${{disabledApps ? `
                    <div style="margin-top:16px; background:#eff6ff; border:1px solid #bfdbfe; border-radius:10px; padding:12px 18px; display:flex; align-items:center; gap:12px;">
                      <div style="background:#1a6cf0; color:#fff; border-radius:50%; width:28px; height:28px; display:flex; align-items:center; justify-content:center; font-weight:900;">✓</div>
                      <div><div style="font-weight:800; color:#1e40af; font-size:15px;">Apps Disabled From Startup!</div><div style="font-size:13px; color:#2563eb;">No background auto-launch \u2022 Saves ~1.8 GB RAM on boot</div></div>
                    </div>
                  ` : ''}}
                </div>
              </div>
              ${{showCtx ? `
                <div class="ctx-menu" style="left:340px; top:110px;">
                  <div class="ctx-item highlight">Disable</div>
                  <div class="ctx-item">Open file location</div>
                  <div class="ctx-item">Search online</div>
                  <div class="ctx-item">Properties</div>
                </div>
              ` : ''}}
            </div>
            ${{cursorSVG(curX, curY, clicking)}}
            ${{winTaskbarHTML}}
          </div>
        `;
      }}

      // SCENE 4: METHOD 3 - CHROME SETTINGS (37.76 - 53.20s)
      if (t < 53.20) {{
        const isPart2 = t >= 46.08;
        const subElapsed = isPart2 ? (t - 46.08) : (t - 37.76);
        const toggleActive = subElapsed > 2.5;
        const curX = 760;
        const curY = 160;
        const clicking = subElapsed >= 2.3 && subElapsed <= 2.7;

        return `
          <div class="win-desktop">
            <div class="app-window">
              <div class="app-titlebar" style="background:#f1f5f9;">
                <div style="display:flex; align-items:center; gap:12px; width:70%;">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="#ea580c"><circle cx="12" cy="12" r="8"/></svg>
                  <div style="background:#ffffff; border:1px solid #cbd5e1; border-radius:20px; padding:4px 16px; font-size:12px; color:#475569; width:100%; display:flex; align-items:center; gap:6px;">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="#10b981"><circle cx="12" cy="12" r="8"/></svg>
                    <span>chrome://settings/${{isPart2 ? 'system' : 'performance'}}</span>
                  </div>
                </div>
                <div class="app-controls">
                  <div class="app-ctrl-dot" style="background:#cbd5e1;"></div>
                  <div class="app-ctrl-dot" style="background:#cbd5e1;"></div>
                  <div class="app-ctrl-dot" style="background:#f87171;"></div>
                </div>
              </div>
              <div class="tm-layout">
                <div class="tm-sidebar" style="width:190px;">
                  <div class="tm-tab" style="color:#64748b;">You and Google</div>
                  <div class="tm-tab" style="color:#64748b;">Privacy and security</div>
                  <div class="tm-tab ${{isPart2 ? '' : 'active'}}">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
                    <span>Performance</span>
                  </div>
                  <div class="tm-tab ${{isPart2 ? 'active' : ''}}">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-2 2 2 2 0 01-2-2v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83 0 2 2 0 010-2.83l.06-.06a1.65 1.65 0 00.33-1.82 1.65 1.65 0 00-1.51-1H3a2 2 0 01-2-2 2 2 0 012-2h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 010-2.83 2 2 0 012.83 0l.06.06a1.65 1.65 0 001.82.33H9a1.65 1.65 0 001-1.51V3a2 2 0 012-2 2 2 0 012 2v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 0 2 2 0 010 2.83l-.06.06a1.65 1.65 0 00-.33 1.82V9a1.65 1.65 0 001.51 1H21a2 2 0 012 2 2 2 0 01-2 2h-.09a1.65 1.65 0 00-1.51 1z"/></svg>
                    <span>System</span>
                  </div>
                </div>
                <div class="tm-main" style="padding:24px;">
                  ${{!isPart2 ? `
                    <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px; padding:20px; display:flex; align-items:center; justify-content:space-between;">
                      <div style="max-width:520px;">
                        <div style="font-size:18px; font-weight:800; color:#0f172a; margin-bottom:6px;">Memory Saver</div>
                        <div style="font-size:13px; color:#64748b; line-height:1.4;">When on, Chrome frees up memory from inactive tabs so active tabs and other apps have more computer resources and Chrome stays fast.</div>
                      </div>
                      <div class="switch-ui ${{toggleActive ? 'on' : ''}}">
                        <div class="switch-knob"></div>
                      </div>
                    </div>
                    ${{toggleActive ? `
                      <div style="margin-top:16px; background:#eff6ff; border:1px solid #bfdbfe; border-radius:10px; padding:12px 18px; display:flex; align-items:center; gap:12px;">
                        <div style="background:#1a6cf0; color:#fff; border-radius:50%; width:28px; height:28px; display:flex; align-items:center; justify-content:center; font-weight:900;">✓</div>
                        <div style="font-weight:700; color:#1e40af; font-size:14px;">Memory Saver Activated! Automatically suspends idle background tabs.</div>
                      </div>
                    ` : ''}}
                  ` : `
                    <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px; padding:20px; display:flex; align-items:center; justify-content:space-between;">
                      <div style="max-width:520px;">
                        <div style="font-size:17px; font-weight:800; color:#0f172a; margin-bottom:6px;">Continue running background apps when Google Chrome is closed</div>
                        <div style="font-size:13px; color:#64748b; line-height:1.4;">Stops Chrome processes and extension services from silently hoarding RAM in the background after closing the browser window.</div>
                      </div>
                      <div class="switch-ui ${{toggleActive ? '' : 'on'}}">
                        <div class="switch-knob"></div>
                      </div>
                    </div>
                    ${{toggleActive ? `
                      <div style="margin-top:16px; background:#ecfdf5; border:1px solid #6ee7b7; border-radius:10px; padding:12px 18px; display:flex; align-items:center; gap:12px;">
                        <div style="background:#10b981; color:#fff; border-radius:50%; width:28px; height:28px; display:flex; align-items:center; justify-content:center; font-weight:900;">✓</div>
                        <div style="font-weight:700; color:#065f46; font-size:14px;">Option Disabled! Completely stops background memory drain when Chrome closes.</div>
                      </div>
                    ` : ''}}
                  `}}
                </div>
              </div>
            </div>
            ${{cursorSVG(curX, curY, clicking)}}
            ${{winTaskbarHTML}}
          </div>
        `;
      }}

      // SCENE 5: METHOD 4 - RESTART PC & CACHE FLUSH (53.20 - 63.60s)
      if (t < 63.60) {{
        const m4Elapsed = t - 53.20;
        const rebooting = m4Elapsed > 2.0 && m4Elapsed < 6.0;
        const fresh = m4Elapsed >= 6.0;

        if (rebooting) {{
          return `
            <div class="win-desktop" style="background:#0a0a0a; align-items:center; justify-content:center;">
              <div style="text-align:center;">
                <div style="width:50px; height:50px; border:4px solid rgba(255,255,255,0.2); border-top-color:#1a6cf0; border-radius:50%; animation:spin 1s linear infinite; margin:0 auto 20px;"></div>
                <div style="font-size:26px; font-weight:800; color:#ffffff; margin-bottom:8px;">Restarting...</div>
                <div style="background:rgba(26,108,240,0.25); color:#60a5fa; border:1px solid #1a6cf0; padding:6px 18px; border-radius:20px; font-size:14px; font-weight:700; display:inline-block;">
                  FLUSHING STANDBY RAM CACHE
                </div>
              </div>
            </div>
          `;
        }}

        return `
          <div class="win-desktop" style="align-items:center; justify-content:center;">
            <div style="background:#ffffff; border-radius:18px; padding:32px 48px; text-align:center; box-shadow:0 25px 50px rgba(0,0,0,0.15); width:640px; border:2px solid ${{fresh ? '#bbf7d0' : '#e2e8f0'}};">
              <div style="background:${{fresh ? '#dcfce7' : '#e0f2fe'}}; color:${{fresh ? '#15803d' : '#0369a1'}}; padding:6px 18px; border-radius:20px; font-weight:800; font-size:14px; display:inline-block; margin-bottom:12px;">
                ${{fresh ? '✓ FRESH SYSTEM START' : 'WINDOWS POWER REBOOT'}}
              </div>
              <div style="font-size:32px; font-weight:900; color:#1e293b; margin-bottom:8px;">
                ${{fresh ? 'RAM Cache Emptied!' : 'Restarting Clears Standby Cache'}}
              </div>
              <div style="font-size:68px; font-weight:900; color:${{fresh ? '#10b981' : '#1a6cf0'}}; line-height:1.1; margin:8px 0;">
                ${{fresh ? '21.4%' : '94.2%'}}
              </div>
              <div style="font-size:18px; color:#64748b; font-weight:600; margin-bottom:16px;">
                ${{fresh ? 'Only 3.4 GB / 16 GB Used \u2022 Over 12 GB Free!' : 'Flushes ghost memory cache instantly'}}
              </div>
              <div style="width:100%; height:14px; background:#f1f5f9; border-radius:7px; overflow:hidden;">
                <div style="width:${{fresh ? '21.4%' : '94.2%'}}; height:100%; background:${{fresh ? '#10b981' : '#1a6cf0'}}; border-radius:7px;"></div>
              </div>
            </div>
            ${{winTaskbarHTML}}
          </div>
        `;
      }}

      // SCENE 6: OUTRO & RECAP (63.60s - END)
      return `
        <div class="win-desktop" style="align-items:center; justify-content:center;">
          <div style="width:780px; background:#ffffff; border-radius:18px; padding:28px 36px; box-shadow:0 20px 45px rgba(0,0,0,0.12); text-align:center;">
            <div style="background:#e0f2fe; color:#0369a1; padding:4px 16px; border-radius:16px; font-weight:800; font-size:13px; display:inline-block; margin-bottom:12px;">
              PC PERFORMANCE RESTORED
            </div>
            <div style="font-size:28px; font-weight:900; color:#0f172a; margin-bottom:16px;">
              4 Ways To Free Up RAM Recap
            </div>
            <div style="text-align:left; display:flex; flex-direction:column; gap:10px; margin-bottom:20px;">
              <div style="display:flex; align-items:center; gap:12px; font-weight:700; font-size:15px; color:#1e293b;">
                <span style="background:#10b981; color:#fff; border-radius:50%; width:24px; height:24px; display:flex; align-items:center; justify-content:center; font-size:12px;">✓</span>
                1. Close heavy tasks in Task Manager (End Task)
              </div>
              <div style="display:flex; align-items:center; gap:12px; font-weight:700; font-size:15px; color:#1e293b;">
                <span style="background:#10b981; color:#fff; border-radius:50%; width:24px; height:24px; display:flex; align-items:center; justify-content:center; font-size:12px;">✓</span>
                2. Disable high-impact startup apps (Discord, Spotify)
              </div>
              <div style="display:flex; align-items:center; gap:12px; font-weight:700; font-size:15px; color:#1e293b;">
                <span style="background:#10b981; color:#fff; border-radius:50%; width:24px; height:24px; display:flex; align-items:center; justify-content:center; font-size:12px;">✓</span>
                3. Chrome: Memory Saver ON & Background Apps OFF
              </div>
              <div style="display:flex; align-items:center; gap:12px; font-weight:700; font-size:15px; color:#1e293b;">
                <span style="background:#10b981; color:#fff; border-radius:50%; width:24px; height:24px; display:flex; align-items:center; justify-content:center; font-size:12px;">✓</span>
                4. Restart PC to flush stale standby cache
              </div>
            </div>
            <div style="background:#1a6cf0; color:#ffffff; padding:12px 24px; border-radius:24px; font-size:18px; font-weight:800; display:inline-block; box-shadow:0 8px 20px rgba(26,108,240,0.35);">
              Subscribe to @Ez_peter for Daily Tech Tips! 🚀
            </div>
          </div>
          ${{winTaskbarHTML}}
        </div>
      `;
    }}

    let currentChunkIdx = -1;

    window.renderAt = function(t) {{
      const clampedT = clamp(t, 0, TOTAL_DURATION);

      // 1. Render Screen Scene
      screenElem.innerHTML = renderScreen(clampedT);

      // 2. Progress Bar
      const currentSecIdx = Math.floor(clampedT);
      const secFraction = clampedT - currentSecIdx;
      for (let s = 0; s < TOTAL_SECS; s++) {{
        if (s < currentSecIdx) {{
          progFills[s].style.width = "100%";
        }} else if (s === currentSecIdx) {{
          progFills[s].style.width = `${{(secFraction * 100).toFixed(1)}}%`;
        }} else {{
          progFills[s].style.width = "0%";
        }}
      }}

      // 3. Section Titles & Breadcrumbs
      let sec = SECTIONS[0];
      for (let i = 0; i < SECTIONS.length; i++) {{
        if (clampedT >= SECTIONS[i].start) sec = SECTIONS[i];
      }}
      stepLabel.innerText = sec.step;
      sceneTitle.innerText = sec.title;
      breadcrumb.innerHTML = renderBreadcrumb(sec.path);

      // 4. Character Animations (Peter Left, Stewie Right with smooth 0.22s slide-in)
      const turns = CAPTIONS_DATA.turn_ranges;
      let activeTurn = null;
      for (let i = 0; i < turns.length; i++) {{
        if (clampedT >= turns[i].start && clampedT <= turns[i].end) {{
          activeTurn = turns[i];
          break;
        }}
      }}
      if (!activeTurn && turns.length > 0) {{
        for (let i = 0; i < turns.length - 1; i++) {{
          if (clampedT > turns[i].end && clampedT < turns[i+1].start) {{
            const mid = (turns[i].end + turns[i+1].start) / 2;
            activeTurn = (clampedT < mid) ? turns[i] : turns[i+1];
            break;
          }}
        }}
        if (!activeTurn) activeTurn = turns[turns.length - 1];
      }}

      const isPeter = activeTurn && activeTurn.speaker.toLowerCase() === "peter";
      const isStewie = activeTurn && activeTurn.speaker.toLowerCase() === "stewie";

      if (isPeter) {{
        const turnElapsed = clampedT - activeTurn.start;
        const turnRemaining = activeTurn.end - clampedT;
        let peterX = 0;
        if (turnElapsed < 0.22) {{
          const inFrac = easeOutCubic(clamp(turnElapsed / 0.22, 0, 1));
          peterX = -1200 * (1 - inFrac);
        }} else if (turnRemaining < 0.22) {{
          const outFrac = easeInOutQuad(clamp((0.22 - turnRemaining) / 0.22, 0, 1));
          peterX = -1200 * outFrac;
        }}
        const bobY = Math.sin(clampedT * Math.PI * 4) * 6;
        const breathScale = 1.0 + 0.012 * Math.sin(clampedT * Math.PI * 2);
        peterImg.style.transform = `translateX(${{peterX}}px) translateY(${{bobY}}px) scale(${{breathScale}})`;
        stewieImg.style.transform = "translateX(1200px)";
      }} else if (isStewie) {{
        const turnElapsed = clampedT - activeTurn.start;
        const turnRemaining = activeTurn.end - clampedT;
        let stewieX = 0;
        if (turnElapsed < 0.22) {{
          const inFrac = easeOutCubic(clamp(turnElapsed / 0.22, 0, 1));
          stewieX = 1200 * (1 - inFrac);
        }} else if (turnRemaining < 0.22) {{
          const outFrac = easeInOutQuad(clamp((0.22 - turnRemaining) / 0.22, 0, 1));
          stewieX = 1200 * outFrac;
        }}
        const bobY = Math.sin(clampedT * Math.PI * 4) * 6;
        const breathScale = 1.0 + 0.012 * Math.sin(clampedT * Math.PI * 2);
        stewieImg.style.transform = `translateX(${{stewieX}}px) translateY(${{bobY}}px) scale(${{breathScale}})`;
        peterImg.style.transform = "translateX(-1200px)";
      }} else {{
        peterImg.style.transform = "translateX(-1200px)";
        stewieImg.style.transform = "translateX(1200px)";
      }}

      // 5. Captions & Active Word
      if (window.hideCaptions) {{
        captionsElem.innerHTML = "";
        return;
      }}

      const chunks = CAPTIONS_DATA.chunks;
      let activeChunk = chunks.find(c => clampedT >= c.start && clampedT < c.display_end);

      if (!activeChunk) {{
        currentChunkIdx = -1;
        captionsElem.innerHTML = "";
        return;
      }}

      if (currentChunkIdx !== activeChunk.chunk_index) {{
        currentChunkIdx = activeChunk.chunk_index;
        captionsElem.innerHTML = activeChunk.words.map((w, idx) => 
          `<span class="caption-word" id="w_${{idx}}">${{w.text}}</span>`
        ).join("");
      }}

      activeChunk.words.forEach((w, idx) => {{
        const wordEl = document.getElementById(`w_${{idx}}`);
        if (wordEl) {{
          if (clampedT >= w.global_start && clampedT <= w.global_end) {{
            wordEl.classList.add("word-active");
          }} else {{
            wordEl.classList.remove("word-active");
          }}
        }}
      }});
    }};

    // Initial render
    window.renderAt(0);
  </script>
</body>
</html>
"""

with open("video-engine/four_ways_ram.html", "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"Generated video-engine/four_ways_ram.html successfully! ({total_duration:.2f}s duration)")
