# Longme's Pixel-Art Framework (`stardew-ui` v2.1)

An **Agent-Ready**, zero-runtime-dependency, Stardew Valley-inspired **9-Slice Pixel-Art Web UI Framework & Design System** built with Vanilla CSS/JS, 100% original generated sprites, stepped pixel animations, reusable pixel-QA tooling, and verified **134/134 Vietnamese diacritic** pixel typography.

> **For AI Coding Agents:** Read [`AGENTS.md`](./AGENTS.md) and [`stardew-ui/DESIGN.md`](./stardew-ui/DESIGN.md) before writing UI code so you inherit exact 9-slice geometry, Stardew item art rules, contrast guardrails, and the 2-pass pixel QA workflow on the first pass.

---

## Highlights (v2.1 Agent-Ready & Hardened)

- **Crisp Integer 9-Slice Frames (HiDPI Seam-Sealed):** Wooden panels, parchment cards, sunken inventory slots, text inputs, buttons, tabs, and energy bars scaled strictly on `--sdv-px` (`2x`, `3x`, `4x`) with `image-rendering: pixelated`, `background-clip: padding-box` interior seam seals for `125%`/`150%` OS zoom, exact pixel-tip 32×32 cursors, and `0px` smooth border-radius.
- **100% Vietnamese Pixel Typography (SIL OFL 1.1):** Bundled local `Handjet`, `VT323`, `ArkPixel`, and `Tiny5` fonts verified across all 134 Vietnamese accented glyphs.
- **Battle-Tested Core Components (`components.css` + `stardew-ui.js` + `.d.ts`):**
  - Scrollable single-row `WoodTabs` with automatic smooth horizontal tab centering and dynamic right-overflow `›` scroll cue.
  - Programmatic & declarative `LetterModal` (`openSdvModal` / `closeSdvModal`) with parchment-styled scrollbars, mobile-safe Close `X` clearance, and viewport scroll protection.
  - Cross-browser `.sdv-select` (Firefox double-arrow fix), high-contrast `.sdv-subcard` for nested prose, 5 semantic `.sdv-tag` badges, `.sdv-btn--bold` display buttons, centered `.sdv-toast` notifications, and opt-in `.sdv-responsive-2x` mobile scaling.
- **Optional Pure-CSS Stepped Motion (`motion.css`) & Zero-Bleed Spritesheets:** Frame-by-frame animated coin spin, twinkling star, radiating sound-wave speaker (all audited `0` horizontal edge bleed), GPU-composited & A4 print-safe `.sdv-sprite-stage` for `24×24 × 6f` hero items, and `clip-path` Energy Bar sheen — locked cleanly to Frame 0 under `prefers-reduced-motion: reduce` and `@media print`.
- **Atmosphere & Cozy Audio (`themes.css`, `print.css`, `createCozyWoodSound()`):** Lightweight `day` / `dusk` / `night` backdrop tokens, ink-saving A4 PDF print rules, and warm Web Audio wood/paper SFX.
- **Pixelsrc (`.pxl`) Starter Templates & Automated Sprite QA (`scripts/audit_spritesheets.py`):** Reference zero-bleed `.pxl` sprite sources plus a standalone Python CLI that checks edge bleed, hue-shifted outlines (zero `#000000`), and generates 4×/6× Contact Sheets on authentic `#D68F54`/`#FFD284` surfaces.

---

## Quick Start (Interactive Showcase)

```bash
cd stardew-ui
npm install
npm run dev
```

Build production bundle:

```bash
cd stardew-ui
npm run build
```

---

## Integrating into Your App

Copy `stardew-ui/` into your project (e.g. `src/vendor/stardew-ui/`) and import stylesheets in this exact order:

```ts
// Core (required)
import './vendor/stardew-ui/src/styles/tokens.css';
import './vendor/stardew-ui/src/styles/nine-slice.css';
import './vendor/stardew-ui/src/styles/components.css';

// Optional v2.0 layers
import './vendor/stardew-ui/src/styles/themes.css';
import './vendor/stardew-ui/src/styles/motion.css';
import './vendor/stardew-ui/src/styles/print.css';

import {
  createCozyWoodSound,
  initSdvButtons,
  initSdvModals,
  initSdvTabs,
  setSdvSoundHandler,
} from './vendor/stardew-ui/src/components/stardew-ui.js';

setSdvSoundHandler(createCozyWoodSound());
initSdvTabs();
initSdvButtons();
initSdvModals();
```

---

## File Map

| Path | Purpose |
| :--- | :--- |
| `AGENTS.md` | Concise implementation playbook & real-world pitfalls for AI coding agents |
| `stardew-ui/DESIGN.md` | Visual grammar, bevel light direction, WCAG contrast table, motion & mobile rules |
| `stardew-ui/src/styles/tokens.css` | Local `@font-face`, color ramps, spacing scale, shadows, z-index tokens |
| `stardew-ui/src/styles/nine-slice.css` | Exact `border-image-slice` utilities & pixel icon classes |
| `stardew-ui/src/styles/components.css` | Core UI components + v2.0 `.sdv-subcard`, `.sdv-tag`, `.sdv-toast`, `.sdv-responsive-2x` |
| `stardew-ui/src/styles/motion.css` | Optional pure-CSS stepped animations & spritesheet utilities |
| `stardew-ui/src/styles/themes.css` | Optional `day` / `dusk` / `night` scenic backdrop tokens |
| `stardew-ui/src/styles/print.css` | Optional A4 ink-saving print/PDF stylesheet |
| `stardew-ui/src/components/stardew-ui.js` | Zero-dep JS enhancers (`tabs`, `modals`, `tooltips`, `bars`, `toast`, cozy wood SFX) + `.d.ts` |
| `stardew-ui/assets/ui/` | 100% original generated PNG 9-slice frames, 32×32 cursors, icons & zero-bleed spritesheets |
| `stardew-ui/scripts/pxl/` | Strict-validated zero-bleed [`pixelsrc`](https://github.com/scbrown/pixelsrc) `.pxl` animation templates |
| `stardew-ui/scripts/audit_spritesheets.py` | CLI pixel QA auditor (edge bleed, `#000000` check, 4×/6× Contact Sheet generator) |

---

## Copyright & Licensing

- **100% Original Assets:** Every PNG texture, cursor, icon, and spritesheet in `stardew-ui/assets/ui/` is deterministically generated from our own color tokens (`generate_ui_assets.py` / `scripts/pxl/`). Zero copyrighted game sprites are shipped in this repository.
- **Bundled Fonts:** `Handjet`, `VT323`, `ArkPixel`, and `Tiny5` are open-source fonts under **SIL Open Font License 1.1** (see `stardew-ui/assets/fonts/*-OFL.txt`).
