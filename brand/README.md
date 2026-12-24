# pord brand assets

Drag any file straight into Figma, Canva, Keynote, Slides, Notion, X, LinkedIn or a website. Everything is also in `pord-brand-assets.zip`.

## Which file to use

| You need | Use |
|---|---|
| Logo on a light background | `logo/pord-wordmark-ink.svg` (or `png/pord-wordmark-ink-w2000.png`) |
| Logo on a dark background | `logo/pord-wordmark-bone.svg` |
| Logo on orange | `logo/pord-wordmark-on-hazard.svg` |
| One-colour logo (print, stamps, embossing) | `logo/pord-wordmark-black.svg` / `pord-wordmark-white.svg` |
| Square icon / avatar | `png/pord-icon-dark-1024.png` (also `-light`, `-hazard`) |
| App icon (rounded) | `png/pord-app-icon-1024.png` |
| Mark with no background | `logo/pord-mark-ink.svg` / `pord-mark-bone.svg` / `pord-mark-on-hazard.svg` |
| Website favicon | `favicon/` (`favicon.ico`, `favicon.svg`, `apple-touch-icon.png`, 16–192 px PNGs) |
| Link preview (Open Graph) | `social/og-image-1200x630.png` |
| X / Twitter header | `social/x-header-1500x500.png` |
| LinkedIn banner | `social/linkedin-banner-1584x396.png` |
| Profile picture | `social/profile-picture-800.png` |
| Instagram / LinkedIn post | `social/square-post-1080.png` |
| One-page overview | `social/brand-sheet-1920x1080.png` |
| Colours for code or design tools | `colors/pord-colors.css`, `pord-colors.json`, `pord-palette.png` |
| Fonts | `fonts/` (Geist, Geist Mono, SIL Open Font License) |

SVGs use outlined paths, so they open correctly without the font installed. PNG logos have transparent backgrounds.

## Rules

- **Colours:** Ink `#0A0A0A`, Bone `#F5F1EA`, Hazard `#FF5A1F`. Hazard is the only accent. Use it for one thing per frame: the dot, the key number, or the verdict.
- **Name:** always lowercase **pord**, in the logo and in running text.
- **The dot** is part of the logo. Keep it, don't move it, and don't recolour it except as in the variants provided.
- **Clear space:** leave at least the height of the "o" around the logo.
- **Minimum size:** wordmark 64 px wide on screen. Below that, use the icon.
- **Don't** stretch, rotate, outline, add shadows, or put the logo on busy photos.
- **Type:** Geist for headlines and text (headlines at 500 weight, tight tracking, about −0.04em). Geist Mono for commands, labels and numbers. For desktop apps, install Geist from vercel.com/font. The files here are web fonts (woff2).

## Rebuild

```bash
pip install fonttools brotli pillow
python3 brand/src/logo.py      # logo SVGs (needs video/node_modules for the Geist font)
node brand/src/render.js       # PNGs, favicons, social images
```
