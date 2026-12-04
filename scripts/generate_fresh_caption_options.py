import asyncio
import os
import re
from pathlib import Path
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw, ImageFont

NEW_OPTIONS = [
    {
        'id': 'opt_a_hormozi_neon',
        'title': 'Style A: Neon Kinetic Pop (Hormozi / Minimalist)',
        'description': 'Pure floating typography, no box, high-contrast white with electric neon green active word & crisp drop glow.',
        'css': """
            @font-face {
              font-family: 'MontserratBlack';
              src: url('assets/fonts/Montserrat.ttf') format('truetype');
              font-weight: 900;
            }
            #captions {
              position: absolute;
              top: 930px;
              left: 40px;
              width: 1000px;
              height: 160px;
              display: flex;
              align-items: center;
              justify-content: center;
              flex-wrap: wrap;
              gap: 14px 22px;
              text-align: center;
              z-index: 30;
            }
            .caption-word {
              font-family: 'MontserratBlack', 'Arial Black', sans-serif;
              font-size: 76px;
              font-weight: 900;
              text-transform: uppercase;
              color: #ffffff;
              letter-spacing: -1px;
              line-height: 1.1;
              display: inline-block;
              filter: drop-shadow(0 6px 12px rgba(0,0,0,0.95)) drop-shadow(0 2px 4px rgba(0,0,0,0.9));
              -webkit-text-stroke: 2.5px rgba(0,0,0,0.8);
              transition: transform 0.08s ease;
            }
            .caption-word.word-active {
              color: #00ff66 !important;
              transform: scale(1.15);
              filter: drop-shadow(0 0 25px rgba(0,255,102,0.65)) drop-shadow(0 6px 12px rgba(0,0,0,0.95));
              -webkit-text-stroke: 2.5px #000000;
            }
        """,
        'wrap_box': ''
    },
    {
        'id': 'opt_b_dark_frosted_glass',
        'title': 'Style B: Dark Frosted Glass Capsule (Apple / Tech HUD)',
        'description': 'Sleek dark translucent blur pill, platinum text with glowing electric cyan active word.',
        'css': """
            @font-face {
              font-family: 'RubikBlack';
              src: url('assets/fonts/Rubik.ttf') format('truetype');
              font-weight: 900;
            }
            #captions {
              position: absolute;
              top: 925px;
              left: 40px;
              width: 1000px;
              height: 160px;
              display: flex;
              align-items: center;
              justify-content: center;
              z-index: 30;
            }
            .glass-capsule {
              background: rgba(14, 18, 26, 0.82);
              backdrop-filter: blur(24px);
              -webkit-backdrop-filter: blur(24px);
              border: 1.5px solid rgba(255, 255, 255, 0.22);
              border-radius: 9999px;
              padding: 14px 44px;
              display: inline-flex;
              align-items: center;
              justify-content: center;
              flex-wrap: wrap;
              gap: 12px 22px;
              box-shadow: 0 20px 50px rgba(0, 0, 0, 0.65), 0 0 0 1px rgba(0, 0, 0, 0.4);
              max-width: 960px;
            }
            .caption-word {
              font-family: 'RubikBlack', sans-serif;
              font-size: 66px;
              font-weight: 900;
              text-transform: uppercase;
              color: #f1f5f9;
              letter-spacing: 0.5px;
              line-height: 1.1;
              display: inline-block;
              transition: transform 0.08s ease;
            }
            .caption-word.word-active {
              color: #00f0ff !important;
              transform: scale(1.1);
              text-shadow: 0 0 24px rgba(0, 240, 255, 0.85);
            }
        """,
        'wrap_box': 'glass-capsule'
    },
    {
        'id': 'opt_c_highlighter_marker',
        'title': 'Style C: Yellow Highlighter Marker (Viral Punch)',
        'description': 'White bold words with the active word stamped inside a tilted neon yellow marker badge.',
        'css': """
            @font-face {
              font-family: 'MontserratBlack';
              src: url('assets/fonts/Montserrat.ttf') format('truetype');
              font-weight: 900;
            }
            #captions {
              position: absolute;
              top: 930px;
              left: 40px;
              width: 1000px;
              height: 160px;
              display: flex;
              align-items: center;
              justify-content: center;
              flex-wrap: wrap;
              gap: 14px 22px;
              text-align: center;
              z-index: 30;
            }
            .caption-word {
              font-family: 'MontserratBlack', Impact, sans-serif;
              font-size: 74px;
              font-weight: 900;
              text-transform: uppercase;
              color: #ffffff;
              letter-spacing: -0.5px;
              line-height: 1.1;
              padding: 4px 12px;
              display: inline-block;
              filter: drop-shadow(0 6px 12px rgba(0,0,0,0.95));
              -webkit-text-stroke: 2.5px #000000;
              transition: transform 0.08s ease;
            }
            .caption-word.word-active {
              background: #ffe600 !important;
              color: #000000 !important;
              -webkit-text-stroke: 0px transparent !important;
              border-radius: 12px;
              transform: rotate(-2deg) scale(1.12);
              box-shadow: 0 12px 28px rgba(0,0,0,0.6);
              filter: none;
            }
        """,
        'wrap_box': ''
    },
    {
        'id': 'opt_d_3d_cartoon_pop',
        'title': 'Style D: 3D Cartoon Bevel (MrBeast / Family Guy Pop)',
        'description': 'Layered 3D extruded lettering with flame orange active word pop, matching Peter and Stewie.',
        'css': """
            @font-face {
              font-family: 'LuckiestGuy';
              src: url('assets/fonts/LuckiestGuy.ttf') format('truetype');
              font-weight: 400;
            }
            #captions {
              position: absolute;
              top: 925px;
              left: 40px;
              width: 1000px;
              height: 160px;
              display: flex;
              align-items: center;
              justify-content: center;
              flex-wrap: wrap;
              gap: 14px 22px;
              text-align: center;
              z-index: 30;
            }
            .caption-word {
              font-family: 'LuckiestGuy', Impact, cursive;
              font-size: 76px;
              text-transform: uppercase;
              color: #ffffff;
              letter-spacing: 1.5px;
              line-height: 1.1;
              display: inline-block;
              -webkit-text-stroke: 3px #000000;
              text-shadow: 0 2px 0 #000, 0 4px 0 #000, 0 6px 0 #000, 0 8px 0 #000, 0 12px 24px rgba(0,0,0,0.85);
              transition: transform 0.08s ease;
            }
            .caption-word.word-active {
              color: #ff5500 !important;
              transform: scale(1.15) rotate(2deg);
              text-shadow: 0 2px 0 #000, 0 4px 0 #000, 0 6px 0 #000, 0 8px 0 #000, 0 0 25px rgba(255,85,0,0.7), 0 14px 28px rgba(0,0,0,0.9);
            }
        """,
        'wrap_box': ''
    },
    {
        'id': 'opt_e_esports_tall_condensed',
        'title': 'Style E: Esports Condensed Tall (Clean & High-Contrast)',
        'description': 'Ultra-tall Bebas typography with electric cyan-to-purple gradient punch, high gamer aesthetic.',
        'css': """
            @font-face {
              font-family: 'BebasNeue';
              src: url('assets/fonts/BebasNeue.ttf') format('truetype');
              font-weight: 400;
            }
            #captions {
              position: absolute;
              top: 920px;
              left: 40px;
              width: 1000px;
              height: 160px;
              display: flex;
              align-items: center;
              justify-content: center;
              flex-wrap: wrap;
              gap: 12px 24px;
              text-align: center;
              z-index: 30;
            }
            .caption-word {
              font-family: 'BebasNeue', Impact, sans-serif;
              font-size: 92px;
              text-transform: uppercase;
              color: #ffffff;
              letter-spacing: 2px;
              line-height: 1.0;
              display: inline-block;
              -webkit-text-stroke: 3.5px #000000;
              text-shadow: 0 8px 20px rgba(0,0,0,0.9);
              transition: transform 0.08s ease;
            }
            .caption-word.word-active {
              color: #00ffff !important;
              transform: scale(1.12);
              text-shadow: 0 0 30px rgba(0,255,255,0.8), 0 8px 20px rgba(0,0,0,0.9);
            }
        """,
        'wrap_box': ''
    }
]

with open('video-engine/four_ways_ram_minecraft.html', 'r', encoding='utf-8') as f:
    base_html = f.read()

# Generate temp files
for opt in NEW_OPTIONS:
    mod_html = re.sub(r'/\* CAPTIONS \*/(.*?)/\* CHARACTERS \*/', '/* CAPTIONS */\n' + opt['css'] + '\n    /* CHARACTERS */', base_html, flags=re.DOTALL)
    if opt['wrap_box']:
        target_pattern = r'captionsElem\.innerHTML = .*?;'
        replacement = f'captionsElem.innerHTML = `<div class="{opt["wrap_box"]}">` + activeChunk.words.map((w, idx) => `<span class="caption-word" id="w_${{idx}}">${{w.text}}</span>`).join("") + `</div>`;'
        mod_html = re.sub(target_pattern, replacement, mod_html, flags=re.DOTALL)
    else:
        target_pattern = r'captionsElem\.innerHTML = .*?;'
        replacement = 'captionsElem.innerHTML = activeChunk.words.map((w, idx) => `<span class="caption-word" id="w_${idx}">${w.text}</span>`).join("");'
        mod_html = re.sub(target_pattern, replacement, mod_html, flags=re.DOTALL)

    p = Path(f'video-engine/temp_{opt["id"]}.html')
    p.write_text(mod_html, encoding='utf-8')

async def capture_all():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for opt in NEW_OPTIONS:
            page = await browser.new_page(viewport={"width": 1080, "height": 1920})
            file_url = Path(f'video-engine/temp_{opt["id"]}.html').resolve().as_uri()
            await page.goto(file_url)
            await page.wait_for_timeout(300)
            
            # Frame 1: Peter "STOP SCROLLING!" (t=0.55s)
            await page.evaluate("window.renderAt(0.55)")
            await page.wait_for_timeout(150)
            snap1 = f"output/snapshots/{opt['id']}_hook.jpg"
            await page.screenshot(path=snap1, quality=92, type="jpeg")
            print(f"Captured: {snap1}")
            
            # Frame 2: Peter "Is your PC..." (t=1.8s)
            await page.evaluate("window.renderAt(1.8)")
            await page.wait_for_timeout(150)
            snap2 = f"output/snapshots/{opt['id']}_pc.jpg"
            await page.screenshot(path=snap2, quality=92, type="jpeg")
            print(f"Captured: {snap2}")
            
            await page.close()
        await browser.close()

asyncio.run(capture_all())

# Build composite board
crops = []
card_h = 420
for opt in NEW_OPTIONS:
    im = Image.open(f"output/snapshots/{opt['id']}_hook.jpg")
    crop = im.crop((0, 800, 1080, 800 + card_h))
    crops.append((opt, crop))

spacing = 25
header_h = 55
board_h = (card_h + header_h + spacing) * len(crops) + 40
board = Image.new('RGB', (1080, board_h), (16, 18, 24))
draw = ImageDraw.Draw(board)

try:
    font_title = ImageFont.truetype('arialbd.ttf', 30)
    font_desc = ImageFont.truetype('arial.ttf', 20)
except:
    font_title = ImageFont.load_default()
    font_desc = font_title

y_pos = 20
for opt, crop_img in crops:
    draw.text((40, y_pos), opt['title'], font=font_title, fill=(255, 255, 255))
    draw.text((40, y_pos + 32), opt['description'], font=font_desc, fill=(160, 175, 200))
    y_pos += header_h
    board.paste(crop_img, (0, y_pos))
    y_pos += card_h + spacing

board_out = "output/snapshots/new_caption_options_board.jpg"
board.save(board_out, quality=95)
print(f"SAVED COMPOSITE COMPARISON BOARD: {board_out}")
