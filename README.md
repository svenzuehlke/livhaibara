# Liv Haibara

One-page website for Liv Haibara: logo, intro, video teasers, photo gallery and a custom audio player.

Everything lives in `index.html` (no build step). Host it anywhere static, e.g. GitHub Pages.

## Adding content

All content is configured at the top of the `<script>` block in `index.html`:

- **Songs:** put MP3s in `audio/` and set `src` in `tracks` (e.g. `"audio/beyond.mp3"`). Empty `src` plays a demo sound.
- **Photos:** put images in `img/` and set `src` in `PHOTOS`.
- **Videos:** YouTube IDs in `VIDEOS`.
