import json

captions_data = json.load(open("video-engine/four_ways_ram_captions.json", encoding="utf-8"))

html_template = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>4 Easy Ways to Free Up RAM - Ez_peter</title>
  <style>
    :root {
      --bg: #000000;
      --text: #0d0d0d;
      --accent: #1a6cf0;
      --accent-hover: #1557c0;
      --red: #e53935;
      --green: #10b981;
      --gold: #f59e0b;
      --cyan: #06b6d4;
    }
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      -webkit-font-smoothing: antialiased;
    }
    body {
      background: #000;
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 100vh;
      font-family: 'Segoe UI Variable Display', 'Segoe UI', Inter, system-ui, sans-serif;
      overflow: hidden;
    }
    
    #stage {
      position: relative;
      width: 1080px;
      height: 1920px;
      background: #000000;
      overflow: hidden;
    }

    #minecraftBg {
      position: absolute;
      top: 0;
      left: 0;
      width: 1080px;
      height: 1920px;
      object-fit: cover;
      z-index: 1;
    }

    /* TOP AREA */
    #topArea {
      position: absolute;
      top: 55px;
      left: 60px;
      width: 960px;
      display: flex;
      flex-direction: column;
      align-items: center;
      z-index: 20;
    }
    #progressBar {
      width: 100%;
      height: 8px;
      display: flex;
      gap: 3px;
      margin-bottom: 20px;
    }
    .prog-seg {
      flex: 1;
      height: 100%;
      background: rgba(255, 255, 255, 0.25);
      border-radius: 4px;
      overflow: hidden;
    }
    .prog-fill {
      width: 0%;
      height: 100%;
      background: #38bdf8;
      box-shadow: 0 0 8px #38bdf8;
    }
    #pillTag {
      background: rgba(0, 0, 0, 0.7);
      backdrop-filter: blur(12px);
      color: #ffffff;
      font-size: 19px;
      font-weight: 800;
      letter-spacing: 2px;
      padding: 6px 20px;
      border-radius: 20px;
      margin-bottom: 10px;
      border: 1px solid rgba(255, 255, 255, 0.15);
      box-shadow: 0 4px 15px rgba(0,0,0,0.4);
    }
    #stepLabel {
      color: #38bdf8;
      font-size: 24px;
      font-weight: 900;
      letter-spacing: 3px;
      text-transform: uppercase;
      margin-bottom: 6px;
      height: 30px;
      text-shadow: 0 2px 10px rgba(0, 0, 0, 0.95);
    }
    #sceneTitle {
      font-size: 50px;
      font-weight: 900;
      text-align: center;
      line-height: 1.1;
      margin-bottom: 8px;
      height: 60px;
      color: #ffffff;
      text-shadow: 0 4px 16px rgba(0, 0, 0, 0.95);
      letter-spacing: -0.5px;
    }
    #breadcrumb {
      font-size: 21px;
      font-weight: 800;
      color: #f1f5f9;
      text-align: center;
      height: 36px;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      background: rgba(15, 23, 42, 0.75);
      backdrop-filter: blur(12px);
      padding: 2px 16px;
      border-radius: 20px;
      border: 1px solid rgba(255, 255, 255, 0.15);
      box-shadow: 0 4px 15px rgba(0,0,0,0.4);
    }
    .path-token {
      background: rgba(255, 255, 255, 0.2);
      color: #ffffff;
      padding: 2px 10px;
      border-radius: 6px;
      font-size: 18px;
      font-weight: 800;
    }
    .path-arrow {
      color: #38bdf8;
      font-size: 17px;
    }
    .path-action {
      background: #1a6cf0;
      color: #ffffff;
      padding: 2px 12px;
      border-radius: 6px;
      font-size: 18px;
      font-weight: 800;
      box-shadow: 0 2px 8px rgba(26, 108, 240, 0.5);
    }

    /* CENTER SHOWCASE CONTAINER */
    #showcaseContainer {
      position: absolute;
      top: 290px;
      left: 60px;
      width: 960px;
      height: 590px;
      z-index: 10;
      display: flex;
      align-items: center;
      justify-content: center;
    }

    /* CARD STYLES */
    .showcase-card {
      width: 100%;
      height: 100%;
      background: rgba(15, 23, 42, 0.88);
      backdrop-filter: blur(24px);
      border-radius: 24px;
      border: 1.5px solid rgba(255, 255, 255, 0.18);
      box-shadow: 0 25px 60px rgba(0, 0, 0, 0.55), 0 0 40px rgba(56, 189, 248, 0.15);
      position: relative;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      animation: cardPulse 0.35s cubic-bezier(0.16, 1, 0.3, 1);
    }

    .card-header {
      height: 48px;
      background: rgba(255, 255, 255, 0.06);
      border-bottom: 1px solid rgba(255, 255, 255, 0.12);
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 20px;
    }
    .card-dots {
      display: flex;
      gap: 8px;
    }
    .card-dot {
      width: 13px;
      height: 13px;
      border-radius: 50%;
    }
    .card-title-text {
      color: #94a3b8;
      font-size: 15px;
      font-weight: 700;
      letter-spacing: 1px;
      text-transform: uppercase;
    }
    .card-badge {
      padding: 3px 10px;
      border-radius: 8px;
      font-size: 12px;
      font-weight: 900;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }

    .card-body {
      flex: 1;
      padding: 24px 32px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      position: relative;
    }

    /* MOTION GRAPHIC BADGE */
    #motionBadge {
      position: absolute;
      top: 895px;
      left: 50%;
      transform: translateX(-50%);
      z-index: 25;
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 6px 20px;
      border-radius: 30px;
      font-size: 20px;
      font-weight: 900;
      letter-spacing: 1px;
      text-transform: uppercase;
      box-shadow: 0 10px 25px rgba(0, 0, 0, 0.5);
      transition: all 0.2s ease;
      animation: badgePop 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
    }

    /* CAPTIONS */
    #captions {
      position: absolute;
      top: 955px;
      left: 40px;
      width: 1000px;
      height: 150px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-wrap: wrap;
      gap: 12px 18px;
      text-align: center;
      z-index: 30;
    }
    .caption-word {
      font-size: 64px;
      font-weight: 900;
      color: #ffffff;
      letter-spacing: -1px;
      line-height: 1.1;
      padding: 6px 18px;
      border-radius: 20px;
      display: inline-block;
      background: rgba(10, 10, 10, 0.75);
      backdrop-filter: blur(8px);
      text-shadow: 0 2px 10px rgba(0, 0, 0, 0.95);
      border: 1px solid rgba(255, 255, 255, 0.14);
      transition: transform 0.08s ease;
    }
    .caption-word.word-active {
      background: #1a6cf0 !important;
      color: #ffffff !important;
      text-shadow: 0 2px 12px rgba(26, 108, 240, 0.6) !important;
      transform: scale(1.08);
      border: 1px solid #60a5fa !important;
      box-shadow: 0 10px 30px rgba(26, 108, 240, 0.6);
    }

    /* CHARACTERS */
    .char-layer {
      position: absolute;
      bottom: -150px;
      left: 0;
      width: 1080px;
      height: 1920px;
      pointer-events: none;
      z-index: 15;
      will-change: transform;
    }
    #peterImg {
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
    }
    #stewieImg {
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
    }

    @keyframes cardPulse {
      0% { transform: scale(0.97); opacity: 0.85; }
      100% { transform: scale(1.0); opacity: 1.0; }
    }
    @keyframes badgePop {
      0% { transform: translateX(-50%) scale(0.85); opacity: 0; }
      100% { transform: translateX(-50%) scale(1.0); opacity: 1; }
    }
  </style>
</head>
<body>
  <div id="stage">
    <!-- NATIVE 60 FPS MINECRAFT GAMEPLAY FRAME -->
    <img id="minecraftBg" src="assets/bg_frames/frame_00001.jpg" alt="Minecraft Background">

    <div id="topArea">
      <div id="progressBar"></div>
      <div id="pillTag">PC TIPS BY EZ_PETER</div>
      <div id="stepLabel">RAM OPTIMIZATION</div>
      <div id="sceneTitle">4 Easy Ways to Free Up RAM</div>
      <div id="breadcrumb"></div>
    </div>

    <!-- SHOWCASE CARD -->
    <div id="showcaseContainer">
      <div id="screen"></div>
    </div>

    <!-- MOTION GRAPHIC BADGE TIED TO CAPTION WORDS -->
    <div id="motionBadge"></div>

    <!-- CAPTIONS -->
    <div id="captions"></div>

    <!-- CHARACTERS -->
    <div class="char-layer">
      <img id="peterImg" src="assets/peter.png" alt="Peter Griffin">
      <img id="stewieImg" src="assets/stewie.png" alt="Stewie Griffin">
    </div>
  </div>

  <script>
    const CAPTIONS_DATA = __CAPTIONS_DATA_PLACEHOLDER__;
    const TOTAL_DURATION = 71.44;
    const TOTAL_SECS = 71;

    const screenElem = document.getElementById("screen");
    const stepLabel = document.getElementById("stepLabel");
    const sceneTitle = document.getElementById("sceneTitle");
    const breadcrumb = document.getElementById("breadcrumb");
    const captionsElem = document.getElementById("captions");
    const motionBadge = document.getElementById("motionBadge");
    const peterImg = document.getElementById("peterImg");
    const stewieImg = document.getElementById("stewieImg");
    const mcBg = document.getElementById("minecraftBg");

    // Initialize progress bar
    const progBar = document.getElementById("progressBar");
    progBar.innerHTML = "";
    for (let i = 0; i < TOTAL_SECS; i++) {
      const seg = document.createElement("div");
      seg.className = "prog-seg";
      seg.innerHTML = '<div class="prog-fill"></div>';
      progBar.appendChild(seg);
    }
    const progFills = document.querySelectorAll(".prog-fill");

    function easeOutCubic(x) { return 1 - Math.pow(1 - x, 3); }
    function easeInOutQuad(x) { return x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2; }
    function clamp(val, min, max) { return Math.max(min, Math.min(max, val)); }

    // Section cues across the 71.44s timeline
    const SECTIONS = [
      { start: 0.00, end: 4.80, step: "RAM BOTTLENECK", title: "Is Your RAM Redlining?", path: ["Task Manager", "Memory: 94%", "ALERT"] },
      { start: 4.80, end: 10.08, step: "WINDOWS OPTIMIZATION", title: "4 Ways To Free Up RAM", path: ["4 Proven Steps", "Instant Speed Boost"] },
      { start: 10.08, end: 20.88, step: "METHOD 1 · CLOSE APPS", title: "Task Manager: End Task", path: ["Win + X", "Task Manager", "Processes", "End Task"] },
      { start: 20.88, end: 28.96, step: "METHOD 2 · STARTUP APPS", title: "Disable Startup Hoggers", path: ["Task Manager", "Startup Apps", "Right-Click", "Disable"] },
      { start: 28.96, end: 37.76, step: "METHOD 2 · BACKGROUND", title: "Save Background RAM", path: ["Startup Impact: High", "Disabled", "+1.8 GB RAM Saved"] },
      { start: 37.76, end: 46.08, step: "METHOD 3 · CHROME", title: "Turn On Memory Saver", path: ["Google Chrome", "Settings", "Performance", "Memory Saver: ON"] },
      { start: 46.08, end: 53.20, step: "METHOD 3 · SYSTEM", title: "Stop Background Chrome", path: ["Google Chrome", "Settings", "System", "Background Apps: OFF"] },
      { start: 53.20, end: 60.00, step: "METHOD 4 · RESTART PC", title: "Clear The RAM Cache", path: ["Start", "Power", "Restart", "Flush Cache"] },
      { start: 60.00, end: 63.60, step: "METHOD 4 · FRESH START", title: "RAM Restored & Fast", path: ["Memory Drops 94% ➔ 21%", "Clean State"] },
      { start: 63.60, end: 68.08, step: "RECAP & SUMMARY", title: "4 Easy Ways Complete", path: ["Keep Your PC Running Fast", "Zero Cost"] },
      { start: 68.08, end: 72.00, step: "SUBSCRIBE", title: "Follow @Ez_peter", path: ["Subscribe", "Daily Windows & PC Tips"] }
    ];

    function renderBreadcrumb(pathList) {
      return pathList.map((item, idx) => {
        const isLast = idx === pathList.length - 1;
        const cls = isLast ? "path-action" : "path-token";
        const arrow = isLast ? "" : '<span class="path-arrow">➔</span>';
        return `<span class="${cls}">${item}</span>${arrow}`;
      }).join("");
    }

    // 25 BEATS (~2 to 2.5s pacing) WITH GRAPHIC IMAGES & MOTION BADGES
    function renderShowcase(t) {
      // BEAT 1 (0.00 - 2.50s): Redline Alert
      if (t < 2.50) {
        const pct = Math.min(95.4, 88 + t * 2.8).toFixed(1);
        return {
          badge: { text: "⚠ CRITICAL: RAM AT 95%", bg: "rgba(220, 38, 38, 0.9)", border: "#ef4444", color: "#fff" },
          html: `
            <div class="showcase-card" style="border-color: rgba(239, 68, 68, 0.4); box-shadow: 0 0 50px rgba(239, 68, 68, 0.25);">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#ef4444;"></div><div class="card-dot" style="background:#f59e0b;"></div><div class="card-dot" style="background:#10b981;"></div></div>
                <div class="card-title-text">SYSTEM HARDWARE VITAL</div>
                <div class="card-badge" style="background:#fee2e2; color:#b91c1c;">REDLINE ALERT</div>
              </div>
              <div class="card-body">
                <div style="font-size:24px; font-weight:800; color:#f87171; letter-spacing:1px; margin-bottom:4px;">MEMORY BOTTLENECK DETECTED</div>
                <div style="font-size:80px; font-weight:900; color:#ef4444; line-height:1; margin:10px 0; text-shadow:0 0 25px rgba(239, 68, 68, 0.5);">${pct}%</div>
                <div style="font-size:20px; color:#cbd5e1; font-weight:700; margin-bottom:20px;">15.2 GB of 16 GB Consumed · Heavy Stutter Risk</div>
                <div style="width:85%; height:18px; background:rgba(255,255,255,0.1); border-radius:10px; overflow:hidden; border:1px solid rgba(255,255,255,0.15);">
                  <div style="width:${pct}%; height:100%; background:linear-gradient(90deg, #f59e0b, #ef4444); border-radius:10px; box-shadow:0 0 15px #ef4444;"></div>
                </div>
              </div>
            </div>`
        };
      }

      // BEAT 2 (2.50 - 4.80s): RGB RAM Stick Graphic
      if (t < 4.80) {
        return {
          badge: { text: "💾 16GB SYSTEM MEMORY LOCKED", bg: "rgba(245, 158, 11, 0.9)", border: "#f59e0b", color: "#000" },
          html: `
            <div class="showcase-card" style="border-color: rgba(245, 158, 11, 0.4);">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#64748b;"></div><div class="card-dot" style="background:#64748b;"></div><div class="card-dot" style="background:#64748b;"></div></div>
                <div class="card-title-text">HARDWARE DIAGNOSTIC</div>
                <div class="card-badge" style="background:#fef3c7; color:#b45309;">DDR4 / DDR5 DUAL-CHANNEL</div>
              </div>
              <div class="card-body">
                <div style="display:flex; align-items:center; gap:36px;">
                  <div style="width:200px; height:240px; background:linear-gradient(145deg, #1e293b, #0f172a); border-radius:18px; border:2px solid #f59e0b; padding:16px; display:flex; flex-direction:column; justify-content:space-between; box-shadow:0 0 30px rgba(245, 158, 11, 0.2);">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                      <span style="font-size:12px; font-weight:800; color:#f59e0b;">RGB MODULE 1</span>
                      <span style="font-size:11px; background:#f59e0b; color:#000; padding:2px 6px; border-radius:4px; font-weight:900;">8 GB</span>
                    </div>
                    <div style="height:10px; background:linear-gradient(90deg, #ec4899, #8b5cf6, #3b82f6, #10b981); border-radius:5px; box-shadow:0 0 12px #3b82f6;"></div>
                    <div style="font-size:13px; color:#94a3b8; font-weight:700; text-align:center;">3200 MHz CL16</div>
                    <div style="display:flex; gap:4px; justify-content:center;">
                      <div style="width:6px; height:18px; background:#eab308; border-radius:2px;"></div>
                      <div style="width:6px; height:18px; background:#eab308; border-radius:2px;"></div>
                      <div style="width:6px; height:18px; background:#eab308; border-radius:2px;"></div>
                      <div style="width:6px; height:18px; background:#eab308; border-radius:2px;"></div>
                    </div>
                  </div>
                  <div>
                    <div style="font-size:32px; font-weight:900; color:#ffffff; margin-bottom:8px;">Don't Restart Yet!</div>
                    <div style="font-size:18px; color:#94a3b8; font-weight:600; line-height:1.4; max-width:440px; margin-bottom:16px;">Windows stores gigabytes of dead data in standby memory. Reclaim it in 4 simple moves without rebooting.</div>
                    <div style="display:inline-block; background:rgba(56, 189, 248, 0.15); border:1px solid #38bdf8; color:#38bdf8; font-size:16px; font-weight:800; padding:8px 18px; border-radius:12px;">⚡ SPEED FIX AHEAD</div>
                  </div>
                </div>
              </div>
            </div>`
        };
      }

      // BEAT 3 (4.80 - 7.50s): 4-Step Blueprint
      if (t < 7.50) {
        return {
          badge: { text: "⚡ 4 EASY WAYS TO FREE UP RAM", bg: "rgba(56, 189, 248, 0.9)", border: "#38bdf8", color: "#000" },
          html: `
            <div class="showcase-card">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#38bdf8;"></div><div class="card-dot" style="background:#38bdf8;"></div><div class="card-dot" style="background:#38bdf8;"></div></div>
                <div class="card-title-text">OPTIMIZATION BLUEPRINT</div>
                <div class="card-badge" style="background:#e0f2fe; color:#0369a1;">ALL WINDOWS VERSIONS</div>
              </div>
              <div class="card-body">
                <div style="font-size:26px; font-weight:900; color:#fff; margin-bottom:18px; text-align:center;">The 4-Step Memory Reclaim System</div>
                <div style="display:grid; grid-template-columns:1fr 1fr; gap:16px; width:100%; max-width:820px;">
                  <div style="background:rgba(30, 41, 59, 0.7); border:1.5px solid #38bdf8; border-radius:14px; padding:16px; display:flex; align-items:center; gap:14px;">
                    <div style="width:44px; height:44px; background:#1a6cf0; color:#fff; border-radius:10px; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:20px;">1</div>
                    <div><div style="font-weight:800; font-size:17px; color:#f8fafc;">Close Heavy Tasks</div><div style="font-size:13px; color:#94a3b8;">Task Manager ➔ End Task</div></div>
                  </div>
                  <div style="background:rgba(30, 41, 59, 0.7); border:1px solid rgba(255,255,255,0.1); border-radius:14px; padding:16px; display:flex; align-items:center; gap:14px;">
                    <div style="width:44px; height:44px; background:#475569; color:#fff; border-radius:10px; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:20px;">2</div>
                    <div><div style="font-weight:800; font-size:17px; color:#cbd5e1;">Disable Startup Apps</div><div style="font-size:13px; color:#64748b;">Startup Apps ➔ Disable</div></div>
                  </div>
                  <div style="background:rgba(30, 41, 59, 0.7); border:1px solid rgba(255,255,255,0.1); border-radius:14px; padding:16px; display:flex; align-items:center; gap:14px;">
                    <div style="width:44px; height:44px; background:#475569; color:#fff; border-radius:10px; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:20px;">3</div>
                    <div><div style="font-weight:800; font-size:17px; color:#cbd5e1;">Browser Memory Saver</div><div style="font-size:13px; color:#64748b;">Chrome ➔ Performance</div></div>
                  </div>
                  <div style="background:rgba(30, 41, 59, 0.7); border:1px solid rgba(255,255,255,0.1); border-radius:14px; padding:16px; display:flex; align-items:center; gap:14px;">
                    <div style="width:44px; height:44px; background:#475569; color:#fff; border-radius:10px; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:20px;">4</div>
                    <div><div style="font-weight:800; font-size:17px; color:#cbd5e1;">Restart & Clear Cache</div><div style="font-size:13px; color:#64748b;">Power ➔ Fresh Reboot</div></div>
                  </div>
                </div>
              </div>
            </div>`
        };
      }

      // BEAT 4 (7.50 - 10.08s): Speedometer Card
      if (t < 10.08) {
        return {
          badge: { text: "🚀 +45% PC SPEED & FPS BOOST", bg: "rgba(16, 185, 129, 0.9)", border: "#10b981", color: "#fff" },
          html: `
            <div class="showcase-card" style="border-color: rgba(16, 185, 129, 0.4);">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#10b981;"></div><div class="card-dot" style="background:#10b981;"></div><div class="card-dot" style="background:#10b981;"></div></div>
                <div class="card-title-text">PERFORMANCE TELEMETRY</div>
                <div class="card-badge" style="background:#d1fae5; color:#065f46;">SMOOTH 60+ FPS</div>
              </div>
              <div class="card-body">
                <div style="display:flex; align-items:center; gap:50px;">
                  <div style="text-align:center;">
                    <div style="font-size:72px; font-weight:900; color:#10b981; line-height:1; text-shadow:0 0 30px rgba(16, 185, 129, 0.5);">165</div>
                    <div style="font-size:20px; font-weight:800; color:#cbd5e1; letter-spacing:2px;">FPS TARGET</div>
                  </div>
                  <div style="border-left:2px solid rgba(255,255,255,0.15); padding-left:40px;">
                    <div style="font-size:28px; font-weight:900; color:#fff; margin-bottom:8px;">Zero Micro-Stutters</div>
                    <div style="font-size:17px; color:#94a3b8; font-weight:600; line-height:1.4; margin-bottom:14px;">When Windows doesn't have to swap RAM to disk, games stay silky smooth.</div>
                    <div style="color:#f59e0b; font-size:16px; font-weight:800;">⚡ Ready for Step 1? Let's dive in.</div>
                  </div>
                </div>
              </div>
            </div>`
        };
      }

      // BEAT 5 (10.08 - 12.80s): Method 1 Shortcut
      if (t < 12.80) {
        return {
          badge: { text: "🛠 METHOD 1: TASK MANAGER", bg: "rgba(26, 108, 240, 0.9)", border: "#1a6cf0", color: "#fff" },
          html: `
            <div class="showcase-card">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#1a6cf0;"></div><div class="card-dot" style="background:#1a6cf0;"></div><div class="card-dot" style="background:#1a6cf0;"></div></div>
                <div class="card-title-text">STEP 1 OF 4</div>
                <div class="card-badge" style="background:#dbeafe; color:#1e40af;">CLOSE UNNECESSARY APPS</div>
              </div>
              <div class="card-body">
                <div style="font-size:24px; font-weight:800; color:#94a3b8; margin-bottom:12px;">QUICK LAUNCH SHORTCUT</div>
                <div style="display:flex; gap:14px; margin-bottom:24px;">
                  <div style="background:#1e293b; border:2px solid #38bdf8; color:#fff; font-size:32px; font-weight:900; padding:14px 24px; border-radius:14px; box-shadow:0 8px 20px rgba(56, 189, 248, 0.3);">Ctrl</div>
                  <div style="font-size:32px; font-weight:900; color:#64748b; align-self:center;">+</div>
                  <div style="background:#1e293b; border:2px solid #38bdf8; color:#fff; font-size:32px; font-weight:900; padding:14px 24px; border-radius:14px; box-shadow:0 8px 20px rgba(56, 189, 248, 0.3);">Shift</div>
                  <div style="font-size:32px; font-weight:900; color:#64748b; align-self:center;">+</div>
                  <div style="background:#1e293b; border:2px solid #38bdf8; color:#fff; font-size:32px; font-weight:900; padding:14px 24px; border-radius:14px; box-shadow:0 8px 20px rgba(56, 189, 248, 0.3);">Esc</div>
                </div>
                <div style="font-size:22px; font-weight:800; color:#f8fafc;">Instantly Opens Windows Task Manager</div>
              </div>
            </div>`
        };
      }

      // BEAT 6 (12.80 - 15.50s): Task Manager Processes UI
      if (t < 15.50) {
        return {
          badge: { text: "📊 PROCESSES TAB (88% RAM)", bg: "rgba(56, 189, 248, 0.9)", border: "#38bdf8", color: "#000" },
          html: `
            <div class="showcase-card">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#64748b;"></div><div class="card-dot" style="background:#64748b;"></div><div class="card-dot" style="background:#64748b;"></div></div>
                <div class="card-title-text">TASK MANAGER · PROCESSES</div>
                <div class="card-badge" style="background:#fee2e2; color:#b91c1c;">88% MEMORY USED</div>
              </div>
              <div class="card-body" style="padding:16px 24px; justify-content:flex-start;">
                <div style="width:100%; background:rgba(30, 41, 59, 0.8); border-radius:12px; border:1px solid rgba(255,255,255,0.1); overflow:hidden;">
                  <div style="display:flex; justify-content:space-between; padding:10px 18px; border-bottom:1px solid rgba(255,255,255,0.1); color:#94a3b8; font-size:14px; font-weight:800;">
                    <span>Name</span><span>Memory</span>
                  </div>
                  <div style="display:flex; justify-content:space-between; padding:14px 18px; background:rgba(239, 68, 68, 0.15); border-left:4px solid #ef4444; color:#fff; font-size:16px; font-weight:800;">
                    <span>🌐 Google Chrome (24 tabs)</span><span style="color:#f87171;">2,450 MB (Very High)</span>
                  </div>
                  <div style="display:flex; justify-content:space-between; padding:12px 18px; border-bottom:1px solid rgba(255,255,255,0.05); color:#cbd5e1; font-size:15px; font-weight:700;">
                    <span>💬 Discord</span><span>780 MB</span>
                  </div>
                  <div style="display:flex; justify-content:space-between; padding:12px 18px; color:#cbd5e1; font-size:15px; font-weight:700;">
                    <span>🎵 Spotify</span><span>490 MB</span>
                  </div>
                </div>
              </div>
            </div>`
        };
      }

      // BEAT 7 (15.50 - 18.00s): Target & Right-Click Context Menu
      if (t < 18.00) {
        return {
          badge: { text: "🎯 TARGET: GOOGLE CHROME (2.4 GB)", bg: "rgba(239, 68, 68, 0.9)", border: "#ef4444", color: "#fff" },
          html: `
            <div class="showcase-card" style="border-color:#ef4444;">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#ef4444;"></div><div class="card-dot" style="background:#64748b;"></div><div class="card-dot" style="background:#64748b;"></div></div>
                <div class="card-title-text">RIGHT-CLICK CONTEXT MENU</div>
                <div class="card-badge" style="background:#fee2e2; color:#b91c1c;">RESOURCE HOGGER</div>
              </div>
              <div class="card-body">
                <div style="background:#1e293b; border-radius:14px; border:2px solid #ef4444; width:340px; box-shadow:0 15px 40px rgba(0,0,0,0.6); overflow:hidden;">
                  <div style="padding:14px 20px; color:#f8fafc; font-size:16px; font-weight:800; border-bottom:1px solid rgba(255,255,255,0.1);">Google Chrome</div>
                  <div style="padding:12px 20px; background:#ef4444; color:#fff; font-size:17px; font-weight:900; display:flex; justify-content:space-between; align-items:center;">
                    <span>❌ End Task</span><span style="font-size:12px; background:rgba(0,0,0,0.3); padding:2px 8px; border-radius:4px;">Del</span>
                  </div>
                  <div style="padding:10px 20px; color:#94a3b8; font-size:14px; font-weight:700;">Resource values</div>
                  <div style="padding:10px 20px; color:#94a3b8; font-size:14px; font-weight:700;">Open file location</div>
                </div>
              </div>
            </div>`
        };
      }

      // BEAT 8 (18.00 - 20.88s): End Task RAM Freed Payoff
      if (t < 20.88) {
        return {
          badge: { text: "💥 END TASK: INSTANT -2.4 GB", bg: "rgba(16, 185, 129, 0.9)", border: "#10b981", color: "#fff" },
          html: `
            <div class="showcase-card" style="border-color:#10b981; box-shadow:0 0 50px rgba(16, 185, 129, 0.25);">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#10b981;"></div><div class="card-dot" style="background:#10b981;"></div><div class="card-dot" style="background:#10b981;"></div></div>
                <div class="card-title-text">PAYOFF: MEMORY FREED</div>
                <div class="card-badge" style="background:#d1fae5; color:#065f46;">SUCCESSFUL CLEANUP</div>
              </div>
              <div class="card-body">
                <div style="font-size:24px; font-weight:800; color:#6ee7b7; margin-bottom:8px;">INSTANT MEMORY DROP</div>
                <div style="display:flex; align-items:baseline; gap:16px;">
                  <span style="font-size:72px; font-weight:900; color:#10b981;">-2.45 GB</span>
                  <span style="font-size:24px; font-weight:800; color:#cbd5e1;">RELEASED</span>
                </div>
                <div style="font-size:20px; color:#f8fafc; font-weight:700; margin:14px 0;">RAM Usage dropped from 88% ➔ 54%</div>
                <div style="background:rgba(16, 185, 129, 0.2); border:1px solid #10b981; color:#a7f3d0; padding:6px 16px; border-radius:20px; font-weight:800; font-size:15px;">✓ Easy enough! Let's do Method 2.</div>
              </div>
            </div>`
        };
      }

      // BEAT 9 (20.88 - 24.00s): Method 2 Startup Rocket
      if (t < 24.00) {
        return {
          badge: { text: "🚀 METHOD 2: STARTUP APPS", bg: "rgba(245, 158, 11, 0.9)", border: "#f59e0b", color: "#000" },
          html: `
            <div class="showcase-card">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#f59e0b;"></div><div class="card-dot" style="background:#f59e0b;"></div><div class="card-dot" style="background:#f59e0b;"></div></div>
                <div class="card-title-text">STEP 2 OF 4</div>
                <div class="card-badge" style="background:#fef3c7; color:#92400e;">DISABLE STARTUP HOGGERS</div>
              </div>
              <div class="card-body">
                <div style="font-size:64px; margin-bottom:12px;">🚀</div>
                <div style="font-size:32px; font-weight:900; color:#fff; margin-bottom:10px;">Stop Slow Startup Times</div>
                <div style="font-size:18px; color:#94a3b8; font-weight:600; text-align:center; max-width:480px;">Don't let apps secretly open the moment you turn on your PC. Keep boot times blazing fast.</div>
              </div>
            </div>`
        };
      }

      // BEAT 10 (24.00 - 26.50s): Startup Apps UI List
      if (t < 26.50) {
        return {
          badge: { text: "📑 STARTUP TAB: 4 HOGGERS", bg: "rgba(56, 189, 248, 0.9)", border: "#38bdf8", color: "#000" },
          html: `
            <div class="showcase-card">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#64748b;"></div><div class="card-dot" style="background:#64748b;"></div><div class="card-dot" style="background:#64748b;"></div></div>
                <div class="card-title-text">TASK MANAGER · STARTUP APPS</div>
                <div class="card-badge" style="background:#fee2e2; color:#b91c1c;">HIGH IMPACT DETECTED</div>
              </div>
              <div class="card-body" style="padding:16px 24px;">
                <div style="width:100%; background:rgba(30, 41, 59, 0.8); border-radius:12px; border:1px solid rgba(255,255,255,0.1); overflow:hidden;">
                  <div style="display:flex; justify-content:space-between; padding:12px 18px; border-bottom:1px solid rgba(255,255,255,0.08); color:#fff; font-size:15px; font-weight:800;">
                    <span>🎮 Steam Client Bootstrapper</span><span style="color:#ef4444;">High Impact</span>
                  </div>
                  <div style="display:flex; justify-content:space-between; padding:12px 18px; border-bottom:1px solid rgba(255,255,255,0.08); color:#fff; font-size:15px; font-weight:800;">
                    <span>💬 Discord Auto-Start</span><span style="color:#ef4444;">High Impact</span>
                  </div>
                  <div style="display:flex; justify-content:space-between; padding:12px 18px; color:#fff; font-size:15px; font-weight:800;">
                    <span>🎵 Spotify Web Helper</span><span style="color:#f59e0b;">Medium Impact</span>
                  </div>
                </div>
              </div>
            </div>`
        };
      }

      // BEAT 11 (26.50 - 28.96s): Disable Toggle Switch
      if (t < 28.96) {
        return {
          badge: { text: "🚫 TOGGLE: DISABLED", bg: "rgba(239, 68, 68, 0.9)", border: "#ef4444", color: "#fff" },
          html: `
            <div class="showcase-card" style="border-color:#ef4444;">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#ef4444;"></div><div class="card-dot" style="background:#64748b;"></div><div class="card-dot" style="background:#64748b;"></div></div>
                <div class="card-title-text">RIGHT-CLICK ACTION</div>
                <div class="card-badge" style="background:#fee2e2; color:#b91c1c;">ACTION REQUIRED</div>
              </div>
              <div class="card-body">
                <div style="background:#1e293b; border-radius:14px; border:2px solid #ef4444; width:340px; box-shadow:0 15px 40px rgba(0,0,0,0.6); overflow:hidden;">
                  <div style="padding:14px 20px; color:#f8fafc; font-size:16px; font-weight:800; border-bottom:1px solid rgba(255,255,255,0.1);">Discord / Steam</div>
                  <div style="padding:12px 20px; background:#ef4444; color:#fff; font-size:17px; font-weight:900; display:flex; justify-content:space-between; align-items:center;">
                    <span>🚫 Disable</span><span style="font-size:12px; background:rgba(0,0,0,0.3); padding:2px 8px; border-radius:4px;">OFF</span>
                  </div>
                  <div style="padding:10px 20px; color:#94a3b8; font-size:14px; font-weight:700;">Open file location</div>
                </div>
              </div>
            </div>`
        };
      }

      // BEAT 12 (28.96 - 32.00s): Shield / Boot Protected
      if (t < 32.00) {
        return {
          badge: { text: "🛡 0 APPS ON WINDOWS BOOT", bg: "rgba(16, 185, 129, 0.9)", border: "#10b981", color: "#fff" },
          html: `
            <div class="showcase-card" style="border-color:#10b981;">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#10b981;"></div><div class="card-dot" style="background:#10b981;"></div><div class="card-dot" style="background:#10b981;"></div></div>
                <div class="card-title-text">BOOT TIME BENEFIT</div>
                <div class="card-badge" style="background:#d1fae5; color:#065f46;">CLEAN STARTUP</div>
              </div>
              <div class="card-body">
                <div style="font-size:64px; margin-bottom:8px;">🛡</div>
                <div style="font-size:30px; font-weight:900; color:#fff; margin-bottom:8px;">Protected from Auto-Start Bloat</div>
                <div style="font-size:18px; color:#94a3b8; font-weight:600; text-align:center; max-width:440px;">Those apps won't eat your RAM in the background until you choose to open them.</div>
              </div>
            </div>`
        };
      }

      // BEAT 13 (32.00 - 34.50s): Purge Background Ghosts
      if (t < 34.50) {
        return {
          badge: { text: "🧹 STOP BACKGROUND GHOST APPS", bg: "rgba(56, 189, 248, 0.9)", border: "#38bdf8", color: "#000" },
          html: `
            <div class="showcase-card">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#38bdf8;"></div><div class="card-dot" style="background:#38bdf8;"></div><div class="card-dot" style="background:#38bdf8;"></div></div>
                <div class="card-title-text">BACKGROUND DRAIN STOPPED</div>
                <div class="card-badge" style="background:#e0f2fe; color:#0369a1;">+1.8 GB FREED</div>
              </div>
              <div class="card-body">
                <div style="font-size:28px; font-weight:900; color:#fff; margin-bottom:12px;">Less Background Junk Running</div>
                <div style="width:75%; height:20px; background:rgba(255,255,255,0.1); border-radius:10px; overflow:hidden; margin:16px 0;">
                  <div style="width:38%; height:100%; background:#10b981; border-radius:10px; box-shadow:0 0 15px #10b981;"></div>
                </div>
                <div style="font-size:18px; color:#a7f3d0; font-weight:800;">RAM Usage Down to 38%</div>
              </div>
            </div>`
        };
      }

      // BEAT 14 (34.50 - 37.76s): Max Gaming RAM Allocation
      if (t < 37.76) {
        return {
          badge: { text: "🎮 MAXIMUM GAMING RAM", bg: "rgba(245, 158, 11, 0.9)", border: "#f59e0b", color: "#000" },
          html: `
            <div class="showcase-card" style="border-color:#f59e0b;">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#f59e0b;"></div><div class="card-dot" style="background:#f59e0b;"></div><div class="card-dot" style="background:#f59e0b;"></div></div>
                <div class="card-title-text">WORKLOAD ALLOCATION</div>
                <div class="card-badge" style="background:#fef3c7; color:#92400e;">GAMES & CREATIVE APPS</div>
              </div>
              <div class="card-body">
                <div style="font-size:26px; font-weight:900; color:#fff; margin-bottom:12px;">More Memory For Things You Actually Use</div>
                <div style="display:flex; gap:20px; margin-top:10px;">
                  <div style="background:#1e293b; padding:16px 24px; border-radius:12px; border:1px solid #38bdf8; text-align:center;">
                    <div style="font-size:36px; font-weight:900; color:#38bdf8;">11.8 GB</div>
                    <div style="font-size:13px; font-weight:700; color:#94a3b8;">AVAILABLE RAM</div>
                  </div>
                  <div style="background:#1e293b; padding:16px 24px; border-radius:12px; border:1px solid #10b981; text-align:center;">
                    <div style="font-size:36px; font-weight:900; color:#10b981;">0%</div>
                    <div style="font-size:13px; font-weight:700; color:#94a3b8;">DISK SWAPPING</div>
                  </div>
                </div>
              </div>
            </div>`
        };
      }

      // BEAT 15 (37.76 - 40.00s): Method 3 Chrome Logo
      if (t < 40.00) {
        return {
          badge: { text: "🌐 METHOD 3: CHROME TWEAKS", bg: "rgba(26, 108, 240, 0.9)", border: "#1a6cf0", color: "#fff" },
          html: `
            <div class="showcase-card">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#1a6cf0;"></div><div class="card-dot" style="background:#1a6cf0;"></div><div class="card-dot" style="background:#1a6cf0;"></div></div>
                <div class="card-title-text">STEP 3 OF 4</div>
                <div class="card-badge" style="background:#dbeafe; color:#1e40af;">BROWSER OPTIMIZATION</div>
              </div>
              <div class="card-body">
                <div style="font-size:64px; margin-bottom:8px;">🌐</div>
                <div style="font-size:32px; font-weight:900; color:#fff; margin-bottom:8px;">Tame Google Chrome</div>
                <div style="font-size:18px; color:#94a3b8; font-weight:600; text-align:center; max-width:440px;">Two built-in Chrome settings can cut its memory hunger in half.</div>
              </div>
            </div>`
        };
      }

      // BEAT 16 (40.00 - 42.80s): Chrome Settings Navigation
      if (t < 42.80) {
        return {
          badge: { text: "⚙ CHROME ➔ PERFORMANCE", bg: "rgba(56, 189, 248, 0.9)", border: "#38bdf8", color: "#000" },
          html: `
            <div class="showcase-card">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#64748b;"></div><div class="card-dot" style="background:#64748b;"></div><div class="card-dot" style="background:#64748b;"></div></div>
                <div class="card-title-text">GOOGLE CHROME · SETTINGS</div>
                <div class="card-badge" style="background:#e0f2fe; color:#0369a1;">PERFORMANCE TAB</div>
              </div>
              <div class="card-body" style="padding:16px 24px;">
                <div style="width:100%; background:rgba(30, 41, 59, 0.8); border-radius:12px; padding:20px; border:1px solid rgba(255,255,255,0.1);">
                  <div style="font-size:22px; font-weight:800; color:#fff; margin-bottom:12px;">Navigate to:</div>
                  <div style="font-size:20px; font-weight:900; color:#38bdf8; background:rgba(56, 189, 248, 0.15); padding:10px 18px; border-radius:10px; border:1px solid #38bdf8;">
                    chrome://settings/performance
                  </div>
                </div>
              </div>
            </div>`
        };
      }

      // BEAT 17 (42.80 - 46.08s): Memory Saver Feature Card
      if (t < 46.08) {
        return {
          badge: { text: "💡 MEMORY SAVER: ACTIVATED", bg: "rgba(16, 185, 129, 0.9)", border: "#10b981", color: "#fff" },
          html: `
            <div class="showcase-card" style="border-color:#10b981;">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#10b981;"></div><div class="card-dot" style="background:#10b981;"></div><div class="card-dot" style="background:#10b981;"></div></div>
                <div class="card-title-text">CHROME PERFORMANCE FEATURE</div>
                <div class="card-badge" style="background:#d1fae5; color:#065f46;">ESSENTIAL FEATURE</div>
              </div>
              <div class="card-body" style="padding:20px 28px;">
                <div style="width:100%; background:rgba(30, 41, 59, 0.85); border-radius:14px; border:2px solid #10b981; padding:20px; display:flex; justify-content:space-between; align-items:center;">
                  <div>
                    <div style="font-size:22px; font-weight:900; color:#fff; margin-bottom:6px;">Memory Saver</div>
                    <div style="font-size:15px; color:#94a3b8; font-weight:600; max-width:400px;">Frees up memory from inactive tabs so active tabs and other apps have more memory.</div>
                  </div>
                  <div style="width:60px; height:32px; background:#10b981; border-radius:16px; position:relative; box-shadow:0 0 15px #10b981;">
                    <div style="width:26px; height:26px; background:#fff; border-radius:50%; position:absolute; right:3px; top:3px;"></div>
                  </div>
                </div>
              </div>
            </div>`
        };
      }

      // BEAT 18 (46.08 - 49.00s): Chrome System Settings
      if (t < 49.00) {
        return {
          badge: { text: "💻 SYSTEM TAB SETTINGS", bg: "rgba(56, 189, 248, 0.9)", border: "#38bdf8", color: "#000" },
          html: `
            <div class="showcase-card">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#64748b;"></div><div class="card-dot" style="background:#64748b;"></div><div class="card-dot" style="background:#64748b;"></div></div>
                <div class="card-title-text">GOOGLE CHROME · SYSTEM</div>
                <div class="card-badge" style="background:#e0f2fe; color:#0369a1;">STEP 3B</div>
              </div>
              <div class="card-body">
                <div style="font-size:26px; font-weight:900; color:#fff; margin-bottom:12px;">Next: The System Tab</div>
                <div style="font-size:18px; color:#94a3b8; font-weight:600; text-align:center; max-width:440px;">Chrome often stays running in the background even after you close every window.</div>
              </div>
            </div>`
        };
      }

      // BEAT 19 (49.00 - 53.20s): Background Apps Kill Switch
      if (t < 53.20) {
        return {
          badge: { text: "🛑 KILL BACKGROUND CHROME TASKS", bg: "rgba(239, 68, 68, 0.9)", border: "#ef4444", color: "#fff" },
          html: `
            <div class="showcase-card" style="border-color:#ef4444;">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#ef4444;"></div><div class="card-dot" style="background:#64748b;"></div><div class="card-dot" style="background:#64748b;"></div></div>
                <div class="card-title-text">PREVENT BACKGROUND GHOSTS</div>
                <div class="card-badge" style="background:#fee2e2; color:#b91c1c;">TOGGLE OFF</div>
              </div>
              <div class="card-body" style="padding:20px 28px;">
                <div style="width:100%; background:rgba(30, 41, 59, 0.85); border-radius:14px; border:2px solid #ef4444; padding:20px; display:flex; justify-content:space-between; align-items:center;">
                  <div>
                    <div style="font-size:20px; font-weight:900; color:#fff; margin-bottom:6px;">Continue running background apps when Chrome is closed</div>
                    <div style="font-size:14px; color:#f87171; font-weight:700;">FLIP THIS SWITCH OFF</div>
                  </div>
                  <div style="width:60px; height:32px; background:#475569; border-radius:16px; position:relative;">
                    <div style="width:26px; height:26px; background:#fff; border-radius:50%; position:absolute; left:3px; top:3px;"></div>
                  </div>
                </div>
              </div>
            </div>`
        };
      }

      // BEAT 20 (53.20 - 56.00s): Method 4 Restart Menu
      if (t < 56.00) {
        return {
          badge: { text: "🔄 METHOD 4: FRESH RESTART", bg: "rgba(26, 108, 240, 0.9)", border: "#1a6cf0", color: "#fff" },
          html: `
            <div class="showcase-card">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#1a6cf0;"></div><div class="card-dot" style="background:#1a6cf0;"></div><div class="card-dot" style="background:#1a6cf0;"></div></div>
                <div class="card-title-text">STEP 4 OF 4</div>
                <div class="card-badge" style="background:#dbeafe; color:#1e40af;">POWER CYCLE</div>
              </div>
              <div class="card-body">
                <div style="background:#1e293b; border-radius:16px; border:2px solid #38bdf8; width:280px; padding:16px; box-shadow:0 15px 40px rgba(0,0,0,0.6);">
                  <div style="padding:10px 16px; color:#cbd5e1; font-size:16px; font-weight:700;">🌙 Sleep</div>
                  <div style="padding:10px 16px; color:#cbd5e1; font-size:16px; font-weight:700;">⏻ Shut down</div>
                  <div style="padding:12px 16px; background:#1a6cf0; color:#fff; font-size:18px; font-weight:900; border-radius:10px; display:flex; align-items:center; gap:10px;">
                    <span>🔄 Restart</span>
                  </div>
                </div>
              </div>
            </div>`
        };
      }

      // BEAT 21 (56.00 - 58.50s): Flush Standby Cache
      if (t < 58.50) {
        return {
          badge: { text: "🧼 FLUSH STANDBY CACHE", bg: "rgba(56, 189, 248, 0.9)", border: "#38bdf8", color: "#000" },
          html: `
            <div class="showcase-card">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#38bdf8;"></div><div class="card-dot" style="background:#38bdf8;"></div><div class="card-dot" style="background:#38bdf8;"></div></div>
                <div class="card-title-text">WINDOWS KERNEL CACHE</div>
                <div class="card-badge" style="background:#e0f2fe; color:#0369a1;">STANDBY LIST PURGE</div>
              </div>
              <div class="card-body">
                <div style="font-size:64px; margin-bottom:8px;">🧼</div>
                <div style="font-size:30px; font-weight:900; color:#fff; margin-bottom:8px;">Flush Out Zombie Caches</div>
                <div style="font-size:18px; color:#94a3b8; font-weight:600; text-align:center; max-width:440px;">A clean Restart flushes trapped memory pools that "Shut Down" leaves behind due to Fast Startup.</div>
              </div>
            </div>`
        };
      }

      // BEAT 22 (58.50 - 60.00s): Clean Slate Desktop
      if (t < 60.00) {
        return {
          badge: { text: "🌱 CLEAN SYSTEM SLATE", bg: "rgba(16, 185, 129, 0.9)", border: "#10b981", color: "#fff" },
          html: `
            <div class="showcase-card" style="border-color:#10b981;">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#10b981;"></div><div class="card-dot" style="background:#10b981;"></div><div class="card-dot" style="background:#10b981;"></div></div>
                <div class="card-title-text">POST-REBOOT VITALS</div>
                <div class="card-badge" style="background:#d1fae5; color:#065f46;">FRESH BOOT</div>
              </div>
              <div class="card-body">
                <div style="font-size:64px; font-weight:900; color:#10b981; margin-bottom:8px;">2.1 GB / 16 GB</div>
                <div style="font-size:24px; font-weight:800; color:#fff; margin-bottom:8px;">87% Completely Free</div>
                <div style="font-size:16px; color:#94a3b8;">Uptime reset · Zero memory leaks</div>
              </div>
            </div>`
        };
      }

      // BEAT 23 (60.00 - 63.60s): 4 Checkmarks Summary
      if (t < 63.60) {
        return {
          badge: { text: "🎉 4 EASY ZERO-COST TWEAKS", bg: "rgba(245, 158, 11, 0.9)", border: "#f59e0b", color: "#000" },
          html: `
            <div class="showcase-card">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#f59e0b;"></div><div class="card-dot" style="background:#f59e0b;"></div><div class="card-dot" style="background:#f59e0b;"></div></div>
                <div class="card-title-text">COMPLETE PROTOCOL</div>
                <div class="card-badge" style="background:#fef3c7; color:#92400e;">4 CHECKS COMPLETED</div>
              </div>
              <div class="card-body" style="padding:16px 32px;">
                <div style="display:flex; flex-direction:column; gap:10px; width:100%; max-width:440px;">
                  <div style="background:rgba(30, 41, 59, 0.8); padding:10px 18px; border-radius:10px; color:#fff; font-size:16px; font-weight:800; border-left:4px solid #10b981;">✓ 1. Closed Heavy Tasks in Task Manager</div>
                  <div style="background:rgba(30, 41, 59, 0.8); padding:10px 18px; border-radius:10px; color:#fff; font-size:16px; font-weight:800; border-left:4px solid #10b981;">✓ 2. Disabled Startup App Hoggers</div>
                  <div style="background:rgba(30, 41, 59, 0.8); padding:10px 18px; border-radius:10px; color:#fff; font-size:16px; font-weight:800; border-left:4px solid #10b981;">✓ 3. Enabled Chrome Memory Saver</div>
                  <div style="background:rgba(30, 41, 59, 0.8); padding:10px 18px; border-radius:10px; color:#fff; font-size:16px; font-weight:800; border-left:4px solid #10b981;">✓ 4. Clean Restart Cache Flush</div>
                </div>
              </div>
            </div>`
        };
      }

      // BEAT 24 (63.60 - 68.08s): Before vs After Performance
      if (t < 68.08) {
        return {
          badge: { text: "📈 165 FPS BUTTERY SMOOTH", bg: "rgba(16, 185, 129, 0.9)", border: "#10b981", color: "#fff" },
          html: `
            <div class="showcase-card" style="border-color:#10b981;">
              <div class="card-header">
                <div class="card-dots"><div class="card-dot" style="background:#10b981;"></div><div class="card-dot" style="background:#10b981;"></div><div class="card-dot" style="background:#10b981;"></div></div>
                <div class="card-title-text">RESULTS COMPARISON</div>
                <div class="card-badge" style="background:#d1fae5; color:#065f46;">BEFORE VS AFTER</div>
              </div>
              <div class="card-body">
                <div style="display:flex; gap:30px;">
                  <div style="background:rgba(239, 68, 68, 0.15); border:1.5px solid #ef4444; border-radius:16px; padding:20px; width:220px; text-align:center;">
                    <div style="font-size:16px; font-weight:800; color:#fca5a5;">BEFORE</div>
                    <div style="font-size:42px; font-weight:900; color:#ef4444; margin:8px 0;">94%</div>
                    <div style="font-size:14px; color:#cbd5e1;">45 FPS Stutter</div>
                  </div>
                  <div style="background:rgba(16, 185, 129, 0.15); border:1.5px solid #10b981; border-radius:16px; padding:20px; width:220px; text-align:center;">
                    <div style="font-size:16px; font-weight:800; color:#6ee7b7;">AFTER</div>
                    <div style="font-size:42px; font-weight:900; color:#10b981; margin:8px 0;">38%</div>
                    <div style="font-size:14px; color:#cbd5e1;">165 FPS Smooth</div>
                  </div>
                </div>
              </div>
            </div>`
        };
      }

      // BEAT 25 (68.08 - 72.00s): Subscribe CTA Card
      return {
        badge: { text: "❤️ DOUBLE TAP & FOLLOW", bg: "rgba(236, 72, 153, 0.9)", border: "#ec4899", color: "#fff" },
        html: `
          <div class="showcase-card" style="border-color:#ec4899; box-shadow:0 0 50px rgba(236, 72, 153, 0.3);">
            <div class="card-header">
              <div class="card-dots"><div class="card-dot" style="background:#ec4899;"></div><div class="card-dot" style="background:#ec4899;"></div><div class="card-dot" style="background:#ec4899;"></div></div>
              <div class="card-title-text">DAILY PC TIPS</div>
              <div class="card-badge" style="background:#fce7f3; color:#be185d;">SUBSCRIBE</div>
            </div>
            <div class="card-body">
              <div style="font-size:60px; margin-bottom:8px;">❤️</div>
              <div style="font-size:34px; font-weight:900; color:#fff; margin-bottom:6px;">Follow @Ez_peter</div>
              <div style="font-size:18px; color:#cbd5e1; font-weight:700; margin-bottom:14px;">Daily Windows Shortcuts & Gaming Tweaks</div>
              <div style="background:#1a6cf0; color:#fff; font-size:18px; font-weight:900; padding:10px 28px; border-radius:30px; box-shadow:0 6px 20px rgba(26, 108, 240, 0.5);">
                SUBSCRIBE FOR MORE
              </div>
            </div>
          </div>`
      };
    }

    let currentChunkIdx = -1;

    window.renderAt = function(t) {
      const clampedT = clamp(t, 0, TOTAL_DURATION);

      // 0. Update native 60fps Minecraft background frame
      const bgFrameIdx = Math.min(4288, Math.max(1, Math.floor(clampedT * 60) + 1));
      if (mcBg) {
        mcBg.src = "assets/bg_frames/frame_" + String(bgFrameIdx).padStart(5, '0') + ".jpg";
      }

      // 1. Render Center Showcase Card & Motion Badge
      const showcase = renderShowcase(clampedT);
      screenElem.innerHTML = showcase.html;
      
      motionBadge.innerText = showcase.badge.text;
      motionBadge.style.background = showcase.badge.bg;
      motionBadge.style.borderColor = showcase.badge.border;
      motionBadge.style.color = showcase.badge.color;

      // 2. Progress Bar
      const currentSecIdx = Math.floor(clampedT);
      const secFraction = clampedT - currentSecIdx;
      for (let s = 0; s < TOTAL_SECS; s++) {
        if (s < currentSecIdx) {
          progFills[s].style.width = "100%";
        } else if (s === currentSecIdx) {
          progFills[s].style.width = `${(secFraction * 100).toFixed(1)}%`;
        } else {
          progFills[s].style.width = "0%";
        }
      }

      // 3. Section Titles & Breadcrumbs
      const curSection = SECTIONS.find(sec => clampedT >= sec.start && clampedT < sec.end) || SECTIONS[SECTIONS.length - 1];
      stepLabel.innerText = curSection.step;
      sceneTitle.innerText = curSection.title;
      breadcrumb.innerHTML = renderBreadcrumb(curSection.path);

      // 4. Character Animation: Single Active Speaker
      const activeTurn = CAPTIONS_DATA.turn_ranges.find(tr => clampedT >= tr.start && clampedT < tr.end);
      if (activeTurn && activeTurn.speaker === "peter") {
        const turnElapsed = clampedT - activeTurn.start;
        const turnRemaining = activeTurn.end - clampedT;
        let peterX = 0;
        if (turnElapsed < 0.22) {
          const inFrac = easeOutCubic(clamp(turnElapsed / 0.22, 0, 1));
          peterX = -1200 * (1 - inFrac);
        } else if (turnRemaining < 0.22) {
          const outFrac = easeInOutQuad(clamp((0.22 - turnRemaining) / 0.22, 0, 1));
          peterX = -1200 * outFrac;
        }
        const bobY = Math.sin(clampedT * Math.PI * 4) * 6;
        const breathScale = 1.0 + 0.012 * Math.sin(clampedT * Math.PI * 2);
        peterImg.style.transform = `translateX(${peterX}px) translateY(${bobY}px) scale(${breathScale})`;
        stewieImg.style.transform = "translateX(1200px)";
      } else if (activeTurn && activeTurn.speaker === "stewie") {
        const turnElapsed = clampedT - activeTurn.start;
        const turnRemaining = activeTurn.end - clampedT;
        let stewieX = 0;
        if (turnElapsed < 0.22) {
          const inFrac = easeOutCubic(clamp(turnElapsed / 0.22, 0, 1));
          stewieX = 1200 * (1 - inFrac);
        } else if (turnRemaining < 0.22) {
          const outFrac = easeInOutQuad(clamp((0.22 - turnRemaining) / 0.22, 0, 1));
          stewieX = 1200 * outFrac;
        }
        const bobY = Math.sin(clampedT * Math.PI * 4) * 6;
        const breathScale = 1.0 + 0.012 * Math.sin(clampedT * Math.PI * 2);
        stewieImg.style.transform = `translateX(${stewieX}px) translateY(${bobY}px) scale(${breathScale})`;
        peterImg.style.transform = "translateX(-1200px)";
      } else {
        peterImg.style.transform = "translateX(-1200px)";
        stewieImg.style.transform = "translateX(1200px)";
      }

      // 5. Captions & Active Word
      const chunks = CAPTIONS_DATA.chunks;
      let activeChunk = chunks.find(c => clampedT >= c.start && clampedT < c.display_end);

      if (!activeChunk) {
        currentChunkIdx = -1;
        captionsElem.innerHTML = "";
        return;
      }

      if (currentChunkIdx !== activeChunk.chunk_index) {
        currentChunkIdx = activeChunk.chunk_index;
        captionsElem.innerHTML = activeChunk.words.map((w, idx) => 
          `<span class="caption-word" id="w_${idx}">${w.text}</span>`
        ).join("");
      }

      activeChunk.words.forEach((w, idx) => {
        const wordEl = document.getElementById(`w_${idx}`);
        if (wordEl) {
          if (clampedT >= w.global_start && clampedT <= w.global_end) {
            wordEl.classList.add("word-active");
          } else {
            wordEl.classList.remove("word-active");
          }
        }
      });
    };

    window.renderAt(0);
  </script>
</body>
</html>
"""

final_html = html_template.replace("__CAPTIONS_DATA_PLACEHOLDER__", json.dumps(captions_data))

with open("video-engine/four_ways_ram_minecraft.html", "w", encoding="utf-8") as f:
    f.write(final_html)

print("Updated video-engine/four_ways_ram_minecraft.html successfully!")
