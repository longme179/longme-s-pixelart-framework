/**
 * Stardew-Inspired Pixel UI Framework — Lightweight JS Enhancers
 * Zero external dependencies. Safe for Vanilla HTML/JS or any bundler (Vite).
 */

let soundHandler = null;

/**
 * Register a sound callback triggered by interactive UI events:
 * ('click' | 'tab' | 'hover' | 'open' | 'close' | 'select')
 */
export function setSdvSoundHandler(fn) {
  soundHandler = typeof fn === 'function' ? fn : null;
}

export function playSdvSound(eventName) {
  if (soundHandler) soundHandler(eventName);
}

/**
 * Optional built-in retro chiptune Web Audio blip handler for demos.
 */
export function createRetroBlipSound() {
  let ctx = null;
  const tones = {
    click: [520, 0.045, 'square'],
    tab: [660, 0.055, 'triangle'],
    select: [740, 0.05, 'square'],
    open: [440, 0.08, 'triangle'],
    close: [320, 0.06, 'square'],
  };
  return (name) => {
    const spec = tones[name];
    if (!spec) return;
    try {
      ctx = ctx || new (window.AudioContext || window.webkitAudioContext)();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = spec[2];
      osc.frequency.value = spec[0];
      gain.gain.setValueAtTime(0.06, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + spec[1]);
      osc.connect(gain).connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + spec[1]);
    } catch {
      // Ignore blocked autoplay audio context errors
    }
  };
}

/**
 * Set integer pixel scale (2, 3, or 4) on a root element.
 */
export function setSdvScale(scale, root = document.documentElement) {
  const valid = [2, 3, 4].includes(Number(scale)) ? String(scale) : '3';
  root.setAttribute('data-sdv-scale', valid);
}

/**
 * Wire accessible WoodTabs ([data-sdv-tabs]).
 */
export function initSdvTabs(root = document) {
  root.querySelectorAll('[data-sdv-tabs]').forEach((group) => {
    const tabs = [...group.querySelectorAll('[role="tab"]')];
    const panels = [...group.querySelectorAll('[role="tabpanel"]')];

    const activate = (targetTab, shouldFocus = false) => {
      tabs.forEach((tab) => {
        const active = tab === targetTab;
        tab.setAttribute('aria-selected', String(active));
        tab.tabIndex = active ? 0 : -1;
      });
      const targetId = targetTab.getAttribute('aria-controls');
      panels.forEach((panel) => {
        panel.hidden = panel.id !== targetId;
      });
      if (shouldFocus) targetTab.focus();
    };

    tabs.forEach((tab, idx) => {
      tab.addEventListener('click', () => {
        activate(tab);
        playSdvSound('tab');
      });
      tab.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
          e.preventDefault();
          const dir = e.key === 'ArrowRight' ? 1 : -1;
          const next = tabs[(idx + dir + tabs.length) % tabs.length];
          activate(next, true);
          playSdvSound('tab');
        }
      });
    });
  });
}

/**
 * Wire sound hooks onto all .sdv-btn buttons (respects data-sdv-sound="click").
 */
export function initSdvButtons(root = document) {
  root.addEventListener('click', (e) => {
    const btn = e.target.closest('.sdv-btn:not(:disabled), .sdv-close-btn, .sdv-dialog__choice');
    if (!btn) return;
    const ev = btn.dataset.sdvSound || (btn.classList.contains('sdv-close-btn') ? 'close' : 'click');
    playSdvSound(ev);
  });
}

/**
 * Wire floating pixel tooltip for any element with [data-tooltip-name].
 */
export function initSdvTooltip(tooltipEl, root = document) {
  if (!tooltipEl) return;
  const nameEl = tooltipEl.querySelector('[data-tt-name]');
  const catEl = tooltipEl.querySelector('[data-tt-category]');
  const descEl = tooltipEl.querySelector('[data-tt-desc]');
  const priceEl = tooltipEl.querySelector('[data-tt-price]');
  const metaWrap = tooltipEl.querySelector('[data-tt-meta]');

  const position = (clientX, clientY) => {
    const pad = 16;
    const rect = tooltipEl.getBoundingClientRect();
    let x = clientX + pad;
    let y = clientY + pad;
    if (x + rect.width > window.innerWidth - 8) x = clientX - rect.width - pad;
    if (y + rect.height > window.innerHeight - 8) y = clientY - rect.height - pad;
    tooltipEl.style.left = `${Math.max(8, Math.round(x))}px`;
    tooltipEl.style.top = `${Math.max(8, Math.round(y))}px`;
  };

  const show = (target, cx, cy) => {
    nameEl.textContent = target.dataset.tooltipName || '';
    catEl.textContent = target.dataset.tooltipCategory || '';
    descEl.textContent = target.dataset.tooltipDesc || '';
    if (target.dataset.tooltipPrice) {
      priceEl.textContent = target.dataset.tooltipPrice;
      metaWrap.hidden = false;
    } else {
      metaWrap.hidden = true;
    }
    tooltipEl.hidden = false;
    position(cx, cy);
  };

  const hide = () => {
    tooltipEl.hidden = true;
  };

  root.addEventListener('pointerover', (e) => {
    const target = e.target.closest('[data-tooltip-name]');
    if (target) show(target, e.clientX, e.clientY);
  });
  root.addEventListener('pointermove', (e) => {
    if (!tooltipEl.hidden) position(e.clientX, e.clientY);
  });
  root.addEventListener('pointerout', (e) => {
    if (e.target.closest('[data-tooltip-name]')) hide();
  });
  root.addEventListener('focusin', (e) => {
    const target = e.target.closest('[data-tooltip-name]');
    if (!target) return;
    const r = target.getBoundingClientRect();
    show(target, r.right, r.top);
  });
  root.addEventListener('focusout', (e) => {
    if (e.target.closest('[data-tooltip-name]')) hide();
  });
}

/**
 * Wire accessible LetterModal ([data-sdv-modal-open="id"] / [data-sdv-modal-close]).
 */
export function initSdvModals(root = document) {
  let activeModal = null;
  let lastTrigger = null;

  const openModal = (modal, trigger) => {
    activeModal = modal;
    lastTrigger = trigger;
    modal.hidden = false;
    playSdvSound('open');
    const focusable = modal.querySelector('button, [href], input, select, [tabindex="0"]');
    if (focusable) focusable.focus();
  };

  const closeModal = () => {
    if (!activeModal) return;
    activeModal.hidden = true;
    activeModal = null;
    playSdvSound('close');
    if (lastTrigger) lastTrigger.focus();
  };

  root.addEventListener('click', (e) => {
    const openBtn = e.target.closest('[data-sdv-modal-open]');
    if (openBtn) {
      const modal = document.getElementById(openBtn.dataset.sdvModalOpen);
      if (modal) openModal(modal, openBtn);
      return;
    }
    if (e.target.closest('[data-sdv-modal-close]') || (activeModal && e.target === activeModal)) {
      closeModal();
    }
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && activeModal) closeModal();
  });
}

/**
 * Update a horizontal or vertical ProgressBar / EnergyBar (0..100).
 */
export function updateSdvBar(fillEl, pct, { vertical = false } = {}) {
  const clamped = Math.max(0, Math.min(100, Math.round(pct)));
  fillEl.dataset.empty = String(clamped === 0);
  if (vertical) {
    fillEl.style.height = `${clamped}%`;
  } else {
    fillEl.style.width = `${clamped}%`;
  }
  fillEl.classList.remove('sdv-bar-fill--green', 'sdv-bar-fill--gold', 'sdv-bar-fill--red');
  if (clamped <= 25) {
    fillEl.classList.add('sdv-bar-fill--red');
  } else if (clamped <= 55) {
    fillEl.classList.add('sdv-bar-fill--gold');
  } else {
    fillEl.classList.add('sdv-bar-fill--green');
  }
}
