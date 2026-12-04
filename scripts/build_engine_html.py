import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))

with open("video-engine/new_script_captions.json", "r", encoding="utf-8") as f:
    captions_data = json.load(f)

# Load 1-second visual descriptions from timeline
from scripts.build_deliverables_and_timeline import visual_catalog

TOTAL_DURATION = captions_data["total_duration"]

# Generate visual card data dictionary for JavaScript
visual_cards_js = []
for sec, spk, line, visual, anim in visual_catalog:
    visual_cards_js.append({
        "second": sec,
        "speaker": spk,
        "line": line,
        "visual": visual,
        "animation": anim
    })

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Windows RAM Optimization - Peter & Stewie</title>
  <style>
    * {{
      margin: 0;
      padding: 0;
      box-sizing: border-box;
    }}
    body {{
      background: #0b0f19;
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
      background: radial-gradient(circle at 50% 20%, #ffffff 0%, #f4f7fb 45%, #e6edf7 100%);
      color: #0f172a;
      overflow: hidden;
    }}

    /* SUBTLE AMBIENT GRID */
    .ambient-grid {{
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      background-image: 
        radial-gradient(rgba(148, 163, 184, 0.25) 1.5px, transparent 1.5px),
        linear-gradient(to bottom, rgba(255,255,255,0.7) 0%, transparent 60%);
      background-size: 36px 36px, 100% 100%;
      pointer-events: none;
      z-index: 1;
    }}

    /* WATERMARK CORNER SLOT */
    #watermark {{
      position: absolute;
      top: 36px;
      right: 48px;
      display: flex;
      align-items: center;
      gap: 8px;
      background: rgba(255, 255, 255, 0.85);
      border: 1px solid rgba(203, 213, 225, 0.8);
      border-radius: 20px;
      padding: 6px 16px;
      font-size: 16px;
      font-weight: 800;
      color: #334155;
      letter-spacing: 1px;
      box-shadow: 0 4px 12px rgba(0,0,0,0.06);
      z-index: 100;
    }}
    .wm-dot {{
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: #0066ff;
    }}

    /* TOP AREA & PROGRESS BAR */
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
      gap: 2px;
      margin-bottom: 24px;
    }}
    .prog-seg {{
      flex: 1;
      height: 100%;
      background: rgba(148, 163, 184, 0.35);
      border-radius: 4px;
      overflow: hidden;
    }}
    .prog-fill {{
      height: 100%;
      width: 0%;
      background: #0066ff;
      border-radius: 4px;
    }}

    #pillTag {{
      background: #0f172a;
      color: #ffffff;
      font-size: 20px;
      font-weight: 800;
      letter-spacing: 2px;
      padding: 6px 22px;
      border-radius: 24px;
      text-transform: uppercase;
      margin-bottom: 14px;
      box-shadow: 0 6px 20px rgba(15, 23, 42, 0.18);
    }}
    #sceneTitle {{
      font-size: 46px;
      font-weight: 900;
      text-align: center;
      line-height: 1.15;
      margin-bottom: 10px;
      height: 56px;
      color: #0f172a;
      letter-spacing: -0.5px;
    }}

    /* 1-SECOND MOTION GRAPHICS DISPLAY CONTAINER */
    #motionGraphicsContainer {{
      position: absolute;
      top: 250px;
      left: 60px;
      width: 960px;
      height: 600px;
      background: #ffffff;
      border-radius: 28px;
      border: 1px solid rgba(226, 232, 240, 0.9);
      box-shadow: 0 25px 60px rgba(15, 23, 42, 0.08), 0 4px 12px rgba(15, 23, 42, 0.04);
      overflow: hidden;
      display: flex;
      flex-direction: column;
      z-index: 10;
    }}
    .mg-header {{
      height: 48px;
      background: #f8fafc;
      border-bottom: 1px solid #e2e8f0;
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 20px;
      font-size: 15px;
      font-weight: 700;
      color: #64748b;
    }}
    .mg-dots {{
      display: flex;
      gap: 8px;
    }}
    .mg-dot {{
      width: 12px;
      height: 12px;
      border-radius: 50%;
    }}
    .dot-red {{ background: #ef4444; }}
    .dot-yellow {{ background: #f59e0b; }}
    .dot-green {{ background: #10b981; }}

    .mg-body {{
      flex: 1;
      position: relative;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 30px;
    }}

    /* DYNAMIC VISUAL STAGE CONTENT */
    #visualCard {{
      width: 100%;
      height: 100%;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      position: relative;
    }}

    .visual-icon-wrap {{
      width: 170px;
      height: 170px;
      border-radius: 36px;
      background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
      border: 2px solid #bfdbfe;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 84px;
      box-shadow: 0 20px 40px rgba(0, 102, 255, 0.12);
      margin-bottom: 24px;
      transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    .visual-title {{
      font-size: 40px;
      font-weight: 900;
      color: #0f172a;
      letter-spacing: -0.5px;
      line-height: 1.2;
      margin-bottom: 12px;
      max-width: 840px;
    }}
    .visual-pill {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: #f1f5f9;
      color: #0066ff;
      border: 1px solid #cbd5e1;
      padding: 6px 18px;
      border-radius: 20px;
      font-size: 20px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 1px;
    }}

    /* CAPTIONS */
    #captions {{
      position: absolute;
      top: 920px;
      left: 50px;
      width: 980px;
      height: 160px;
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
      color: #0f172a;
      letter-spacing: -1px;
      line-height: 1.1;
      padding: 6px 16px;
      border-radius: 20px;
      display: inline-block;
      text-shadow: 0 2px 10px rgba(255, 255, 255, 0.95);
      transition: transform 0.08s ease;
    }}
    .caption-word.word-active {{
      background: #0066ff;
      color: #ffffff !important;
      text-shadow: 0 2px 12px rgba(0, 102, 255, 0.5) !important;
      transform: scale(1.08);
      box-shadow: 0 8px 25px rgba(0, 102, 255, 0.4);
    }}

    /* CHARACTERS (ONLY ONE VISIBLE AT A TIME) */
    .char-layer {{
      position: absolute;
      bottom: -150px;
      left: 0;
      width: 1080px;
      height: 1920px;
      pointer-events: none;
      z-index: 15;
    }}
    #peterImg {{
      position: absolute;
      right: 0;
      bottom: 0;
      width: 1080px;
      height: 1920px;
      object-fit: contain;
      transform: translateX(1400px);
      filter: drop-shadow(0 25px 35px rgba(0, 0, 0, 0.35));
      image-rendering: -webkit-optimize-contrast;
      transform-origin: bottom center;
      will-change: transform;
    }}
    #stewieImg {{
      position: absolute;
      left: 0;
      bottom: 0;
      width: 1080px;
      height: 1920px;
      object-fit: contain;
      transform: translateX(-1400px);
      filter: drop-shadow(0 25px 35px rgba(0, 0, 0, 0.35));
      image-rendering: -webkit-optimize-contrast;
      transform-origin: bottom center;
      will-change: transform;
    }}
  </style>
</head>
<body>
  <div id="stage">
    <div class="ambient-grid"></div>

    <!-- WATERMARK -->
    <div id="watermark">
      <div class="wm-dot"></div>
      <span>@PETER.TECH.TIPS</span>
    </div>

    <!-- TOP AREA -->
    <div id="topArea">
      <div id="progressBar"></div>
      <div id="pillTag">SECRET WINDOWS OPTIMIZATION</div>
      <div id="sceneTitle">STOP BLAMING YOUR GPU!</div>
    </div>

    <!-- 1-SECOND MOTION GRAPHICS DISPLAY -->
    <div id="motionGraphicsContainer">
      <div class="mg-header">
        <div class="mg-dots">
          <div class="mg-dot dot-red"></div>
          <div class="mg-dot dot-yellow"></div>
          <div class="mg-dot dot-green"></div>
        </div>
        <div id="secondCounter">00s / 82s</div>
        <div id="stepHeaderBadge">STEP 1: RECLAIM RAM</div>
      </div>
      <div class="mg-body">
        <div id="visualCard">
          <div class="visual-icon-wrap" id="visualIcon">🛑</div>
          <div class="visual-title" id="visualTitle">Stop Blaming Your Graphics Card!</div>
          <div class="visual-pill" id="visualPill">GPU Stutter Detected</div>
        </div>
      </div>
    </div>

    <!-- CAPTIONS -->
    <div id="captions"></div>

    <!-- CHARACTERS (ONLY ONE ON SCREEN WHILE SPEAKING) -->
    <div class="char-layer">
      <img id="stewieImg" src="assets/stewie.png" alt="Stewie Griffin">
      <img id="peterImg" src="assets/peter.png" alt="Peter Griffin">
    </div>
  </div>

  <script>
    const CAPTIONS_DATA = {json.dumps(captions_data)};
    const VISUALS_DATA = {json.dumps(visual_cards_js)};
    const TOTAL_DURATION = {TOTAL_DURATION};
    const TOTAL_SECS = {len(visual_catalog)};

    const progBar = document.getElementById("progressBar");
    progBar.innerHTML = "";
    for (let i = 0; i < TOTAL_SECS; i++) {{
      const seg = document.createElement("div");
      seg.className = "prog-seg";
      seg.innerHTML = `<div class="prog-fill" id="pfill_${{i}}"></div>`;
      progBar.appendChild(seg);
    }}

    const sceneTitle = document.getElementById("sceneTitle");
    const secondCounter = document.getElementById("secondCounter");
    const visualIcon = document.getElementById("visualIcon");
    const visualTitle = document.getElementById("visualTitle");
    const visualPill = document.getElementById("visualPill");
    const captionsElem = document.getElementById("captions");
    const peterImg = document.getElementById("peterImg");
    const stewieImg = document.getElementById("stewieImg");

    // Icons mapping for all 83 seconds
    const EMOJI_ICONS = [
      "🛑", "⛓️", "🎭", "📈", "🚨", "🫘", "💎", "💥",
      "🥔", "🛠️", "🔒", "👻", "🎮", "💔", "⏰", "🧟",
      "🪦", "🟣", "🚪", "🔐", "📊", "💻", "🔨", "⚠️",
      "🕶️", "🌐", "⌨️", "⭐", "🏢", "🏴‍☠️", "⛏️", "🔥",
      "🧐", "🧊", "🐒", "🛡️", "📜", "✅", "📦", "👆",
      "⚡", "📂", "📋", "🛡️", "⚡", "🔌", "🖥️", "🌈",
      "🟣", "🔍", "📊", "🧟", "🏷️", "🔝", "👆", "📜",
      "🔢", "💣", "🤔", "🧹", "✨", "📉", "💨", "🎯",
      "🤯", "🚀", "⏱️", "🗑️", "📋", "👆", "🧼", "📉",
      "🌿", "💥", "🧊", "🎯", "📈", "🕺", "💵", "👍",
      "🔔", "😉", "🌟"
    ];

    let currentChunkIdx = -1;
    let lastSecond = -1;

    function renderAt(t) {{
      const clampedT = Math.max(0, Math.min(t, TOTAL_DURATION));
      const currentSec = Math.min(TOTAL_SECS - 1, Math.floor(clampedT));

      // 1. Progress Bar
      for (let i = 0; i < TOTAL_SECS; i++) {{
        const fill = document.getElementById(`pfill_${{i}}`);
        if (fill) {{
          if (i < currentSec) fill.style.width = "100%";
          else if (i === currentSec) {{
            const frac = clampedT - currentSec;
            fill.style.width = (frac * 100) + "%";
          }} else fill.style.width = "0%";
        }}
      }}

      // 2. 1-Second Visual Change (Guaranteed change every 1 second)
      if (currentSec !== lastSecond) {{
        lastSecond = currentSec;
        const v = VISUALS_DATA[currentSec];
        if (v) {{
          secondCounter.innerText = `${{String(currentSec).padStart(2, '0')}}s / ${{TOTAL_SECS - 1}}s`;
          visualIcon.innerText = EMOJI_ICONS[currentSec % EMOJI_ICONS.length];
          visualTitle.innerText = v.visual;
          visualPill.innerText = v.animation;
          
          // Animate visual card pop
          visualIcon.style.transform = "scale(1.15) rotate(-3deg)";
          setTimeout(() => {{
            visualIcon.style.transform = "scale(1.0) rotate(0deg)";
          }}, 120);
        }}
      }}

      // 3. Characters: ONLY ONE on screen at a time, strictly while speaking!
      const turns = CAPTIONS_DATA.turns;
      let activeTurn = null;
      for (let i = 0; i < turns.length; i++) {{
        if (clampedT >= turns[i].start && clampedT <= turns[i].end) {{
          activeTurn = turns[i];
          break;
        }}
      }}

      if (activeTurn) {{
        sceneTitle.innerText = activeTurn.on_screen_text;
        
        // Character speech bobbing
        const speechOsc = Math.sin(clampedT * 18) * 6;
        const mouthOsc = Math.abs(Math.sin(clampedT * 22)) * 0.04;

        if (activeTurn.speaker === "stewie") {{
          // Stewie ON SCREEN (left), Peter OFF SCREEN
          stewieImg.style.transform = `translateX(0px) translateY(${{speechOsc}}px) scale(${{1 + mouthOsc}})`;
          peterImg.style.transform = `translateX(1400px)`;
        }} else {{
          // Peter ON SCREEN (right), Stewie OFF SCREEN
          peterImg.style.transform = `translateX(0px) translateY(${{speechOsc}}px) scale(${{1 + mouthOsc}})`;
          stewieImg.style.transform = `translateX(-1400px)`;
        }}
      }} else {{
        // Neither speaking in brief gap -> both off screen
        stewieImg.style.transform = `translateX(-1400px)`;
        peterImg.style.transform = `translateX(1400px)`;
      }}

      // 4. Captions: word-by-word highlight
      const chunks = CAPTIONS_DATA.chunks;
      let activeChunk = chunks.find(c => clampedT >= c.start && clampedT < c.end);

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
          if (clampedT >= w.start && clampedT <= w.end) {{
            wordEl.className = "caption-word word-active";
          }} else {{
            wordEl.className = "caption-word";
          }}
        }}
      }});
    }}

    window.renderAt = renderAt;
    // Initial frame
    renderAt(0);
  </script>
</body>
</html>
"""

Path("video-engine/refactored_video_engine.html").write_text(html_content, encoding="utf-8")
print("Saved video-engine/refactored_video_engine.html")
