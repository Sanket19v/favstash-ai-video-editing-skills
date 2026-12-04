import asyncio
import os
from pathlib import Path
from playwright.async_api import async_playwright

# Variant 1: Crisp White Card with Dark Words & Blue Active Pill
style_v1_white_card = """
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
    .caption-card-box {
      background: #ffffff;
      border-radius: 28px;
      padding: 12px 36px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex-wrap: wrap;
      gap: 12px 18px;
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6), 0 0 0 2px rgba(255, 255, 255, 0.2);
      max-width: 960px;
    }
    .caption-word {
      font-size: 64px;
      font-weight: 900;
      color: #0d0d0d;
      letter-spacing: -1px;
      line-height: 1.1;
      padding: 6px 14px;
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
"""

# Variant 2: Pure Bold White Text with Thick Outline & Neon Blue Highlight (TikTok viral)
style_v2_bold_white = """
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
      gap: 12px 20px;
      text-align: center;
      z-index: 30;
    }
    .caption-word {
      font-size: 72px;
      font-weight: 900;
      color: #ffffff;
      letter-spacing: -1px;
      line-height: 1.1;
      padding: 4px 10px;
      display: inline-block;
      -webkit-text-stroke: 4px #000000;
      text-shadow: 0 6px 20px rgba(0, 0, 0, 1), 0 0 8px rgba(0, 0, 0, 1);
      transition: transform 0.08s ease;
    }
    .caption-word.word-active {
      color: #38bdf8 !important;
      -webkit-text-stroke: 4px #000000 !important;
      text-shadow: 0 0 25px rgba(56, 189, 248, 0.9), 0 6px 20px rgba(0, 0, 0, 1) !important;
      transform: scale(1.14);
    }
"""

with open("video-engine/four_ways_ram_minecraft.html", "r", encoding="utf-8") as f:
    base_html = f.read()

# Build V1 HTML (White Card)
html_v1 = base_html.replace(
    'captionsElem.innerHTML = activeChunk.words.map((w, idx) => \n          `<span class="caption-word" id="w_${idx}">${w.text}</span>`\n        ).join("");',
    'captionsElem.innerHTML = `<div class="caption-card-box">` + activeChunk.words.map((w, idx) => `<span class="caption-word" id="w_${idx}">${w.text}</span>`).join("") + `</div>`;'
)
# Inject V1 styles
html_v1 = html_v1.replace('.caption-word {', style_v1_white_card + '\n .caption-word_orig {')

with open("video-engine/test_v1_white_card.html", "w", encoding="utf-8") as f:
    f.write(html_v1)

# Build V2 HTML (Bold White Text with black outline)
html_v2 = base_html.replace('.caption-word {', style_v2_bold_white + '\n .caption-word_orig {')
with open("video-engine/test_v2_bold_white.html", "w", encoding="utf-8") as f:
    f.write(html_v2)

print("Generated test_v1_white_card.html and test_v2_bold_white.html")
