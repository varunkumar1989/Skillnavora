# SkillNavora 3D logo and intro

Source for the 3D logo (header lockup, favicon, app icon) and the 3D intro video.
Built with three.js from the real logo shapes (the badge path and the "S" from assets/logo-s.svg).

Re-render:
1. In this folder: `npm init -y && npm install three@0.169.0`
2. Serve it: `python3 -m http.server 8820`
3. Stills for the site: `node siteshots.js` (header lockups light and dark, badge) -> out/
   Large renders: `node shoot.js stills` -> out/
4. Intro frames: `node shoot.js frames 1920 1080 frames`, sound: `python3 make_sound3d.py`,
   then `ffmpeg -framerate 30 -i frames/f_%04d.png -i intro3d_sound.wav -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest intro.mp4`

URL options for logo3d.html: mode=intro|mark|lockup, theme=dark, bg=1, shadow=0, angle=<radians>,
mk=<mark height as share of frame>, fz=<font size>, gap=<share of frame>.
The site files (assets/skillnavora-lockup*.png, logo-badge.png, favicon-64.png, apple-touch-icon.png,
data-science/assets/logo.svg) are cropped and resized from these renders.
