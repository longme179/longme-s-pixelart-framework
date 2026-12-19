# AGENTS.md — AI Coding Agent Playbook for `stardew-ui` v2.0

Read this file and `stardew-ui/DESIGN.md` before building any web app with `longme's-pixelart-framework`. These rules come directly from shipping production apps on this framework and prevent the most common visual, contrast, layout, and interaction bugs.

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

## 2. Six Real-World Pitfalls to Avoid Immediately

1. **Nested Sub-Card Contrast Trap (Never put paragraphs inside `.sdv-frame-slot`):**
   - `.sdv-frame-slot` uses sunken brown `#D68F54` — great for 16×16 icons or giant single numbers, **terrible** for multi-line body copy (contrast drops below AA).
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
   - `.sdv-bar-fill` derives its entire visible height from `border-image` (`2 * --sdv-px`). Putting `overflow: hidden` on it will hide or clip pseudo-elements awkwardly.
   - Use `.sdv-progress--sheen` from `motion.css` (which uses `clip-path: inset(0)` + negative-inset `::after`) instead of writing custom bar animations.
6. **Mobile Viewport Hygiene (`<= 680px`):**
   - Keep `class="sdv-responsive-2x"` on `<html>` so `--sdv-scale` drops cleanly from `3` to `2` on phones (integer scaling, zero giant cramped panels).
   - Never leave fixed bottom-right floating buttons floating over mobile reading cards; dock them into the header grid on `@media (max-width: 680px)`.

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

---

## 4. Authoring New Pixel Icons & Spritesheets

When creating custom pixel assets for an app using this framework:
1. **Palette Lock:** Reuse exact hex tokens from `tokens.css` (`#44121C` deep outline, `#5B2B2A` standard outline, `#FFF0BA` highlight, `#F7BA00` / `#FA9305` gold-amber, `#B14E05` / `#853605` wood).
2. **Tooling:** Prefer [`pixelsrc`](https://github.com/scbrown/pixelsrc) (`pxl validate --strict` → `pxl render --spritesheet`) using the templates in `stardew-ui/scripts/pxl/` (`coin.pxl`, `star.pxl`, `sound-on.pxl`), or deterministic Python Pillow scripts. Never hand-eyeball mixed pixel scales.
3. **Zero-Drift CSS Animation:** For an `N`-frame horizontal spritesheet, set `background-size: N00% 100%` and animate `background-position` with `steps(1, end)` and explicit `%` stops (`0%`, `100/(N-1)%`, ..., `100%`), resting on Frame 0 for ~75–85% of the cycle for cozy readability. Always reset `background-position: 0% 0` inside `@media (prefers-reduced-motion: reduce)`.
4. **Copyright Boundary:** Never copy raw sprites from any commercial game or reference dump. Keep all reference dumps strictly outside version control.
