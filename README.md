<!-- readme-standard: 2026-11-02 -->
<div align="center">

<img src="assets/banner.svg" width="100%" alt="Taylor'd Wraps on GitHub Pages: an arch of thirteen stones in the shop's magenta lights from both sides inward until its keystone is reached.">

# Taylor'd Wraps: the front door

*The shop's GitHub Pages site: who the shop is, a check-in for the crew, and a van to paint for fun.*

![Status](https://img.shields.io/badge/Status-live-ec4899?style=flat-square)
[![License](https://img.shields.io/badge/License-MIT_%2B_CC_BY--SA-9d174d?style=flat-square)](./LICENSE)
[![Live](https://img.shields.io/badge/Live-taylordwraps.github.io-a855f7?style=flat-square)](https://taylordwraps.github.io/)
[![The shop](https://img.shields.io/badge/The_shop-taylordwraps.com-be185d?style=flat-square)](https://taylordwraps.com)
![An unofficial gift](https://img.shields.io/badge/Unofficial_gift-the_shop's_to_change_or_take_down-64748b?style=flat-square)

<img src="assets/icons/map-pin.svg" width="16" height="16" alt=""> **You are here:** Taylor'd Wraps › `taylordwraps.github.io` · public · `main` is the working branch

</div>

## <img src="assets/icons/compass.svg" width="24" height="24" alt=""> TL;DR

1. <img src="assets/icons/sprout.svg" width="16" height="16" alt=""> **What this is.** The shop's front door on GitHub, served at [taylordwraps.github.io](https://taylordwraps.github.io/): six pages of plain HTML, CSS and a little JavaScript.
2. <img src="assets/icons/users-round.svg" width="16" height="16" alt=""> **Who it is for.** The crew (what to read first, how to ask for access) and the shop's customers (a wrap color to play with).
3. <img src="assets/icons/footprints.svg" width="16" height="16" alt=""> **Do this first.** Open [the employees' check-in](https://taylordwraps.github.io/employees/), or [try a wrap color](https://taylordwraps.github.io/wrap/).

**It is an unofficial gift.** It is still finding its fit with what the shop is doing, and becomes the shop's only if the shop takes the keys. Christopher W, a friend, set it up for the shop, with AI helpers. Everything in it is the shop's to change or take
down: one message to Kenney, or a reply to Christopher, is enough.

Everything about a real job (quotes, the store, getting in touch) stays at the shop's own site, [taylordwraps.com](https://taylordwraps.com).

## <img src="assets/icons/door-open.svg" width="24" height="24" alt=""> The pages

| Page | What it holds |
| --- | --- |
| [`/`](https://taylordwraps.github.io/) | Who the shop is, how to reach it (through taylordwraps.com), and the gift and how to have it changed, and the way to the reading room, the procedures, the record and the welcome deck |
| [`/employees/`](https://taylordwraps.github.io/employees/) | The check-in: five things to read in order, the procedures with their PDFs, and how to ask for access. No sign-in, no forms |
| [`/work/`](https://taylordwraps.github.io/work/) | The shop's work: the jobs on the shop's own portfolio, by the shop's own kinds, as a wall of drawings with a full-screen viewer. Each leads to the shop's photographs |
| [`/wrap/`](https://taylordwraps.github.io/wrap/) | Try a wrap color: twelve colors or your own, five finishes (gloss, satin, matte, metallic, color-shift), on a drawn van. A link keeps the look in the address |
| [`/give/`](https://taylordwraps.github.io/give/) | How to hire the shop, in the shop's own words, and a place kept for anyone who would simply like to give. It takes no order and no payment |
| [`/replay/`](https://taylordwraps.github.io/replay/) | The pictures on the shop's GitHub profile, each with a button that plays it again |
| `404.html` | A friendly wrong turn, with the way back |

## <img src="assets/icons/layers.svg" width="24" height="24" alt=""> How it is built

- **No build step.** Every file is served as it is. Edit, commit, push to `main`; GitHub Pages publishes from the root of `main`.
- **One stylesheet,** [`site.css`](./site.css), with the reading room's colors (magenta `ec4899`, grape `a855f7`, teal `2dd4bf`) and a dark mode that follows the visitor's device.
- **Icons are [Lucide](https://lucide.dev) (ISC),** written into each page as inline SVG, so nothing is fetched to draw them.
- **The wrap page** is [`wrap/wrap.js`](./wrap/wrap.js): vanilla JavaScript that recolors one SVG drawing. The color names are plain words, not any film maker's product names.
- **The give page** is written from one file, [`give/give.json`](./give/give.json), by [`give/write-give.py`](./give/write-give.py); the link in the foot of every page opens the same words as a window ([`give/give.js`](./give/give.js)). Change a word in `give.json`, run `python3 -I give/write-give.py`, then the same with `--check`. The rule at the top of that file does not bend: only the shop supplies a way to give, and each line names the shop's page it was read on and the day.
- **The work page** is written from one file, [`work/work.json`](./work/work.json), by [`work/write-work.py`](./work/write-work.py) (run it after a change, then with `--check`). **The light switch:** one value there, `"photographs"`, turns the wall from drawings to the shop's own photographs. It is off, it is the shop's, and nothing of the shop's is copied here while it is off: the script refuses a picture until the shop's yes is written down. How to flip it, and flip it back, is at the top of the script; each photograph gets a line in [`work/PROVENANCE.md`](./work/PROVENANCE.md).
- **Share pictures** are in `assets/share/` (1200 by 630), drawn from the same van; [`assets/share/card.html`](./assets/share/card.html) is what they are taken from. **Search engines are not invited yet:** a sitemap and a `robots.txt` that names it wait in [`_waiting-for-the-shop/`](./_waiting-for-the-shop), a folder GitHub Pages does not serve, until the shop says so. Never add a `.nojekyll` file here: it would serve that folder.
- **Look before you push:** `python3 -m http.server` in this folder, then open `http://localhost:8000/`. Check a phone width, the dark theme, and reduced motion.

## <img src="assets/icons/shield-check.svg" width="24" height="24" alt=""> What it never does

No sign-in, no forms, no cookies, no analytics, no local storage. The wrap page keeps a chosen look only in the address (`#c=ec4899&f=gloss`), so a link carries it and nothing is sent anywhere. Every file the pages need comes from this address, the Anton heading font included (`assets/fonts/anton/`, under the SIL Open Font License, beside it in `OFL.txt`), so no page asks another website for anything. No prices, no quotes, no testimonials and no staff names are written here: those are the shop's to say.

## <img src="assets/icons/git-pull-request.svg" width="24" height="24" alt=""> Suggest a change

Noticed something? Open an [issue](../../issues) or a pull request against `main`; the lab reads them and a person with the role merges (with a merge commit, never a squash). Not on GitHub? Reach the shop through [taylordwraps.com](https://taylordwraps.com), or Kenney, the shop's one point of contact. Commit subjects start with one gitmoji ([GITMOJI.md](https://github.com/drasticstatic/my-template/blob/main/GITMOJI.md)); run `sh scripts/install-hooks.sh` once per clone.

<sub>The front door follows the living [README standard](https://github.com/drasticstatic/my-template/blob/main/README-STANDARD.md). Code MIT ([`LICENSE`](./LICENSE)); words CC BY-SA 4.0 ([`LICENSE-CONTENT`](./LICENSE-CONTENT)); the Taylor'd Wraps name, logo and taglines are the shop's own ([`TRADEMARKS.md`](./TRADEMARKS.md)). Icons: Lucide (ISC). Kept ready by the drasticstatic lab as a gift.</sub>
