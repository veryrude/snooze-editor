/* Snooze Snowfall settings dialog (no Background Editor). */
(() => {
  'use strict';
  const LS_KEY = 'taay.snow.v1';
  const DEFAULTS = { enabled: true, count: 34, opacity: 0.85 };

  const load = () => {
    try {
      const raw = localStorage.getItem(LS_KEY);
      if (!raw) return { ...DEFAULTS };
      const p = JSON.parse(raw);
      return {
        enabled: p.enabled !== false,
        count: Number.isFinite(Number(p.count)) ? Math.max(0, Math.min(80, Number(p.count))) : DEFAULTS.count,
        opacity: Number.isFinite(Number(p.opacity)) ? Math.max(0.1, Math.min(1, Number(p.opacity))) : DEFAULTS.opacity,
      };
    } catch {
      return { ...DEFAULTS };
    }
  };

  let cfg = load();
  const save = () => { try { localStorage.setItem(LS_KEY, JSON.stringify(cfg)); } catch {} };
  const apply = () => {
    if (window.TaaySnow && typeof window.TaaySnow.apply === 'function') {
      window.TaaySnow.apply(cfg);
    }
  };

  const openModal = () => {
    let dlg = document.getElementById('snz-snow-dlg');
    if (dlg) dlg.remove();
    dlg = document.createElement('dialog');
    dlg.id = 'snz-snow-dlg';
    dlg.className = 'snz-snow-dlg';
    dlg.setAttribute('aria-labelledby', 'snz-snow-title');
    dlg.innerHTML = `
      <div class="snz-snow-head">
        <h2 id="snz-snow-title">Snowflakes</h2>
        <button type="button" class="btn small quiet" data-snow-close aria-label="Close">✕</button>
      </div>
      <div class="snz-snow-body">
        <label class="snz-snow-check">
          <input type="checkbox" data-snow-key="enabled"${cfg.enabled ? ' checked' : ''}>
          <span>Enable snowfall</span>
        </label>
        <label class="snz-snow-row">
          <div class="snz-snow-lbl">
            <span>Snowflake count</span>
            <span class="snz-snow-val" data-snow-val="count">${cfg.count}</span>
          </div>
          <input type="range" min="0" max="80" step="2" data-snow-key="count" value="${cfg.count}">
        </label>
        <label class="snz-snow-row">
          <div class="snz-snow-lbl">
            <span>Snowflake brightness</span>
            <span class="snz-snow-val" data-snow-val="opacity">${Math.round(cfg.opacity * 100)}%</span>
          </div>
          <input type="range" min="0.1" max="1" step="0.05" data-snow-key="opacity" value="${cfg.opacity}">
        </label>
      </div>
      <div class="snz-snow-foot">
        <button type="button" class="btn small quiet" data-snow-reset>Reset</button>
        <button type="button" class="btn small primary" data-snow-close>Done</button>
      </div>
    `;
    document.body.appendChild(dlg);

    dlg.querySelectorAll('[data-snow-key]').forEach(el => {
      const k = el.dataset.snowKey;
      el.addEventListener('input', () => {
        if (k === 'enabled') cfg.enabled = el.checked;
        else if (k === 'count') {
          cfg.count = Number(el.value);
          dlg.querySelector('[data-snow-val="count"]').textContent = String(cfg.count);
        } else if (k === 'opacity') {
          cfg.opacity = Number(el.value);
          dlg.querySelector('[data-snow-val="opacity"]').textContent = `${Math.round(cfg.opacity * 100)}%`;
        }
        save();
        apply();
      });
    });

    dlg.querySelector('[data-snow-reset]').addEventListener('click', () => {
      cfg = { ...DEFAULTS };
      save();
      apply();
      dlg.close();
      openModal();
    });

    dlg.querySelectorAll('[data-snow-close]').forEach(b => b.addEventListener('click', () => dlg.close()));
    dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener('close', () => dlg.remove());
    dlg.showModal();
  };

  const init = () => {
    apply();
    const pill = document.getElementById('snow-pill');
    if (pill) pill.addEventListener('click', openModal);
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, { once: true });
  else init();
})();
