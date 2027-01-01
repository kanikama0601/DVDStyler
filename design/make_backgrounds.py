#!/usr/bin/env python3
"""Draws the menu backgrounds: 1920x1080 JPEGs in ../backgrounds.

Usage: make_backgrounds.py [name...]      (needs rsvg-convert and ffmpeg)

All pictures are 16:9. A 4:3 menu shows the middle 1440 pixels (x = 240 to
1680), so nothing that matters may sit outside of them, and the middle has to
stay calm enough for titles and buttons.
"""
import math
import random
import subprocess
import sys
import tempfile
from pathlib import Path

W, H = 1920, 1080
OUT = Path(__file__).resolve().parent.parent / "backgrounds"
BACKGROUNDS = {}


def background(func):
    BACKGROUNDS[func.__name__.lstrip("_")] = func
    return func


# ---------------------------------------------------------------- helpers

def f(v):
    return f"{v:.1f}"


def smooth(pts, closed=True):
    """Catmull-Rom spline through the points as an SVG path."""
    n = len(pts)
    d = f"M{f(pts[0][0])},{f(pts[0][1])}"
    for i in range(n if closed else n - 1):
        if closed:
            p0, p1, p2, p3 = (pts[(i + k) % n] for k in (-1, 0, 1, 2))
        else:
            p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])}"
    return d + ("z" if closed else "")


def blob(cx, cy, r, seed, n=7, var=0.22, sx=1.0, sy=1.0):
    rnd = random.Random(seed)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.15, 0.15)
        rr = r * rnd.uniform(1 - var, 1 + var)
        pts.append((cx + rr * sx * math.cos(a), cy + rr * sy * math.sin(a)))
    return smooth(pts)


def wave(y, amp, length, phase, bottom=True, tilt=0.0, amp2=0.35):
    """Area below (or above) a soft wave."""
    pts = []
    for i in range(-1, 26):
        x = i * 80
        t = 2 * math.pi * x / length + phase
        pts.append((x, y + tilt * (x - W / 2) + amp * math.sin(t) + amp * amp2 * math.sin(2.3 * t + 1.1)))
    edge = H + 50 if bottom else -50
    return smooth(pts, False) + f"L{pts[-1][0]},{edge}L{pts[0][0]},{edge}z"


def path(d, fill="none", **kw):
    return f'<path d="{d}" fill="{fill}"{attrs(kw)}/>'


def attrs(kw):
    return "".join(f' {k.replace("_", "-")}="{v}"' for k, v in kw.items())


def circle(x, y, r, fill="none", **kw):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}"{attrs(kw)}/>'


def rect(x, y, w, h, fill="none", **kw):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="{fill}"{attrs(kw)}/>'


def group(content, **kw):
    return f"<g{attrs(kw)}>{content}</g>"


def at(x, y, content, rot=0, scale=1.0, **kw):
    return group(content, transform=f"translate({f(x)},{f(y)}) rotate({f(rot)}) scale({scale:.3f})", **kw)


def lin(id_, stops, x1=0, y1=0, x2=0, y2=1):
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>'
                for o, c, a in ((*t, 1)[:3] for t in stops))
    return f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def rad(id_, stops, cx=0.5, cy=0.5, r=0.5):
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>'
                for o, c, a in ((*t, 1)[:3] for t in stops))
    return f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>'


def glows(spots):
    """Soft colour spots: (x, y, radius x, radius y, colour, opacity)."""
    defs, out = "", ""
    for i, (x, y, rx, ry, c, a) in enumerate(spots):
        # eased stops, a plain two stop gradient shows an edge
        st = [(t / 8, c, round(a * (1 - t / 8) ** 2 * (1 + 2 * t / 8), 4)) for t in range(9)]
        defs += rad(f"gl{i}", st)
        out += f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#gl{i})"/>'
    return f"<defs>{defs}</defs>{out}"


SHADOW = ('<defs><filter id="sh" x="-20%" y="-20%" width="140%" height="140%">'
          '<feGaussianBlur stdDeviation="16"/></filter></defs>')


def layer(d, fill, shadow="#000", opacity=0.22, dx=0, dy=-8):
    """A sheet of paper that drops a soft shadow on what is behind it."""
    return (path(d, shadow, opacity=opacity, filter="url(#sh)", transform=f"translate({dx},{dy})")
            + path(d, fill))


def star(r, inner=0.5, n=5, fill="#fff", round_=0):
    pts = []
    for i in range(2 * n):
        rr = r if i % 2 == 0 else r * inner
        a = math.pi * i / n - math.pi / 2
        pts.append(f"{f(rr * math.cos(a))},{f(rr * math.sin(a))}")
    return (f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{fill}" '
            f'stroke-width="{round_}" stroke-linejoin="round"/>')


def heart(s, fill, **kw):
    return path(f"M0,{f(s*.9)}C{f(-s*1.5)},{f(-s*.1)} {f(-s*.8)},{f(-s*1.1)} 0,{f(-s*.35)}"
                f"C{f(s*.8)},{f(-s*1.1)} {f(s*1.5)},{f(-s*.1)} 0,{f(s*.9)}z", fill, **kw)


def petal_flower(r, n, petal, centre, width=0.42, core=0.3):
    p = "".join(f'<ellipse cx="0" cy="{f(-r*.58)}" rx="{f(r*width)}" ry="{f(r*.52)}" fill="{petal}" '
                f'transform="rotate({360*i/n:.1f})"/>' for i in range(n))
    return p + circle(0, 0, r * core, centre)


def sakura(r, fill, core):
    """Cherry blossom: five notched petals."""
    d = (f"M0,0C{f(-r*.55)},{f(-r*.3)} {f(-r*.48)},{f(-r*.88)} {f(-r*.14)},{f(-r)}"
         f"L0,{f(-r*.84)}L{f(r*.14)},{f(-r)}C{f(r*.48)},{f(-r*.88)} {f(r*.55)},{f(-r*.3)} 0,0z")
    p = "".join(path(d, fill, transform=f"rotate({72*i})") for i in range(5))
    s = "".join(f'<line x1="0" y1="0" x2="0" y2="{f(-r*.36)}" stroke="{core}" stroke-width="{f(r*.035)}" '
                f'transform="rotate({36+72*i})"/>' + circle(0, 0, 0) for i in range(5))
    return p + s + circle(0, 0, r * 0.1, core)


def leaf(l, w, fill, vein=None):
    d = f"M0,0C{f(w)},{f(-l*.25)} {f(w*.8)},{f(-l*.75)} 0,{f(-l)}C{f(-w*.8)},{f(-l*.75)} {f(-w)},{f(-l*.25)} 0,0z"
    v = f'<path d="M0,0L0,{f(-l*.86)}" stroke="{vein}" stroke-width="{f(max(1.5, l*.014))}" fill="none"/>' if vein else ""
    return path(d, fill) + v


def sprig(length, pairs, lw, ll, fill, stem, bend=0.0):
    """A stem with pairs of leaves, growing up from 0,0."""
    out = f'<path d="M0,0Q{f(bend)},{f(-length/2)} 0,{f(-length)}" stroke="{stem}" stroke-width="3" fill="none"/>'
    for i in range(pairs):
        t = (i + 0.8) / (pairs + 0.3)
        x = 2 * (1 - t) * t * bend
        k = 1 - 0.45 * t
        for side in (-1, 1):
            out += at(x, -length * t, leaf(ll * k, lw * k, fill), rot=side * (58 - 22 * t))
    return out + at(0, -length, leaf(ll * 0.6, lw * 0.6, fill))


def scatter(seed, n, gap, keep=None, margin=40):
    """Evenly spread random points; keep(x, y) tells whether a place may be used."""
    rnd = random.Random(seed)
    pts = []
    for _ in range(n * 60):
        if len(pts) >= n:
            break
        x, y = rnd.uniform(-margin, W + margin), rnd.uniform(-margin, H + margin)
        if keep and not keep(x, y):
            continue
        if all((x - a) ** 2 + (y - b) ** 2 > gap ** 2 for a, b in pts):
            pts.append((x, y))
    return pts


def border(x, y, mx=0.66, my=0.66):
    """True near the edges of the part that 4:3 menus show as well."""
    if 560 < x < 1360 and 0 < y < 200:  # headline of the selection menu
        return False
    return max(abs(x - W / 2) / (W / 2 * 0.86) / mx, abs(y - H / 2) / (H / 2) / my) > 1


# ----------------------------------------------------------- calm, modern

@background
def _01_soft_waves():
    return (f'<defs>{lin("b", [(0, "#ffffff"), (1, "#fff4d6")], 0, 0, 1, 1)}</defs>' + rect(0, 0, W, H, "url(#b)")
            + path(blob(230, 60, 470, 3, sx=1.15), "#ffe9b0", opacity=.75)
            + path(blob(1560, 40, 400, 8), "#cfe9f5", opacity=.7)
            + path(blob(1800, 190, 360, 5), "#b9def2", opacity=.6)
            + path(blob(190, 960, 400, 12), "#cbe7f7", opacity=.8)
            + path(blob(420, 1080, 300, 4), "#b4dcec", opacity=.5)
            + path(blob(1710, 1000, 430, 21, sx=1.1), "#ffe08a", opacity=.7))


@background
def _02_aurora():
    return (rect(0, 0, W, H, "#0b1030")
            + glows([(420, 180, 900, 620, "#5b3df5", .75), (1560, 120, 820, 560, "#0fb5c9", .6),
                     (1500, 1010, 900, 560, "#e0439a", .55), (260, 1040, 820, 520, "#1769e0", .6),
                     (960, 560, 760, 380, "#0b1030", .55)]))


@background
def _03_peach_gradient():
    return (rect(0, 0, W, H, "#ffe6d9")
            + glows([(300, 160, 900, 700, "#ffb199", .9), (1650, 200, 860, 700, "#ffd58a", .9),
                     (1500, 1000, 900, 640, "#ff9fb8", .85), (280, 1020, 860, 620, "#d9b8ff", .8),
                     (960, 540, 800, 430, "#fff6ef", .85)]))


@background
def _04_contour():
    rnd = random.Random(5)
    out = f'<defs>{lin("b", [(0, "#14213d"), (1, "#0d3b4f")], 0, 0, 1, 1)}</defs>' + rect(0, 0, W, H, "url(#b)")
    for cx, cy, seed, n in ((330, 120, 2, 13), (1620, 960, 9, 14)):
        for i in range(n):
            rr = random.Random(seed)
            pts = []
            for k in range(11):
                a = 2 * math.pi * k / 11
                r = (60 + i * 52) * (1 + 0.32 * (rr.random() - .5) * (1.3 - i / 40))
                pts.append((cx + 1.25 * r * math.cos(a) + i * 4, cy + r * math.sin(a)))
            out += path(smooth(pts), stroke="#6fd6d2", stroke_width=2.4, opacity=round(.5 * (1 - i / n) ** .8 + .03, 3))
    return out + circle(330, 120, 10, "#ffb86b") + circle(1624, 960, 10, "#ffb86b")


@background
def _05_natural():
    out = rect(0, 0, W, H, "#f6efe6")
    out += path(blob(330, 110, 430, 31, sx=1.1), "#e3c9b0")
    out += path(blob(1640, 950, 450, 14, sx=1.05), "#c9d3bd")
    out += path(blob(1620, 80, 250, 6), "#e7a98a", opacity=.75)
    out += path(blob(250, 1010, 300, 17), "#a9b89b", opacity=.8)
    out += at(330, 1110, sprig(430, 7, 34, 120, "#66785c", "#66785c", 70), rot=14)
    out += at(1590, -40, sprig(420, 7, 30, 112, "#b5694a", "#b5694a", -60), rot=194)
    for i in range(5):
        out += path(f"M{1390+i*26},1100A{300-i*26},{300-i*26} 0 0 1 {1990-i*26},1100", stroke="#fffaf3", stroke_width=5)
    return out


@background
def _06_paper_sea():
    out = SHADOW + f'<defs>{lin("b", [(0, "#eafaf8"), (1, "#c5eeee")])}</defs>' + rect(0, 0, W, H, "url(#b)")
    for y, a, l, p, c in ((770, 52, 1500, .4, "#9fdfe0"), (850, 46, 1250, 2.0, "#5dc4cb"),
                          (930, 42, 1100, 3.9, "#2a9db0"), (1010, 34, 950, 5.2, "#14708a")):
        out += layer(wave(y, a, l, p), c, "#0b4a5c", .3)
    for y, a, l, p, c in ((120, 40, 1400, 1.0, "#d2f3f2"), (50, 34, 1100, 3.0, "#ffffff")):
        out += layer(wave(y, a, l, p, False), c, "#0b4a5c", .14, dy=8)
    return out


@background
def _07_slate_panels():
    out = SHADOW + f'<defs>{lin("b", [(0, "#2b3440"), (1, "#1a2029")], 0, 0, 1, 1)}</defs>' + rect(0, 0, W, H, "url(#b)")
    for d, c in (("M-50,-50L760,-50L-50,800z", "#36424f"), ("M-50,-50L560,-50L-50,590z", "#465463"),
                 ("M-50,-50L360,-50L-50,380z", "#ff7a59"),
                 ("M1970,1130L1160,1130L1970,280z", "#36424f"), ("M1970,1130L1360,1130L1970,490z", "#465463"),
                 ("M1970,1130L1560,1130L1970,700z", "#ff7a59")):
        out += layer(d, c, opacity=.4, dy=6)
    return out


@background
def _08_sunset_hills():
    out = f'<defs>{lin("b", [(0, "#3b2a72"), (.38, "#a24a8e"), (.68, "#ff8a73"), (1, "#ffd28a")])}</defs>'
    out += rect(0, 0, W, H, "url(#b)") + glows([(1400, 700, 620, 520, "#fff0c2", .75)]) + circle(1400, 690, 92, "#fff3d1")
    for y, a, l, p, c in ((790, 60, 1300, .8, "#c9567d"), (870, 56, 1000, 2.6, "#8f3b7a"),
                          (950, 46, 1250, 4.4, "#5c2c68"), (1020, 32, 900, 5.6, "#331d4b")):
        out += path(wave(y, a, l, p), c)
    for x, y in scatter(4, 46, 60, lambda x, y: y < 330):
        out += circle(x, y, 1.6 + (x * 7 % 3) * .7, "#fff", opacity=.65)
    return out


@background
def _09_indigo_wagara():
    # seigaiha (blue sea waves), kept to two corners
    cell = ""
    for r, c in ((60, "#2d4a86"), (46, "#1c3263"), (32, "#2d4a86"), (18, "#1c3263")):
        cell += circle(0, 0, r, c, stroke="#c9b27a", stroke_width=1.6)
    out = f'<defs>{lin("b", [(0, "#1a2c58"), (1, "#111d3d")], 0, 0, 1, 1)}<g id="s">{cell}</g>'
    out += f'<clipPath id="c1"><path d="{blob(300, 1010, 480, 41, sx=1.35)}"/></clipPath>'
    out += f'<clipPath id="c2"><path d="{blob(1650, 50, 430, 18, sx=1.3)}"/></clipPath></defs>'
    out += rect(0, 0, W, H, "url(#b)")
    rows = "".join(f'<use xlink:href="#s" x="{x*120 + (r % 2)*60}" y="{r*30}"/>'
                   for r in range(-1, 41) for x in range(0, 18))
    out += group(rows, clip_path="url(#c1)") + group(rows, clip_path="url(#c2)")
    for x, y, s in ((1180, 90, 5), (1290, 420, 4), (700, 960, 5), (860, 1010, 3), (380, 420, 4), (1560, 560, 5)):
        out += circle(x, y, s, "#d8c08a")
    return out


@background
def _10_gold_arcs():
    out = f'<defs>{rad("b", [(0, "#26262b"), (1, "#111114")], .5, .45, .75)}'
    out += lin("g", [(0, "#f6e3a8"), (.5, "#c99b45"), (1, "#8d6424")], 0, 0, 1, 1) + "</defs>"
    out += rect(0, 0, W, H, "url(#b)")
    for cx, cy in ((240, 0), (1680, 1080)):
        for i in range(9):
            out += circle(cx, cy, 90 + i * 46, stroke="url(#g)", stroke_width=5 if i % 3 == 0 else 1.8,
                          opacity=round(1 - i * .085, 2))
    return out


# -------------------------------------------------------------------- pop

def confetti(seed, n, colours, keep, size=1.0, gap=66):
    rnd = random.Random(seed)
    out = ""
    for x, y in scatter(seed, n, gap, keep):
        c, k, a = rnd.choice(colours), rnd.randrange(5), rnd.uniform(0, 360)
        s = size * rnd.uniform(.8, 1.25)
        shape = (circle(0, 0, 11, c), rect(-15, -6, 30, 12, c, rx=3),
                 star(17, .5, 5, c, 4), path("M-24,0Q-12,-18 0,0T24,0", stroke=c, stroke_width=7, stroke_linecap="round"),
                 path("M0,-14L13,10L-13,10z", c, stroke=c, stroke_width=4, stroke_linejoin="round"))[k]
        out += at(x, y, shape, a, s)
    return out


@background
def _11_confetti():
    return (rect(0, 0, W, H, "#fffaf0")
            + confetti(7, 150, ["#ff5d8f", "#ffb703", "#21c4b5", "#4d7cff", "#9b5de5", "#ff7b3d"],
                       lambda x, y: border(x, y, .74, .70), 1.25, 74))


@background
def _12_memphis():
    out = rect(0, 0, W, H, "#ffd23f")
    out += path(blob(290, 90, 380, 15, sx=1.2), "#ff6b9d") + path(blob(1660, 1000, 420, 27, sx=1.15), "#3ec6e0")
    out += path(blob(1610, 70, 220, 9), "#7b5cff") + path(blob(330, 1020, 240, 33), "#ff8a3d")
    dots = "".join(circle(x * 34, y * 34, 6, "#1d1d3b") for x in range(8) for y in range(6))
    out += at(330, 10, dots, -4) + at(1400, 850, dots, 10)
    zig = "M0,0" + "".join(f"L{(i+1)*34},{-34 if i % 2 == 0 else 0}" for i in range(9))
    line = dict(stroke_width=11, stroke_linejoin="round", stroke_linecap="round")
    out += at(1330, 110, path(zig, stroke="#1d1d3b", **line), 8) + at(470, 1010, path(zig, stroke="#1d1d3b", **line), -6)
    out += at(300, 560, path("M0,0q28,-52 56,0t56,0t56,0", stroke="#fff", **line), 80)
    out += at(1630, 420, path("M0,0q28,-52 56,0t56,0t56,0", stroke="#fff", **line), 96)
    for x, y, r in ((600, 60, 24), (1210, 1010, 26), (1690, 620, 18), (255, 800, 18)):
        out += circle(x, y, r, stroke="#1d1d3b", stroke_width=9)
    out += at(1290, 290, star(26, .5, 5, "#fff", 8), 12) + at(880, 1020, star(28, .5, 5, "#ff6b9d", 8), -10)
    return out


@background
def _13_sunburst():
    out = f'<defs>{rad("v", [(0, "#fff", .55), (.55, "#fff", .12), (1, "#fff", 0)])}</defs>' + rect(0, 0, W, H, "#29b6f6")
    for i in range(18):
        a, b = 2 * math.pi * i / 18, 2 * math.pi * (i + .5) / 18
        out += path(f"M960,540L{f(960+1400*math.cos(a))},{f(540+1400*math.sin(a))}"
                    f"L{f(960+1400*math.cos(b))},{f(540+1400*math.sin(b))}z", "#4fc6fb")
    out += '<ellipse cx="960" cy="540" rx="900" ry="620" fill="url(#v)"/>'
    for gx in range(0, 66):
        for gy in range(0, 38):
            x, y = gx * 30 + (gy % 2) * 15, gy * 30
            for cx, cy, c in ((240, 1080, "#ffeb3b"), (1680, 0, "#ff5fa2")):
                r = 15.5 * (1 - math.hypot(x - cx, y - cy) / 560)
                if r > 1.5:
                    out += circle(x, y, r, c)
    return out


@background
def _14_retro_stripes():
    out = rect(0, 0, W, H, "#fff1d6")
    cols = ["#264653", "#2a9d8f", "#e9c46a", "#f4a261", "#e76f51"]
    for i, c in enumerate(cols):
        r = 470 - i * 52
        out += circle(290, 1120, r, c)
        out += path(f"M{1290+i*52},-60V{170}A{400-i*52+110},{400-i*52+110} 0 0 0 {1290+i*52+400-i*52+110},{170+400-i*52+110}H2000",
                    stroke=c, stroke_width=53)
    return out + circle(290, 1120, 210, "#fff1d6")


def cloud(s, fill="#fff", **kw):
    c = (circle(0, 0, 62, fill) + circle(72, -34, 82, fill) + circle(164, -12, 68, fill)
         + circle(228, 14, 46, fill) + rect(-62, 0, 336, 62, fill, rx=31))
    return group(c, transform=f"scale({s})", **kw)


@background
def _15_candy_sky():
    out = f'<defs>{lin("b", [(0, "#8fd8ff"), (.6, "#cdeeff"), (1, "#ffe3f1")])}</defs>' + rect(0, 0, W, H, "url(#b)")
    for i, c in enumerate(["#ff8fb1", "#ffb97a", "#ffe27a", "#9be59b", "#8ecbff", "#c3a6ff"]):
        out += circle(1560, 1010, 470 - i * 34, stroke=c, stroke_width=35, opacity=.9)
    for x, y, s, o in ((270, 190, 1.15, 1), (1370, 170, 1.0, .95), (700, 80, .5, .8), (1120, 60, .42, .75),
                       (1700, 420, .6, .8), (200, 560, .55, .8)):
        out += at(x, y, cloud(s, opacity=o))
    for x, y, s in ((60, 1010, 1.9), (480, 1060, 1.6), (900, 1090, 1.5), (1180, 1070, 1.6), (1560, 1040, 2.0)):
        out += at(x, y, cloud(s))
    for x, y, r in ((560, 250, 20), (1260, 330, 16), (330, 400, 14), (880, 170, 13), (1640, 300, 18), (400, 790, 18)):
        out += at(x, y, star(r, .5, 5, "#ffe066", 8), x % 40 - 20)
    return out


@background
def _16_bubbles():
    rnd = random.Random(12)
    out = f'<defs>{lin("b", [(0, "#7f7bff"), (.5, "#b57bff"), (1, "#ff8fc7")], 0, 0, 1, 1)}'
    out += rad("bb", [(0, "#fff", 0), (.72, "#fff", .06), (.93, "#fff", .32), (1, "#fff", .55)]) + "</defs>"
    out += rect(0, 0, W, H, "url(#b)") + glows([(960, 520, 900, 520, "#ffffff", .22)])
    for x, y in scatter(12, 52, 118, lambda x, y: border(x, y, .7, .62)):
        r = rnd.uniform(22, 92)
        out += circle(x, y, r, "url(#bb)")
        out += f'<ellipse cx="{f(x-r*.38)}" cy="{f(y-r*.45)}" rx="{f(r*.2)}" ry="{f(r*.11)}" fill="#fff" opacity=".8" transform="rotate(-38 {f(x-r*.38)} {f(y-r*.45)})"/>'
    return out


@background
def _17_daisies():
    out = rect(0, 0, W, H, "#bfe8d4")
    for gx in range(16):
        for gy in range(9):
            if (gx + gy) % 2:
                out += rect(gx * 120, gy * 120, 120, 120, "#cdf0de")
    for (x, y), r in (((300, 130), 150), ((560, 30), 92), ((150, 400), 104), ((1630, 940), 160), ((1370, 1050), 100),
                      ((1790, 690), 110), ((1650, 90), 112), ((1880, 250), 84), ((280, 960), 116), ((70, 760), 84),
                      ((520, 1060), 74), ((1400, 20), 66)):
        out += at(x, y, petal_flower(r, 8, "#fffdf6", "#ffc93c", .24, .27), x % 45)
    return out


def balloon(s, c, tail=330):
    return (path(f"M0,{f(s*1.24)}q{f(-s*.3)},{tail*.3} 0,{tail*.6}t0,{tail*.5}", stroke="#8a7f8d", stroke_width=3, opacity=.7)
            + f'<ellipse cx="0" cy="0" rx="{f(s)}" ry="{f(s*1.2)}" fill="{c}"/>'
            + path(f"M{f(-s*.13)},{f(s*1.33)}L0,{f(s*1.16)}L{f(s*.13)},{f(s*1.33)}z", c, stroke=c, stroke_width=4, stroke_linejoin="round")
            + f'<ellipse cx="{f(-s*.38)}" cy="{f(-s*.5)}" rx="{f(s*.17)}" ry="{f(s*.32)}" fill="#fff" opacity=".45" transform="rotate(28 {f(-s*.38)} {f(-s*.5)})"/>')


@background
def _18_balloons():
    out = f'<defs>{lin("b", [(0, "#fff7ea"), (1, "#ffe6e6")])}</defs>' + rect(0, 0, W, H, "url(#b)")
    cols = ["#ff6b8b", "#ffc145", "#4cc9c0", "#6a8dff", "#b07bff"]
    # bunting
    for x0, x1, o in ((-40, 690, 0), (1960, 1230, 2)):
        pts = [(x0 + (x1 - x0) * t / 9, 200 * (1 - t / 9) ** 1.6 - 25 + 150 * (t / 9) * (1 - t / 9)) for t in range(10)]
        out += path(smooth(pts, False), stroke="#8a7f8d", stroke_width=4)
        for i in range(9):
            (ax, ay), (bx, by) = sorted((pts[i], pts[i + 1]))
            ax, bx = ax + 7, bx - 7
            out += path(f"M{f(ax)},{f(ay)}L{f(bx)},{f(by)}L{f((ax+bx)/2)},{f((ay+by)/2+82)}z", cols[(i + o) % 5],
                        stroke=cols[(i + o) % 5], stroke_width=4, stroke_linejoin="round")
    for x, y, s, c in ((140, 560, 84, 4), (330, 740, 98, 0), (215, 880, 78, 2), (1600, 720, 98, 3), (1770, 560, 86, 1),
                       (1715, 890, 80, 0)):
        out += at(x, y, balloon(s, cols[c]), (x - 960) / 120)
    return out + confetti(3, 40, cols, lambda x, y: y > 240 and border(x, y, .8, .8), .9, 90)


@background
def _19_sports():
    out = f'<defs>{lin("b", [(0, "#ff3d2e"), (1, "#ff8a00")], 0, 0, 1, 1)}</defs>' + rect(0, 0, W, H, "url(#b)")
    for gx in range(46):
        for gy in range(13):
            out += circle(260 + gx * 32, 1064 - gy * 32, 11 * (1 - gy / 13), "#ffd23f", opacity=.45)
    for x, w, c, o in ((-60, 260, "#c81d25", .9), (230, 90, "#ffffff", .95), (350, 34, "#ffffff", .6),
                       (1480, 40, "#ffffff", .6), (1550, 110, "#ffffff", .95), (1690, 420, "#1b1f3b", 1)):
        out += path(f"M{x+330},-20H{x+330+w}L{x+w-60},1100H{x-60}z", c, opacity=o)
    return out


# ------------------------------------------------------ seasons, occasions

@background
def _20_sakura():
    rnd = random.Random(20)
    out = f'<defs>{lin("b", [(0, "#fff3f6"), (1, "#ffdbe6")], 0, 0, 1, 1)}</defs>' + rect(0, 0, W, H, "url(#b)")
    out += glows([(1500, 940, 800, 500, "#ffc2d6", .6), (960, 500, 700, 380, "#ffffff", .7)])
    br = dict(stroke="#8a5a52", stroke_linecap="round")
    out += path("M-20,40C200,70 380,120 640,90", stroke_width=15, **br) + path("M250,80C340,160 400,230 420,330", stroke_width=9, **br)
    out += path("M1940,1000C1740,990 1560,960 1330,1010", stroke_width=15, **br) + path("M1700,975C1620,900 1590,820 1600,730", stroke_width=9, **br)
    for cx, cy, n, sp in ((330, 110, 17, 190), (420, 310, 7, 80), (1640, 960, 17, 190), (1600, 750, 6, 80), (90, 60, 8, 110), (1860, 1010, 8, 110)):
        for _ in range(n):
            x, y = cx + rnd.gauss(0, sp * .62), cy + rnd.gauss(0, sp * .34)
            out += at(x, y, sakura(rnd.uniform(38, 66), rnd.choice(["#ffb3cb", "#ff9dbd", "#ffc9da", "#ffd9e5"]), "#e0558a"), rnd.uniform(0, 72))
    for x, y in scatter(8, 30, 120):
        r = rnd.uniform(9, 17)
        out += at(x, y, leaf(r * 2, r, "#ff9dbd"), rnd.uniform(0, 360), opacity=.7)
    return out


@background
def _21_summer_beach():
    out = SHADOW + f'<defs>{lin("b", [(0, "#4cc3f0"), (1, "#c8f1fb")])}</defs>' + rect(0, 0, W, H, "url(#b)")
    out += glows([(1500, 190, 480, 480, "#fff8d0", .8)]) + circle(1500, 190, 96, "#ffdf5e")
    for i in range(12):
        out += at(1500, 190, rect(-7, -172, 14, 46, "#ffdf5e", rx=7), i * 30)
    out += at(300, 210, cloud(.85)) + at(760, 110, cloud(.45, opacity=.9))
    for y, a, l, p, c in ((800, 20, 820, .5, "#1f9fd0"), (858, 22, 760, 2.4, "#3dbbdc"), (915, 24, 900, 4.2, "#8fe0e8")):
        out += path(wave(y, a, l, p), c)
    out += path(wave(962, 20, 1000, 1.3), "#ffffff") + path(wave(982, 20, 1000, 1.3), "#ffe2a6")
    for (x, y, c) in ((380, 1030, "#ff7f6e"), (1520, 1040, "#ff9f5a")):
        out += at(x, y, star(36, .5, 5, c, 14), 14)
    boat = path("M-70,0H74L46,34H-44z", "#fff") + path("M0,-10V-120L64,-10z", "#ff6b6b") + path("M-8,-10V-96L-54,-10z", "#fff")
    return out + at(440, 800, boat, -3)


def maple(r, fill):
    pts = []
    for deg, rr in ((0, 1), (14, .55), (30, .62), (48, .96), (62, .5), (78, .48), (98, .8), (120, .36), (150, .5), (172, .22)):
        pts.append((deg, rr))
    full = pts + [(360 - d, q) for d, q in reversed(pts) if d]
    p = " ".join(f"{f(r*q*math.sin(math.radians(d)))},{f(-r*q*math.cos(math.radians(d)))}" for d, q in full)
    return (f'<polygon points="{p}" fill="{fill}" stroke="{fill}" stroke-width="{f(r*.07)}" stroke-linejoin="round"/>'
            f'<path d="M0,{f(r*.2)}Q{f(r*.06)},{f(r*.5)} {f(r*.16)},{f(r*.78)}" stroke="{fill}" stroke-width="{f(r*.06)}" fill="none" stroke-linecap="round"/>')


@background
def _22_autumn():
    rnd = random.Random(44)
    out = f'<defs>{lin("b", [(0, "#fff6e5"), (1, "#fbdcae")], 0, 0, 1, 1)}</defs>' + rect(0, 0, W, H, "url(#b)")
    cols = ["#d1495b", "#e8703a", "#f2a541", "#b5452c", "#8f5a2a", "#f6c667"]
    for x, y in scatter(44, 74, 104, lambda x, y: border(x, y, .78, .74), 30):
        s, c, a = rnd.uniform(44, 86), rnd.choice(cols), rnd.uniform(0, 360)
        out += at(x, y, maple(s, c) if rnd.random() < .6 else leaf(s * 2, s * .75, c, "#fff3dc"), a)
    return out


def pine(h, fill, snow=None):
    out = ""
    for i, (y, w) in enumerate(((0, .5), (.24, .42), (.48, .32))):
        b = -h * y
        out += path(f"M{f(-h*w)},{f(b)}L0,{f(b-h*.5)}L{f(h*w)},{f(b)}z", fill, stroke=fill, stroke_width=f(h * .03), stroke_linejoin="round")
    if snow:
        out += path(f"M{f(-h*.13)},{f(-h*.79)}L0,{f(-h*.985)}L{f(h*.13)},{f(-h*.79)}q{f(-h*.065)},{f(h*.05)} {f(-h*.13)},0t{f(-h*.13)},0z", snow)
    return out


@background
def _23_winter():
    out = f'<defs>{lin("b", [(0, "#21406f"), (.6, "#5f93c4"), (1, "#c9e2f2")])}</defs>' + rect(0, 0, W, H, "url(#b)")
    out += glows([(520, 220, 380, 380, "#ffffff", .5)]) + circle(520, 220, 70, "#fdfcf2")
    out += path(wave(800, 44, 1500, .3), "#a9cbe4")
    for x, h in ((60, 250), (210, 330), (370, 240), (1480, 260), (1620, 350), (1780, 280), (1900, 230)):
        out += at(x, 880, pine(h, "#3b6a94", "#eaf5fc"))
    out += path(wave(880, 34, 1250, 2.4), "#dcecf7")
    for x, h in ((290, 270), (1540, 230), (1700, 250)):
        out += at(x, 985, pine(h, "#24507c", "#ffffff"))
    out += path(wave(975, 26, 1400, 4.4), "#ffffff")
    rnd = random.Random(2)
    for x, y in scatter(2, 120, 66, lambda x, y: y < 960):
        out += circle(x, y, rnd.uniform(3, 9), "#fff", opacity=round(rnd.uniform(.35, .9), 2))
    return out


@background
def _24_christmas():
    out = f'<defs>{rad("b", [(0, "#1f6b4f"), (1, "#0c3b2c")], .5, .45, .75)}</defs>' + rect(0, 0, W, H, "url(#b)")
    rnd = random.Random(24)
    for x, y in scatter(6, 70, 90):
        out += circle(x, y, rnd.uniform(2, 5), "#fff", opacity=.45)
    for x, h, c in ((90, 330, "#14543d"), (300, 430, "#2c8a64"), (480, 270, "#1c6e50"), (1460, 290, "#1c6e50"), (1640, 440, "#2c8a64"), (1830, 340, "#14543d")):
        out += at(x, 1030, pine(h, c) + at(0, -h * 1.0, star(h * .075, .5, 5, "#ffd76a", 5)))
    out += path(wave(1020, 16, 1300, 1), "#f4fbf8")
    cols = ["#ff5a5f", "#ffd76a", "#ffffff", "#6fe3c1"]
    pts = [(-40 + 2000 * t / 24, 4 + 34 * abs(math.sin(math.pi * t / 6))) for t in range(25)]
    out += path(smooth(pts, False), stroke="#08261d", stroke_width=5)
    for i, (x, y) in enumerate(pts):
        c = cols[i % 4]
        out += circle(x, y + 24, 42, c, opacity=.16) + f'<ellipse cx="{f(x)}" cy="{f(y+24)}" rx="13" ry="18" fill="{c}"/>' + rect(x - 7, y - 2, 14, 11, "#08261d", rx=3)
    return out


@background
def _25_wedding():
    out = f'<defs>{lin("b", [(0, "#ffffff"), (1, "#f6f1ea")], 0, 0, 1, 1)}{lin("g", [(0, "#e7c987"), (1, "#b08a46")], 0, 0, 1, 1)}</defs>'
    out += rect(0, 0, W, H, "url(#b)") + glows([(260, 140, 620, 460, "#f7d9d6", .7), (1660, 960, 640, 460, "#dfe8dc", .9)])
    for x, y, sgn in ((240, 0, 1), (1680, 1080, -1)):
        r0 = 0 if sgn == 1 else 180
        g = ""
        for a, l, c in ((100, 440, "#a9bda3"), (128, 400, "#c5d3bf"), (152, 420, "#8da488"), (176, 340, "#c5d3bf"), (78, 330, "#8da488")):
            g += at(0, 0, sprig(l, 7, 24, 96, c, c, 40), a)
        for a, l in ((114, 480), (166, 440)):
            g += at(0, 0, sprig(l, 9, 9, 50, "url(#g)", "#c09a55", 30), a)
        for fx, fy, r, c in ((60, 60, 92, "#fbe3e0"), (190, 30, 66, "#fff6f2"), (30, 190, 70, "#f6cfcb")):
            g += at(fx, fy, petal_flower(r, 7, c, "#e0b96c", .38, .17), fx)
        out += at(x - 240 * sgn, y, g, r0)
    return out + rect(300, 60, 1320, 960, stroke="url(#g)", stroke_width=2.5, opacity=.55)


@background
def _26_hearts():
    rnd = random.Random(26)
    out = f'<defs>{lin("b", [(0, "#ffe3ec"), (1, "#ffc4d6")], 0, 0, 1, 1)}</defs>' + rect(0, 0, W, H, "url(#b)")
    out += glows([(960, 520, 860, 480, "#ffffff", .7)])
    for x, y in scatter(26, 60, 124, lambda x, y: border(x, y, .76, .7)):
        out += at(x, y, heart(rnd.uniform(24, 74), rnd.choice(["#ff7aa2", "#ff9dbb", "#ff5c8a", "#ffb7cd", "#ffffff"]),
                              opacity=.88), rnd.uniform(-28, 28))
    return out


@background
def _27_travel():
    out = f'<defs>{lin("b", [(0, "#fdf3dc"), (1, "#f9e2bd")])}</defs>' + rect(0, 0, W, H, "url(#b)")
    for cx, cy in ((1520, 250),):
        out += circle(cx, cy, 130, stroke="#e2a15c", stroke_width=5) + circle(cx, cy, 104, stroke="#e2a15c", stroke_width=2)
        for i in range(8):
            l = 122 if i % 2 == 0 else 70
            out += at(cx, cy, path(f"M0,{-l}L15,0L-15,0z", "#e2744a" if i == 0 else "#2f6f7e" if i % 2 == 0 else "#e2a15c"), i * 45)
    out += path("M300,300C310,170 360,120 440,104", stroke="#2f6f7e", stroke_width=7, stroke_dasharray="2 24", stroke_linecap="round")
    plane = path("M62,0C62,-9 44,-11 26,-11L-10,-58H-26L-10,-11H-36L-52,-28H-64L-54,0L-64,28H-52L-36,11H-10L-26,58H-10L26,11C44,11 62,9 62,0z", "#2f6f7e")
    out += at(510, 88, plane, -14, 1.0)
    out += at(300, 320, path("M0,0C-52,-62 -46,-118 0,-118S52,-62 0,0z", "#e2744a") + circle(0, -76, 18, "#fdf3dc"))
    for d, c in (("M-20,1100L330,690L600,1100z", "#79a9a6"), ("M240,1100L560,790L840,1100z", "#5c9491"),
                 ("M1120,1100L1470,760L1760,1100z", "#5c9491"), ("M1420,1100L1720,670L2050,1100z", "#79a9a6")):
        out += path(d, c)
    out += path("M330,690L262,770L302,800L336,764L372,804L398,793z", "#fffaf0") + path("M1720,670L1650,770L1692,800L1726,758L1762,802L1788,768z", "#fffaf0")
    return out + path(wave(985, 24, 1100, .7), "#2f6f7e") + path(wave(1030, 18, 900, 2.9), "#225563")


@background
def _28_cinema():
    out = rect(0, 0, W, H, "#15090d") + glows([(960, 420, 900, 620, "#7d1128", .95)])
    folds = ""
    for i in range(7):
        for side in (0, 1):
            x = i * 62 - 40 if side == 0 else W - (i * 62 - 40) - 62
            folds += rect(x, -10, 62, 1100, "url(#fo)")
    out += f'<defs>{lin("fo", [(0, "#5c0a1c"), (.45, "#c2203f"), (.62, "#a31733"), (1, "#4a0716")], 0, 0, 1, 0)}{lin("fl", [(0, "#3a1a10"), (1, "#1b0b08")])}</defs>'
    out += folds
    for i in range(16):
        x = i * 122 - 20
        out += path(f"M{x},-20h122v62q-61,58 -122,0z", "url(#fo)") + path(f"M{x},42q61,58 122,0", stroke="#e3b65b", stroke_width=9)
    out += rect(0, 985, W, 95, "url(#fl)") + rect(0, 981, W, 6, "#e3b65b", opacity=.8)
    return out + '<ellipse cx="960" cy="1030" rx="560" ry="34" fill="#ffdf9e" opacity=".16"/>'


# ----------------------------------------------------------------- output

def render(name):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'width="{W}" height="{H}" viewBox="0 0 {W} {H}">{BACKGROUNDS[name]()}</svg>')
    with tempfile.TemporaryDirectory() as tmp:
        src, png = Path(tmp) / "bg.svg", Path(tmp) / "bg.png"
        src.write_text(svg, encoding="utf-8")
        subprocess.run(["rsvg-convert", "-o", png, src], check=True)
        # 4:4:4 would be wasted: DVDs have 4:2:0
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", png, "-pix_fmt", "yuvj420p", "-q:v", "2",
                        OUT / f"{name}.jpg"], check=True)


if __name__ == "__main__":
    for n in sys.argv[1:] or BACKGROUNDS:
        render(n)
        print(n)
