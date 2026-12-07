# Social post: source files

`poster.html` is the 1080 x 1350 social media post (rendered at 2x, then downscaled).

To finish it with the logo:
1. Put the ESCP Foundation logo here as `logo.png` (transparent background is best). Recolour it to match the poster if wanted: cream `#f4ecdc`, amber `#e08a3c`, gold `#e7c79a` on the dark background.
2. Render: `node render_poster.js "$PWD/poster.html" poster_2x.png`, then downscale to 1080 x 1350 (for example with Pillow, LANCZOS).
3. Check that the QR code still scans (it must open https://jpilof-cmd.github.io/st-matthew-reindeer-journey/).

Files: `bg_a.jpg` (in-game scene), `qr.png` (tested QR code), `fonts/` (Jost and Barlow Semi Condensed, SIL Open Font License, from github.com/google/fonts).
