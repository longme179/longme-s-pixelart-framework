# AGENTS.md — AI Coding Agent Playbook for `stardew-ui` v2.1

Read this file and `stardew-ui/DESIGN.md` before building any web app with `longme's-pixelart-framework`. Every rule below comes directly from shipping, auditing, and fixing real production apps on this framework.

---

## 1. Exact Import & Markup Boilerplate

Always import stylesheets in this order so overrides cascade predictably:

```ts
import './vendor/stardew-ui/src/styles/tokens.css';
import './vendor/stardew-ui/src/styles/nine-slice.css';
import './vendor/stardew-ui/src/styles/components.css';
import './vendor/stardew-ui/src/styles/themes.css'; // optional day/dusk/night backdrop tokens
import './vendor/stardew-ui/src/styles/motion.css'; // optional pure-CSS stepped motion & spritesheets
import './vendor/stardew-ui/src/styles/print.css';  // optional A4 PDF print safety
```

Root HTML attributes:

```html
<html lang="vi" data-sdv-scale="3" data-sdv-theme="day" class="sdv-responsive-2x">
  <body class="sdv-root">
    <div class="sdv-scenic-bg" aria-hidden="true"></div>
    <!-- Your app content sits inside a z-index >= 1 wrapper -->
  </body>
</html>
```

---

## 2. Twelve Real-World Pitfalls to Avoid Immediately

1. **Nested Sub-Card Contrast Trap (Never put paragraphs inside `.sdv-frame-slot`):**
   - `.sdv-frame-slot` uses sunken brown `#D68F54` — great for icons or giant single numbers, **terrible** for multi-line body copy (contrast drops below AA).
   - For cards nested inside a wooden or parchment panel, ALWAYS use `.sdv-subcard` (`#FFF0BA` surface + crisp `#5B2B2A` border + inner bevel).
2. **Bold Vietnamese Navigation & Primary CTA Buttons:**
   - Default `.sdv-btn` uses `ArkPixel` (`16px`), which looks light in top toolbars and hero CTAs.
   - Add `.sdv-btn--bold` (`Handjet`, weight `800`) to header navigation buttons, theme switchers, and floating action buttons so Vietnamese labels look crisp and balanced immediately.
3. **Never Open Modals by Setting `modal.hidden = false` Directly:**
   - Always call `openSdvModal(modalEl, triggerEl)` and `closeSdvModal(modalEl)` from `stardew-ui.js`.
   - This guarantees focus management, Escape-key closing, backdrop click closing, and SFX playback stay synchronized.
4. **Never Animate `transform` Directly on `.sdv-btn` or `.sdv-tab[aria-selected="true"]`:**
   - `.sdv-btn:active` uses `transform: translateY(var(--sdv-press-offset))` — an idle animation on `.sdv-btn` will override press feedback. Animate the **inner icon** (`.sdv-icon--coin-spin`, `.sdv-icon--star-twinkle`) instead.
   - `.sdv-tab[aria-selected="true"]` fuses pixel-for-pixel into the wooden panel rim — shifting it breaks the 9-slice seam.
5. **Energy Bar Overlay Clipping (`border-image` Trap):**
   - `.sdv-bar-fill` derives its entire visible height from `border-image` (`2 * --sdv-px`). Putting `overflow: hidden` on it clips pseudo-elements awkwardly.
   - Use `.sdv-progress--sheen` from `motion.css` (`clip-path: inset(0)` + negative-inset `::after`) instead of writing custom bar animations.
6. **Fractional-DPI 9-Slice Hairline Seams (`125%`/`150%` OS Zoom):**
   - `border-image` alone can expose 1px transparent seams on Windows/Linux fractional zoom. Always keep `background-clip: padding-box` + solid interior fill matching the panel's core color (built into `nine-slice.css` v2.1) and keep `--sdv-slice-*` tokens synced with PNG slice dimensions.
7. **Never Apply `image-rendering: pixelated` to Downscaled Previews (`scale < 1x`):**
   - Pixelated nearest-neighbor downscaling destroys small Vietnamese diacritics on exported PNG card previews and warps QR module stripes so phones fail to scan them. Keep `image-rendering: pixelated` strictly for `>= 1x` upscaling and switch `< 1x` preview elements to `image-rendering: auto`.
8. **Dock Floating Utility Stacks Below `1520px` & Guard CSS Grids with `minmax(0, 1fr)`:**
   - On `1024px–1440px` laptops, fixed bottom-right buttons collide with datepickers, cards, and footers inside an `1120px` main container. Keep fixed corner docking for `>= 1520px` only, dock into the header below `1520px`, and pair `<html class="sdv-responsive-2x">` for exact integer `2x` mobile scaling (`<= 680px`).
   - Whenever placing horizontally scrollable `.sdv-tabs` inside a single-column mobile CSS Grid, use `grid-template-columns: minmax(0, 1fr)` (NOT `1fr`) so intrinsic `nowrap` tab width never blows out the mobile viewport (`components.css` v2.1 also locks `.sdv-tabs` & `.sdv-panel-shell` to `min-width: 0; max-width: 100%`).
9. **Cross-Browser `<select>` & Popover Layering Traps:**
   - Firefox renders a duplicate native chevron unless `.sdv-select` sets `-moz-appearance: none; background-image: none;` (included in `components.css` v2.1).
   - Sibling `.sdv-panel` cards share `z-index`, so an open datepicker/popover inside Panel 1 can slide underneath Panel 2; elevate the parent via `#panel:has(.popover:not([hidden])) { z-index: 40; }`.
10. **SVG Charts & Selection Rims:**
    - Always draw SVG grids in order `cellBoxes → connectorArrows → cellLabels` with a cream `paint-order="stroke"` halo on digits so animated arrows never slash across numbers.
    - Never use blurred `box-shadow` glows for selected cards — use crisp 0px-blur 4-way pixel `drop-shadow` or stepped borders.
11. **Pixel-Art Authoring Traps (Bleed, Freckles, Cramped Circles & Loop Snaps):**
    - Every multi-frame spritesheet MUST keep `x = 0` and `x = frameW - 1` transparent (**0 horizontal edge bleed**); never put isolated `1×1` `.` holes inside a sprite before auto-outlining (they turn into dark freckles — carve V-notches from the outer contour); drop cramped circular rings on `<= 14px` icons; use symmetric eased pendulums `[-2, -1, +1, +2, +1, -1]` so loops never snap on `lastFrame → f0`.
12. **Cloudflare Workers / Static Host `_headers` `Content-Type` Trap:**
    - NEVER place `Content-Type: text/html; charset=utf-8` under `/*` in `public/_headers`! Combined with `X-Content-Type-Options: nosniff`, it turns `.js`, `.css`, `.png`, `.mp3`, and `.ttf` into `text/html` and bricks the entire app. Scope `Content-Type: text/html` strictly to `/` and `/index.html`.

---

## 3. Copy-Paste Component Recipes

### Scrollable Auto-Centering `WoodTabs` (5+ Tabs Safe)
```html
<div class="sdv-tabs" data-sdv-tabs>
  <div class="sdv-tabs__list" role="tablist">
    <button id="t-1" type="button" role="tab" aria-selected="true" aria-controls="p-1" class="sdv-9slice sdv-frame-tab sdv-tab">Tab 1</button>
    <button id="t-2" type="button" role="tab" aria-selected="false" aria-controls="p-2" tabindex="-1" class="sdv-9slice sdv-frame-tab sdv-tab">Tab 2</button>
  </div>
  <div class="sdv-9slice sdv-frame-wood sdv-panel">
    <div id="p-1" role="tabpanel" aria-labelledby="t-1" class="sdv-tabpanel">...</div>
    <div id="p-2" role="tabpanel" aria-labelledby="t-2" class="sdv-tabpanel" hidden>...</div>
  </div>
</div>
```

### Nested High-Contrast Sub-Card + Semantic Tags
```html
<article class="sdv-subcard">
  <span class="sdv-tag sdv-tag--green">ACTIVE</span>
  <h3 class="sdv-subtitle">Sub-Card Title</h3>
  <p class="sdv-body-text">Crisp AAA-contrast body text nested safely inside a wooden or parchment panel.</p>
</article>
```

### Energy Bar with Stepped Pixel Sheen (`motion.css`)
```html
<div class="sdv-progress sdv-progress--sheen">
  <div class="sdv-progress__header"><span>Energy</span><span>82 / 100</span></div>
  <div class="sdv-9slice sdv-frame-bar sdv-progress__track">
    <div class="sdv-bar-fill sdv-bar-fill--green sdv-progress__fill" style="width: 82%;"></div>
  </div>
</div>
```

### Animated Spritesheet Icons (`motion.css`)
```html
<button type="button" class="sdv-9slice sdv-frame-btn-amber sdv-btn sdv-btn--bold">
  <span class="sdv-icon sdv-icon--star sdv-icon--star-twinkle" aria-hidden="true"></span>
  Primary Action
</button>
<button type="button" class="sdv-9slice sdv-frame-btn-amber sdv-btn sdv-btn--bold">
  <span class="sdv-icon sdv-icon--coin sdv-icon--coin-spin" aria-hidden="true"></span>
  Support
</button>
```

### Print-Safe GPU Sprite Stage (`24×24 × 6f` Hero Items — `motion.css` + `print.css`)
```html
<!-- Renders 72x72 on desktop (3x) and 48x48 on mobile (2x); prints crisp Frame 0 on A4 PDF! -->
<span class="sdv-sprite-stage" data-sdv-rhythm="live" aria-hidden="true">
  <img src="./artifacts/item-sheet.png" alt="" class="sdv-sprite-strip sdv-pixelated" width="144" height="24" decoding="async" />
</span>
<!-- Use data-sdv-rhythm="glint" for calm icons (rests ~52% on Frame 0 before shimmering) -->
```

---

## 4. Authoring Stardew-Grade Pixel Art & 2-Pass QA Workflow (v2.1)

Never ship procedurally generated or hand-plotted pixel art without inspecting it zoomed in! Follow this repeatable 5-step pipeline:

1. **Stardew Material Palette & Hue-Shifted Outlines:**
   - Never use pure `#000000`. Use `#44121C` (warm wood/gold/fire), `#1E2046` (cool moon/crystal/sea), `#1B3B24` (foliage), or `#362A3E` (stone/iron), softening lit top-left corners (*sel-out*), with **7–10 colors per hero item** (`24×24` native).
2. **Deterministic Compilation (`pixelsrc`):**
   - Author reusable `.pxl` JSONL sources (or a Python generator script emitting `.pxl`, see `stardew-ui/scripts/pxl/`) and compile via `pxl validate --strict` → `pxl render --spritesheet --scale 1` (or `--scale 2` for `14×14`/`16×16` HUD icons).
3. **Automated Hygiene Gate (`audit_spritesheets.py`):**
   - Run the bundled audit tool to guarantee zero horizontal edge bleed, zero pure black `#000000`, exact frame geometry, and generate a **4× or 6× zoomed QA Contact Sheet** on authentic Stardew `#D68F54` / `#FFD284` backgrounds:
   ```bash
   python3 stardew-ui/scripts/audit_spritesheets.py public/artifacts/*.png \
     --frames 6 --strict-vertical --contact-sheet qa_contact_sheet.png --zoom 4 --bg "#D68F54"
   ```
4. **Mandatory 2-Pass Visual QA Critique:**
   - Inspect the zoomed Contact Sheet (delegate image inspection to a read-only visual QA subagent in long sessions to avoid context bloat / TTFT spikes) checking **4 axes**: (a) instant silhouette recognizability, (b) Stardew volume & contrast against `#D68F54` / `#FFD284`, (c) seamless `lastFrame → f0` loop flow, and (d) zero clipping or mud-on-mud details. Fix every flagged pixel defect and re-verify before browser preview.
5. **Copyright Boundary:**
   - Never copy raw sprites from any commercial game or reference dump. Keep all reference dumps strictly outside version control.

---

## 5. Production Launch Hygiene (OG Cards, Security Headers & Cozy Audio)

- **Multi-Platform Open Graph Social Preview (`public/og-preview.jpg`):**
  - Exact `1200×630 px` **baseline JPEG** (`progressive=False`, `quality ~85–88`), strictly **`< 250 KB`** (passes WhatsApp `300 KB` & Zalo `500 KB` hard limits). Keep focal art inside the central `70% × 72%` safe zone; keep `<meta>` tags single-line at the very top of `<head>` with absolute `https://` URLs and `og:description <= 90` chars; avoid tiny Vietnamese diacritic text baked into AI-generated cover art.
  - Add `Cache-Control: public, max-age=86400` for `/og-preview.jpg` and verify HTTP 200 across `facebookexternalhit/1.1`, `Discordbot/2.0`, `TelegramBot`, `WhatsApp/2.23`, `Twitterbot/1.0`, and `ZaloPC-win32`.
- **Static SPA Security Headers (`public/_headers`):**
  - Ship `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `Strict-Transport-Security`, `Permissions-Policy`, and strict `Content-Security-Policy` under `/*`; scope `Content-Type: text/html; charset=utf-8` strictly to `/` and `/index.html`.
- **Cozy Web Audio & BGM Headroom:**
  - Route `bgmBus` and `sfxGain` into a single `masterGain` capped at `<= 0.95` (keep worst-case simultaneous `BGM + SFX chord < 1.0` to prevent digital clipping), auto-pause/fade smoothly on `document.visibilitychange`, and compensate for LAME MP3 encoder priming (`~0.026s`) on seamless looping BGM tracks.
