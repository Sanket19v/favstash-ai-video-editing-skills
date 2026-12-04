import json
from pathlib import Path

with open("audio/new_script_optimized_timing.json", "r", encoding="utf-8") as f:
    timing_data = json.load(f)

turns = timing_data["turns"]
total_seconds = int(timing_data["total_duration"]) + 1 # 83 seconds (0 to 82)

# 1. Build new_script.json matching exact user schema:
# scene id, start/end time, speaker, line, on-screen text, visual description, sound effect.
new_script_scenes = []

visual_descriptions = [
    "Red alert glitching gaming PC icon with 100% GPU strain warning and 12GB RAM lock graphic",
    "Peter panicking meme face popping in with emergency sirens and flashing FBI badge graphic",
    "Giant cartoon potato graphic shaking with a red X stamped over expensive $200 RAM sticks",
    "Cracked game controller smoking with rage-quit icon and 3-hour clock spinning backward",
    "Spooky purple phantom graveyard full of dead process tombstones labeled 'Standby Memory'",
    "Task Manager window shaking violently with a red X stamp slamming onto 'End Task' button",
    "Chrome browser search bar typing 'Microsoft RAMMap' with pulsing search glow and blue arrow",
    "Bitcoin miner malware warning cartoon with a skull and crossbones crossed out by a green check",
    "Official Microsoft Sysinternals verified badge with gold shield and genuine engineer signature",
    "Zip archive folder popping open with 3D bounce effect revealing RAMMap.exe installation file",
    "Glowing Windows UAC Shield prompt pulsing with golden lightning bolt on 'Run as Administrator'",
    "RAMMap main dashboard expanding with vibrant neon memory breakdown bars showing 92% usage",
    "Giant purple Standby List chunk highlighted with pulsing red callout bracket and arrow",
    "Top menu bar sliding down with 'Empty' dropdown expanding into view with pop animation",
    "Glowing blue cursor clicking 'Empty Standby List' with dynamic neon ripple wave",
    "Massive digital counter showing 8.2 GB dropped into green 'FREE MEMORY' pool in 0.5s",
    "Highlighted 'Empty Working Sets' button with fresh mint green squeegee wiping away bloat",
    "Memory bar plunging from 92% deep red to 19% cool ice blue, lock-on 144 FPS gamer badge",
    "Cartoon piggy bank stuffed with $200 cash, followed by vibrating gold follow & subscribe bell"
]

for t in turns:
    idx = t["id"]
    new_script_scenes.append({
        "scene_id": idx + 1,
        "start_time": f"{t['start']:.2f}s",
        "end_time": f"{t['end']:.2f}s",
        "speaker": t["speaker"].capitalize() + " Griffin",
        "line": t["line"],
        "on_screen_text": t["on_screen_text"],
        "visual_description": visual_descriptions[idx],
        "sound_effect": t["sfx"] + ".mp3"
    })

Path("new_script.json").write_text(json.dumps(new_script_scenes, indent=2), encoding="utf-8")
print("Saved new_script.json")

# 2. Build 1-second visual timeline for timeline_table.md
# Exactly one visual per second for 83 seconds (0 to 82)
timeline_rows = []

# Detailed visual catalog for all 83 seconds
visual_catalog = [
    # 0-4s: Turn 0 (Stewie: Stop blaming your graphics card...)
    (0, "Stewie", "Stop blaming your graphics card for game stutters!", "Glitching GPU icon with FPS drop spike", "Glitch shake + zoom-in"),
    (1, "Stewie", "Stop blaming your graphics card for game stutters!", "16GB RAM stick locked behind steel chains", "Steel chains slide & lock"),
    (2, "Stewie", "Windows has been secretly holding twelve gigabytes of your RAM hostage.", "Windows 11 logo with dark bandit mask", "Pop-up badge with pulse"),
    (3, "Stewie", "Windows has been secretly holding twelve gigabytes of your RAM hostage.", "Digital gauge pinned at 12GB Hostage RAM", "Gauge needle slamming into red"),
    
    # 4-7s: Turn 1 (Peter: Hostage?! Should I call the FBI...)
    (4, "Peter", "Hostage?! Should I call the FBI...", "Flashing red and blue FBI siren badges", "Rapid strobe shake"),
    (5, "Peter", "Should I call the FBI or sell a kidney...", "Cartoon medical kidney with a price tag", "Bounce pop with question mark"),
    (6, "Peter", "...for sixty-four gigs of DDR5?!", "Gold DDR5 RAM stick with glowing aura", "Golden glow zoom-out"),
    (7, "Peter", "...for sixty-four gigs of DDR5?!", "Panic meter exploding past 100%", "Needle break + spark burst"),
    
    # 8-12s: Turn 2 (Stewie: Calm down, you giant potato...)
    (8, "Stewie", "Calm down, you giant potato.", "Derpy potato wearing Peter Griffin glasses", "Squash and stretch bounce"),
    (9, "Stewie", "You don't need new hardware.", "Screwdriver and hardware upgrade crossed out", "Red neon X-mark wipe"),
    (10, "Stewie", "Windows just refuses to let go of closed programs.", "Closed app windows glued to desktop surface", "Sticky pull animation"),
    (11, "Stewie", "Windows just refuses to let go of closed programs.", "Phantom ghost apps clinging to memory bars", "Parallax ghost drift"),
    
    # 12-16s: Turn 3 (Peter: Closed programs? Like that game I rage-quit...)
    (12, "Peter", "Closed programs? You mean like that game...", "Split screen of Steam & Epic Games library", "Horizontal slide wipe"),
    (13, "Peter", "...that game I rage-quit three hours ago?", "Cracked monitor screen with 'DEFEAT' banner", "Screen crack impact shake"),
    (14, "Peter", "...rage-quit three hours ago?", "Clock spinning backward three hours in fast-forward", "Clockwise dial rotation"),
    (15, "Peter", "...rage-quit three hours ago?", "Game process lingering secretly in memory", "Creepy ghost fade-in"),
    
    # 16-21s: Turn 4 (Stewie: Precisely. Windows dumps dead apps...)
    (16, "Stewie", "Precisely. Windows dumps dead apps...", "Tombstone labeled 'Dead Process' with zombie arm", "Pop up from ground"),
    (17, "Stewie", "...into a phantom memory pool called the Standby List...", "Purple glowing pool labeled 'STANDBY CACHE'", "Liquid ripple expansion"),
    (18, "Stewie", "...called the Standby List and locks it away.", "High-tech safe door slamming shut", "Safe door heavy thud"),
    (19, "Stewie", "...and locks it away.", "Padlock clicking shut over free RAM bar", "Lock click animation"),
    (20, "Stewie", "...and locks it away.", "Memory pie chart showing 75% trapped cache", "Pie slice highlight pop"),
    
    # 21-24s: Turn 5 (Peter: Can't I just smash End Task...)
    (21, "Peter", "Can't I just smash End Task in Task Manager?", "Task Manager Processes window appearing", "Window zoom-in"),
    (22, "Peter", "Can't I just smash End Task in Task Manager?", "Massive comic hammer smashing 'End Task' button", "Hammer slam shake"),
    (23, "Peter", "Can't I just smash End Task in Task Manager?", "Zero effect - memory bar stays completely red", "Dull grey buzz with vibration"),
    
    # 24-29s: Turn 6 (Stewie: Task Manager is completely blind to it...)
    (24, "Stewie", "Task Manager is completely blind to it.", "Task Manager wearing blackout sunglasses", "Sunglasses drop meme pop"),
    (25, "Stewie", "Go to your browser...", "Clean Edge/Chrome browser window opening", "Smooth upward slide"),
    (26, "Stewie", "...and look up Microsoft RAMMap.", "Search bar typing: 'Microsoft RAMMap'", "Keyboard typing stroke effect"),
    (27, "Stewie", "...look up Microsoft RAMMap.", "Google search results with #1 official result", "Green highlight border expand"),
    (28, "Stewie", "...look up Microsoft RAMMap.", "Official Microsoft Learn logo appearing", "Soft pastel fade-in"),
    
    # 29-33s: Turn 7 (Peter: Hold on... is this some sketchy third-party junk...)
    (29, "Peter", "Hold on... is this some sketchy third-party junk...", "Sketchy pirate website with spinning banners", "Glitch flicker"),
    (30, "Peter", "...that's gonna mine crypto on my PC?", "Pickaxe mining Bitcoin block with toxic smoke", "Pixelated bounce"),
    (31, "Peter", "...mine crypto on my PC?", "CPU temperature thermometer catching fire", "Flames rising animation"),
    (32, "Peter", "...mine crypto on my PC?", "Peter squinting suspiciously with magnifying glass", "Zoom-in punch"),
    
    # 33-38s: Turn 8 (Stewie: It's from Microsoft Sysinternals...)
    (33, "Stewie", "It's from Microsoft Sysinternals...", "Sysinternals holographic cube logo", "3D rotation pop"),
    (34, "Stewie", "...you paranoid baboon.", "Cartoon baboon scratching head in confusion", "Silly wobble animation"),
    (35, "Stewie", "Built by Microsoft engineers.", "Microsoft official verified blue badge", "Badge drop with ripple"),
    (36, "Stewie", "Built by Microsoft engineers.", "Clean code bracket terminal with 0 threats", "Clean scan beam pass"),
    (37, "Stewie", "Completely safe.", "Giant green shield with gold certified seal", "Certified pulse"),
    
    # 38-41s: Turn 9 (Peter: Alright, downloaded the zip...)
    (38, "Peter", "Alright, downloaded the zip!", "RAMMap.zip file landing on clean desktop", "Gravity drop bounce"),
    (39, "Peter", "Do I just click it?", "Cursor hovering over zip file with yellow click ring", "Hover scale-up"),
    (40, "Peter", "Do I just click it?", "Windows extraction progress bar filling 100%", "Fast progress fill"),
    
    # 41-46s: Turn 10 (Stewie: Extract it and run RAMMap as administrator...)
    (41, "Stewie", "Extract it and run RAMMap as administrator...", "Extracted folder with RAMMap.exe icon glowing", "Folder unfold animation"),
    (42, "Stewie", "...run RAMMap as administrator...", "Right click context menu showing 'Run as Administrator'", "Menu expand slide"),
    (43, "Stewie", "...so it gets kernel-level permissions...", "Windows UAC golden shield click animation", "Shield flash impact"),
    (44, "Stewie", "...kernel-level permissions to flush memory.", "Kernel core memory bridge connecting", "Electric arc pulse"),
    (45, "Stewie", "...to flush memory.", "Direct memory bus access icon", "Circuit board trace glow"),
    
    # 46-51s: Turn 11 (Peter: Whoa, look at all these colorful bars...)
    (46, "Peter", "Whoa, look at all these colorful bars!", "RAMMap app window opening with full UI", "Modern window pop-in"),
    (47, "Peter", "Whoa, look at all these colorful bars!", "Multi-colored memory map: Green, Blue, Purple, Orange", "Color spectrum stagger reveal"),
    (48, "Peter", "Why is half of my memory bar completely purple?", "Purple bar labeled 'Standby' flashing at 88%", "Purple neon flash"),
    (49, "Peter", "Why is half of my memory bar completely purple?", "Magnifying glass zooming onto the giant purple section", "Smooth zoom crop"),
    (50, "Peter", "Why is half of my memory bar completely purple?", "Stat label: '14,200 MB Standby Cache'", "Text shake with exclamation"),
    
    # 51-56s: Turn 12 (Stewie: That giant purple chunk is trapped zombie cache...)
    (51, "Stewie", "That giant purple chunk is trapped zombie cache.", "Zombie byte mascot waving from inside RAM stick", "Cute zombie peek bounce"),
    (52, "Stewie", "That giant purple chunk is trapped zombie cache.", "Expired memory tags peeling off", "Peeling paper animation"),
    (53, "Stewie", "Click the Empty menu at the top.", "Top menu bar highlighting 'Empty' in electric blue", "Highlighter pill slide"),
    (54, "Stewie", "Click the Empty menu at the top.", "Finger click indicator pressing 'Empty'", "Tap ripple pulse"),
    (55, "Stewie", "Click the Empty menu at the top.", "Dropdown menu unfolding smoothly with 5 options", "Dropdown cascade slide"),
    
    # 56-59s: Turn 13 (Peter: Okay, I see five different options...)
    (56, "Peter", "Okay, I see five different options.", "Numbered badges 1, 2, 3, 4, 5 popping on menu rows", "Numbered badge pop"),
    (57, "Peter", "Which one nukes it?", "Tiny nuclear explosion icon over memory bloat", "Comic mushroom cloud pop"),
    (58, "Peter", "Which one nukes it?", "Peter scratching his chin with question marks", "Wobble question marks"),
    
    # 59-64s: Turn 14 (Stewie: Select Empty Standby List first...)
    (59, "Stewie", "Select Empty Standby List first.", "Menu row 'Empty Standby List' highlighted in bright cyan", "Row highlight glow"),
    (60, "Stewie", "Select Empty Standby List first.", "Click spark landing on Empty Standby List", "Laser click spark"),
    (61, "Stewie", "Now watch your available memory gauge.", "Circular RAM gauge zooming into center", "Gauge zoom-in"),
    (62, "Stewie", "Now watch your available memory gauge.", "Purple bar disintegrating into sparkling dust", "Particle wipe dissolve"),
    (63, "Stewie", "Now watch your available memory gauge.", "Memory gauge needle swinging from 90% down to 35%", "Needle rapid sweep"),
    
    # 64-68s: Turn 15 (Peter: Holy crap! It just dumped eight point two gigs...)
    (64, "Peter", "Holy crap! It just dumped eight point two gigs...", "Peter's jaw dropping in comic disbelief", "Jaw drop stretch"),
    (65, "Peter", "...dumped eight point two gigs of junk in half a second!", "Giant '8.2 GB FREED' green text banner", "Slam-down stamp impact"),
    (66, "Peter", "...in half a second!", "Stopwatch showing 0.5s with speed lines", "Speed line zoom"),
    (67, "Peter", "...in half a second!", "Trash can flushing away memory garbage", "Clean flush swirl"),
    
    # 68-73s: Turn 16 (Stewie: Now click Empty Working Sets...)
    (68, "Stewie", "Now click Empty Working Sets...", "Menu reopening with cursor on 'Empty Working Sets'", "Menu slide in"),
    (69, "Stewie", "Now click Empty Working Sets...", "Selection click on 'Empty Working Sets'", "Green click flash"),
    (70, "Stewie", "...to squeeze the bloat out of idle background processes.", "Squeegee sponge cleaning dirty process icons", "Squeegee wipe animation"),
    (71, "Stewie", "...squeeze the bloat out of idle background processes.", "Chrome, Discord, and Spotify memory shrinking 60%", "Shrink scale-down"),
    (72, "Stewie", "...idle background processes.", "All background processes relaxed and green", "Green halo pulse"),
    
    # 73-78s: Turn 17 (Peter: My RAM usage just dropped from ninety-two percent...)
    (73, "Peter", "My RAM usage just dropped from ninety-two percent...", "Red 92% badge cracking and breaking apart", "Badge fracture shatter"),
    (74, "Peter", "...down to nineteen percent!", "Ice cold blue 19% badge locking in place", "Lock-in snap pop"),
    (75, "Peter", "Games are locked at smooth frames!", "Game HUD showing locked 144 FPS in bright neon green", "144 FPS glow pulse"),
    (76, "Peter", "Games are locked at smooth frames!", "Ultra-smooth buttery FPS curve graphic", "Smooth wave glide"),
    (77, "Peter", "Games are locked at smooth frames!", "Peter dancing happily in front of glowing monitor", "Dance wiggle loop"),
    
    # 78-83s: Turn 18 (Stewie: And you didn't waste two hundred dollars...)
    (78, "Stewie", "And you didn't waste two hundred dollars on new RAM.", "$200 dollar bills flying safely back into wallet", "Money fly-in animation"),
    (79, "Stewie", "And you didn't waste two hundred dollars on new RAM.", "Thumbs up next to perfectly tuned PC tower", "Thumbs up bounce"),
    (80, "Stewie", "Hit that follow button...", "Vibrant animated Follow & Subscribe bell button", "Bell ring tilt shake"),
    (81, "Stewie", "...before Windows bloats your memory again.", "Windows logo smiling cheekily with sneaky wink", "Wink sparkle pop"),
    (82, "Stewie", "...before Windows bloats your memory again.", "Final branded creator card with watermark and follow arrow", "End screen pulse glow")
]

# Write timeline_table.md
md_lines = [
    "# Master Production Timeline Table (1 Visual per Second)",
    "",
    "| Second | Speaker | Line Spoken | 1-Second Visual Graphic | Animation Effect |",
    "|:---:|:---:|:---|:---|:---|"
]

for sec, spk, line, visual, anim in visual_catalog:
    md_lines.append(f"| **{sec:02d}s** | {spk} | {line} | {visual} | {anim} |")

md_lines.append("")
md_lines.append("### Summary Stats")
md_lines.append(f"- **Total Duration:** {len(visual_catalog)} seconds (0s - {len(visual_catalog)-1}s)")
md_lines.append(f"- **Total Visual Changes:** {len(visual_catalog)} distinct visuals (Exactly 1 visual per second, zero gaps)")
md_lines.append("- **Dialogue Turns:** 19 turns (Stewie: 10, Peter: 9)")
md_lines.append("- **Character Rule:** Only ONE character on screen at a time, strictly while speaking.")

Path("timeline_table.md").write_text("\n".join(md_lines), encoding="utf-8")
print("Saved timeline_table.md")
