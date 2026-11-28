#!/usr/bin/env python3
"""draw_emblems.py — one small emblem per course, drawn from what the course is about.

    python3 scripts/draw_emblems.py        writes assets/emblems/<DIR>.svg for every
                                           course in knowledge/catalog.yaml

Each thread has a ground and a family of figures; each course in the thread
gets its own figure. The figures are computed, not traced: the parabola is a
parabola, the tree is a tree. Output is deterministic, so running this twice
changes nothing. Run it when a course is added to the catalog.
"""
from __future__ import annotations

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "emblems"
W, H = 400, 300

INK, PAPER, CREAM, GOLD, GOLDB, MARINE, DEEP = (
    "#101C2C", "#FCFBF8", "#F4F1E8", "#A8842C", "#D4B968", "#234E70", "#16304A")

# thread -> (ground, line, accent)
GROUNDS = {
    "canon":          (INK,    PAPER,  GOLDB),
    "math-science":   (CREAM,  INK,    GOLD),
    "computation":    (MARINE, PAPER,  GOLDB),
    "rhetoric":       (PAPER,  INK,    GOLD),
    "signal":         (DEEP,   PAPER,  GOLDB),
    "workshop":       (CREAM,  INK,    GOLD),
    "field-capstone": (MARINE, PAPER,  GOLDB),
    "depth":          (INK,    PAPER,  GOLDB),
}


class Pen:
    def __init__(self, line, accent):
        self.line, self.accent, self.parts = line, accent, []

    def path(self, pts, color=None, width=2.5, close=False, dash=None, fill="none", opacity=1):
        d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        tag = "polygon" if close else "polyline"
        extra = (f' stroke-dasharray="{dash}"' if dash else "") + (f' opacity="{opacity}"' if opacity != 1 else "")
        self.parts.append(
            f'<{tag} points="{d}" fill="{fill}" stroke="{color or self.line}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round"{extra}/>')

    def circle(self, x, y, r, color=None, width=2.5, fill="none", opacity=1):
        extra = f' opacity="{opacity}"' if opacity != 1 else ""
        self.parts.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{color or self.line}" '
            f'stroke-width="{width}"{extra}/>')

    def dot(self, x, y, r=5, color=None):
        self.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color or self.accent}"/>')

    def arc(self, cx, cy, r, a0, a1, color=None, width=2.5, n=48, opacity=1):
        self.path([(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n))
                   for i in range(n + 1)], color, width, opacity=opacity)

    def rect(self, x, y, w, h, color=None, width=2.5, fill="none", opacity=1):
        self.path([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], color, width, close=True, fill=fill, opacity=opacity)


CX, CY = W / 2, H / 2


# ── The Canon: eight semesters, eight phases of one moon over one horizon ──
def canon(p: Pen, i: int, ground: str):
    r = 62
    cy = 128
    p.circle(CX, cy, r, p.accent, 2.5)
    # the lit part of the disc: phase i of 8, drawn as a filled lune
    k = (i + 1) / 8.0                      # 1/8 .. 1
    pts = []
    for j in range(0, 49):                 # right limb, top to bottom
        a = -math.pi / 2 + math.pi * j / 48
        pts.append((CX + r * math.cos(a), cy + r * math.sin(a)))
    t = 1 - 2 * k                          # terminator: +1 (thin) .. -1 (full)
    for j in range(48, -1, -1):
        a = -math.pi / 2 + math.pi * j / 48
        pts.append((CX + t * r * math.cos(a), cy + r * math.sin(a)))
    p.path(pts, p.accent, 0, close=True, fill=p.accent)
    for row in range(3):
        y = 226 + row * 16
        p.path([(60 + x, y + 4 * math.sin(x / 22.0 + row * 1.3 + i)) for x in range(0, 281, 6)],
               p.line, 2, opacity=0.9 - row * 0.25)


# ── Mathematics & Science: the figure each course is named for ──
def math_science(p: Pen, dir_name: str):
    if dir_name == "MATH-110":             # motion: a trajectory and its tangent
        f = lambda x: 240 - 0.0052 * (x - 60) * (340 - x) * 1.35
        p.path([(60, 240), (340, 240)], p.line, 1.5, opacity=0.5)
        p.path([(x, f(x)) for x in range(60, 341, 4)], p.line, 3)
        x0 = 140
        m = (f(x0 + 1) - f(x0 - 1)) / 2
        p.path([(x0 - 70, f(x0) - 70 * m), (x0 + 90, f(x0) + 90 * m)], p.accent, 2.5)
        p.dot(x0, f(x0), 6)
    elif dir_name == "MATH-120":           # sound: a note, its overtone, their sum
        for row, (fn, col, w) in enumerate((
                (lambda t: math.sin(t), p.line, 2),
                (lambda t: 0.5 * math.sin(2 * t), p.line, 2),
                (lambda t: math.sin(t) + 0.5 * math.sin(2 * t), p.accent, 3))):
            y0 = 80 + row * 75
            p.path([(60 + x, y0 - 22 * fn(x / 280 * 4 * math.pi)) for x in range(0, 281, 3)], col, w)
    elif dir_name == "PHYS-110":           # how things move: a pendulum and its arc
        px, py, L = CX, 50, 170
        p.path([(120, py), (280, py)], p.line, 3)
        p.arc(px, py, L, math.radians(55), math.radians(125), p.line, 1.5, opacity=0.5)
        for a, o in ((125, 0.35), (105, 0.6), (72, 1)):
            x, y = px + L * math.cos(math.radians(a)), py + L * math.sin(math.radians(a))
            p.path([(px, py), (x, y)], p.line, 2, opacity=o)
            p.circle(x, y, 13, p.accent if o == 1 else p.line, 2.5, fill=p.accent if o == 1 else "none", opacity=o)
    elif dir_name == "PHYS-120":           # why waves break: a swell steepening toward shore
        for row in range(4):
            y0 = 90 + row * 44
            amp = 10 + row * 7
            pts = []
            for x in range(0, 281, 3):
                t = x / 280
                skew = row * 0.22
                ph = t * 3 * math.pi
                pts.append((60 + x + skew * amp * math.cos(ph), y0 - amp * math.sin(ph) * (0.6 + 0.4 * t)))
            p.path(pts, p.accent if row == 3 else p.line, 3 if row == 3 else 2)
    elif dir_name == "MATH-210":           # images: a grid, and the same grid transformed
        n = 5
        for g, (col, w) in enumerate(((p.line, 1.5), (p.accent, 2.5))):
            def T(u, v):
                x, y = (u - 2.5) * 34, (v - 2.5) * 34
                if g:
                    x, y = x * 0.92 + y * 0.55, -x * 0.25 + y * 0.9
                return CX + x, CY + y
            for k in range(n + 1):
                p.path([T(k, 0), T(k, n)], col, w, opacity=0.55 if not g else 1)
                p.path([T(0, k), T(n, k)], col, w, opacity=0.55 if not g else 1)
    else:                                  # MATH-220 forecasting: a bell curve and what was observed
        g = lambda x: 235 - 150 * math.exp(-((x - CX) / 58) ** 2)
        p.path([(60, 235), (340, 235)], p.line, 1.5, opacity=0.5)
        p.path([(x, g(x)) for x in range(60, 341, 4)], p.line, 3)
        for x, dy in ((118, 6), (150, -8), (176, 9), (204, -6), (226, 8), (252, -9), (286, 5)):
            p.dot(x, g(x) + dy, 4.5)


# ── Computation: code, logic, a tree, a network, a conversation ──
def computation(p: Pen, dir_name: str):
    if dir_name == "CS-110":               # speaking to machines: indented lines of a program
        rows = [(0, 150), (1, 110), (1, 170), (2, 90), (2, 130), (1, 80), (0, 60)]
        for k, (ind, w) in enumerate(rows):
            y = 62 + k * 30
            x = 90 + ind * 34
            p.path([(x, y), (x + w, y)], p.accent if k == 3 else p.line, 5)
        p.path([(72, 62), (72, 242)], p.line, 1.5, opacity=0.4)
    elif dir_name == "CS-120":             # how machines think: a row of gates, bits in, bits out
        for r in range(5):
            for c in range(8):
                on = ((r * 3 + c * 5 + r * c) % 4) in (0, 3)
                x, y = 88 + c * 32, 78 + r * 36
                if on:
                    p.circle(x, y, 9, p.accent if (r + c) % 5 == 0 else p.line, 2.5,
                             fill=p.accent if (r + c) % 5 == 0 else p.line)
                else:
                    p.circle(x, y, 9, p.line, 1.8, opacity=0.55)
    elif dir_name == "CS-210":             # making things fast: a balanced tree
        def node(x, y, depth, span):
            if depth < 4:
                for s in (-1, 1):
                    nx, ny = x + s * span, y + 52
                    p.path([(x, y), (nx, ny)], p.line, 2)
                    node(nx, ny, depth + 1, span / 2)
            p.circle(x, y, 7, p.line, 2.2, fill=GROUNDS["computation"][0])
        node(CX, 52, 1, 76)
        p.dot(CX + 76 - 38 + 19, 52 + 52 * 3, 7)
    elif dir_name in ("CS-220", "CS-310"):  # teaching machines: layers of a network
        layers = [3, 5, 5, 2] if dir_name == "CS-220" else [4, 6, 6, 6, 3]
        xs = [80 + k * (240 / (len(layers) - 1)) for k in range(len(layers))]
        pos = [[(xs[k], CY + (j - (n - 1) / 2) * 40) for j in range(n)] for k, n in enumerate(layers)]
        for a, b in zip(pos, pos[1:]):
            for pa in a:
                for pb in b:
                    p.path([pa, pb], p.line, 1, opacity=0.35)
        for k, layer in enumerate(pos):
            for j, (x, y) in enumerate(layer):
                hot = k == len(pos) - 1 and j == 0
                p.circle(x, y, 9, p.accent if hot else p.line, 2.2, fill=p.accent if hot else "none")
    else:                                  # CS-320 working with intelligence: two voices, turn by turn
        for k in range(5):
            y = 62 + k * 44
            left = k % 2 == 0
            w = (150, 110, 170, 90, 140)[k]
            x = 70 if left else 330 - w
            p.rect(x, y, w, 26, p.line if left else p.accent, 2.5)


# ── Rhetoric & Epistemics ──
def rhetoric(p: Pen, dir_name: str):
    if dir_name == "RHET-110":             # writing that lands: a paragraph, one line doing the work
        widths = (230, 250, 200, 250, 240, 150)
        for k, w in enumerate(widths):
            y = 70 + k * 32
            p.path([(75, y), (75 + w, y)], p.accent if k == 2 else p.line, 6 if k == 2 else 4,
                   opacity=1 if k == 2 else 0.75)
    else:                                  # knowing what's true: the claim, the evidence, the overlap
        p.circle(CX - 44, CY, 78, p.line, 2.5)
        p.circle(CX + 44, CY, 78, p.line, 2.5)
        lens = []
        a = math.acos(44 / 78)
        for j in range(25):
            t = -a + 2 * a * j / 24
            lens.append((CX - 44 + 78 * math.cos(t), CY + 78 * math.sin(t)))
        for j in range(25):
            t = math.pi - a + 2 * a * j / 24
            lens.append((CX + 44 + 78 * math.cos(t), CY + 78 * math.sin(t)))
        p.path(lens, p.accent, 0, close=True, fill=p.accent, opacity=0.85)


# ── Culture & Signal: a source and the rings going out from it ──
def signal(p: Pen, i: int):
    sx, sy = (100, 236)
    p.dot(sx, sy, 9)
    for k in range(3 + i * 2):
        r = 46 + k * (40 - i * 7)
        p.arc(sx, sy, r, -math.pi / 2 - 0.15, 0.15, p.accent if k == 2 + i else p.line, 2.5,
              opacity=max(0.25, 1 - k * 0.09))


# ── The Workshop: a figure constructed with compass and straightedge, one more side each semester ──
def workshop(p: Pen, i: int):
    n = i + 3
    r = 96
    p.circle(CX, CY, r, p.line, 1.5, opacity=0.55)
    p.path([(CX - r - 22, CY), (CX + r + 22, CY)], p.line, 1, dash="3 7", opacity=0.6)
    p.path([(CX, CY - r - 22), (CX, CY + r + 22)], p.line, 1, dash="3 7", opacity=0.6)
    pts = [(CX + r * math.cos(-math.pi / 2 + 2 * math.pi * k / n),
            CY + r * math.sin(-math.pi / 2 + 2 * math.pi * k / n)) for k in range(n)]
    p.path(pts, p.line, 3, close=True)
    for x, y in pts:
        p.arc(x, y, 16, 0, 2 * math.pi, p.accent, 1.5)
    p.dot(CX, CY, 4, p.line)


# ── Field Term & Capstone ──
def field_capstone(p: Pen, dir_name: str):
    if dir_name == "FLD-301":              # the field: contour lines of ground you have not walked yet
        for k in range(6):
            r = 26 + k * 21
            pts = []
            for j in range(0, 73):
                a = 2 * math.pi * j / 72
                rr = r * (1 + 0.16 * math.sin(3 * a + k * 0.5) + 0.09 * math.cos(5 * a - k))
                pts.append((CX - 20 + rr * math.cos(a) * 1.25, CY + 8 + rr * math.sin(a) * 0.85))
            p.path(pts, p.accent if k == 0 else p.line, 2.2, close=True, opacity=1 - k * 0.11)
    else:                                  # the capstone: an arch, and the stone that locks it
        n = 9
        r1, r2 = 70, 112
        cy = 232
        for k in range(n):
            a0 = math.pi + math.pi * k / n
            a1 = math.pi + math.pi * (k + 1) / n
            quad = [(CX + r1 * math.cos(a0), cy + r1 * math.sin(a0)), (CX + r2 * math.cos(a0), cy + r2 * math.sin(a0)),
                    (CX + r2 * math.cos(a1), cy + r2 * math.sin(a1)), (CX + r1 * math.cos(a1), cy + r1 * math.sin(a1))]
            key = k == n // 2
            placed = dir_name == "CAP-402" or not key
            p.path(quad, p.accent if key else p.line, 2.5, close=True,
                   fill=p.accent if key and placed else "none",
                   dash=None if placed else "5 6")
        p.path([(60, cy), (340, cy)], p.line, 2.5)


# ── The Depths: the eight studios ──
def depth(p: Pen, dir_name: str):
    if dir_name == "ART-310":              # interfaces: a screen, a control, a pointer
        p.rect(80, 62, 240, 176, p.line, 2.5)
        p.path([(80, 92), (320, 92)], p.line, 1.5)
        p.rect(104, 116, 92, 56, p.line, 2)
        p.rect(212, 116, 84, 22, p.accent, 2.5, fill=p.accent)
        p.path([(212, 156), (296, 156)], p.line, 3)
        p.path([(104, 196), (296, 196)], p.line, 3, opacity=0.6)
        p.path([(262, 150), (262, 186), (272, 177), (280, 192), (286, 189), (278, 174), (290, 174)],
               p.line, 2, close=True, fill=INK)
    elif dir_name == "ART-320":            # film: a strip of frames, a horizon moving through them
        for k in range(3):
            x = 62 + k * 96
            p.rect(x, 86, 84, 128, p.line, 2.5)
            hy = 178 - k * 26
            p.path([(x, hy), (x + 84, hy)], p.line, 1.5)
            p.circle(x + 26 + k * 16, hy - 20 + k * 2, 11, p.accent, 2.5, fill=p.accent)
        for k in range(10):
            for y in (66, 226):
                p.rect(66 + k * 28, y, 12, 9, p.line, 1.5, opacity=0.7)
    elif dir_name == "ART-330":            # music production: a waveform, then its envelope
        import random
        rnd = random.Random(330)
        for k in range(46):
            x = 64 + k * 6
            env = math.sin(math.pi * k / 45) ** 0.7 * (0.55 + 0.45 * abs(math.sin(k * 0.45)))
            h = 12 + 78 * env * (0.7 + 0.3 * rnd.random())
            p.path([(x, CY - h), (x, CY + h)], p.accent if 18 <= k <= 22 else p.line, 3)
    elif dir_name == "ART-410":            # generative media: one rule, repeated, makes the figure
        pts = []
        for j in range(0, 721):
            t = 2 * math.pi * j / 720
            r = 100 * math.cos(5 * t / 2) ** 2 + 18
            pts.append((CX + r * math.cos(t), CY + r * math.sin(t)))
        p.path(pts, p.line, 1.8, close=True)
        p.circle(CX, CY, 18, p.accent, 2.5)
    elif dir_name == "ENGR-310":           # design and fabrication: a part, drawn with its dimensions
        body = [(110, 100), (250, 100), (290, 140), (290, 210), (110, 210)]
        p.path(body, p.line, 3, close=True)
        p.circle(160, 155, 24, p.accent, 2.5)
        p.path([(160, 120), (160, 190)], p.line, 1, dash="8 4 2 4")
        p.path([(125, 155), (195, 155)], p.line, 1, dash="8 4 2 4")
        p.path([(110, 236), (290, 236)], p.line, 1.5)
        for x in (110, 290):
            p.path([(x, 228), (x, 244)], p.line, 1.5)
        p.path([(312, 100), (312, 210)], p.line, 1.5)
        for y in (100, 210):
            p.path([(304, y), (320, y)], p.line, 1.5)
    elif dir_name == "ENGR-320":           # machines that sense: a sensor, and the field it reads
        p.rect(CX - 26, CY - 26, 52, 52, p.line, 2.5)
        for k in range(4):
            for s in (-1, 1):
                p.path([(CX - 18 + k * 12, CY + s * 26), (CX - 18 + k * 12, CY + s * 40)], p.line, 2)
        p.dot(CX, CY, 7)
        for k in range(4):
            r = 62 + k * 22
            p.arc(CX, CY, r, -0.55, 0.55, p.line, 2, opacity=1 - k * 0.2)
            p.arc(CX, CY, r, math.pi - 0.55, math.pi + 0.55, p.line, 2, opacity=1 - k * 0.2)
    elif dir_name == "ENGR-410":           # robots in the world: an arm of three links, reaching
        joints = [(110, 232), (168, 138), (258, 112), (306, 172)]
        p.path([(80, 232), (150, 232)], p.line, 3)
        p.path(joints, p.line, 5)
        for k, (x, y) in enumerate(joints[:-1]):
            p.circle(x, y, 11, p.line, 2.5, fill=INK)
        x, y = joints[-1]
        p.path([(x - 12, y + 6), (x, y), (x + 12, y + 6)], p.accent, 3)
        p.arc(168, 138, 96, -1.0, 0.75, p.accent, 1.5, opacity=0.7)
    else:                                  # CS-310 engineering intelligence
        computation(p, dir_name)


def emblem(course: dict, index_in_thread: int) -> str:
    thread = course.get("thread", "")
    ground, line, accent = GROUNDS.get(thread, (CREAM, INK, GOLD))
    p = Pen(line, accent)
    d = course["dir"]
    if thread == "canon":
        canon(p, index_in_thread, ground)
    elif thread == "math-science":
        math_science(p, d)
    elif thread == "computation":
        computation(p, d)
    elif thread == "rhetoric":
        rhetoric(p, d)
    elif thread == "signal":
        signal(p, index_in_thread)
    elif thread == "workshop":
        workshop(p, index_in_thread)
    elif thread == "field-capstone":
        field_capstone(p, d)
    else:
        depth(p, d)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="">\n<rect width="{W}" height="{H}" fill="{ground}"/>\n' + "\n".join(p.parts) + "\n</svg>\n")


def write_all() -> int:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from catalog import load_catalog
    cat = load_catalog()
    OUT.mkdir(parents=True, exist_ok=True)
    seen: dict[str, int] = {}
    n = 0
    for c in cat["courses"]:
        i = seen.get(c["thread"], 0)
        seen[c["thread"]] = i + 1
        svg = emblem(c, i)
        path = OUT / f'{c["dir"]}.svg'
        if not path.exists() or path.read_text(encoding="utf-8") != svg:
            path.write_text(svg, encoding="utf-8")
            n += 1
    return n


if __name__ == "__main__":
    print(f"draw_emblems: {write_all()} emblem(s) written")
