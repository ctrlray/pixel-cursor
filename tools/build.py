#!/usr/bin/env python3
"""Build a recolored Xcursor theme from the role-letter templates.

usage: build.py --palette palette.json --name THEME_NAME --out OUTDIR [--sizes 24,48,72,96]

Python standard library only.
"""
import argparse, colorsys, json, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# template letter -> palette slot
ROLES = {'#': 'edge', 'i': 'inside', 'H': 'light', 'M': 'main', 'S': 'shade', 'D': 'deep'}
REQUIRED = ('edge', 'inside', 'main')


def parse_hex(value, slot):
    m = re.fullmatch(r'#?([0-9a-fA-F]{6})', str(value).strip())
    if not m:
        sys.exit(f'palette: "{slot}" must be a 6-digit hex colour, got {value!r}')
    h = m.group(1)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def derive(main):
    """light/shade/deep ramp from one accent (same rule as the original violet)."""
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in main))

    def mk(dh, dl, ms):
        r, g, b = colorsys.hls_to_rgb((h + dh / 360) % 1, max(0, min(1, l + dl)), min(1, s * ms))
        return tuple(round(v * 255) for v in (r, g, b))

    return {'light': mk(0.4, 0.13, 1.0), 'shade': mk(-3.6, -0.14, 0.8), 'deep': mk(-9, -0.36, 0.6)}


def load_palette(path):
    raw = json.load(open(path))
    for slot in REQUIRED:
        if slot not in raw:
            sys.exit(f'palette: missing required slot "{slot}" (need {", ".join(REQUIRED)})')
    pal = {k: parse_hex(v, k) for k, v in raw.items() if k in ROLES.values()}
    for k, v in derive(pal['main']).items():
        pal.setdefault(k, v)
    return pal


def load_template(path):
    hotspot, delay, frames = None, 50, []
    for line in open(path):
        line = line.rstrip('\n')
        if not line or line.startswith('#  ') or line.startswith('# '):
            continue
        if line.startswith('hotspot'):
            hotspot = tuple(int(v) for v in line.split()[1:3])
        elif line.startswith('delay'):
            delay = int(line.split()[1])
        elif line == 'frame':
            frames.append([])
        else:
            frames[-1].append(line)
    for f in frames:
        assert len(f) == 24 and all(len(r) == 24 for r in f), f'{path}: frames must be 24x24'
    return hotspot, delay, frames


def render(frame, pal, scale):
    """frame rows -> little-endian ARGB bytes, nearest-neighbour upscaled."""
    out = bytearray()
    for row in frame:
        line = bytearray()
        for ch in row:
            if ch == '.':
                px = b'\x00\x00\x00\x00'
            else:
                r, g, b = pal[ROLES[ch]]
                px = bytes((b, g, r, 255))
            line += px * scale
        out += bytes(line) * scale
    return bytes(out)


def xcursor(hotspot, delay, frames, pal, sizes):
    chunks = []
    for size in sizes:
        scale = size // 24
        # hotspot = centre of the template's hotspot pixel, scaled
        hx, hy = [((2 * h + 1) * scale) // 2 for h in hotspot]
        for frame in frames:
            px = render(frame, pal, scale)
            head = struct.pack('<IIIIIIIII', 36, 0xfffd0002, size, 1, size, size, hx, hy, delay)
            chunks.append((size, head + px))
    n = len(chunks)
    pos = 16 + 12 * n
    toc, body = b'', b''
    for size, data in chunks:
        toc += struct.pack('<III', 0xfffd0002, size, pos + len(body))
        body += data
    return struct.pack('<4sIII', b'Xcur', 16, 0x10000, n) + toc + body


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--palette', required=True)
    ap.add_argument('--name', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--sizes', default='24,48,72,96')
    a = ap.parse_args()
    sizes = [int(s) for s in a.sizes.split(',')]
    if any(s % 24 for s in sizes):
        sys.exit('sizes must be multiples of 24 (crisp pixel scaling)')
    pal = load_palette(a.palette)

    cdir = os.path.join(a.out, a.name, 'cursors')
    os.makedirs(cdir, exist_ok=True)
    tdir = os.path.join(ROOT, 'cursors')
    for fn in sorted(os.listdir(tdir)):
        if fn.endswith('.txt'):
            hotspot, delay, frames = load_template(os.path.join(tdir, fn))
            with open(os.path.join(cdir, fn[:-4]), 'wb') as f:
                f.write(xcursor(hotspot, delay, frames, pal, sizes))
    for line in open(os.path.join(ROOT, 'aliases.txt')):
        if line.strip():
            alias, target = line.split()
            os.symlink(target, os.path.join(cdir, alias))
    with open(os.path.join(a.out, a.name, 'index.theme'), 'w') as f:
        f.write(f'[Icon Theme]\nName={a.name}\nComment=Recolorable pixel-art cursor theme\nInherits=Adwaita\n')


if __name__ == '__main__':
    main()
