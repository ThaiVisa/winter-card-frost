#!/usr/bin/env python3
"""Zero-dependency procedural 2x Retina frost-fern and ice-crystal PNG generator.
Uses only Python 3 standard library (math, random, struct, zlib).
"""
import argparse
import math
import os
import random
import struct
import zlib


def write_png(path, w, h, rgba_bytes):
    def chunk(tag, data):
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    raw = bytearray()
    stride = w * 4
    for y in range(h):
        raw.append(0)
        raw.extend(rgba_bytes[y * stride : (y + 1) * stride])

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), 9)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", ihdr))
        f.write(chunk(b"IDAT", idat))
        f.write(chunk(b"IEND", b""))


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.r = [0.0] * (w * h)
        self.g = [0.0] * (w * h)
        self.b = [0.0] * (w * h)
        self.a = [0.0] * (w * h)

    def blend(self, x, y, cr, cg, cb, ca):
        if x < 0 or y < 0 or x >= self.w or y >= self.h or ca <= 0.001:
            return
        i = y * self.w + x
        da = self.a[i]
        out_a = ca + da * (1.0 - ca)
        if out_a <= 1e-6:
            return
        inv = 1.0 / out_a
        self.r[i] = (cr * ca + self.r[i] * da * (1.0 - ca)) * inv
        self.g[i] = (cg * ca + self.g[i] * da * (1.0 - ca)) * inv
        self.b[i] = (cb * ca + self.b[i] * da * (1.0 - ca)) * inv
        self.a[i] = out_a

    def add_screen(self, x, y, cr, cg, cb, ca):
        if x < 0 or y < 0 or x >= self.w or y >= self.h or ca <= 0.001:
            return
        i = y * self.w + x
        na = 1.0 - (1.0 - self.a[i]) * (1.0 - ca)
        if na <= 1e-6:
            return
        w1 = self.a[i]
        w2 = ca
        tot = w1 + w2
        self.r[i] = (self.r[i] * w1 + cr * w2) / tot
        self.g[i] = (self.g[i] * w1 + cg * w2) / tot
        self.b[i] = (self.b[i] * w1 + cb * w2) / tot
        self.a[i] = min(1.0, na)

    def draw_aa_line(self, x0, y0, x1, y1, width, cr, cg, cb, alpha):
        dx = x1 - x0
        dy = y1 - y0
        length = math.hypot(dx, dy)
        if length < 0.25:
            return
        steps = max(1, int(math.ceil(length * 1.5)))
        hw = width * 0.5
        rad = int(math.ceil(hw + 1.0))
        for s in range(steps + 1):
            t = s / steps
            px = x0 + dx * t
            py = y0 + dy * t
            ix0 = max(0, int(math.floor(px)) - rad)
            ix1 = min(self.w - 1, int(math.ceil(px)) + rad)
            iy0 = max(0, int(math.floor(py)) - rad)
            iy1 = min(self.h - 1, int(math.ceil(py)) + rad)
            for iy in range(iy0, iy1 + 1):
                dy_p = iy - py
                for ix in range(ix0, ix1 + 1):
                    d = math.hypot(ix - px, dy_p)
                    if d < hw + 1.0:
                        cov = max(0.0, min(1.0, hw + 1.0 - d))
                        self.add_screen(ix, iy, cr, cg, cb, alpha * cov * 0.58)

    def box_blur(self, radius):
        w, h = self.w, self.h
        out = Canvas(w, h)
        tmp_r = [0.0] * (w * h)
        tmp_g = [0.0] * (w * h)
        tmp_b = [0.0] * (w * h)
        tmp_a = [0.0] * (w * h)
        k = 2 * radius + 1
        inv_k = 1.0 / k
        for y in range(h):
            row = y * w
            sr = sg = sb = sa = 0.0
            for dx in range(-radius, radius + 1):
                x = max(0, min(w - 1, dx))
                i = row + x
                a = self.a[i]
                sr += self.r[i] * a
                sg += self.g[i] * a
                sb += self.b[i] * a
                sa += a
            for x in range(w):
                idx = row + x
                tmp_r[idx] = sr * inv_k
                tmp_g[idx] = sg * inv_k
                tmp_b[idx] = sb * inv_k
                tmp_a[idx] = sa * inv_k
                ia = row + min(w - 1, x + radius + 1)
                isub = row + max(0, x - radius)
                aa = self.a[ia]
                asub = self.a[isub]
                sr += self.r[ia] * aa - self.r[isub] * asub
                sg += self.g[ia] * aa - self.g[isub] * asub
                sb += self.b[ia] * aa - self.b[isub] * asub
                sa += aa - asub

        for x in range(w):
            sr = sg = sb = sa = 0.0
            for dy in range(-radius, radius + 1):
                y = max(0, min(h - 1, dy))
                i = y * w + x
                sr += tmp_r[i]
                sg += tmp_g[i]
                sb += tmp_b[i]
                sa += tmp_a[i]
            for y in range(h):
                idx = y * w + x
                oa = sa * inv_k
                if oa > 1e-5:
                    out.r[idx] = min(1.0, (sr * inv_k) / oa)
                    out.g[idx] = min(1.0, (sg * inv_k) / oa)
                    out.b[idx] = min(1.0, (sb * inv_k) / oa)
                    out.a[idx] = min(1.0, oa)
                ia = min(h - 1, y + radius + 1) * w + x
                isub = max(0, y - radius) * w + x
                sr += tmp_r[ia] - tmp_r[isub]
                sg += tmp_g[ia] - tmp_g[isub]
                sb += tmp_b[ia] - tmp_b[isub]
                sa += tmp_a[ia] - tmp_a[isub]
        return out

    def composite_over(self, other, opacity=1.0):
        for i in range(self.w * self.h):
            oa = other.a[i] * opacity
            if oa <= 0.001:
                continue
            da = self.a[i]
            na = oa + da * (1.0 - oa)
            if na <= 1e-6:
                continue
            inv = 1.0 / na
            self.r[i] = (other.r[i] * oa + self.r[i] * da * (1.0 - oa)) * inv
            self.g[i] = (other.g[i] * oa + self.g[i] * da * (1.0 - oa)) * inv
            self.b[i] = (other.b[i] * oa + self.b[i] * da * (1.0 - oa)) * inv
            self.a[i] = min(1.0, na)

    def to_rgba_bytes(self):
        out = bytearray(self.w * self.h * 4)
        for i in range(self.w * self.h):
            o = i * 4
            out[o] = int(max(0.0, min(1.0, self.r[i])) * 255 + 0.5)
            out[o + 1] = int(max(0.0, min(1.0, self.g[i])) * 255 + 0.5)
            out[o + 2] = int(max(0.0, min(1.0, self.b[i])) * 255 + 0.5)
            out[o + 3] = int(max(0.0, min(1.0, self.a[i])) * 255 + 0.5)
        return bytes(out)


def draw_fern(cv, rng, x, y, angle, length, width, alpha, depth=0):
    if length < 4.5 or alpha < 0.04 or depth > 3:
        return
    segs = 3 if length > 24 else 2
    cx, cy = x, y
    cur_ang = angle
    seg_len = length / segs
    pts = [(cx, cy)]
    for s in range(segs):
        cur_ang += rng.uniform(-0.07, 0.07)
        nx = cx + math.cos(cur_ang) * seg_len
        ny = cy + math.sin(cur_ang) * seg_len
        t = s / segs
        w_here = max(0.45, width * (1.0 - 0.55 * t))
        a_here = alpha * (1.0 - 0.35 * t)
        cv.draw_aa_line(cx, cy, nx, ny, w_here, 0.90, 0.95, 1.0, a_here)
        cx, cy = nx, ny
        pts.append((cx, cy))
        if depth < 2:
            barbs = rng.randint(1, 3) if depth == 0 else 1
            for b in range(barbs):
                bt = (b + 0.4 + rng.uniform(-0.15, 0.15)) / barbs
                bx = pts[-2][0] + (nx - pts[-2][0]) * bt
                by = pts[-2][1] + (ny - pts[-2][1]) * bt
                for side in (-1, 1):
                    if rng.random() < (0.68 if depth == 0 else 0.42):
                        spread = rng.uniform(0.58, 0.96) * side
                        blen = length * rng.uniform(0.20, 0.36) * (1.0 - 0.38 * ((s + bt) / segs))
                        draw_fern(
                            cv, rng, bx, by, cur_ang + spread, blen,
                            max(0.35, width * 0.62), a_here * rng.uniform(0.62, 0.85), depth + 1,
                        )


def build_right_frost(out_dir, seed):
    w, h = 640, 360
    rng = random.Random(seed)
    base = Canvas(w, h)
    for y in range(h):
        for x in range(w):
            dx = (w - 1 - x) / 290.0
            dy = (y - 45.0) / 210.0
            d2 = dx * dx + dy * dy
            if d2 < 2.6:
                m = math.exp(-d2 * 1.75) * 0.14
                edge_r = math.exp(-((w - 1 - x) / 36.0) ** 2) * math.exp(-(y / 250.0) ** 2) * 0.09
                edge_t = math.exp(-(y / 14.0) ** 2) * math.exp(-((w - 1 - x) / 240.0) ** 2) * 0.06
                a = min(0.24, m + edge_r + edge_t)
                if a > 0.002:
                    base.blend(x, y, 0.85, 0.92, 1.0, a)

    ferns = Canvas(w, h)
    for rx, length, alpha in [
        (78, 30, 0.12), (124, 42, 0.16), (178, 52, 0.22), (232, 38, 0.16),
        (280, 56, 0.24), (328, 46, 0.20), (376, 54, 0.25), (424, 64, 0.28),
        (466, 72, 0.34), (506, 82, 0.40), (542, 92, 0.46), (572, 98, 0.50),
        (598, 90, 0.52), (618, 76, 0.48),
    ]:
        draw_fern(ferns, rng, rx + rng.uniform(-6, 6), 0.0, math.pi * 0.5 + rng.uniform(-0.36, 0.32),
                  length, 0.78 if alpha > 0.35 else 0.62, alpha, 0)
    for _ in range(7):
        draw_fern(ferns, rng, rng.uniform(w - 125, w - 6), rng.uniform(0, 28),
                  rng.uniform(math.pi * 0.50, math.pi * 0.90), rng.uniform(52, 112),
                  rng.uniform(0.60, 0.88), rng.uniform(0.24, 0.48), 0)
    for ry, length, alpha in [
        (20, 96, 0.48), (52, 102, 0.46), (86, 86, 0.40), (124, 72, 0.34),
        (164, 64, 0.28), (206, 56, 0.24), (248, 48, 0.20), (290, 40, 0.16),
    ]:
        draw_fern(ferns, rng, float(w - 1), ry + rng.uniform(-5, 5), math.pi + rng.uniform(-0.44, 0.44),
                  length, 0.76 if alpha > 0.35 else 0.60, alpha, 0)

    base.composite_over(ferns.box_blur(2), 0.38)
    base.composite_over(ferns, 0.82)

    for _ in range(2600):
        mode = rng.random()
        if mode < 0.34:
            px, py = int(w - 1 - (rng.random() ** 1.55) * 320), int((rng.random() ** 1.35) * 240)
        elif mode < 0.64:
            px, py = int(w - 1 - (rng.random() ** 1.75) * 260), int(rng.random() * (h - 24))
        else:
            px, py = int(w - 1 - (rng.random() ** 1.35) * (w - 30)), int(rng.random() * (h - 30))
        if px < 0 or py < 0 or px >= w or py >= h:
            continue
        dx, dy = (w - 1 - px) / float(w), py / float(h)
        falloff = math.exp(-dx * 2.15) * (0.52 + 0.48 * math.exp(-dy * 1.1))
        if px < 72:
            falloff *= px / 72.0
        if py > h - 44:
            falloff *= max(0.0, (h - py) / 44.0)
        a = rng.uniform(0.08, 0.56) * (0.30 + 0.90 * falloff)
        if dx < 0.25 and dy < 0.45 and rng.random() < 0.14:
            a = min(0.82, a * 1.65)
        if a < 0.03:
            continue
        sz_r = rng.random()
        cr, cg, cb = (0.91, 0.95, 1.0) if rng.random() < 0.72 else (0.80, 0.89, 1.0)
        if sz_r < 0.52:
            base.add_screen(px, py, cr, cg, cb, a)
        elif sz_r < 0.92:
            for oy in (0, 1):
                for ox in (0, 1):
                    base.add_screen(px + ox, py + oy, cr, cg, cb, a * (0.92 if ox == 0 and oy == 0 else 0.68))
        else:
            base.add_screen(px, py, 0.98, 0.99, 1.0, min(0.85, a * 1.1))
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                base.add_screen(px + ox, py + oy, cr, cg, cb, a * 0.40)

    rad = 38.0
    cx, cy = w - rad, rad
    for y in range(int(rad) + 2):
        for x in range(int(w - rad) - 2, w):
            if x > cx and y < cy:
                d = math.hypot(x - cx, y - cy)
                if d > rad:
                    base.a[y * w + x] = 0.0
                elif d > rad - 1.5:
                    base.a[y * w + x] *= max(0.0, (rad - d) / 1.5)
    for y in range(h - 28, h):
        f = max(0.0, (h - 1 - y) / 28.0)
        row = y * w
        for x in range(w):
            base.a[row + x] *= f

    out = os.path.join(out_dir, "frost-right.png")
    write_png(out, w, h, base.to_rgba_bytes())
    return out


def build_left_frost(out_dir, seed):
    w, h = 320, 260
    rng = random.Random(seed + 1)
    base = Canvas(w, h)
    for y in range(h):
        for x in range(w):
            dx, dy = x / 135.0, (h - 1 - y) / 115.0
            d2 = dx * dx + dy * dy
            if d2 < 2.0:
                a = math.exp(-d2 * 2.1) * 0.14
                if a > 0.002:
                    base.blend(x, y, 0.84, 0.91, 1.0, a)
    ferns = Canvas(w, h)
    for ry, length, alpha in [(h - 16, 62, 0.42), (h - 44, 58, 0.38), (h - 78, 48, 0.30), (h - 116, 40, 0.22), (h - 156, 32, 0.16)]:
        draw_fern(ferns, rng, 0.0, ry, rng.uniform(-0.45, 0.35), length, 0.82, alpha, 0)
    for rx, length, alpha in [(24, 48, 0.36), (56, 38, 0.26), (92, 30, 0.18)]:
        draw_fern(ferns, rng, rx, float(h - 1), -math.pi * 0.5 + rng.uniform(-0.35, 0.35), length, 0.78, alpha, 0)
    base.composite_over(ferns.box_blur(3), 0.45)
    base.composite_over(ferns, 0.85)
    for _ in range(420):
        px = int((rng.random() ** 2.0) * (w - 24))
        py = int(h - 1 - (rng.random() ** 1.7) * (h - 28))
        falloff = math.exp(-(px / float(w)) * 2.8) * math.exp(-((h - 1 - py) / float(h)) * 1.8)
        a = min(0.82, rng.uniform(0.14, 0.76) * (0.28 + 0.9 * falloff))
        if a < 0.04:
            continue
        if rng.random() < 0.65:
            base.add_screen(px, py, 0.92, 0.96, 1.0, a)
        else:
            for oy in (0, 1):
                for ox in (0, 1):
                    base.add_screen(px + ox, py + oy, 0.92, 0.96, 1.0, a * 0.78)
    rad = 38.0
    cx, cy = rad, h - rad
    for y in range(int(h - rad) - 2, h):
        for x in range(int(rad) + 2):
            if x < cx and y > cy:
                d = math.hypot(x - cx, y - cy)
                if d > rad:
                    base.a[y * w + x] = 0.0
                elif d > rad - 1.5:
                    base.a[y * w + x] *= max(0.0, (rad - d) / 1.5)

    out = os.path.join(out_dir, "frost-left.png")
    write_png(out, w, h, base.to_rgba_bytes())
    return out


def main():
    p = argparse.ArgumentParser(description="Generate 2x Retina procedural frost PNG textures.")
    p.add_argument("--out", default="assets", help="Output directory (default: assets)")
    p.add_argument("--seed", type=int, default=20261226, help="PRNG seed")
    args = p.parse_args()
    os.makedirs(args.out, exist_ok=True)
    r = build_right_frost(args.out, args.seed)
    l = build_left_frost(args.out, args.seed)
    print(f"Generated {r} ({os.path.getsize(r)} bytes)")
    print(f"Generated {l} ({os.path.getsize(l)} bytes)")


if __name__ == "__main__":
    main()
