import test, { before, after } from 'node:test';
import assert from 'node:assert/strict';
import { attachWinterSnow } from '../src/winter-snow.mjs';

const origDoc = globalThis.document;
const origWin = globalThis.window;
const origRaf = globalThis.requestAnimationFrame;
const origCaf = globalThis.cancelAnimationFrame;

function mockCanvas() {
  const calls = [];
  return {
    tagName: 'CANVAS',
    className: '',
    style: {},
    attrs: {},
    width: 0,
    height: 0,
    removed: false,
    setAttribute(k, v) { this.attrs[k] = String(v); },
    remove() { this.removed = true; },
    getContext(kind) {
      if (kind !== '2d') return null;
      return {
        setTransform(...a) { calls.push(['setTransform', a]); },
        clearRect(...a) { calls.push(['clearRect', a]); },
        beginPath() { calls.push(['beginPath']); },
        arc(...a) { calls.push(['arc', a]); },
        fill() { calls.push(['fill']); },
        set fillStyle(v) { calls.push(['fillStyle', v]); },
      };
    },
    _calls: calls,
  };
}

before(() => {
  globalThis.document = {
    hidden: false,
    listeners: {},
    createElement() { return mockCanvas(); },
    addEventListener(k, fn) { this.listeners[k] = fn; },
    removeEventListener(k) { delete this.listeners[k]; },
  };
  globalThis.window = {
    devicePixelRatio: 2,
    matchMedia: () => ({ matches: true }),
    addEventListener() {},
    removeEventListener() {},
  };
  globalThis.requestAnimationFrame = () => 1;
  globalThis.cancelAnimationFrame = () => {};
});

after(() => {
  globalThis.document = origDoc;
  globalThis.window = origWin;
  globalThis.requestAnimationFrame = origRaf;
  globalThis.cancelAnimationFrame = origCaf;
});

test('attachWinterSnow mounts a Retina canvas and cleans up on destroy()', () => {
  let mounted = null;
  const card = {
    clientWidth: 640,
    querySelector: () => mounted,
    prepend(el) { mounted = el; },
  };
  const handle = attachWinterSnow(card, { height: 86 });
  assert.ok(mounted);
  assert.equal(mounted.className, 'winter-snow-sky');
  assert.equal(mounted.attrs['aria-hidden'], 'true');
  assert.equal(mounted.width, 1280);
  assert.equal(mounted.height, 172);
  assert.ok(mounted._calls.some(([name]) => name === 'arc'));
  handle.destroy();
  assert.equal(mounted.removed, true);
});
