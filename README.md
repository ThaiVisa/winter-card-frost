# winter-card-frost

**Zero-dependency CSS snowbank, HTML5 Canvas snowfall animation, and 2x procedural frost-fern glass effect for dark-mode cards, chat composers, and holiday/Christmas UI.**

![winter-card-frost — CSS snowbank, Retina Canvas snowfall animation, and procedural frost-fern card preview](./assets/preview.png)

- **Interactive Demo (GitHub Pages):** [Live Demo →](https://thaivisa.github.io/winter-card-frost/demo/)
- **Live in Production:** [ThaiVisa.net](https://thaivisa.net/) (Icy Blue) · [Nitero.com](https://nitero.com/) (Crimson Obsidian)

---

## Why winter-card-frost?

Most web snowfall scripts cover the entire viewport with distracting overlay flakes or rely on rigid, repeating CSS `background-position` loops. **winter-card-frost** scopes a realistic winter atmosphere tightly to a single dark-glass card or composer box—with **zero layout shift** and **zero dependencies**:

- **Irregular 110-Node CSS Snowbank (`::after`)** — multi-octave organic snow drift seated flush on a double-bezel dark border with downward-curving corner taper and **0px extra vertical margin**.
- **Retina HTML5 Canvas Snowfall Physics** — independent multi-depth snowflakes with individual fall speed, subtle twinkle, dual-harmonic irregular horizontal sway, and shifting wind gusts. Clipped strictly behind the snowbank (`z-index: 2 < 3`) so flakes land naturally into the snow and never peek underneath.
- **2x Procedural Fractal Frost-Fern Textures** — includes pre-rendered transparent Retina PNG frost overlays (`assets/frost-right.png`, `assets/frost-left.png`) plus a zero-dependency Python 3 generator (`scripts/generate-frost.py`) to render custom seeds, sizes, and densities.
- **Battery & Accessibility Friendly** — automatically pauses via `IntersectionObserver`, `document.visibilitychange`, and respects `prefers-reduced-motion: reduce`.
- **Framework Agnostic** — works directly with Vanilla JS, React, Vue, Svelte, Astro, or Tailwind CSS.
- **Two Built-in Dark Themes** — default **Icy Blue** and `.winter-card--crimson` (**Crimson Obsidian**).

## Quick Start (Vanilla JS / HTML)

```html
<link rel="stylesheet" href="./src/winter-card.css" />

<div class="winter-card" id="composer" style="padding: 18px;">
  <!-- Your composer, search bar, or card content -->
</div>

<script type="module">
  import { attachWinterSnow } from './src/winter-snow.mjs';

  const snow = attachWinterSnow(document.getElementById('composer'), {
    height: 86,
    density: 12.5,
  });

  // Clean up on unmount (React useEffect / Vue onUnmounted)
  // snow.destroy();
</script>
```

### React / Vue / Svelte Example

```tsx
import { useEffect, useRef } from 'react';
import { attachWinterSnow } from 'winter-card-frost';
import 'winter-card-frost/css';

export function WinterComposer() {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!ref.current) return;
    const snow = attachWinterSnow(ref.current, { height: 86, density: 12.5 });
    return () => snow.destroy();
  }, []);

  return <div ref={ref} className="winter-card">...</div>;
}
```

### Crimson Obsidian Variant

Add `.winter-card--crimson` and pass neutral pearl distant flake color (`farColor: '242,244,250'`):

```js
attachWinterSnow(el, { farColor: '242,244,250' });
```

## CSS Custom Properties

| Variable | Default | Description |
| --- | --- | --- |
| `--wc-radius` | `20px` | Card border radius |
| `--wc-snow-height` | `86px` | Snowfall sky height above the card |
| `--wc-frost-right` | `url("../assets/frost-right.png")` | Upper-right 2x frost texture |
| `--wc-frost-left` | `url("../assets/frost-left.png")` | Lower-left 2x frost texture |
| `--wc-glow-right` | `rgb(206 228 255 / .14)` | Upper-right corner icy mist glow |
| `--wc-border` | `rgb(224 238 255 / .16)` | Inner frosted glass bezel border |

## Regenerating Procedural Frost Textures

Pure Python 3 standard library (`math`, `random`, `struct`, `zlib`)—no Pillow or `pip install` needed:

```bash
python3 scripts/generate-frost.py --out assets --seed 20261226
```

## Running Tests

```bash
npm test
```

## License

MIT © [ThaiVisa.net](https://thaivisa.net/) · Also featured on [Nitero.com](https://nitero.com/)
