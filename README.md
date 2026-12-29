# Bene Fonts

**BeneHack** and **BeneComic** are two free headline fonts. This repository contains the font files, the script that builds them and the website to try them.

**Try them: [fonts.benedikt-pkr.info](https://fonts.benedikt-pkr.info)**

![CI](https://github.com/Beneking102/bene-design-font-preview/actions/workflows/ci.yml/badge.svg)
[![Fonts: OFL-1.1](https://img.shields.io/badge/fonts-OFL--1.1-blue)](font-source/OFL.txt)

![BeneHack in red on black, BeneComic in white on yellow](public/og.png)

| | BeneHack | BeneComic |
|---|---|---|
| Look | Narrow, slanted, straight cuts instead of curves | Heavy, round, as if drawn with a thick pen |
| Made for | Security tools, dashboards, terminals | Landing pages, stickers, posters |
| Special | Slashed zero, so that 0 and O look different | Three drawings of each letter and number that take turns |
| Archive | [BeneHack.zip](public/fonts/BeneHack.zip) | [BeneComic.zip](public/fonts/BeneComic.zip) |

Both cover the Latin languages of Western, Central and Northern Europe as well as Turkish, and include arrows, a star and a check mark. The archives contain WOFF2 for websites, TTF for the computer and the license.

## Use on a website

```css
@font-face {
  font-family: "BeneHack";
  src: url("/fonts/BeneHack.woff2") format("woff2");
  font-display: swap;
}

.headline {
  font-family: "BeneHack", sans-serif;
}
```

Both fonts work best from about 24 pixels. For longer text, choose a calmer font.

## What is new in version 3

- Drawn anew from Poppins ExtraBold. In version 2, many letters of BeneHack had notches and holes, and BeneComic was hardly more than a slanted Poppins.
- Kerning, so that pairs such as AV and To stand close enough
- New characters: ★ ✓ ← ↑ → ↓
- WOFF2 files, about 15 KB for BeneHack and 53 KB for BeneComic
- Without the Indian script Devanagari, which version 2 contained in damaged form

## Build the fonts

Requires Python 3.11 or newer.

```bash
cd font-source
pip install -r requirements.txt
python build.py
```

The same source always gives the same files. `build.py` reads the outlines of Poppins, replaces curves by cuts (BeneHack) or bends lines and rounds corners (BeneComic), measures the distances for the kerning and writes `public/fonts` and `src/data/fonts.json`.

## Run the website

Requires Node.js 22.18 or newer.

```bash
npm install
npm run dev
```

| Command | Purpose |
|---|---|
| `npm run build` | Writes the finished website to `dist` |
| `npm test` | Checks font files, license and the CSS to copy |
| `npm run lint`, `npm run type-check` | Code checks |

The folder `dist` runs on any static host. `public/_headers` sets the security headers on Cloudflare Pages and Netlify. The website uses no cookies, no analytics and no external servers.

## License

The fonts are based on [Poppins](https://github.com/itfoundry/Poppins) by Jonny Pinhorn, Ninad Kale and the Indian Type Foundry. Like Poppins, they are licensed under the [SIL Open Font License 1.1](font-source/OFL.txt): free for private and commercial work, only the font files may not be sold on their own.

The website and the build script are available under the [Business Source License 1.1](LICENSE) and change to the MIT License on 1 January 2028. © Benedikt Pankratz
