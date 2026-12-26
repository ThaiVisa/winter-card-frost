# winter-card-frost

A lightweight, zero-dependency winter glass card shell featuring an irregular 110-node snowbank, Retina Canvas independent particle snowfall, and 2x procedural fractal frost-fern corner textures.

- **Live in production:** [ThaiVisa.net](https://thaivisa.net/) (Icy Blue theme) · [Nitero.com](https://nitero.com/) (Crimson Obsidian theme)

## Features

- **Irregular multi-octave snowbank (`::after`)**: 110-node SVG silhouette seated flush on the outer double-bezel with downward-curving corner taper and **zero added layout height**.
- **Independent Retina Canvas snowfall**: per-flake depth, speed, subtle twinkle, dual-harmonic irregular horizontal sway, and shifting global wind gusts—clipped strictly behind the snowbank so flakes never peek underneath.
- **Zero CPU waste**: pauses automatically via `IntersectionObserver`, `visibilitychange`, and honors `prefers-reduced-motion: reduce`.
- **Procedural 2x frost-fern textures**: includes pre-rendered transparent Retina frost PNGs (`assets/frost-right.png`, `assets/frost-left.png`) plus a pure Python 3 zero-dependency generator (`scripts/generate-frost.py`) to regenerate custom seeds.
- **Two dark themes out of the box**: default Icy Blue and `.winter-card--crimson` (Crimson Obsidian).

## Quick Start

```html
<link rel="stylesheet" href="./src/winter-card.css" />

<div class="winter-card" id="composer" style="padding: 18px;">
  <!-- Your composer, search box, or card content -->
</div>

<script type="module">
  import { attachWinterSnow } from './src/winter-snow.mjs';

  const snow = attachWinterSnow(document.getElementById('composer'), {
    height: 86,
    density: 12.5,
  });

  // Later, if unmounting:
  // snow.destroy();
</script>
```

### Crimson Obsidian Variant

```html
<div class="winter-card winter-card--crimson" id="crimson-card">...</div>
```

Pass `farColor: '242,244,250'` to `attachWinterSnow()` for crisp neutral pearl snowflakes matching the crimson obsidian shell.

## Regenerating Procedural Frost Textures

No Pillow or external packages required—pure Python 3 standard library (`math`, `random`, `struct`, `zlib`):

```bash
python3 scripts/generate-frost.py --out assets --seed 20261226
```

## Demo & Tests

- Open `demo/index.html` over any local static server (e.g. `python3 -m http.server`) to preview both themes live.
- Run unit tests:

```bash
npm test
```

## License

MIT © [ThaiVisa.net](https://thaivisa.net/)
