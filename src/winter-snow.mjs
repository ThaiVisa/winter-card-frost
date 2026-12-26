// @ts-self-types="../index.d.ts"
/**
 * Attach a Retina Canvas physics snowfall sky above any `.winter-card` element.
 * Flakes fall with per-flake depth, dual-harmonic irregular sway, shifting wind gusts,
 * and automatically pause when off-screen, hidden, or when reduced motion is preferred.
 *
 * @param {HTMLElement} card - Target `.winter-card` container element.
 * @param {object} [options]
 * @param {number} [options.height=86] - Snow sky height in CSS pixels.
 * @param {number} [options.density=12.5] - Horizontal pixels per snowflake (smaller = denser).
 * @param {string} [options.nearColor='255,255,255'] - RGB triplet for foreground flakes.
 * @param {string} [options.farColor='226,238,255'] - RGB triplet for distant flakes.
 */
export function attachWinterSnow(card, options = {}) {
  if (!card) return { destroy() {}, resize() {} };

  const existing = card.querySelector(':scope > canvas.winter-snow-sky');
  if (existing) existing.remove();

  const H = Number.isFinite(options.height) && options.height > 0 ? options.height : 86;
  const density = Number.isFinite(options.density) && options.density > 0 ? options.density : 12.5;
  const nearRgb = options.nearColor || '255,255,255';
  const farRgb = options.farColor || '226,238,255';

  const cv = document.createElement('canvas');
  cv.className = 'winter-snow-sky';
  cv.setAttribute('aria-hidden', 'true');
  if (H !== 86) cv.style.height = `${H}px`;
  card.prepend(cv);

  const ctx = cv.getContext('2d');
  if (!ctx) return { destroy() { cv.remove(); }, resize() {} };

  let W = 0;
  let dpr = 1;
  let flakes = [];
  let raf = 0;
  let visible = true;
  let last = 0;
  let elapsed = 0;
  let destroyed = false;

  const reduced =
    typeof window !== 'undefined' &&
    typeof window.matchMedia === 'function' &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function spawn(w, yRandom) {
    const z = 0.22 + Math.random() * 0.78;
    return {
      x: Math.random() * w,
      y: yRandom ? Math.random() * H : -3 - Math.random() * 16,
      z,
      r: 0.65 + z * 1.45,
      vy: (9 + z * 22) * (0.76 + Math.random() * 0.48),
      vx: (Math.random() - 0.5) * 7,
      amp: 5 + Math.random() * 14,
      f1: 0.35 + Math.random() * 0.75,
      f2: 0.9 + Math.random() * 1.3,
      p1: Math.random() * 6.283,
      p2: Math.random() * 6.283,
      a: 0.26 + z * 0.7,
      tw: 0.8 + Math.random() * 1.6,
    };
  }

  function resize() {
    if (destroyed) return;
    const nw = Math.max(120, Math.round(card.clientWidth || 320));
    dpr = Math.min((typeof window !== 'undefined' ? window.devicePixelRatio : 1) || 1, 2);
    if (nw === W && cv.width === Math.round(nw * dpr)) return;
    W = nw;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    const target = Math.max(24, Math.min(72, Math.round(W / density)));
    while (flakes.length < target) flakes.push(spawn(W, true));
    if (flakes.length > target) flakes.length = target;
    if (reduced) draw(0);
  }

  function draw(dt) {
    elapsed += dt;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);
    const gust = Math.sin(elapsed * 0.23) * 5.2 + Math.sin(elapsed * 0.61 + 1.4) * 2.8;
    for (let i = 0; i < flakes.length; i++) {
      const p = flakes[i];
      if (dt > 0) {
        const sway =
          Math.cos(elapsed * p.f1 + p.p1) * p.amp * p.f1 +
          Math.sin(elapsed * p.f2 + p.p2) * p.amp * 0.35;
        p.x += (p.vx + gust * p.z + sway) * dt;
        p.y += p.vy * dt;
        if (p.x < -4) p.x = W + 4;
        else if (p.x > W + 4) p.x = -4;
        if (p.y > H + 3) flakes[i] = spawn(W, false);
      }
      const edgeFade = Math.min(1, p.x / 18, (W - p.x) / 18);
      const alpha = p.a * (0.84 + 0.16 * Math.sin(elapsed * p.tw + p.p1)) * Math.max(0, edgeFade);
      if (alpha <= 0.02) continue;
      ctx.fillStyle = `rgba(${p.z > 0.65 ? nearRgb : farRgb},${alpha.toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, 6.2832);
      ctx.fill();
    }
  }

  function stop() {
    if (raf) {
      cancelAnimationFrame(raf);
      raf = 0;
    }
  }

  function tick(now) {
    if (destroyed || !visible || (typeof document !== 'undefined' && document.hidden)) {
      raf = 0;
      return;
    }
    const dt = last ? Math.min(0.05, (now - last) / 1000) : 0.016;
    last = now;
    draw(dt);
    raf = requestAnimationFrame(tick);
  }

  function start() {
    if (!destroyed && !reduced && visible && !(typeof document !== 'undefined' && document.hidden) && !raf) {
      last = 0;
      raf = requestAnimationFrame(tick);
    }
  }

  resize();

  let ro = null;
  let io = null;
  const onWinResize = () => resize();
  if (typeof ResizeObserver !== 'undefined') {
    ro = new ResizeObserver(resize);
    ro.observe(card);
  } else if (typeof window !== 'undefined') {
    window.addEventListener('resize', onWinResize);
  }

  if (typeof IntersectionObserver !== 'undefined') {
    io = new IntersectionObserver(
      (entries) => {
        visible = entries[0]?.isIntersecting ?? true;
        if (visible) start();
        else stop();
      },
      { threshold: 0 },
    );
    io.observe(card);
  }

  const onVis = () => {
    if (document.hidden) stop();
    else start();
  };
  if (typeof document !== 'undefined') {
    document.addEventListener('visibilitychange', onVis);
  }

  if (reduced) draw(0);
  else start();

  return {
    resize,
    destroy() {
      destroyed = true;
      stop();
      if (ro) ro.disconnect();
      else if (typeof window !== 'undefined') window.removeEventListener('resize', onWinResize);
      if (io) io.disconnect();
      if (typeof document !== 'undefined') document.removeEventListener('visibilitychange', onVis);
      cv.remove();
    },
  };
}
