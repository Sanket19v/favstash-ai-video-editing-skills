import asyncio
import os
import re
from pathlib import Path
from playwright.async_api import async_playwright

variants = [
    {
        'id': 'style1_white_card_orange',
        'title': 'Option 1: Classic Videolab White Card (Orange Active Word)',
        'css': """
            @font-face {
              font-family: 'RockwellExtraBold';
              src: url('assets/Rockwell_Extra_Bold.ttf') format('truetype');
              font-weight: 900;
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
              z-index: 30;
            }
            .caption-card-box {
              background: #ffffff;
              border-radius: 32px;
              padding: 14px 44px;
              display: inline-flex;
              align-items: center;
              justify-content: center;
              flex-wrap: wrap;
              gap: 12px 20px;
              box-shadow: 0 18px 50px rgba(0, 0, 0, 0.6), 0 0 0 2px rgba(255, 255, 255, 0.4);
              max-width: 960px;
            }
            .caption-word {
              font-family: 'RockwellExtraBold', Impact, sans-serif;
              font-size: 68px;
              font-weight: 900;
              text-transform: uppercase;
              color: #111111;
              letter-spacing: 0.5px;
              line-height: 1.1;
              display: inline-block;
              transition: transform 0.08s ease;
            }
            .caption-word.word-active {
              color: #ff7700 !important;
              transform: scale(1.08);
            }
        """,
        'wrap_box': True
    },
    {
        'id': 'style2_white_card_blue_pill',
        'title': 'Option 2: Clean White Card (Vibrant Blue Active Pill)',
        'css': """
            @font-face {
              font-family: 'RockwellExtraBold';
              src: url('assets/Rockwell_Extra_Bold.ttf') format('truetype');
              font-weight: 900;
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
              z-index: 30;
            }
            .caption-card-box {
              background: #ffffff;
              border-radius: 32px;
              padding: 14px 44px;
              display: inline-flex;
              align-items: center;
              justify-content: center;
              flex-wrap: wrap;
              gap: 12px 20px;
              box-shadow: 0 18px 50px rgba(0, 0, 0, 0.6), 0 0 0 2px rgba(255, 255, 255, 0.4);
              max-width: 960px;
            }
            .caption-word {
              font-family: 'RockwellExtraBold', Impact, sans-serif;
              font-size: 68px;
              font-weight: 900;
              text-transform: uppercase;
              color: #111111;
              letter-spacing: 0.5px;
              line-height: 1.1;
              padding: 4px 14px;
              border-radius: 18px;
              display: inline-block;
              transition: transform 0.08s ease;
            }
            .caption-word.word-active {
              background: #1a6cf0 !important;
              color: #ffffff !important;
              transform: scale(1.08);
              box-shadow: 0 8px 24px rgba(26, 108, 240, 0.45);
            }
        """,
        'wrap_box': True
    },
    {
        'id': 'style3_bold_white_text_yellow',
        'title': 'Option 3: Pure White Bold Text with Black Outline (Yellow Active Word)',
        'css': """
            @font-face {
              font-family: 'RockwellExtraBold';
              src: url('assets/Rockwell_Extra_Bold.ttf') format('truetype');
              font-weight: 900;
            }
            #captions {
              position: absolute;
              top: 935px;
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
              font-family: 'RockwellExtraBold', Impact, sans-serif;
              font-size: 78px;
              font-weight: 900;
              text-transform: uppercase;
              color: #ffffff;
              -webkit-text-stroke: 4.5px #000000;
              text-shadow: 0 6px 18px rgba(0, 0, 0, 0.95), 0 2px 4px rgba(0, 0, 0, 0.9);
              letter-spacing: 1.5px;
              line-height: 1.1;
              display: inline-block;
              transition: transform 0.08s ease;
            }
            .caption-word.word-active {
              color: #ffe600 !important;
              -webkit-text-stroke: 4.5px #000000;
              transform: scale(1.12);
              text-shadow: 0 0 25px rgba(255, 230, 0, 0.7), 0 6px 18px rgba(0, 0, 0, 0.95);
            }
        """,
        'wrap_box': False
    }
]

with open('video-engine/four_ways_ram_minecraft.html', 'r', encoding='utf-8') as f:
    base_html = f.read()

# Generate temp files
for v in variants:
    mod_html = re.sub(r'/\* CAPTIONS \*/(.*?)/\* CHARACTERS \*/', '/* CAPTIONS */\n' + v['css'] + '\n    /* CHARACTERS */', base_html, flags=re.DOTALL)
    if v['wrap_box']:
        target_pattern = r'captionsElem\.innerHTML = activeChunk\.words\.map\(.*?\)\.join\(""\);'
        replacement = 'captionsElem.innerHTML = `<div class="caption-card-box">` + activeChunk.words.map((w, idx) => `<span class="caption-word" id="w_${idx}">${w.text}</span>`).join("") + `</div>`;'
        mod_html = re.sub(target_pattern, replacement, mod_html, flags=re.DOTALL)
    p = Path(f'video-engine/temp_{v["id"]}.html')
    p.write_text(mod_html, encoding='utf-8')

async def capture_snapshots():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for v in variants:
            page = await browser.new_page(viewport={"width": 1080, "height": 1920})
            file_url = Path(f'video-engine/temp_{v["id"]}.html').resolve().as_uri()
            await page.goto(file_url, wait_until="networkidle")
            # seek to t=0.55s where 'SCROLLING!' is active
            await page.evaluate("window.renderAt(0.55)")
            await page.wait_for_timeout(200)
            out_path = f"output/snapshots/{v['id']}_01.jpg"
            await page.screenshot(path=out_path, quality=90, type="jpeg")
            print(f"Captured: {out_path}")
            
            # seek to t=1.8s where 'PC' is active
            await page.evaluate("window.renderAt(1.8)")
            await page.wait_for_timeout(200)
            out_path2 = f"output/snapshots/{v['id']}_02.jpg"
            await page.screenshot(path=out_path2, quality=90, type="jpeg")
            print(f"Captured: {out_path2}")
            
            await page.close()
        await browser.close()

asyncio.run(capture_snapshots())
print("ALL SNAPSHOTS GENERATED SUCCESSFULLY!")
