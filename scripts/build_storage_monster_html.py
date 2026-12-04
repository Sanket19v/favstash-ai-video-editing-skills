import json
from pathlib import Path

CAPTIONS_PATH = Path("E:/Ez_peter/video-engine/storage_monster_captions.json")
OUT_HTML = Path("E:/Ez_peter/video-engine/storage_monster_60fps.html")

SCENE_STYLES = {
    1: {"step_label": "🚨 STORAGE ALERT", "scene_title": "Storage Full Again?!", "breadcrumbs": ["Camera", "Error", "127.9 / 128 GB Full"], "motion_graphic": "📸 CAMERA BLOCKED · STORAGE FULL", "kind": "hook_full"},
    2: {"step_label": "THE CULPRIT", "scene_title": "4,000 Sandwich Photos", "breadcrumbs": ["Photos", "Camera Roll", "4,000 Items"], "motion_graphic": "🥪 4,000 SANDWICH PHOTOS", "kind": "sandwich_bar"},
    3: {"step_label": "TIP 01 · INSPECT", "scene_title": "Check Storage Breakdown", "breadcrumbs": ["Settings", "General", "Storage"], "motion_graphic": "📊 FIND THE BIGGEST APPS", "kind": "storage_chart"},
    4: {"step_label": "TIP 02 · CLEANUP", "scene_title": "Offload Unused Apps", "breadcrumbs": ["Settings", "App Store", "Offload Unused Apps"], "motion_graphic": "🎚️ OFFLOAD APPS: OFF → ON", "kind": "offload_toggle"},
    5: {"step_label": "TIP 03 · BACKUP", "scene_title": "Back Up Before Deleting", "breadcrumbs": ["Photos", "Cloud Backup", "Safe Delete"], "motion_graphic": "☁️ 100% BACKED UP FIRST", "kind": "cloud_backup"},
    6: {"step_label": "PAYOFF", "scene_title": "30 Gigabytes Free!", "breadcrumbs": ["Storage", "Cleared", "30 GB Available"], "motion_graphic": "🎉 30 GB FREED INSTANTLY", "kind": "payoff_green"},
    7: {"step_label": "⚠️ THE TWIST", "scene_title": "What Is 'System Helper'?", "breadcrumbs": ["Storage", "System Helper", "8.0 GB · Blank Icon"], "motion_graphic": "⚠️ MYSTERY 8 GB BLANK APP", "kind": "spy_twist"},
    8: {"step_label": "CLIFFHANGER", "scene_title": "Ep 8: The Spy App", "breadcrumbs": ["System Helper", "Spyware?", "To Be Continued"], "motion_graphic": "🕵️ TO BE CONTINUED · PART 8", "kind": "cliffhanger"},
}

def build():
    with open(CAPTIONS_PATH, "r", encoding="utf-8") as f:
        cap = json.load(f)

    turns = []
    for tr in cap["turn_ranges"]:
        meta = SCENE_STYLES[tr["scene_num"]]
        turns.append({**tr, **meta})

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>The Storage Monster - Peter & Stewie 60FPS</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-font-smoothing: antialiased; }}
    body {{ background: #000; display: flex; justify-content: center; align-items: center; min-height: 100vh; font-family: 'Segoe UI Variable Display', 'Segoe UI', Inter, sans-serif; overflow: hidden; }}
    #stage {{ position: relative; width: 1080px; height: 1920px; background: #000; overflow: hidden; }}
    #minecraftBg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 1; filter: brightness(0.84); }}

    #topArea {{ position: absolute; top: 40px; left: 40px; width: 1000px; display: flex; flex-direction: column; align-items: center; z-index: 20; }}
    #progressBar {{ width: 100%; height: 9px; display: flex; gap: 4px; margin-bottom: 16px; }}
    .prog-seg {{ flex: 1; height: 100%; background: rgba(255,255,255,0.25); border-radius: 4px; overflow: hidden; }}
    .prog-fill {{ width: 0%; height: 100%; background: #38bdf8; box-shadow: 0 0 10px #38bdf8; }}
    #pillTag {{ background: rgba(0,0,0,0.8); backdrop-filter: blur(14px); color: #fff; font-size: 18px; font-weight: 800; letter-spacing: 2px; padding: 5px 22px; border-radius: 20px; margin-bottom: 8px; border: 1px solid rgba(255,255,255,0.2); }}
    #stepLabel {{ color: #38bdf8; font-size: 24px; font-weight: 900; letter-spacing: 3px; text-transform: uppercase; margin-bottom: 4px; text-shadow: 0 2px 12px rgba(0,0,0,0.95); }}
    #sceneTitle {{ font-size: 46px; font-weight: 900; text-align: center; line-height: 1.1; margin-bottom: 10px; color: #fff; text-shadow: 0 4px 18px rgba(0,0,0,0.95); }}
    #breadcrumb {{ display: flex; align-items: center; justify-content: center; gap: 8px; background: rgba(15,23,42,0.85); backdrop-filter: blur(12px); padding: 6px 20px; border-radius: 20px; border: 1px solid rgba(255,255,255,0.2); }}
    .path-token {{ background: rgba(255,255,255,0.18); color: #fff; padding: 2px 12px; border-radius: 8px; font-size: 18px; font-weight: 800; }}
    .path-arrow {{ color: #38bdf8; font-size: 18px; }}
    .path-action {{ background: #4f46e5; color: #fff; padding: 2px 14px; border-radius: 8px; font-size: 18px; font-weight: 800; }}

    #showcaseContainer {{ position: absolute; top: 245px; left: 40px; width: 1000px; height: 700px; z-index: 10; display: flex; align-items: center; justify-content: center; }}
    .showcase-card {{ width: 100%; height: 100%; background: rgba(248,250,252,0.96); border-radius: 30px; border: 2.5px solid rgba(255,255,255,0.9); box-shadow: 0 30px 70px rgba(0,0,0,0.68); overflow: hidden; display: flex; flex-direction: column; }}
    .card-header {{ height: 52px; background: #fff; border-bottom: 1.5px solid #e2e8f0; display: flex; align-items: center; justify-content: space-between; padding: 0 24px; flex-shrink: 0; }}
    .card-dots {{ display: flex; gap: 9px; }}
    .card-dot {{ width: 13px; height: 13px; border-radius: 50%; }}
    .card-title-text {{ color: #475569; font-size: 16px; font-weight: 800; letter-spacing: 1.2px; text-transform: uppercase; }}
    .card-badge {{ padding: 4px 14px; border-radius: 10px; font-size: 13px; font-weight: 900; background: #e0e7ff; color: #4338ca; }}
    .card-body {{ flex: 1; position: relative; overflow: hidden; display: flex; align-items: center; justify-content: center; background: radial-gradient(circle at 50% 30%, #ffffff 0%, #edf2f7 100%); padding: 36px; }}

    .panel {{ width: 860px; background: #fff; border-radius: 26px; padding: 34px; border: 2px solid #e2e8f0; box-shadow: 0 20px 45px rgba(15,23,42,0.1); display: flex; flex-direction: column; gap: 22px; }}
    .bar-bg {{ width: 100%; height: 38px; background: #e2e8f0; border-radius: 19px; overflow: hidden; display: flex; }}
    .row-item {{ display: flex; align-items: center; justify-content: space-between; padding: 18px 22px; border-radius: 16px; background: #f8fafc; border: 1.5px solid #e2e8f0; font-size: 23px; font-weight: 800; color: #0f172a; }}
    .row-item.alert {{ background: #fef2f2; border-color: #ef4444; color: #b91c1c; }}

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
    <img id="minecraftBg" src="assets/bg_frames_storage/frame_00001.jpg" alt="Minecraft">
    <div id="topArea">
      <div id="progressBar"></div>
      <div id="pillTag">EPISODE 7 · EZ_PETER</div>
      <div id="stepLabel">STORAGE ALERT</div>
      <div id="sceneTitle">Storage Full Again?!</div>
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
          <div class="card-title-text" id="cardHeaderTitle">THE STORAGE MONSTER</div>
          <div class="card-badge">MOTION GRAPHIC</div>
        </div>
        <div class="card-body" id="cardBody"></div>
      </div>
    </div>
    <div id="motionBadge">🚨 STORAGE FULL</div>
    <div id="captions"></div>
    <div class="char-layer">
      <img id="peterImg" src="../assets/peter.png" alt="Peter">
      <img id="stewieImg" src="../assets/stewie.png" alt="Stewie">
    </div>
  </div>
  <script>
    const CAPTIONS_DATA = {json.dumps(cap)};
    const TURNS = {json.dumps(turns)};
    const TOTAL_DURATION = {cap["total_duration"]};
    let TOTAL_BG_FRAMES = 720;
    function easeOutCubic(x) {{ return 1 - Math.pow(1 - x, 3); }}

    document.getElementById('progressBar').innerHTML = [1,2,3,4,5,6,7,8].map(() => `<div class="prog-seg"><div class="prog-fill"></div></div>`).join('');

    function renderBody(tr, tRel) {{
      const k = tr.kind;
      if (k === 'hook_full') {{
        const shake = Math.sin(tRel * 28) * 6;
        return `
          <div class="panel" style="border-color:#ef4444;background:#fef2f2;transform:translateX(${{shake}}px);">
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <span style="font-size:34px;font-weight:900;color:#b91c1c;">⚠️ CANNOT TAKE PHOTO</span>
              <span style="padding:8px 18px;border-radius:12px;background:#ef4444;color:#fff;font-size:20px;font-weight:900;">127.9 / 128 GB</span>
            </div>
            <div class="bar-bg"><div style="width:99.5%;background:#ef4444;"></div></div>
            <div style="font-size:22px;font-weight:700;color:#7f1d1d;">There is not enough available storage to take a selfie.</div>
          </div>
        `;
      }}
      if (k === 'sandwich_bar') {{
        const count = Math.min(4000, Math.floor(800 + tRel * 1100));
        const pct = Math.min(99, Math.floor(65 + tRel * 12));
        return `
          <div class="panel">
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <span style="font-size:30px;font-weight:900;color:#0f172a;">🥪 Sandwich Photos</span>
              <span style="font-size:34px;font-weight:900;color:#ef4444;">${{count.toLocaleString()}} Files</span>
            </div>
            <div class="bar-bg">
              <div style="width:52%;background:#f59e0b;"></div>
              <div style="width:28%;background:#ef4444;"></div>
              <div style="width:${{Math.max(0, pct - 80)}}%;background:#4f46e5;"></div>
            </div>
            <div style="display:flex;justify-content:space-between;font-size:20px;font-weight:800;color:#64748b;">
              <span>🟨 Photos: 64 GB</span><span>🟥 Apps: 42 GB</span><span>🟦 Cache: 21 GB</span>
            </div>
          </div>
        `;
      }}
      if (k === 'storage_chart') {{
        return `
          <div class="panel">
            <div style="font-size:28px;font-weight:900;color:#0f172a;">Settings › General › Storage</div>
            <div class="row-item"><span>📸 Photos & Videos</span><span style="color:#f59e0b;">64.2 GB</span></div>
            <div class="row-item alert"><span>🎮 Unused Game (2 yrs ago)</span><span>4.0 GB</span></div>
            <div class="row-item"><span>💬 Messages</span><span style="color:#64748b;">6.8 GB</span></div>
          </div>
        `;
      }}
      if (k === 'offload_toggle') {{
        const on = tRel >= 1.2;
        return `
          <div class="panel">
            <div class="row-item" style="border-color:${{on ? '#4f46e5' : '#e2e8f0'}};background:${{on ? '#eef2ff' : '#f8fafc'}};">
              <div>
                <div style="font-size:26px;font-weight:900;">Offload Unused Apps</div>
                <div style="font-size:18px;color:#64748b;">Keep documents & data, free app space</div>
              </div>
              <div style="padding:10px 24px;border-radius:999px;background:${{on ? '#4f46e5' : '#cbd5e1'}};color:#fff;font-weight:900;">${{on ? 'ON' : 'OFF'}}</div>
            </div>
            <div class="row-item"><span>🗑️ Sudoku Free</span><span style="color:#10b981;">${{on ? 'OFFLOADED (-1.8 GB)' : '1.8 GB'}}</span></div>
          </div>
        `;
      }}
      if (k === 'cloud_backup') {{
        const pct = Math.min(100, Math.floor(25 + tRel * 30));
        return `
          <div class="panel" style="align-items:center;text-align:center;">
            <div style="font-size:56px;">☁️</div>
            <div style="font-size:30px;font-weight:900;color:#0f172a;">Cloud Backup: ${{pct}}% ${{pct === 100 ? '✅' : ''}}</div>
            <div class="bar-bg"><div style="width:${{pct}}%;background:#10b981;"></div></div>
            <div style="font-size:20px;font-weight:700;color:#64748b;">${{pct === 100 ? 'Safe to delete local originals!' : 'Uploading originals to cloud...'}}</div>
          </div>
        `;
      }}
      if (k === 'payoff_green') {{
        return `
          <div class="panel" style="border-color:#10b981;background:#ecfdf5;align-items:center;text-align:center;">
            <div style="font-size:48px;font-weight:900;color:#059669;">🎉 30.4 GB FREE!</div>
            <div class="bar-bg"><div style="width:42%;background:#10b981;"></div></div>
            <div style="font-size:22px;font-weight:800;color:#065f46;">Storage Healthy · Camera Ready</div>
          </div>
        `;
      }}
      if (k === 'spy_twist') {{
        return `
          <div class="panel">
            <div class="row-item alert"><span>⬜ System Helper (Blank Icon)</span><span>8.0 GB</span></div>
            <div class="row-item"><span>Last Used</span><span style="color:#ef4444;">Never</span></div>
          </div>
        `;
      }}
      return `
        <div class="panel" style="background:#0f172a;border-color:#ef4444;align-items:center;text-align:center;">
          <div style="font-size:52px;">🕵️</div>
          <div style="font-size:36px;font-weight:900;color:#ef4444;">EPISODE 8: THE SPY APP</div>
          <div style="font-size:24px;font-weight:800;color:#fff;">TO BE CONTINUED...</div>
        </div>
      `;
    }}

    window.renderAt = function(t) {{
      const bgIdx = (Math.floor(t * 60) % TOTAL_BG_FRAMES) + 1;
      document.getElementById('minecraftBg').src = `assets/bg_frames_storage/frame_${{String(bgIdx).padStart(5,'0')}}.jpg`;

      let tr = TURNS[0];
      for (const x of TURNS) {{ if (t >= x.start && t < x.end) {{ tr = x; break; }} }}
      if (t >= TOTAL_DURATION) tr = TURNS[TURNS.length - 1];
      const tRel = Math.max(0, t - tr.start);

      const segs = document.querySelectorAll('.prog-fill');
      for (let i = 0; i < 8; i++) {{
        if (tr.scene_num > i + 1) segs[i].style.width = '100%';
        else if (tr.scene_num < i + 1) segs[i].style.width = '0%';
        else segs[i].style.width = `${{Math.min(100, (tRel / (tr.end - tr.start)) * 100)}}%`;
      }}

      document.getElementById('stepLabel').innerText = tr.step_label;
      document.getElementById('sceneTitle').innerText = tr.scene_title;
      document.getElementById('motionBadge').innerText = tr.motion_graphic;
      document.getElementById('breadcrumb').innerHTML = tr.breadcrumbs.map((b, i) => {{
        const last = i === tr.breadcrumbs.length - 1;
        return `<span class="${{last ? 'path-action' : 'path-token'}}">${{b}}</span>` + (!last ? `<span class="path-arrow">›</span>` : '');
      }}).join('');

      document.getElementById('cardBody').innerHTML = renderBody(tr, tRel);

      let activeChunk = null;
      for (const ch of CAPTIONS_DATA.chunks) {{ if (t >= ch.start && t <= ch.display_end) {{ activeChunk = ch; break; }} }}
      document.getElementById('captions').innerHTML = activeChunk ? activeChunk.words.map(w => `<span class="caption-word ${{(t >= w.global_start && t <= w.global_end) ? 'word-active' : ''}}">${{w.text}}</span>`).join('') : '';

      const peterEl = document.getElementById('peterImg');
      const stewieEl = document.getElementById('stewieImg');
      const slideIn = easeOutCubic(Math.min(1, tRel / 0.25));
      const bob = Math.sin(t * 7) * 8;
      if (tr.speaker === 'peter') {{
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
