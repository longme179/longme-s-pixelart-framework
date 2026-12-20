# Stardew-Inspired Pixel UI Framework — Design System (`DESIGN.md`)

> Concise art-direction and engineering specification for building crisp, cozy, Stardew Valley-inspired web interfaces with original pixel-art assets and full Vietnamese (`134/134` diacritics) typography support.

---

## 1. Core Aesthetic Principles

1. **Integer Pixel Grid Only (Zero Mixels):**
   - All pixel-art sprites are authored at **1x native resolution** and rendered at an **integer scale** (`--sdv-scale: 3` default; `2` compact; `4` large desktop).
   - Every visual asset and `border-image` MUST use `image-rendering: pixelated;`.
   - Spacing, border widths, and interactive offsets MUST derive from `--sdv-px` (`calc(1px * var(--sdv-scale))`) so strokes never land on subpixels or mix mismatched pixel densities.

2. **Original Assets Only (Copyright Boundary):**
   - Never copy, import, or ship raw unpacked game sprites into `stardew-ui/`.
   - All textures in `assets/ui/` are generated deterministically by Python (`Pillow`) scripts using our semantic token ramp, matching the bevel logic and proportions without reusing copyrighted bitmaps.

3. **Zero Smooth `border-radius`:**
   - `--sdv-radius` is strictly `0px`.
   - Warmth comes from **stepped 1px–2px pixel corners** baked directly into 9-slice sprite corners (`..##` / `.###` on large wooden panels & tabs; `.###` on compact buttons & inputs), never CSS rounded curves.

---

## 2. Light Direction & Bevel Grammar

Measured directly from reference UI geometry—do not invert arbitrarily:

- **Primary Light Source:** **Top / Top-Right** on wooden frames and inputs; **Top** on compact raised buttons.
- **Cast Shadow Direction:** Hard pixel shadow with **0px blur**, falling **Bottom-Left** (`calc(-2 * var(--sdv-px)) calc(2 * var(--sdv-px)) 0 rgba(57, 54, 65, 0.26)`).
- **Raised Surfaces (Wood Frame, Buttons, Badges):**
  - Outer perimeter: `1px` dark outline (`#44121C` on heavy panels/buttons; `#5B2B2A` on tabs/inputs/HUD).
  - Top & Right edges: bright wood/amber bevel (`#DC7B05` / `#FA9305` / `#F7BA00`).
  - Bottom & Left edges: shaded wood (`#853605` / `#B14E05`).
- **Sunken Wells (Dialog Interior, Inventory Slots, Text Inputs):**
  - Recessed surfaces **invert** the inner bevel:
    - Top & Right inner edges receive an inner shadow (`#ECA65F` on panels; `#965C3A` on inputs; `#C47A48` on deep slots).
    - Bottom & Left inner edges catch a subtle reflected highlight (`#FFE5BA` / `#FFF0BA`).
- **Engraved Inner Dividers (Tooltips & Sections):**
  - `2px` dark warm-brown groove (`--sdv-divider-groove: #B67038`) immediately above a `1px` bright highlight (`--sdv-divider-highlight: #FFE5BA`).

---

## 3. Color Palette & WCAG 2.1 Readability Rules

| Role | Token | Hex | Verified Contrast |
| :--- | :--- | :--- | :--- |
| Deepest Outline / Strong Ink | `--sdv-wood-outline-deep` / `--sdv-text-strong` | `#44121C` | **10.97:1 (AAA)** on `#FFD284`, **5.87:1 (AA)** on `#D68F54` |
| Standard Outline / Primary Ink | `--sdv-wood-outline` / `--sdv-text-primary` | `#5B2B2A` | **8.12:1 (AAA)** on `#FFD284`, **9.32:1 (AAA)** on `#FFE4B3` |
| Muted Wood Ink (Choices/Meta) | `--sdv-wood-shadow` / `--sdv-text-muted` | `#853605` | **5.86:1 (AA)** on `#FFD284` |
| Terracotta Form Label | `--sdv-text-label` | `#9B2C16` | **5.35:1 (AA)** on `#FFD284` *(darkened from `#C43A21` for AA)* |
| Light Ink on Dark Wood | `--sdv-text-on-wood` | `#FFF0BA` | **7.29:1 (AAA)** on `#853605`, **13.66:1 (AAA)** on `#44121C` |
| Danger Button Text | `#FFFFFF` on `--sdv-danger` | `#D43200` | **4.93:1 (AA)** |
| Amber Button Ink | `--sdv-text-strong` on `--sdv-wood-bright` | `#FA9305` | **6.85:1 (AA)** |

**Hard Accessibility Rule:** Never place `--sdv-text-primary` (`#5B2B2A`) as normal body text directly over deep sunken slots (`#D68F54`, only `4.34:1`). Always switch to `--sdv-text-strong` (`#44121C`, `5.87:1 AA`) or outlined `--sdv-text-counter` (`#FFFFFF` + `1px #44121C` stroke) inside inventory slots.

---

## 4. Typography & Vietnamese Diacritic Rules

All 4 bundled local fonts (SIL OFL 1.1 in `assets/fonts/`) are `cmap`-verified at **134/134 Vietnamese accented glyphs**:

| Role | Font Family | Recommended Sizes | Line-Height | Text Shadow |
| :--- | :--- | :--- | :---: | :--- |
| Banners & Panel Titles | `Handjet` (weight `700`) | `34px`, `44px` | `1.15` | `--sdv-text-shadow-md` (or `--sdv-text-shadow-wood` on dark wood) |
| Dialogue, Letters, Inputs | `VT323` | `22px`, `26px` | `1.45` | `--sdv-text-shadow-sm` |
| Proportional UI Labels / Tabs | `ArkPixel` (12px native) | `12px`, `16px`, `24px` | `1.35` | `--sdv-text-shadow-sm` |
| Slot Counters & HUD Badges | `Tiny5` | `12px`, `16px` | `1.15` | `--sdv-text-outline-counter` |

- Always keep `line-height >= 1.35` on UI/body copy so stacked Vietnamese diacritics (`Ắ`, `Ế`, `Ớ`, `Ứ`, `Ộ`) never collide with upper borders or adjacent lines.
- Never apply blurred `text-shadow`—only `0px`-blur hard offsets (`1px 1px 0` or `2px 2px 0`).

---

## 5. Component Layout & Interactive States

- **9-Slice Scaling (`border-image`):**
  - Resizable panels, parchment cards, buttons, inputs, and slots MUST use `border-image-source` + `border-image-slice: <N> fill` + `border-image-width: calc(<N> * var(--sdv-px))` + `border-image-repeat: stretch` (or `repeat` for patterned wood grain).
  - Never stretch a full panel PNG via `background-size: 100% 100%`—corners must stay locked to integer pixel dimensions.
- **Wooden Tabs (`WoodTabs`):**
  - Sit along the outer top edge inset by `--sdv-tab-offset-x`.
  - Inactive tabs render behind/above the top rim with a closed bottom edge (`--sdv-z-tab-inactive`).
  - Active tab shifts downward by `--sdv-tab-active-drop` (`2 * --sdv-px`) at `--sdv-z-tab-active`, with its bottom border open so its parchment surface merges seamlessly into the panel interior.
- **External Utility Chrome:**
  - Close `X` button, Organize action, and external vertical scrollbars attach **outside** the main wooden frame with a `--sdv-gutter-external` gap rather than crowding inner content padding.
- **Interactive Feedback (Hover / Active / Focus / Disabled):**
  - **Hover:** Crisp brightness/tint shift (swap to lighter parchment/amber state or subtle `filter: brightness(1.06)` on buttons; highlight border on inventory slots). No blurry glow halos.
  - **Active / Pressed:** Translate downward by `--sdv-press-offset` (`1 * --sdv-px`), invert top/bottom inner bevel (or swap to pressed sprite), and reduce cast shadow offset by `1 * --sdv-px`.
  - **Keyboard Focus (`:focus-visible`):** Crisp `var(--sdv-px)` dashed or stepped outline in `--sdv-wood-outline-deep` / `--sdv-gold-bright` with `outline-offset: var(--sdv-px)`.
  - **Disabled:** Desaturated/sepia tint (`filter: grayscale(0.45) sepia(0.35); opacity: 0.65; cursor: not-allowed;`), matching locked crafting recipes.

---

## 6. Strict Do / Don't Checklist

| Do | Don't |
| :--- | :--- |
| Scale all pixel sprites by exact integers (`2x`, `3x`, `4x`) with `image-rendering: pixelated`. | Never use fractional scales (`1.5x`, `2.3x`) or `border-radius: 8px`. |
| Use CSS `border-image` 9-slice for every resizable container and button. | Never use `box-shadow` with `blur-radius > 0` or soft CSS gradients on UI chrome. |
| Use hard 1px–2px `#E4AE6E` drop-shadow for dark text on parchment. | Never put `#5B2B2A` body text directly on sunken `#D68F54` slots (use `#44121C` or outlined `#FFFFFF`). |
| Keep motion discrete (`0ms` or `steps(2)`). | Never apply slow spring animations or glassy `backdrop-filter: blur()` to Stardew panels. |
| Keep `stardew-ui/` 100% original generated assets + SIL OFL fonts. | Never copy raw sprites from `StardewValley-sample-assets/` into `stardew-ui/`. |

---

## 7. Nested Sub-Card Contrast & Bold Display Buttons (v2.0)

- **Nested Cards (`.sdv-subcard`):** When placing secondary cards or multi-line explanations inside a wooden or parchment container, use `.sdv-subcard` (`#FFF0BA` bright parchment surface with `var(--sdv-px)` `#5B2B2A` border and subtle inner bevel). Reserve `.sdv-frame-slot` (`#D68F54`) strictly for compact item icons, badges, or single oversized numerals.
- **Navigation & Hero CTA Typography (`.sdv-btn--bold`):** Pair `.sdv-btn` with `.sdv-btn--bold` (`Handjet` weight `800`, `21px` desktop / `16px` mobile) on header buttons, theme toggles, and primary floating actions so Vietnamese glyphs carry clear visual authority.
- **Scrollable Single-Row Tabs:** `.sdv-tabs__list` stays single-row (`flex-wrap: nowrap; overflow-x: auto`) and `initSdvTabs()` automatically centers the active tab horizontally so 5+ tabs never wrap into overlapping rows.

---

## 8. Stepped Pixel Motion & Spritesheet Grammar (`motion.css`)

- **Cozy Idle Rhythm:** Idle UI animations must never compete with reading prose. Periodic icon glints/spins rest motionless on **Frame 0 for ~75–85%** of each cycle and only animate briefly (or continuously on hover).
- **Zero-Drift Spritesheets:** Author horizontal `N`-frame strips (see `scripts/pxl/*.pxl`) and play them with `background-size: N00% 100%`, explicit percentage stops (`0%` → `100%`), and `steps(1, end)`.
- **Energy Bar Sheen (`border-image` safe):** Use `.sdv-progress--sheen` (`clip-path: inset(0)` + `::after` overlay) rather than `overflow: hidden` so the sheen glides cleanly inside `.sdv-bar-fill`.
- **Mandatory Reduced-Motion Lock:** Under `@media (prefers-reduced-motion: reduce)`, halt all keyframes, hide `::after` sheens, and force every spritesheet to `background-position: 0% 0`.

---

## 9. Mobile 2x Scaling & Print Safety (`print.css`)

- **Integer 2x Mobile Preset (`.sdv-responsive-2x`):** Adding `class="sdv-responsive-2x"` on `<html>` automatically steps `--sdv-scale` down to `2` (`--sdv-px: 2px`) below `680px` with balanced Vietnamese mobile typography — zero fractional blur and zero oversized borders on phones.
- **Modal Viewport Safety:** `.sdv-modal-backdrop` scrolls safely (`align-content: safe center; overflow-y: auto`), `.sdv-modal .sdv-card` caps height inside the viewport, and `.sdv-close-btn` pulls inside the top-right corner below `820px`. Always use `openSdvModal()` / `closeSdvModal()` for programmatic modals.
- **Ink-Saving A4 Print (`print.css`):** Strip `border-image`, cast shadows, animations, and fixed backdrops under `@media print` so pages export cleanly to A4 PDF.

---

## 10. Stardew Valley Item & Hero Icon Art-Style Grammar (v2.1)

Measured quantitatively across 92 classic museum items/gems/relics and validated through production pixel-art QA:

1. **Hue-Shifted Outlines Only (Zero `#000000`):**
   - **96.7%** of Stardew-style items use colored dark contours instead of pure black. Pair each material family with its matching shadow outline and optional top-left *sel-out* highlight:
     - Warm gold / wood / fire / parchment: `#44121C` (sel-out `#6E2B14`)
     - Cool crystal / moon / glass / sea / blueprint: `#1E2046` (sel-out `#344C8A`)
     - Foliage / moss / sprout: `#1B3B24`
     - Stone / iron / slate: `#362A3E`
2. **Material Depth (7–10 Colors / Item):**
   - Avoid flat 3-color silhouettes. Build 4–5 step value ramps per material plus a `1px` `#FFFFFF` specular catchlight so items read with carved 3D volume inside sunken `#D68F54` slots.
3. **Zero-Mixel Native Resolutions:**
   - Compact button/HUD icons: `12×12 @ 2x = 24px`, `14×14 @ 2x = 28px`, or `16×16 @ 2x = 32px` (never render a `16×16` sprite at `24px` or `36px`). Pair sibling buttons of `24px` and `28px` icons with `margin: 2px 0` on the `24px` icon so button heights stay pixel-identical.
   - Hero items / museum artifacts: **`24×24` native** scaled by `--sdv-scale` (`72×72` desktop `3x`, `48×48` mobile `2x`) — every sprite pixel matches `1 × --sdv-px` of surrounding wooden frames exactly.
4. **Six Silhouette & Animation Craft Rules:**
   - **Zero Horizontal Edge Bleed:** Keep `x = 0` and `x = W - 1` strictly transparent on every frame of multi-frame strips (and keep `y = 0` / `y = H - 1` transparent when animating vertical lifts) so fractional DPI never leaks neighbor frames or clips crowns.
   - **Carve V-Notches from the Outer Silhouette:** Never place isolated `1×1` transparent `.` holes inside a sprite before running an auto-outline pass — they turn into dark "freckles". Indent directly from the exterior contour.
   - **Drop Cramped Enclosing Circles on Tiny (`<= 14px`) Icons:** Reclaim `+4px` of drawing canvas by placing dark espresso silhouettes (`#2D1318` + `#5C2B2C` top-left rim) directly onto `#FFD284` wood buttons, with pure `#FFFFFF` sparkles (yellow sparkles vanish on `#FFD284`).
   - **Keep Dark Outlines Exterior Only:** Never scatter dark outline brown inside radiant gold/sun medallions; use warm mid-amber (`#9E470A` / `#D47408`) for interior grooves.
   - **Respect 3D Planes in Glint Animations:** Sweep **diagonal** highlights masked strictly to glass/crystal tokens (never flat horizontal scanlines across faceted crystals), and draw glass reflections *behind* focal motifs (e.g., reflected moons) so the silhouette never breaks.
   - **Symmetric Loop Pendulums:** For oscillating needles/scales/leaves on `6` frames, use eased symmetric trajectories (e.g., `[-2, -1, +1, +2, +1, -1]`) so `f5 → f0` loops with zero snap.

---

## 11. Print-Safe GPU Sprite Stage & Downscale Rendering (`< 1x`) (v2.1)

- **GPU-Composited, Print-Safe Hero Sprites (`.sdv-sprite-stage`):** For multi-frame hero items or content graphics (`24×24 × 6f`), prefer `<span class="sdv-sprite-stage"><img class="sdv-sprite-strip sdv-pixelated" .../></span>` over inline SVG `<rect>` grids or CSS `background-image`. Translating by `calc(-N * var(--sdv-sprite-size))` eliminates subpixel drift, shrinks JS bundles, runs on the GPU compositor, and **still prints crisp Frame 0 on A4 PDF** even when users uncheck *"Background graphics"* in the browser print dialog.
- **Scale Direction Rule (`pixelated` vs `auto`):**
  - **Upscaling (`rendered >= native`, e.g., `2x`, `3x`, `4x`):** Always enforce `image-rendering: pixelated;`.
  - **Downscaling (`rendered < native`, e.g., previewing an exported `720×720` PNG stat card or `477×600` QR code inside a `300px` modal):** Always switch that preview `<img>`/`<canvas>` to **`image-rendering: auto;`**. Nearest-neighbor downscaling drops thin Vietnamese diacritic strokes and breaks QR module uniformity.

---

## 12. Visual Artifact Prevention Rules (v2.1)

- **Seal Fractional-DPI 9-Slice Seams:** Every `.sdv-9slice` frame uses `background-clip: padding-box` paired with a solid interior `background-color` matching its core fill token so `125%`/`150%` OS zoom never reveals 1px transparent seams between border slices while stepped outer corners remain transparent.
- **Exact Cursor Tip Hotspots:** Lock 2x (`32×32`) custom cursors to exact pixel tips (`2 0` arrow, `10 0` pointer hand), not arbitrary `2 2` / `10 2` offsets.
- **SVG Chart Layer Order:** Render grids strictly in painter order **`cellBoxes → connectorArrows → labels`**, adding a matching parchment halo (`stroke="#FFE5BA" stroke-width="3" paint-order="stroke"`) on labels so animated lines never slash through numbers.
- **Stepped Selection Highlight & Popover Stacking:** Highlight selected cards with 0px-blur 4-way pixel `drop-shadow` or crisp stepped outlines (never blurry CSS `box-shadow` glow). Elevate cards containing open datepickers/popovers via `:has(.popover:not([hidden])) { z-index: 40; }` so sibling panels below never overlap.
- **Laptop HUD Docking (`< 1520px`):** Fixed bottom-right utility stacks collide with content whenever the viewport is narrower than `mainMaxWidth + 2 × stackWidth`. Dock floating utility buttons into the header below `1520px`, not only on mobile `<= 680px`.
