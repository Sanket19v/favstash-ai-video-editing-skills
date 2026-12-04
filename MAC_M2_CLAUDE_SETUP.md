# Setup & Parity Guide: FavStash + Ez_peter Video Factory on Apple Silicon Mac M2

> **How to use this file (for your friend + Claude on Mac M2):**
> Put this repo + the companion **Asset Pack** (the gitignored files listed in Section 3) on the Mac M2, open this folder in **Claude Code** (or Antigravity / Cursor), and tell Claude:
>
> *"Read `MAC_M2_CLAUDE_SETUP.md` and `AGENTS.md` completely, then set up this entire project on this Apple Silicon Mac M2 so every folder, asset, dependency, font, and factory script works identically to the Windows setup."*

---

## 1. Prerequisites on Apple Silicon Mac M2 (`arm64`)

Run Xcode Command Line Tools and Homebrew first:

```bash
xcode-select --install
# Install Homebrew if missing: https://brew.sh
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

Install exact system runtimes & media tools (`Node >= 22`, `Python 3.12` or `3.14`, `FFmpeg`, `ImageMagick` optional):

```bash
brew install node@22 python@3.12 ffmpeg yt-dlp git
brew link --overwrite node@22
```

Verify architectures are **`arm64` native** (do NOT run under Rosetta x86_64 emulation — Chromium and FFmpeg will be much slower):

```bash
uname -m          # must print: arm64
node -v           # must be v22.x or newer (package.json requires node >=22)
python3 --version # 3.11, 3.12, or 3.14 recommended
ffmpeg -version   # verify libx264 and h264_videotoolbox exist:
ffmpeg -hide_banner -encoders | grep -E "libx264|h264_videotoolbox"
```

---

## 2. Repository Structure & Every Folder Explained

Make sure every folder exists inside the project root (`<REPO_ROOT>`, e.g. `~/Projects/Ez_peter`):

| Folder / File | Tracked in Git? | Purpose |
|---|---|---|
| `AGENTS.md`, `.claude/CLAUDE.md` | Yes | Canonical operating rules & skill routing for agents |
| `skills/` | Yes | All 16 FavStash creator skills (`1-research`, `2-scripting`, `3-editing`, `3-styles-*`, `4-publish-and-learn`) |
| `tests/`, `scripts/validate-repo.mjs` | Yes | Node test suite (`54` tests via `npm test`) & repo validator (`npm run validate`) |
| `package.json` | Yes | Node scripts (`test`, `validate`, `setup`, `doctor`, `sfx-sync`, etc.) |
| `requirements.txt`, `.env.example` | Yes | Python dependencies & Fish Audio env template |
| `mascot_3d_factory.py` | Yes | Mascot 3D Tech Explainer Factory (`1080x1920 @ 30fps`, Three.js + Playwright + FFmpeg + Fish Audio + SFX) |
| `kit_5_websites_builder.py` | Yes | Full-page Peter & Stewie (`1080x1920 @ 60fps`) dark card/3D UI builder |
| `evidence_board_factory.py` | Yes | Netflix/Fern-style Evidence Board documentary builder (`1920x1080 @ 30fps`) |
| `pixel_3d_factory.py` | Yes | Slow-Mo Pixel-3D Machine teardown reels (`1080x1920 @ 60fps` + 120 BPM chiptune audio) |
| `ez_factory.py`, `pipeline_ui_engine.py`, `web_media.py` | Yes | Unified 60fps UI/Minecraft factory & Wikimedia/Openverse web media fetcher |
| `jobs/*.json` | Yes | 12 runnable job configs (`mascot_*.json`, `evidence_*.json`, `pixel_*.json`, `peter_stewie_*.json`, `ez_*.json`) |
| `scripts/*.py` & `*.mjs` | Yes | Pipeline helpers, TTS generators, aligners, screen generators, renderers |
| `screens/`, `screens_ez_batch1/`, `screens_v2/` | Yes | Pre-rendered UI mockup PNGs + `index.json` + `contact_sheet.png` |
| `video-engine/*.html`, `*.json`, `*.srt`, `ui_motion/` | Yes | HTML motion engines & caption timelines |
| `.favstash-studio/runtime/` | **No (gitignored)** | Created by `npm run setup` — installs `hyperframes@0.8.32`, `gsap@3.14.2`, `three@0.168.0` |
| `assets/peter.png`, `assets/stewie.png` | **No (gitignored)** | Transparent Peter & Stewie character cutouts (`assets/` previews ARE in Git; `peter.png`/`stewie.png` are gitignored) |
| Extra external cutouts (`left.png`, `right.png`) | **No (outside repo)** | On Windows stored in `E:/ez_peter_p1/assets/{left,right}.png` — copy into `<REPO_ROOT>/assets/left.png` & `right.png` on Mac! |
| `video-engine/assets/fonts/*.ttf` & root `.ttf` fonts | **No (gitignored)** | `Rubik.ttf`, `Montserrat.ttf`, `BebasNeue.ttf`, `LuckiestGuy.ttf`, `Cooper_Black.ttf`, `Marquee_W00_Solid.ttf`, `Rockwell_Extra_Bold.ttf` — **REQUIRED** by factories! |
| `video-engine/assets/{minecraft_bg.mp4,smooth_bg_gameplay.mp4,caption_bg.png,peter.png,stewie.png}` | **No (gitignored)** | Background gameplay MP4s, caption pill texture, character cutouts |
| `cache/sfx/*.wav`, `cache/web_media/` | **No (gitignored)** | Auto-regenerated on demand (`cache/sfx` by `mascot_3d_factory.py` + Node; `cache/web_media` by `web_media.py`) |
| `audio/` | **No (gitignored)** | Generated TTS turn MP3s/WAVs, `bg_music.wav`, master mixes |
| `final_output/`, `ez_batch_1_output/` | **No (gitignored)** | Rendered final MP4 videos, SRTs, source logs |
| `edits/`, `.favstash-studio/edits/`, `frames*/`, `tmp/` | **No (gitignored)** | Temporary frame sequences & creator edits |
| `.env` | **No (gitignored)** | Holds `FISH_API_KEY=...` (NEVER commit this!) |

---

## 3. Non-Git Asset Pack (What Your Friend MUST Copy Over Separately)

Because `AGENTS.md` and `.gitignore` exclude credentials, large renders, and character/font binaries from Git, **git clone alone will NOT give your friend everything needed to run renders out of the box**.

Share a zipped **Asset Pack** (or the pre-built zips generated under `dist/`: `MacM2_Required_Assets_Pack.zip` (~51 MB) and optionally `MacM2_Gameplay_BGs_Pack.zip` (~345 MB)) via Google Drive / AirDrop / USB and unzip directly into `<REPO_ROOT>`:

```bash
unzip -o MacM2_Required_Assets_Pack.zip -d .
unzip -o MacM2_Gameplay_BGs_Pack.zip -d .   # optional (Minecraft / smooth gameplay MP4s)
```

They contain:

1. **Character Cutouts (Required):**
   - `assets/peter.png`
   - `assets/stewie.png`
   - `assets/left.png` & `assets/right.png` (copied from Windows `E:\ez_peter_p1\assets\left.png` and `right.png` so `kit_5_websites_builder.py` works!)
2. **Fonts & Engine Textures (Required):**
   - `video-engine/assets/fonts/Rubik.ttf` (used by `mascot_3d_factory.py` and `kit_5_websites_builder.py`!)
   - `video-engine/assets/fonts/BebasNeue.ttf`
   - `video-engine/assets/fonts/LuckiestGuy.ttf`
   - `video-engine/assets/fonts/Montserrat.ttf`
   - `video-engine/assets/Cooper_Black.ttf`
   - `video-engine/assets/Marquee_W00_Solid.ttf`
   - `video-engine/assets/Rockwell_Extra_Bold.ttf`
   - `video-engine/assets/caption_bg.png`
   - `video-engine/assets/peter.png` & `video-engine/assets/stewie.png`
3. **Gameplay Backgrounds (Optional if using gameplay BG, ~360 MB+):**
   - `video-engine/assets/minecraft_bg.mp4`
   - `video-engine/assets/smooth_bg_gameplay.mp4`
   - *(Optional from `C:\videolab\assets\gameplays\`: any vertical Minecraft parkour `.mp4` placed into `assets/gameplays/` on Mac)*
   - *(Optional from `C:\videolab\assets\sfx\`: `swish.mp3`, `woosh.mp3` placed into `assets/sfx/` on Mac)*
4. **Already-Generated Audio / Renders (Optional — only if you want identical cached audio & outputs without re-rendering):**
   - `audio/` (`~637 MB`, or skip and let Fish Audio re-generate per job)
   - `cache/` (`~54 MB` — auto-regenerates cleanly if skipped)
   - `final_output/` (`~676 MB` — completed `.mp4` videos)
5. **Private Secret (Send over DM/1Password, NEVER in Git):**
   - Your **Fish Audio API key** (`FISH_API_KEY`), placed into `.env` at the repo root!

---

## 4. Exact Step-by-Step Installation Commands (Run on Mac M2)

Tell Claude on the Mac M2 to execute these steps inside the cloned `<REPO_ROOT>`:

### Step A — Node Workspace & Three.js / HyperFrames / GSAP Runtime
```bash
npm run setup
npm run doctor
npm test
npm run validate
```
*What `npm run setup` creates:* `.favstash-studio/runtime/` with `node_modules/{three, gsap, hyperframes}` — this is **required** because `mascot_3d_factory.py` and `pixel_3d_factory.py` import `.favstash-studio/runtime/node_modules/three/build/three.module.min.js`.

### Step B — Python Virtual Environment + Packages + Playwright Chromium
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
playwright install chromium
```
*(If on macOS Sequoia/Sonoma Chromium needs Rosetta-free binary, `playwright install chromium` automatically downloads `mac-arm64` native Chromium.)*

### Step C — Create `.env` with `FISH_API_KEY`
```bash
cp .env.example .env
# Then edit .env and paste your FISH_API_KEY=...
```
Load it automatically in shell or let scripts load it via `python-dotenv` / `export $(cat .env | xargs)`:
```bash
set -a && source .env && set +a
```

### Step D — Verify Assets Were Placed Correctly
Check these paths all exist before touching code:
```bash
ls -lh assets/peter.png assets/stewie.png assets/left.png assets/right.png
ls -lh video-engine/assets/fonts/Rubik.ttf
ls -lh .favstash-studio/runtime/node_modules/three/build/three.module.min.js
```

---

## 5. Mac M2 Notes & Remaining Legacy Script Paths (`Claude Checklist`)

The primary factories (`mascot_3d_factory.py`, `evidence_board_factory.py`, `kit_5_websites_builder.py`, `pixel_3d_factory.py`, `ez_factory.py`) and audio helpers in `scripts/` **already** load `FISH_API_KEY` from `.env`, use repo-relative `ROOT = Path(__file__).resolve().parent`, and fall back to local `assets/` and `video-engine/assets/` paths. Have Claude on the Mac M2 check/adapt these remaining legacy helpers inside `scripts/` if you plan to invoke old batch scripts directly:

1. **Legacy Windows paths inside older `scripts/*.py`:**
   - Search `scripts/` for `E:/Ez_peter`, `E:\\Ez_peter`, `C:/videolab`, `C:\\videolab`, `C:/Windows/Fonts/segoeui.ttf`, and `py -3.14`:
     - Replace `E:/Ez_peter` / `E:\\Ez_peter` with `Path(__file__).resolve().parents[1]`.
     - Replace `C:/Windows/Fonts/segoeui.ttf` / `segoeuib.ttf` (used in `scripts/build_screen_library.py`, `build_v2_screen_library.py`, `add_v2_screens.py`, `build_ez_batch1_library.py`) with `ROOT / "video-engine" / "assets" / "fonts" / "Rubik.ttf"` (or `/System/Library/Fonts/SFNS.ttf` / `/System/Library/Fonts/Helvetica.ttc`).
     - Replace `C:\videolab\assets\gameplays\...` in older `scripts/render_*.py` with `ROOT / "video-engine" / "assets" / "minecraft_bg.mp4"`.
     - Run Python via `.venv/bin/python` (or `python3`) instead of Windows `py -3.14`.

2. **Fish Audio Voice IDs (public voice model IDs, safe to share):**
   - `peter`: `b1d36a18f8d84bd59dead30474cbe3d7`
   - `stewie` / `narrator`: `08311ef33d5243ef9d8cdd87234e5982`
   - Put your `FISH_API_KEY=...` inside `.env` (gitignored).

3. **FFmpeg Hardware Acceleration on Apple Silicon M2 (Optional Speedup):**
   - On Windows, the factories check `"h264_amf" in encoders` and fall back to `-c:v libx264`.
   - `libx264` works immediately on Mac M2 and gives **highest compatibility + crispest text compression**.
   - Optionally, if Claude wants 3–5× faster exports on M2 Media Engine, replace the `h264_amf` check with `"h264_videotoolbox"` (`-c:v h264_videotoolbox -q:v 68 -pix_fmt yuv420p`) or keep `libx264` for exact bitrate/CRF parity.

4. **Playwright Worker Concurrency on M2:**
   - Default `NUM_WORKERS` is `8` (`mascot_3d_factory.py`, `evidence_board_factory.py`) to `10–12` (`kit_5_websites_builder.py`, `pixel_3d_factory.py`, `ez_factory.py`).
   - Apple M2 has **8 CPU cores** (4P + 4E). Setting `NUM_WORKERS = 6` or `8` avoids memory thrashing on 8 GB / 16 GB M2 MacBooks while keeping Chromium frame capture fast.

---

## 6. Verification Checklist (Run After Setup on Mac M2)

Ask Claude on M2 to run every check below and confirm zero errors:

```bash
# 1. FavStash core tests & repo integrity
npm test                  # expects 54 pass, 0 fail
npm run validate          # expects "Validated 16 skills..."
npm run doctor            # verifies Node, FFmpeg, Playwright/workspace

# 2. Python environment + Chromium + FFmpeg check
source .venv/bin/activate
python -c "import playwright, PIL, pydub, requests, cv2, numpy, dotenv; print('PYTHON OK')"

# 3. HTML-only zero-cost smoke build (no TTS API credits spent!)
python mascot_3d_factory.py --job jobs/mascot_ram_demo.json --html-only
python kit_5_websites_builder.py --html-only

# 4. (If kit_5_websites_builder succeeds) Full 1-video render test with FISH_API_KEY set:
# python mascot_3d_factory.py --job jobs/mascot_ram_demo.json
```

If all 3 steps pass cleanly (`npm test`, `npm run validate`, and `--html-only` HTML builds without missing fonts/cutouts/Three.js), your Mac M2 environment is **100% parity-ready** with the Windows machine.
