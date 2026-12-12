# Liv Haibara

One-page website for Liv Haibara: logo, intro, video teasers, photo gallery and a custom audio player.

Everything lives in `index.html` (no build step). Host it anywhere static, e.g. GitHub Pages.

## Adding content

All content is configured at the top of the `<script>` block in `index.html`:

- **Songs:** MP3s live in `audio/`, listed in `tracks` (title, duration, cover image).
- **Photos:** images live in `img/`, listed in `PHOTOS` (gallery) and used for hero, video posters and covers.
- **Videos:** YouTube IDs in `VIDEOS`.
