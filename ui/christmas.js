/* Lightweight decorative snowfall for Snooze. No network assets. */
(() => {
  'use strict';
  let currentOpts = { enabled: true, count: 34, opacity: 0.85 };

  const renderSnow = () => {
    const existing = document.getElementById('taay-snowfall');
    // Snowfall is controlled by the Snooze setting, not the Windows
    // accessibility animation preference. Keep it visible on every system.
    if (!currentOpts.enabled || currentOpts.count <= 0) {
      if (existing) existing.remove();
      return;
    }
    const layer = existing || document.createElement('div');
    if (!existing) {
      layer.id = 'taay-snowfall';
      layer.setAttribute('aria-hidden', 'true');
    }
    layer.textContent = '';
    const count = Math.max(0, Math.min(80, Number(currentOpts.count) || 0));
    const opScale = Math.max(0.1, Math.min(1.0, Number(currentOpts.opacity) || 0.85));
    for (let i = 0; i < count; i++) {
      const flake = document.createElement('span');
      flake.className = 'taay-snowflake';
      flake.textContent = i % 5 === 0 ? '❄' : (i % 3 === 0 ? '✧' : '·');
      const size = 8 + Math.random() * 15;
      flake.style.setProperty('--snow-x', `${Math.random() * 100}%`);
      flake.style.setProperty('--snow-size', `${size}px`);
      flake.style.setProperty('--snow-opacity', `${(0.28 + Math.random() * 0.58) * opScale}`);
      flake.style.setProperty('--snow-duration', `${9 + Math.random() * 15}s`);
      flake.style.setProperty('--snow-delay', `${-Math.random() * 24}s`);
      flake.style.setProperty('--snow-drift', `${-35 + Math.random() * 70}px`);
      layer.appendChild(flake);
    }
    if (!existing && document.body) document.body.appendChild(layer);
  };

  window.TaaySnow = {
    apply(opts) {
      if (opts && typeof opts === 'object') {
        currentOpts = {
          enabled: opts.enabled !== false,
          count: Number.isFinite(Number(opts.count)) ? Number(opts.count) : 34,
          opacity: Number.isFinite(Number(opts.opacity)) ? Number(opts.opacity) : 0.85,
        };
      }
      if (document.body) renderSnow();
    },
  };

  const start = () => renderSnow();
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true });
  else start();
})();
