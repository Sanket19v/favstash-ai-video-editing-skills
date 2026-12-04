import json
from pathlib import Path

INDEX_PATH = Path("E:/Ez_peter/screens_ez_batch1/index.json")
screens = {s["filename"]: s for s in json.loads(INDEX_PATH.read_text(encoding="utf-8")).get("screens", [])}

def find_rect(filename, kw):
    if not filename or not kw or filename not in screens:
        return None
    for el in screens[filename].get("ui_elements", []):
        if kw.lower() in el.get("text", "").lower():
            return {"x": el["x"], "y": el["y"], "w": el["w"], "h": el["h"]}
    return None

VIDEO_DEFS = {
    "01_dism": {
        "title": "DISM System Repair - Ez_peter",
        "pill": "PC REPAIR BY EZ_PETER",
        "scenes": [
            {"step_label": "🚨 SYSTEM ALERT", "scene_title": "Windows Freezing?", "breadcrumbs": ["Windows 11", "System Files", "Corrupted"], "motion": "⚠️ FREEZE DETECTED", "mode": "mock", "mock": "dism_hook"},
            {"step_label": "HIDDEN REPAIR TOOL", "scene_title": "Built-In Microsoft Fix", "breadcrumbs": ["No Reinstall", "DISM Tool", "1 Command"], "motion": "🛠️ MICROSOFT DISM ENGINE", "mode": "mock", "mock": "dism_hook"},
            {"step_label": "STEP 01 · TERMINAL", "scene_title": "Open Command Prompt", "breadcrumbs": ["Start", "Command Prompt", "Admin"], "motion": "⚡ LAUNCH ADMIN TERMINAL", "mode": "mock", "mock": "cmd_admin"},
            {"step_label": "STEP 01 · ADMIN", "scene_title": "Run as Administrator", "breadcrumbs": ["Search CMD", "Right-Click", "Run as Admin"], "motion": "🛡️ ADMIN PRIVILEGES ON", "mode": "mock", "mock": "cmd_admin"},
            {"step_label": "STEP 02 · COMMAND", "scene_title": "Run DISM RestoreHealth", "breadcrumbs": ["CMD", "DISM /RestoreHealth", "Enter"], "motion": "⌨️ TYPING DISM COMMAND", "mode": "mock", "mock": "dism_term"},
            {"step_label": "HOW IT WORKS", "scene_title": "Scans System Image", "breadcrumbs": ["DISM", "WinSxS Store", "Health Check"], "motion": "🔍 SCANNING WINSXS STORE", "mode": "mock", "mock": "dism_progress"},
            {"step_label": "MICROSOFT SERVERS", "scene_title": "Repairs Corrupted Files", "breadcrumbs": ["Windows Update", "Replace Bad Files", "100%"], "motion": "☁️ REPAIRING SYSTEM FILES", "mode": "mock", "mock": "dism_progress"},
            {"step_label": "FOUNDATION FIXED", "scene_title": "Windows Restored!", "breadcrumbs": ["DISM Complete", "Zero Errors", "Follow"], "motion": "✅ FOUNDATION RESTORED", "mode": "mock", "mock": "dism_done"},
        ]
    },
    "02_cpu": {
        "title": "Fix 100% High CPU Usage - Ez_peter",
        "pill": "PC SPEED BY EZ_PETER",
        "scenes": [
            {"step_label": "🚨 CPU OVERLOAD", "scene_title": "CPU Stuck at 100%?", "breadcrumbs": ["Task Manager", "Performance", "CPU 100%"], "motion": "🔥 CPU 100% OVERLOAD", "mode": "mock", "mock": "cpu_hook"},
            {"step_label": "2 HIDDEN FIXES", "scene_title": "Kill Background Bloat", "breadcrumbs": ["Method 1: msconfig", "Method 2: HPET", "Fast PC"], "motion": "⚡ 2-STEP CPU FIX", "mode": "screenshot", "file": "vid2__taskmgr-cpu100.png", "kw": "100%", "badge": "🔥 CPU: 100%"},
            {"step_label": "METHOD 01 · MSCONFIG", "scene_title": "Open System Configuration", "breadcrumbs": ["msconfig", "General", "Selective Startup"], "motion": "🎚️ SELECTIVE STARTUP", "mode": "screenshot", "file": "vid2__msconfig-general.png", "kw": "Selective", "badge": None},
            {"step_label": "METHOD 01 · SERVICES", "scene_title": "Hide Microsoft Services", "breadcrumbs": ["Services", "Hide Microsoft", "Apply"], "motion": "🛡️ HIDE MICROSOFT SERVICES", "mode": "screenshot", "file": "vid2__msconfig-services.png", "kw": "Hide", "badge": "☑️ JUNK UNCHECKED"},
            {"step_label": "METHOD 02 · SHORTCUT", "scene_title": "Press Win + X", "breadcrumbs": ["Win + X", "Device Manager", "System Devices"], "motion": "⌨️ PRESS WIN + X", "mode": "screenshot", "file": "vid2__devmgr-hpet.png", "kw": "System devices", "badge": None, "parallel_keys": ["⊞ WIN", "X"], "key_words": ["windows", "plus", "x,"]},
            {"step_label": "METHOD 02 · DEVICE MGR", "scene_title": "Expand System Devices", "breadcrumbs": ["Device Manager", "System devices", "HPET"], "motion": "🔍 FIND EVENT TIMER", "mode": "screenshot", "file": "vid2__devmgr-hpet.png", "kw": "High Precision", "badge": None},
            {"step_label": "METHOD 02 · DISABLE", "scene_title": "Disable HPET Timer", "breadcrumbs": ["High Precision Event Timer", "Right-Click", "Disable"], "motion": "🛑 DISABLE HPET DEVICE", "mode": "screenshot", "file": "vid2__devmgr-hpet.png", "kw": "Disable", "badge": "🛑 HPET DISABLED"},
            {"step_label": "CPU FIXED", "scene_title": "CPU Usage Dropped!", "breadcrumbs": ["100% → 12%", "Smooth FPS", "Subscribe"], "motion": "✅ CPU DROPPED TO 12%", "mode": "mock", "mock": "cpu_fixed"},
        ]
    },
    "03_keyboard": {
        "title": "4 Keyboard Moves (No Mouse) - Ez_peter",
        "pill": "KEYBOARD HACKS BY EZ_PETER",
        "scenes": [
            {"step_label": "🖱️ MOUSE DIED?", "scene_title": "Mouse Just Died?!", "breadcrumbs": ["Dead Mouse", "4 Shortcuts", "Full Control"], "motion": "💀 MOUSE SIGNAL LOST", "mode": "mock", "mock": "mouse_dead"},
            {"step_label": "4 PRO SHORTCUTS", "scene_title": "Control Everything by Keys", "breadcrumbs": ["Mouse Keys", "Shift+F10", "Win+A", "Win+X"], "motion": "⌨️ 4 KEYBOARD MOVES", "mode": "mock", "mock": "kb_overview"},
            {"step_label": "MOVE 01 · POINTER", "scene_title": "Left Alt + Shift + Num Lock", "breadcrumbs": ["Alt+Shift+NumLock", "Accessibility", "Mouse Keys"], "motion": "🖱️ NUMPAD MOUSE KEYS ON", "mode": "screenshot", "file": "vid3__mouse-keys.png", "kw": "Mouse keys", "badge": "⌨️ ALT+SHIFT+NUMLOCK", "parallel_keys": ["ALT", "SHIFT", "NUM"], "key_words": ["alt,", "shift,", "num", "lock"]},
            {"step_label": "MOVE 02 · RIGHT-CLICK", "scene_title": "Press Shift + F10", "breadcrumbs": ["Keyboard", "Shift + F10", "Context Menu"], "motion": "📋 SHIFT + F10 RIGHT-CLICK", "mode": "screenshot", "file": "vid3__shift-f10-menu.png", "kw": "Display", "badge": "⌨️ SHIFT + F10", "parallel_keys": ["SHIFT", "F10"], "key_words": ["shift", "plus", "f10"]},
            {"step_label": "MOVE 03 · SETTINGS?", "scene_title": "Need Wi-Fi & Volume?", "breadcrumbs": ["No Mouse", "Quick Controls", "Win + A"], "motion": "📶 QUICK SETTINGS NEEDED", "mode": "mock", "mock": "win_a_keys"},
            {"step_label": "MOVE 03 · QUICK MENU", "scene_title": "Press Win + A", "breadcrumbs": ["Win + A", "Wi-Fi & Bluetooth", "Volume"], "motion": "🔊 WIN + A QUICK SETTINGS", "mode": "screenshot", "file": "vid3__win-a-quicksettings.png", "kw": "Wi-Fi", "badge": "⌨️ WIN + A", "parallel_keys": ["⊞ WIN", "A"], "key_words": ["windows", "plus", "a"]},
            {"step_label": "MOVE 04 · SHUTDOWN", "scene_title": "Press Win + X → U → U", "breadcrumbs": ["Win + X", "Shut down (U)", "Instant Off"], "motion": "⚡ WIN + X → U → U", "mode": "screenshot", "file": "vid3__win-x-shutdown.png", "kw": "Shut down", "badge": "⌨️ WIN + X → U → U", "parallel_keys": ["⊞ WIN", "X", "U"], "key_words": ["windows", "plus", "x,", "tap", "u", "twice"]},
            {"step_label": "SAVED YOUR PC", "scene_title": "Follow for Part 2!", "breadcrumbs": ["4 Moves Mastered", "Zero Mouse", "Follow"], "motion": "✅ NO MOUSE NEEDED · FOLLOW", "mode": "mock", "mock": "kb_overview"},
        ]
    }
}

HTML_TMPL = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>{TITLE}</title>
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
    .showcase-card {{ width: 100%; height: 100%; background: rgba(248,250,252,0.96); border-radius: 30px; border: 2.5px solid rgba(255,255,255,0.9); box-shadow: 0 30px 70px rgba(0,0,0,0.68); overflow: hidden; display: flex; flex-direction: column; position: relative; }}
    .card-header {{ height: 52px; background: #fff; border-bottom: 1.5px solid #e2e8f0; display: flex; align-items: center; justify-content: space-between; padding: 0 24px; flex-shrink: 0; }}
    .card-dots {{ display: flex; gap: 9px; }}
    .card-dot {{ width: 13px; height: 13px; border-radius: 50%; }}
    .card-title-text {{ color: #475569; font-size: 16px; font-weight: 800; letter-spacing: 1.2px; text-transform: uppercase; }}
    .card-badge {{ padding: 4px 14px; border-radius: 10px; font-size: 13px; font-weight: 900; }}
    .badge-clean {{ background: #dcfce7; color: #15803d; }}
    .badge-mock {{ background: #e0e7ff; color: #4338ca; }}
    .card-body {{ flex: 1; position: relative; overflow: hidden; display: flex; align-items: center; justify-content: center; background: radial-gradient(circle at 50% 30%, #ffffff 0%, #edf2f7 100%); }}

    .hook-stage {{ width: 100%; height: 100%; background: radial-gradient(circle at 50% 50%, #1e1b4b 0%, #090d16 78%); display: flex; flex-direction: column; align-items: center; justify-content: center; position: relative; overflow: hidden; }}
    .shock-ring {{ position: absolute; border-radius: 50%; border: 3px solid rgba(239,68,68,0.55); pointer-events: none; }}
    .hook-card {{ position: relative; z-index: 10; background: rgba(239,68,68,0.16); border: 2.5px solid #ef4444; border-radius: 26px; padding: 34px 48px; text-align: center; box-shadow: 0 0 45px rgba(239,68,68,0.45); }}

    .floating-keys {{ position: absolute; bottom: 22px; left: 50%; transform: translateX(-50%); display: flex; align-items: center; gap: 14px; z-index: 60; background: rgba(15,23,42,0.88); backdrop-filter: blur(14px); padding: 14px 24px; border-radius: 22px; border: 2px solid rgba(129,140,248,0.7); box-shadow: 0 18px 40px rgba(0,0,0,0.45); }}
    .mini-key {{ min-width: 78px; height: 74px; padding: 0 16px; background: #fff; border-radius: 14px; display: flex; align-items: center; justify-content: center; font-size: 24px; font-weight: 900; color: #0f172a; box-shadow: 0 8px 0 #cbd5e1; }}
    .mini-key.pressed {{ transform: translateY(6px); box-shadow: 0 2px 0 #818cf8; background: #4f46e5; color: #fff; }}

    .ss-wrap {{ position: relative; width: 920px; height: 580px; display: flex; align-items: center; justify-content: center; transform-origin: center center; }}
    .ss-img {{ width: 920px; height: 580px; object-fit: contain; border-radius: 16px; box-shadow: 0 18px 40px rgba(15,23,42,0.16); }}
    .hl-ring {{ position: absolute; border: 4px solid #4f46e5; border-radius: 12px; background: rgba(79,70,229,0.14); box-shadow: 0 0 28px rgba(79,70,229,0.6); pointer-events: none; }}
    .status-pill {{ position: absolute; top: 22px; right: 22px; background: #4f46e5; color: #fff; font-size: 20px; font-weight: 900; padding: 10px 22px; border-radius: 16px; border: 2px solid #fff; box-shadow: 0 12px 28px rgba(79,70,229,0.45); z-index: 30; }}
    .ui-cursor {{ position: absolute; width: 40px; height: 40px; z-index: 50; pointer-events: none; filter: drop-shadow(0 4px 10px rgba(0,0,0,0.35)); }}
    .ui-ripple {{ position: absolute; width: 64px; height: 64px; border-radius: 50%; border: 4px solid #4f46e5; background: rgba(79,70,229,0.25); z-index: 49; pointer-events: none; }}
    .keycap-3d {{ width: 170px; height: 170px; background: #fff; border-radius: 28px; display: flex; flex-direction: column; align-items: center; justify-content: center; font-size: 46px; font-weight: 900; color: #0f172a; border: 2px solid #e2e8f0; box-shadow: 0 16px 0 #cbd5e1, 0 26px 40px rgba(15,23,42,0.16); }}
    .keycap-3d.pressed {{ transform: translateY(12px); box-shadow: 0 4px 0 #94a3b8, 0 10px 26px rgba(79,70,229,0.45); background: #eef2ff; border-color: #6366f1; color: #4f46e5; }}
    .panel {{ width: 860px; background: #fff; border-radius: 26px; padding: 34px; border: 2px solid #e2e8f0; box-shadow: 0 20px 45px rgba(15,23,42,0.1); display: flex; flex-direction: column; gap: 20px; }}
    .term {{ width: 900px; height: 560px; background: #0b0f19; border-radius: 24px; padding: 34px; font-family: 'JetBrains Mono', Consolas, monospace; color: #e2e8f0; font-size: 22px; line-height: 1.65; border: 2px solid #334155; box-shadow: 0 25px 50px rgba(0,0,0,0.35); }}
    #motionBadge {{ position: absolute; top: 960px; left: 50%; transform: translateX(-50%); z-index: 25; padding: 8px 28px; border-radius: 32px; font-size: 22px; font-weight: 900; letter-spacing: 1.5px; text-transform: uppercase; background: #4f46e5; color: #fff; border: 2px solid rgba(255,255,255,0.4); box-shadow: 0 12px 30px rgba(0,0,0,0.65); white-space: nowrap; }}
    #captions {{ position: absolute; top: 1020px; left: 40px; width: 1000px; height: 160px; display: flex; align-items: center; justify-content: center; flex-wrap: wrap; gap: 12px 16px; text-align: center; z-index: 30; }}
    .caption-word {{ font-size: 56px; font-weight: 900; color: #fff; letter-spacing: -1px; line-height: 1.1; padding: 6px 18px; border-radius: 20px; display: inline-block; background: rgba(10,10,10,0.8); backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.18); }}
    .caption-word.word-active {{ background: #1a6cf0 !important; color: #fff !important; transform: scale(1.08); border: 2px solid #60a5fa !important; box-shadow: 0 10px 30px rgba(26,108,240,0.65); }}
    .char-layer {{ position: absolute; bottom: -150px; left: 0; width: 1080px; height: 1920px; pointer-events: none; z-index: 15; }}
    #peterImg, #stewieImg {{ position: absolute; left: 0; bottom: 0; width: 1080px; height: 1920px; object-fit: contain; transform-origin: bottom center; filter: drop-shadow(0 25px 35px rgba(0,0,0,0.5)); }}
    #peterImg {{ transform: translateX(-1200px); }}
    #stewieImg {{ transform: translateX(1200px); }}
  </style>
</head>
<body>
  <div id="stage">
    <img id="minecraftBg" src="assets/bg_frames_ez_batch1/frame_00001.jpg" alt="Minecraft">
    <div id="topArea">
      <div id="progressBar"></div>
      <div id="pillTag">{PILL}</div>
      <div id="stepLabel"></div>
      <div id="sceneTitle"></div>
      <div id="breadcrumb"></div>
    </div>
    <div id="showcaseContainer">
      <div class="showcase-card">
        <div class="card-header">
          <div class="card-dots"><div class="card-dot" style="background:#ff5f56"></div><div class="card-dot" style="background:#ffbd2e"></div><div class="card-dot" style="background:#27c93f"></div></div>
          <div class="card-title-text" id="cardHeaderTitle">WINDOWS UI</div>
          <div class="card-badge badge-clean" id="cardSourceBadge">CLEAN</div>
        </div>
        <div class="card-body" id="cardBody"></div>
      </div>
    </div>
    <div id="motionBadge"></div>
    <div id="captions"></div>
    <div class="char-layer">
      <img id="peterImg" src="../assets/peter.png" alt="Peter">
      <img id="stewieImg" src="../assets/stewie.png" alt="Stewie">
    </div>
  </div>
  <script>
    const CAPTIONS_DATA = {CAP_JSON};
    const SCENES = {SCENES_JSON};
    const TOTAL_DURATION = {TOTAL_DUR};
    const TOTAL_BG_FRAMES = {BG_FRAMES};
    function easeOutCubic(x) {{ return 1 - Math.pow(1 - x, 3); }}
    function easeInOut(x) {{ return x < 0.5 ? 4*x*x*x : 1 - Math.pow(-2*x+2, 3)/2; }}
    document.getElementById('progressBar').innerHTML = SCENES.map(() => `<div class="prog-seg"><div class="prog-fill"></div></div>`).join('');

    function renderHookStage(icon, headline, sub, tRel) {{
      const p1 = (tRel * 1.8) % 1, p2 = (tRel * 1.8 + 0.5) % 1;
      const shake = Math.sin(tRel * 36) * 7;
      const zoom = 0.88 + 0.16 * easeOutCubic(Math.min(1, tRel * 1.6));
      return `
        <div class="hook-stage">
          <div class="shock-ring" style="width:${{140+p1*440}}px;height:${{140+p1*440}}px;opacity:${{1-p1}};"></div>
          <div class="shock-ring" style="width:${{140+p2*440}}px;height:${{140+p2*440}}px;opacity:${{1-p2}};"></div>
          <div class="hook-card" style="transform:translateX(${{shake}}px) scale(${{zoom}});">
            <div style="font-size:74px;margin-bottom:10px;">${{icon}}</div>
            <div style="font-size:40px;font-weight:900;color:#fff;letter-spacing:-0.5px;">${{headline}}</div>
            <div style="font-size:22px;font-weight:800;color:#fca5a5;margin-top:8px;">${{sub}}</div>
          </div>
        </div>
      `;
    }}

    function renderMock(sc, tRel) {{
      const k = sc.mock;
      if (k === 'dism_hook') return renderHookStage('⚠️', 'WINDOWS FREEZING?', 'CORRUPTED SYSTEM FILES DETECTED', tRel);
      if (k === 'cpu_hook') return renderHookStage('🔥', 'CPU STUCK AT 100%?', 'BACKGROUND BLOAT OVERLOAD', tRel);
      if (k === 'mouse_dead') return renderHookStage('🖱️💀', 'MOUSE JUST DIED?!', 'ZERO MOUSE · 4 PRO SHORTCUTS', tRel);
      if (k === 'cmd_admin') {{
        const hl = tRel >= 0.6;
        return `<div class="panel" style="width:720px;"><div style="font-size:26px;font-weight:900;">Command Prompt (Desktop app)</div><div style="padding:18px;border-radius:14px;background:${{hl?'#eef2ff':'#f8fafc'}};border:2px solid ${{hl?'#4f46e5':'#cbd5e1'}};font-size:24px;font-weight:900;color:#4f46e5;">🛡️ Run as administrator</div></div>`;
      }}
      if (k === 'dism_term') {{
        const cmd = "DISM /Online /Cleanup-Image /RestoreHealth";
        const typed = cmd.substring(0, Math.min(cmd.length, Math.floor(tRel * 16)));
        return `<div class="term"><div style="color:#38bdf8;font-weight:700;">Administrator: Command Prompt</div><br><div>C:\\Windows\\System32&gt; <span style="color:#fff;font-weight:700;">${{typed}}</span><span style="background:#38bdf8;color:#38bdf8;">_</span></div></div>`;
      }}
      if (k === 'dism_progress') {{
        const pct = Math.min(100, Math.floor(20 + tRel * 35));
        return `<div class="term"><div style="color:#38bdf8;font-weight:700;">DISM /Online /Cleanup-Image /RestoreHealth</div><br><div>Scanning WinSxS Component Store...</div><div style="margin-top:16px;color:#10b981;font-weight:700;">[=========================== ${{pct}}% ===========================]</div><div style="margin-top:16px;color:#94a3b8;">Downloading clean files from Microsoft Update...</div></div>`;
      }}
      if (k === 'dism_done') return `<div class="panel" style="border-color:#10b981;background:#ecfdf5;align-items:center;text-align:center;"><div style="font-size:44px;font-weight:900;color:#059669;">✅ RESTORE COMPLETE</div><div style="font-size:24px;font-weight:800;color:#065f46;">The restore operation completed successfully.</div></div>`;
      if (k === 'win_a_keys') {{
        const pr = (tRel >= 0.3 && tRel <= 1.2);
        return `<div style="display:flex;align-items:center;gap:36px;"><div class="keycap-3d ${{pr?'pressed':''}}">⊞<span style="font-size:18px;color:#64748b;">WIN</span></div><div style="font-size:48px;font-weight:900;color:#94a3b8;">+</div><div class="keycap-3d ${{pr?'pressed':''}}">A<span style="font-size:18px;color:#64748b;">QUICK</span></div></div>`;
      }}
      if (k === 'cpu_fixed') return `<div class="panel" style="border-color:#10b981;background:#ecfdf5;align-items:center;text-align:center;"><div style="font-size:48px;font-weight:900;color:#059669;">CPU: 100% → 12% ⚡</div><div style="font-size:24px;font-weight:800;color:#065f46;">Background bloat disabled · Smooth FPS</div></div>`;
      return `<div class="panel"><div style="font-size:28px;font-weight:900;color:#4f46e5;">4 Essential Keyboard Moves</div><div style="font-size:22px;font-weight:800;">1. Left Alt + Shift + Num Lock → Pointer</div><div style="font-size:22px;font-weight:800;">2. Shift + F10 → Right-Click</div><div style="font-size:22px;font-weight:800;">3. Win + A → Quick Settings</div><div style="font-size:22px;font-weight:800;">4. Win + X → U → U → Shut Down</div></div>`;
    }}

    function renderParallelKeys(sc, activeWordText, tRel) {{
      if (!sc.parallel_keys) return '';
      const wLower = (activeWordText || '').toLowerCase();
      const isKeyWord = sc.key_words && sc.key_words.some(kw => wLower.includes(kw));
      const pressed = isKeyWord || (tRel >= 0.25 && tRel <= 1.35);
      return `<div class="floating-keys">` + sc.parallel_keys.map((k, idx) =>
        `<div class="mini-key ${{pressed ? 'pressed' : ''}}">${{k}}</div>` + (idx < sc.parallel_keys.length - 1 ? `<span style="color:#94a3b8;font-size:26px;font-weight:900;">+</span>` : '')
      ).join('') + `</div>`;
    }}

    function renderScreenshot(sc, tRel, activeWordText) {{
      const scaleX = 920.0 / sc.w, scaleY = 580.0 / sc.h;
      const scaleF = Math.min(scaleX, scaleY);
      const offX = (920 - sc.w * scaleF) / 2, offY = (580 - sc.h * scaleF) / 2;
      const zoomProg = easeInOut(Math.min(1, Math.max(0, (tRel - 0.2) / 0.85)));
      const zoomScale = sc.rect ? (1.0 + 0.42 * zoomProg) : 1.08;
      let panX = 0, panY = 0, overlay = '', cursorHtml = '';
      if (sc.rect) {{
        const tx = offX + sc.rect.x * scaleF, ty = offY + sc.rect.y * scaleF;
        const tw = sc.rect.w * scaleF, th = sc.rect.h * scaleF;
        const cx = tx + tw / 2, cy = ty + th / 2;
        panX = (460 - cx) * 0.48 * zoomProg; panY = (290 - cy) * 0.48 * zoomProg;
        const ringOp = Math.min(1, Math.max(0, (tRel - 0.3) * 2.5));
        overlay = `<div class="hl-ring" style="left:${{tx-8}}px;top:${{ty-8}}px;width:${{tw+16}}px;height:${{th+16}}px;opacity:${{ringOp}};"></div>`;
        const moveP = easeInOut(Math.min(1, Math.max(0, tRel / 0.9)));
        const curX = 120 + (cx - 120) * moveP, curY = 480 + (cy - 480) * moveP;
        const clicking = (tRel >= 0.95 && tRel <= 1.35);
        cursorHtml = `<svg class="ui-cursor" style="left:${{curX}}px;top:${{curY}}px;" viewBox="0 0 24 24" fill="none"><path d="M5.5 3.2L18.5 14.5L12.5 15.2L16 21.5L13.5 22.8L10 16.5L5.5 20.8V3.2Z" fill="#0f172a" stroke="#fff" stroke-width="2"/></svg><div class="ui-ripple" style="left:${{curX}}px;top:${{curY}}px;transform:translate(-50%,-50%) scale(${{clicking?1.4:0}});opacity:${{clicking?1:0}};"></div>`;
      }}
      const badgeHtml = (sc.badge && tRel >= 0.8) ? `<div class="status-pill">${{sc.badge}}</div>` : '';
      const keysHtml = renderParallelKeys(sc, activeWordText, tRel);
      return `<div style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;overflow:hidden;position:relative;"><div class="ss-wrap" style="transform:translate(${{panX}}px,${{panY}}px) scale(${{zoomScale}});"><img class="ss-img" src="../screens_ez_batch1/${{sc.file}}" />${{overlay}}${{cursorHtml}}</div>${{badgeHtml}}${{keysHtml}}</div>`;
    }}

    window.renderAt = function(t) {{
      const bgIdx = (Math.floor(t * 60) % TOTAL_BG_FRAMES) + 1;
      document.getElementById('minecraftBg').src = `assets/bg_frames_ez_batch1/frame_${{String(bgIdx).padStart(5,'0')}}.jpg`;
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

      let activeChunk = null, activeWordText = '';
      for (const ch of CAPTIONS_DATA.chunks) {{ if (t >= ch.start && t <= ch.display_end) {{ activeChunk = ch; break; }} }}
      if (activeChunk) {{
        for (const w of activeChunk.words) {{ if (t >= w.global_start && t <= w.global_end) {{ activeWordText = w.text; break; }} }}
      }}
      document.getElementById('captions').innerHTML = activeChunk ? activeChunk.words.map(w => `<span class="caption-word ${{(t >= w.global_start && t <= w.global_end) ? 'word-active' : ''}}">${{w.text}}</span>`).join('') : '';

      document.getElementById('stepLabel').innerText = sc.step_label;
      document.getElementById('sceneTitle').innerText = sc.scene_title;
      document.getElementById('motionBadge').innerText = sc.motion;
      document.getElementById('breadcrumb').innerHTML = sc.breadcrumbs.map((b, i) => {{
        const last = i === sc.breadcrumbs.length - 1;
        return `<span class="${{last ? 'path-action' : 'path-token'}}">${{b}}</span>` + (!last ? `<span class="path-arrow">›</span>` : '');
      }}).join('');

      const badge = document.getElementById('cardSourceBadge');
      if (sc.mode === 'screenshot') {{
        document.getElementById('cardHeaderTitle').innerText = sc.file;
        badge.innerText = 'CLEAN SCREENSHOT'; badge.className = 'card-badge badge-clean';
        document.getElementById('cardBody').innerHTML = renderScreenshot(sc, tRel, activeWordText);
      }} else {{
        document.getElementById('cardHeaderTitle').innerText = 'MOTION GRAPHIC';
        badge.innerText = 'CUSTOM EFFECT'; badge.className = 'card-badge badge-mock';
        document.getElementById('cardBody').innerHTML = renderMock(sc, tRel);
      }}

      const peterEl = document.getElementById('peterImg'), stewieEl = document.getElementById('stewieImg');
      const slideIn = easeOutCubic(Math.min(1, tRel / 0.2)), bob = Math.sin(t * 7) * 8;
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

max_dur = 0.0
for vid_key, vdef in VIDEO_DEFS.items():
    cap = json.loads(Path(f"E:/Ez_peter/video-engine/ez_{vid_key}_captions.json").read_text(encoding="utf-8"))
    max_dur = max(max_dur, cap["total_duration"])

bg_frames_total = int(round(max_dur * 60)) + 30
for vid_key, vdef in VIDEO_DEFS.items():
    cap = json.loads(Path(f"E:/Ez_peter/video-engine/ez_{vid_key}_captions.json").read_text(encoding="utf-8"))
    enriched = []
    for idx, sc in enumerate(vdef["scenes"]):
        tr = cap["turn_ranges"][idx]
        item = {**sc, "speaker": tr["speaker"], "start": tr["start"], "end": tr["end"]}
        if sc["mode"] == "screenshot":
            meta = screens[sc["file"]]
            item["w"] = meta["width"]
            item["h"] = meta["height"]
            item["rect"] = find_rect(sc["file"], sc["kw"])
        enriched.append(item)
    out_html = Path(f"E:/Ez_peter/video-engine/ez_{vid_key}.html")
    out_html.write_text(HTML_TMPL.format(
        TITLE=vdef["title"], PILL=vdef["pill"],
        CAP_JSON=json.dumps(cap), SCENES_JSON=json.dumps(enriched),
        TOTAL_DUR=cap["total_duration"], BG_FRAMES=bg_frames_total
    ), encoding="utf-8")
    print(f"Built {out_html} ({cap['total_duration']:.2f}s, hook={cap['turn_ranges'][0]['end']:.2f}s)")
