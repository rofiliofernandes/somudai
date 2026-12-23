#!/usr/bin/env python3
"""Draws Somudai's artwork: Goa from above, always with people in it.

Writes the Welcome shorelines and one picture per matter to assets/art/, and
the email header and logo to public/email/. Drawn in code, so nothing here is
a photo of a real event. Photos uploaded for a post or matter always win.

    pip install cairocffi pillow numpy
    python3 scripts/make-art.py
"""
import math
import os
import random

import cairocffi as cairo
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ART = os.path.join(ROOT, 'assets', 'art')
EMAIL = os.path.join(ROOT, 'public', 'email')
PAGE = '#FAFAF8'  # colors.bg

SHIRTS = ['#F6F1E4', '#E9A93A', '#C6492F', '#1E6E73', '#2E4B7A', '#E58A8F', '#2F7D4F', '#F6F1E4', '#D9672E', '#7A3B5E']
SKIN = ['#8A5A3C', '#6E452E', '#A06B48', '#59382A']
HAIR = ['#1D1715', '#2A1F1A', '#15110F', '#4A4642']
SUN = (0.80, 0.60)  # the way shadows fall

rgb = lambda h: tuple(int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


# ---------------------------------------------------------------- ground

def noise(w, h, cx, cy, seed, octaves=3):
    """Soft noise in about -1..1; cx and cy are blob sizes in pixels."""
    r = np.random.default_rng(seed)
    out, amp, total = np.zeros((h, w), np.float32), 1.0, 0.0
    for _ in range(octaves):
        gw, gh = max(2, int(w / cx) + 2), max(2, int(h / cy) + 2)
        g = Image.fromarray(r.uniform(-1, 1, (gh, gw)).astype(np.float32), 'F')
        out += amp * np.asarray(g.resize((w, h), Image.BICUBIC))
        total += amp
        amp *= 0.5
        cx, cy = max(2, cx / 2), max(2, cy / 2)
    return out / total * 1.6


def ramp(d, stops):
    xs = [s[0] for s in stops]
    cols = np.array([rgb(s[1]) for s in stops], np.float32)
    return np.stack([np.interp(d, xs, cols[:, i]) for i in range(3)], -1).astype(np.float32)


def mix(img, col, a):
    a = np.clip(a, 0, 1)[..., None]
    return img * (1 - a) + np.array(rgb(col), np.float32) * a


# ---------------------------------------------------------------- drawing

class Scene:
    """A painted ground, a soft shadow layer, and crisp shapes on top."""

    def __init__(self, ground):
        self.ground = ground
        self.h, self.w = ground.shape[:2]
        self.surfaces = [cairo.ImageSurface(cairo.FORMAT_ARGB32, self.w, self.h) for _ in range(2)]
        self.s, self.c = (cairo.Context(x) for x in self.surfaces)
        for c in (self.s, self.c):
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_line_join(cairo.LINE_JOIN_ROUND)
        self.s.set_source_rgba(0, 0, 0, 1)

    def col(self, hexcol, a=1.0):
        r, g, b = rgb(hexcol)
        self.c.set_source_rgba(r / 255, g / 255, b / 255, a)

    def dot(self, x, y, r, col, a=1.0):
        self.col(col, a)
        self.c.arc(x, y, r, 0, 2 * math.pi)
        self.c.fill()

    def poly(self, pts, col, a=1.0):
        self.col(col, a)
        self.c.move_to(*pts[0])
        for p in pts[1:]:
            self.c.line_to(*p)
        self.c.close_path()
        self.c.fill()

    def line(self, pts, width, col, a=1.0):
        self.col(col, a)
        self.c.set_line_width(width)
        self.c.move_to(*pts[0])
        for p in pts[1:]:
            self.c.line_to(*p)
        self.c.stroke()

    def shadow_line(self, a, b, width):
        self.s.set_line_width(width)
        self.s.move_to(*a)
        self.s.line_to(*b)
        self.s.stroke()

    def shadow_poly(self, pts, drop):
        """The shape swept along the sun's direction."""
        for k in range(0, int(drop) + 1, 2):
            self.s.move_to(pts[0][0] + SUN[0] * k, pts[0][1] + SUN[1] * k)
            for p in pts[1:]:
                self.s.line_to(p[0] + SUN[0] * k, p[1] + SUN[1] * k)
            self.s.close_path()
            self.s.fill()

    def person(self, x, y, face, z, shirt=None, long=2.3):
        """Someone from above: shoulders across `face`, head, long shadow."""
        shirt = shirt or RND.choice(SHIRTS)
        self.shadow_line((x, y), (x + SUN[0] * z * long, y + SUN[1] * z * long), z * 0.42)
        hx, hy = x + SUN[0] * z * long, y + SUN[1] * z * long
        self.s.arc(hx + SUN[0] * z * .25, hy + SUN[1] * z * .25, z * 0.25, 0, 2 * math.pi)
        self.s.fill()
        c = self.c
        c.save()
        c.translate(x, y)
        c.rotate(face)
        c.save()
        c.scale(1, 0.56)
        self.col(shirt)
        c.arc(0, 0, z * 0.5, 0, 2 * math.pi)
        c.fill()
        c.restore()
        c.restore()
        self.dot(x - z * .03, y - z * .03, z * 0.235, RND.choice(HAIR))

    def arms(self, a, b, z):
        """Two people holding hands."""
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + z * 0.1
        self.shadow_line((a[0] + SUN[0] * z, a[1] + SUN[1] * z), (b[0] + SUN[0] * z, b[1] + SUN[1] * z), z * 0.12)
        self.line([a, (mx, my), b], z * 0.17, RND.choice(SKIN))

    def tree(self, x, y, r, base='#2C6A45', lift=0.9):
        """A round canopy: a clump of leaves, lit from the top left."""
        self.s.arc(x + SUN[0] * r * lift, y + SUN[1] * r * lift, r, 0, 2 * math.pi)
        self.s.fill()
        b = np.array(rgb(base), float)
        shade = lambda k: '#%02x%02x%02x' % tuple(int(v) for v in np.clip(b * k + (k > 1) * 14 * (k - 1) * 4, 0, 255))
        for i in range(9):
            t = i / 9 * 2 * math.pi + RND.random()
            self.dot(x + math.cos(t) * r * .62, y + math.sin(t) * r * .62, r * RND.uniform(.36, .5), shade(.82))
        self.dot(x, y, r * .8, shade(.95))
        for i in range(26):
            t, q = RND.uniform(0, 2 * math.pi), math.sqrt(RND.random()) * r * .78
            px, py = x + math.cos(t) * q, y + math.sin(t) * q
            lit = -((px - x) * SUN[0] + (py - y) * SUN[1]) / r
            self.dot(px, py, r * RND.uniform(.13, .24), shade(1.0 + lit * .42), .9)

    def palm(self, x, y, r, col='#2F7048'):
        """A coconut palm crown from above."""
        n, off = 11, RND.random()
        for ctx, ox, oy in ((self.s, SUN[0] * r * 1.0, SUN[1] * r * 1.0), (self.c, 0, 0)):
            for i in range(n):
                t = (i + off) / n * 2 * math.pi
                L = r * (0.86 + 0.2 * ((i * 7) % 5) / 5)
                bend = 0.34
                tip = (x + ox + math.cos(t + bend) * L, y + oy + math.sin(t + bend) * L)
                for side, tone in ((1, col), (-1, '#4C9462')):
                    if ctx is self.c:
                        self.col(tone)
                    m = (x + ox + math.cos(t + bend * .3 + side * .2) * L * .6, y + oy + math.sin(t + bend * .3 + side * .2) * L * .6)
                    ctx.move_to(x + ox, y + oy)
                    ctx.curve_to(*m, *m, *tip)
                    q = (x + ox + math.cos(t + bend * .35) * L * .55, y + oy + math.sin(t + bend * .35) * L * .55)
                    ctx.curve_to(*q, *q, x + ox, y + oy)
                    ctx.fill()
        self.dot(x, y, r * .1, '#7C5A35')

    def boat(self, x, y, angle, L, hull='#C6492F', crew=2):
        """A Goan fishing canoe with its outrigger."""
        c = self.c
        place = lambda u, v: (x + math.cos(angle) * u - math.sin(angle) * v, y + math.sin(angle) * u + math.cos(angle) * v)
        for ctx, dx, dy in ((self.s, SUN[0] * L * .09, SUN[1] * L * .09), (c, 0, 0)):
            for grow, col in ((1, '#F6F1E4'), (.88, hull), (.66, '#5B3A28')):
                if ctx is c:
                    self.col(col)
                elif grow < 1:
                    continue
                a, b = place(-L / 2 * grow, 0), place(L / 2 * grow, 0)
                p, q = place(0, -L * .15 * grow), place(0, L * .15 * grow)
                ctx.move_to(a[0] + dx, a[1] + dy)
                ctx.curve_to(p[0] + dx, p[1] + dy, p[0] + dx, p[1] + dy, b[0] + dx, b[1] + dy)
                ctx.curve_to(q[0] + dx, q[1] + dy, q[0] + dx, q[1] + dy, a[0] + dx, a[1] + dy)
                ctx.fill()
        for u in (-.18, .18):
            self.line([place(L * u, 0), place(L * u, L * .3)], L * .018, '#8A6A47')
        self.line([place(-L * .32, L * .3), place(L * .32, L * .3)], L * .035, '#D9B98A')
        for i in range(crew):
            self.person(*place(L * (-.17 + .3 * i), 0), angle + math.pi / 2, L * .15, long=.5)

    def roof(self, x, y, w, h, base='#B9583A', drop=34):
        """A tiled hip roof."""
        self.shadow_poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], drop)
        k = min(w, h) / 2
        a, b = ((x + k, y + h / 2), (x + w - k, y + h / 2)) if w >= h else ((x + w / 2, y + k), (x + w / 2, y + h - k))
        tone = lambda f: '#%02x%02x%02x' % tuple(int(min(255, v * f)) for v in rgb(base))
        tl, tr, br, bl = (x, y), (x + w, y), (x + w, y + h), (x, y + h)
        faces = [([tl, tr, b, a], 1.16), ([bl, br, b, a], .82), ([tl, bl, a], 1.05), ([tr, br, b], .72)] if w >= h else \
                [([tl, bl, b, a], 1.12), ([tr, br, b, a], .78), ([tl, tr, a], 1.2), ([bl, br, b], .84)]
        for pts, f in faces:
            self.poly(pts, tone(f))
        # tile rows
        self.c.save()
        self.c.rectangle(x, y, w, h)
        self.c.clip()
        step = 9
        for i in range(1, int(k / step) + 1):
            o = i * step
            self.col(tone(.6), .28)
            self.c.set_line_width(1.6)
            self.c.rectangle(x + o, y + o, max(0, w - 2 * o), max(0, h - 2 * o))
            self.c.stroke()
        self.c.restore()
        for p, q in ((tl, a), (bl, a if w >= h else b), (tr, b if w >= h else a), (br, b), (a, b)):
            self.line([p, q], 4, tone(1.32), .9)

    def image(self, shade=0.36, grain=2.4, blur=1.6):
        def arr(s):
            return np.frombuffer(s.get_data(), np.uint8).reshape(self.h, self.w, 4)
        sh = Image.fromarray(arr(self.surfaces[0])[..., 3]).filter(ImageFilter.GaussianBlur(blur))
        sh = np.asarray(sh, np.float32)[..., None] / 255 * shade
        img = self.ground * (1 - sh) + np.array([22, 40, 66], np.float32) * sh
        top = arr(self.surfaces[1]).astype(np.float32)
        img = img * (1 - top[..., 3:] / 255) + top[..., 2::-1]
        img += np.random.default_rng(3).normal(0, grain, (self.h, self.w, 1)).astype(np.float32)
        return img


def save(img, path, quality=84):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(path, 'JPEG', quality=quality, progressive=True)
    print(os.path.relpath(path, ROOT), os.path.getsize(path) // 1024, 'KB')


# ---------------------------------------------------------------- shoreline

def shoreline(w, h, side, shore_at, unit, gap_at, boats, fade, seed=11, palms=()):
    """Sea on one side ('top' or 'left'), sand on the other, people hand in
    hand along the water, and two more on their way to fill the gap."""
    along, across = (w, h) if side == 'top' else (h, w)
    t = np.arange(along) / unit
    curve = shore_at * across + unit * (46 * np.sin(t / 235 + .6) + 20 * np.sin(t / 92 + 2.1))
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = (y, x.astype(int)) if side == 'top' else (x, y.astype(int))
    stretch = (lambda a, b: (a, b)) if side == 'top' else (lambda a, b: (b, a))
    n = lambda a, b, s, o=3: noise(w, h, *(max(3, q * unit) for q in stretch(a, b)), seed + s, o)
    d = (u - curve[v]) / unit + 9 * n(90, 60, 1)

    img = ramp(d, [(-900, '#0C4453'), (-560, '#115866'), (-330, '#1C7880'), (-170, '#3C9F9E'), (-75, '#7CC7BA'),
                   (-18, '#BFE3D3'), (0, '#CDB48C'), (30, '#D6BF99'), (95, '#E8D8BB'), (330, '#F0E6D2')])
    sea = smooth(6, -14, d)
    img *= 1 + (.05 * n(130, 16, 2) + .035 * n(40, 7, 3))[..., None] * sea[..., None]
    img *= 1 + (.022 * n(60, 60, 4) + .014 * n(9, 9, 5, 2))[..., None] * (1 - sea)[..., None]
    lace = np.abs(n(26, 18, 6, 3))
    # rows of breaking waves, then the wash at the edge
    for at, thick, wob, s, strength in ((-440, 9, 40, 20, .55), (-275, 13, 34, 21, .8), (-128, 17, 24, 22, .95)):
        e = d - at + wob * n(260, 200, s, 2)
        there = smooth(-.35, .25, n(300, 400, s + 5, 2))
        crest = np.exp(-np.abs(e) / thick) * (e < 0) + smooth(7, 0, e) * (e >= 0)
        trail = smooth(-95, -8, e) * (e < 0) * smooth(.17, .02, lace) * .6
        img = mix(img, '#F5FAF5', np.maximum(crest, trail) * there * strength)
    img = mix(img, '#FBFDF9', smooth(-52, -10, d) * (d < 3) * np.maximum(smooth(.20, .03, lace), smooth(-13, -3, d)) * .95)
    img = mix(img, '#B2966B', smooth(2, 6, d) * smooth(46, 12, d) * .35)

    sc = Scene(img)
    at = lambda s, off: (s, curve[int(np.clip(s, 0, along - 1))] + off * unit) if side == 'top' else \
                        (curve[int(np.clip(s, 0, along - 1))] + off * unit, s)
    z, step = 27 * unit, 31 * unit
    prev, s, jitter = None, -step / 2, random.Random(5)
    while s < along + step:
        if abs(s / along - gap_at) * along < step * .95:
            if prev:
                sc.person(*prev[0], prev[1], z)
            prev = None
        else:
            p = at(s, 74 + jitter.uniform(-3, 3))
            q = at(s + 4, 74)
            face = math.atan2(q[1] - at(s - 4, 74)[1], q[0] - at(s - 4, 74)[0])
            if prev:
                sc.arms(prev[0], p, z)
                sc.person(*prev[0], prev[1], z)
            prev = (p, face)
            s += step * jitter.uniform(.94, 1.06)
            continue
        s += step
    if prev:
        sc.person(*prev[0], prev[1], z)
    base = 0 if side == 'top' else math.pi / 2
    for ds, off, turn in ((-12, 132, .5), (26, 158, .35), (150, 190, -.2), (176, 196, -.2), (-250, 178, .3)):
        sc.person(*at(gap_at * along + ds * unit, off), base + turn, z * (.8 if ds == 26 else 1))
    for bs, bo, ang, L in boats:
        sc.boat(*at(bs * along, bo), ang, L * unit)
    for ps, po, r in palms:
        sc.palm(*at(ps * along, po), r * unit)
    out = sc.image()
    far = u / across
    return mix(out, PAGE, smooth(fade[0], fade[1], far))


# ---------------------------------------------------------------- more Welcome scenes

class Place:
    """A Welcome scene laid out once and drawn twice: page at the bottom
    ('top': phones) or on the right ('left': wide screens).

    Positions are (s, d): s runs along the page edge from the middle, d runs
    towards the page, with 0 at the heart of the picture. The far corner
    (lowest s and d) sits behind the white logo, so it is kept dark.
    """

    def __init__(self, side, seed):
        self.side, self.seed = side, seed
        self.w, self.h, self.k, self.focus, self.fade = \
            (1300, 1500, 1.28, .53, (.78, .985)) if side == 'top' else (1700, 1700, 1.25, .56, (.76, .99))
        along, self.across = (self.w, self.h) if side == 'top' else (self.h, self.w)
        self.mid, self.zero = along / 2, self.focus * self.across
        y, x = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        a, b = (x, y) if side == 'top' else (y, x)
        self.S, self.D, self.far = (a - self.mid) / self.k, (b - self.zero) / self.k, b / self.across
        self.smax, self.dmin = self.mid / self.k, -self.zero / self.k

    def at(self, s, d):
        a, b = self.mid + s * self.k, self.zero + d * self.k
        return (a, b) if self.side == 'top' else (b, a)

    def turn(self, angle):
        """An angle measured from the s axis, in picture terms."""
        return angle if self.side == 'top' else math.pi / 2 - angle

    def noise(self, along, across, seed, octaves=3):
        a, b = max(3, along * self.k), max(3, across * self.k)
        return noise(self.w, self.h, *((a, b) if self.side == 'top' else (b, a)), self.seed * 100 + seed, octaves)

    def box(self, s, d, ls, ld):
        x, y = self.at(s, d)
        return (x, y, ls * self.k, ld * self.k) if self.side == 'top' else (x, y, ld * self.k, ls * self.k)

    def start(self, img):
        self.sc = Scene(img)
        return self.sc

    def person(self, s, d, face=0.0, z=27, **kw):
        self.sc.person(*self.at(s, d), self.turn(face), z * self.k, **kw)

    def tree(self, s, d, r, col=None, lift=.5):
        self.sc.tree(*self.at(s, d), r * self.k, col or RND.choice(['#2C6A45', '#37784A', '#1F5A40', '#3B7D4A']), lift)

    def grove(self, inside, n, r=(26, 50), cols=('#2C6A45', '#37784A', '#1F5A40', '#24603F')):
        pts = [(RND.uniform(-self.smax - 20, self.smax + 20), RND.uniform(self.dmin - 20, 420)) for _ in range(n)]
        for s, d in sorted(pts, key=lambda q: q[1]):
            if inside(s, d):
                self.tree(s, d, RND.uniform(*r), RND.choice(cols))

    def shade_logo(self):
        """Dark trees behind the logo, following its shape on each layout."""
        ls, ld = (400, 120) if self.side == 'top' else (128, 330)
        pts = [(s, d) for s in np.arange(0, ls + 1, 34) for d in np.arange(0, ld + 1, 34)]
        for s, d in sorted(pts, key=lambda q: q[1]):
            over = max(0, s / ls - .75, d / ld - .75)
            self.tree(-self.smax + s + RND.uniform(-9, 9), self.dmin + d + RND.uniform(-9, 9),
                      RND.uniform(38, 50) * (1 - over * .7), RND.choice(['#1F5A40', '#1B4F39', '#24603F']))

    def finish(self):
        img = self.sc.image()
        corner = np.hypot((self.S + self.smax) / 420, (self.D - self.dmin) / 230)
        img *= (1 - .42 * smooth(1.0, .15, corner))[..., None]
        return mix(img, PAGE, smooth(*self.fade, self.far))


SAND = [(-1.2, '#D9C29A'), (0, '#E6D5B5'), (1.2, '#F0E5CF')]


def rampon(side):
    """The village hauling in a rampon, Goa's great shore net."""
    p = Place(side, 31)
    d = p.D - 26 * np.sin(p.S / 210 + 1.2) - 10 * np.sin(p.S / 83) + 9 * p.noise(90, 60, 1)
    img = ramp(d, [(-800, '#0D4A5C'), (-480, '#14657A'), (-280, '#238790'), (-130, '#48A9A6'), (-50, '#8FD0C2'), (-12, '#C6E7D8'),
                   (0, '#C9AE84'), (34, '#D5BC93'), (100, '#E7D5B4'), (330, '#F0E6D2')])
    sea = smooth(6, -14, d)
    img *= 1 + ((.05 * p.noise(130, 16, 2) + .035 * p.noise(40, 7, 3)) * sea + .022 * p.noise(60, 60, 4) * (1 - sea))[..., None]
    lace = np.abs(p.noise(26, 18, 6))
    for at, thick, s, strength in ((-520, 10, 20, .6), (-96, 15, 22, .85)):
        e = d - at + 28 * p.noise(260, 200, s, 2)
        there = smooth(-.3, .3, p.noise(300, 400, s + 5, 2))
        crest = np.exp(-np.abs(e) / thick) * (e < 0) + smooth(7, 0, e) * (e >= 0)
        img = mix(img, '#F5FAF5', np.maximum(crest, smooth(-90, -8, e) * (e < 0) * smooth(.17, .02, lace) * .6) * there * strength)
    img = mix(img, '#FBFDF9', smooth(-46, -10, d) * (d < 3) * np.maximum(smooth(.20, .03, lace), smooth(-13, -3, d)) * .95)
    # inside the net the water is lighter and full of fish
    R, depth = 330, 430
    inside = np.sqrt((p.S / R) ** 2 + (np.minimum(p.D - 20, 0) / depth) ** 2)
    img = mix(img, '#A6DACB', smooth(1.0, .55, inside) * sea * .30)
    sc = p.start(img)
    arc = [(R * math.cos(t), 20 - depth * math.sin(t)) for t in np.linspace(math.pi, 0, 90)]
    for q in (.965, .93, .895):
        sc.line([p.at(s * q, 20 + (v - 20) * q) for s, v in arc], 1.6 * p.k, '#F6F1E4', .45)
    for i in range(0, 89, 2):
        (s, v) = arc[i]
        sc.line([p.at(s, v), p.at(s * .895, 20 + (v - 20) * .895)], 1.2 * p.k, '#F6F1E4', .4)
    sc.line([p.at(*q) for q in arc], 3.4 * p.k, '#F6F1E4', .95)
    for i, q in enumerate(arc):
        if i % 3 == 0:
            sc.dot(*p.at(*q), 6.2 * p.k, '#E9762E' if i % 6 else '#F6F1E4')
    for _ in range(150):
        t, q = RND.uniform(.15, math.pi - .15), math.sqrt(RND.random()) * .78
        s, v = R * q * math.cos(t), -20 - depth * q * math.sin(t)
        a = p.turn(RND.uniform(-.5, .5) + (.4 if s < 0 else -.4))
        x, y = p.at(s, v)
        sc.line([(x, y), (x + math.cos(a) * 9 * p.k, y + math.sin(a) * 9 * p.k)], 3.2 * p.k, RND.choice(['#EAF6F2', '#CFE9E4', '#5FA9A8']), .85)
    # two teams on the ropes
    for sign in (-1, 1):
        a, b = (sign * R, 18), (sign * (R - 95), 262)
        sc.line([p.at(*a), p.at(*b)], 4.5 * p.k, '#8A6A47')
        for i in range(12):
            t = .10 + i * .076
            side_step = 9 if i % 2 else -9
            p.person(a[0] + (b[0] - a[0]) * t + side_step, a[1] + (b[1] - a[1]) * t, sign * -.35, 29)
    for s, v, f in [(-30, 118, 0), (4, 124, .1), (60, 176, .4), (-92, 190, -.3), (-70, 206, -.3)]:
        p.person(s, v, f, 27 if v != 206 else 21)
    sc.boat(*p.at(40, -520), p.turn(.12), 170 * p.k, '#2F7D4F', 2)
    sc.boat(*p.at(-425, -190), p.turn(1.1), 130 * p.k, '#E9A93A', 2)
    return p.finish()


def paddies(side):
    """Planting rice, row by row."""
    p = Place(side, 32)
    q = p.D + 44 * np.sin(p.S / 205 + .4) + 17 * np.sin(p.S / 78 + 1)
    band, edge = 104, 46
    row = np.floor((q - edge) / band)
    r = np.random.default_rng(12)
    shift = r.uniform(0, 260, 40)[(row + 30).astype(int).clip(0, 39)]
    wide = r.uniform(210, 330, 40)[(row + 30).astype(int).clip(0, 39)]
    cell = np.floor((p.S + 900 + shift + .25 * q) / wide)
    palette = np.array([rgb(c) for c in ['#7FAE45', '#5B9440', '#3F7E3C', '#94BC55', '#6BA144', '#2F6E3A', '#86A9A0', '#4E8B3F']], np.float32)
    pick = r.integers(0, 8, (40, 24))[(row + 30).astype(int).clip(0, 39), cell.astype(int).clip(0, 23)]
    pick = np.where(row == -1, 6, pick)  # the nearest fields are flooded for planting
    img = palette[pick]
    water = pick == 6
    img *= np.where(water, 1 + .07 * p.noise(120, 20, 1), 1 + .05 * np.sin(q / 2.6) + .06 * p.noise(50, 50, 2))[..., None]
    img = mix(img, '#DDEBE4', smooth(.35, .9, p.noise(160, 26, 5)) * water * .5)
    fq, fs = (q - edge) % band, (p.S + 900 + shift + .25 * q) % wide
    bund = np.minimum(np.minimum(fq, band - fq), np.minimum(fs, wide - fs))
    img = mix(img, '#2E4A2A', smooth(10, 3, bund) * .35)
    img = mix(img, '#B9A66B', smooth(5.5, 3.5, bund))
    near = q - edge
    path = ramp(near, [(0, '#B98A5E'), (70, '#CFA67A'), (150, '#E2C9A3'), (330, '#F0E6D2')]) * (1 + .03 * p.noise(50, 50, 7))[..., None]
    a = smooth(-3, 5, near)[..., None]
    img = img * (1 - a) + path * a
    sc = p.start(img)
    line = lambda s, off: off + edge - 44 * math.sin(s / 205 + .4) - 17 * math.sin(s / 78 + 1)
    for off in (-76, -46):
        for i in range(-14, 15):
            s = i * 50 + (25 if off == -46 else 0) + RND.uniform(-5, 5)
            if abs(s) < p.smax + 30 and not (off == -46 and 60 < s < 130):
                p.person(s, line(s, off), .05, 26, long=1.5)
        for s in np.arange(-p.smax, p.smax, 9):
            for extra in (-13, -20):
                sc.dot(*p.at(s, line(s, off + extra) + RND.uniform(-1.5, 1.5)), 2.1 * p.k, '#4E9A3E')
    for i, s in enumerate((-330, -296, -150, -118, 40, 92, 250, 284, 318)):
        p.person(s, line(s, 74 + 12 * (i % 3)), .15, 29)
        if i % 2 == 0:  # carrying bundles of seedlings
            sc.dot(*p.at(s + 11, line(s, 74 + 12 * (i % 3)) - 8), 9 * p.k, '#6FB24A')
    for _ in range(26):  # egrets
        s, d = RND.uniform(-p.smax, p.smax), RND.uniform(-480, -90)
        x, y = p.at(s, d)
        sc.line([(x, y), (x + 8 * p.k, y + 3 * p.k)], 4.4 * p.k, '#FFFFFF')
        sc.shadow_line((x + 5, y + 5), (x + 13 * p.k, y + 9 * p.k), 3 * p.k)
    p.grove(lambda s, d: d < p.dmin + 105 + 45 * math.sin(s / 90) or (s < -p.smax + 190 and d < p.dmin + 190), 420)
    for s, d, rad in [(-430, 40, 62), (440, -10, 66), (505, 62, 54), (-505, -70, 58), (300, -330, 56), (-250, -300, 52), (600, -250, 60), (-610, 60, 60)]:
        sc.palm(*p.at(s, d), rad * p.k)
    p.shade_logo()
    return p.finish()


def river(side):
    """A footbridge over a mangrove river, busy with people crossing."""
    p = Place(side, 33)
    bend = lambda s: -265 + 58 * np.sin(s / 190 + .8) + 20 * np.sin(s / 80)
    half = lambda s: 142 + 18 * np.sin(s / 130 + 2)
    d = np.abs(p.D - bend(p.S)) - half(p.S) + 9 * p.noise(70, 70, 1)
    water = ramp(d, [(-150, '#125B69'), (-80, '#21797F'), (-24, '#5FB0A6'), (0, '#9CCDBB')])
    water *= 1 + (.06 * p.noise(120, 13, 2) + .03 * p.noise(36, 7, 3))[..., None]
    land = ramp(p.D - bend(p.S) - half(p.S), [(-400, '#3F7448'), (-1, '#3F7448'), (0, '#A98C60'), (34, '#C4A77A'), (110, '#E0CBA5'), (330, '#F0E6D2')])
    land *= 1 + (.03 * p.noise(55, 55, 4))[..., None]
    a = smooth(-2, 5, d)[..., None]
    img = mix(water * (1 - a) + land * a, '#F2F8F4', np.exp(-np.abs(d + 4) / 3.5) * .55)
    sc = p.start(img)
    p.grove(lambda s, v: v < bend(s) - half(s) - 26, 640)
    b0 = 46
    top, foot = bend(b0) - half(b0) - 70, bend(b0) + half(b0) + 52
    deck = [p.at(b0 - 25, top), p.at(b0 + 25, top), p.at(b0 + 25, foot), p.at(b0 - 25, foot)]
    sc.shadow_poly(deck, 34)
    sc.poly(deck, '#B98B59')
    for v in np.arange(top, foot, 11):
        sc.line([p.at(b0 - 25, v), p.at(b0 + 25, v)], 1.7 * p.k, '#7A5532', .55)
    for e in (-25, 25):
        sc.line([p.at(b0 + e, top), p.at(b0 + e, foot)], 5 * p.k, '#F6F1E4')
        for v in np.arange(top, foot, 44):
            sc.dot(*p.at(b0 + e, v), 5 * p.k, '#8A5F38')
    for i, v in enumerate(np.arange(top + 34, foot + 6, 31)):
        p.person(b0 - 11 + 22 * (i % 2), v, 0, 27, long=1.1)
    # meeting on the near bank
    base = bend(b0) + half(b0)
    for i in range(34):
        t, rr = RND.uniform(-.1, math.pi + .1), 92 + 34 * (i % 3)
        p.person(b0 + math.cos(t) * rr * 1.5, base + 72 + abs(math.sin(t)) * rr * .8, t, 27)
    for s in range(-600, 680, 42):
        off = base * 0 + bend(s) + half(s) + 58
        if abs(s - b0) > 215 and RND.random() < .55:
            p.person(s, off + RND.uniform(-8, 22), .2, 27)
    for s, L, hull, turn in [(-250, 170, '#C6492F', .12), (300, 150, '#E9A93A', -.25), (-560, 140, '#2F7D4F', .3), (560, 150, '#2E4B7A', -.1)]:
        sc.boat(*p.at(s, bend(s) + 20), p.turn(turn), L * p.k, hull)
    for s, v, rad in [(-400, 34, 60), (-470, 92, 48), (415, 0, 64), (640, 40, 58), (-640, 20, 58)]:
        sc.palm(*p.at(s, v), rad * p.k)
    return p.finish()


def lane(side):
    """One long table outside the village houses."""
    p = Place(side, 34)
    sc = p.start(ramp(p.noise(230, 230, 1) + .3 * p.noise(28, 28, 2) + smooth(0, 300, p.D) * .8, SAND))
    tiles = ['#B9583A', '#A94F35', '#C4673F', '#B0523A', '#BE5F3C']
    d = -100.0
    n = 0
    while d > p.dmin - 260:
        deep = (190, 215, 200)[n % 3]
        s = -p.smax - 60 - 90 * (n % 2)
        while s < p.smax + 40:
            ls = RND.uniform(170, 270)
            sc.roof(*p.box(s, d - deep + RND.uniform(0, 26), ls, deep - 26), RND.choice(tiles))
            s += ls + (34 if RND.random() < .7 else 74)
        d -= deep + 46
        n += 1
    for _ in range(46):
        row = RND.choice([0, 1, 2, 3])
        p.tree(RND.uniform(-p.smax, p.smax), -92 - row * 248 + RND.uniform(-10, 14), RND.uniform(22, 38))
    L = p.smax - 60
    corners = [p.at(-L, 58), p.at(L, 58), p.at(L, 112), p.at(-L, 112)]
    sc.shadow_poly(corners, 14)
    sc.poly(corners, '#FBF7EC')
    sc.poly([p.at(-L, 79), p.at(L, 79), p.at(L, 91), p.at(-L, 91)], '#E9A93A', .92)
    count = int(2 * L / 34)
    for i in range(count):
        s = -L + 17 + i * 34
        for v, c in ((68, '#4C8A4F'), (102, '#C6492F' if i % 3 else '#4C8A4F')):
            sc.dot(*p.at(s, v), 7.5 * p.k, c)
            sc.dot(*p.at(s, v), 3.6 * p.k, '#F6E9C8')
        p.person(s, 40 + RND.uniform(-3, 3), 0, 27, long=1.3)
        if i not in (count // 2 + 2, count // 2 + 3):
            p.person(s, 131 + RND.uniform(-3, 3), 0, 27, long=1.3)
    gap = -L + 17 + (count // 2 + 2.5) * 34
    for s, v, z in [(gap - 6, 180, 28), (gap + 24, 194, 21), (-260, 196, 27), (-228, 202, 27), (330, 188, 27), (-90, -28, 27), (-58, -22, 27), (210, -34, 27)]:
        p.person(s, v, .3, z)
    p.shade_logo()
    return p.finish()


def square(side):
    """A town meeting in rings around a speaker."""
    p = Place(side, 35)
    c0 = -105
    img = ramp(p.noise(260, 260, 1) + .3 * p.noise(30, 30, 2) + smooth(0, 330, p.D) * .8, [(-1.2, '#CDBB9C'), (0, '#DCCFB6'), (1.2, '#EFE6D5')])
    rad = np.hypot(p.S, p.D - c0)
    ring = np.floor(rad / 58)
    ang = np.arctan2(p.D - c0, p.S)
    count = np.maximum(8, ring * 8)
    tile = (np.floor((ang / (2 * math.pi) + .5) * count + (ring % 2) / 2) + ring) % 2
    img *= (1 - .045 * tile)[..., None]
    joint = np.minimum(rad % 58, 58 - rad % 58)
    img = mix(img, '#A8977A', smooth(2.4, .8, joint) * .45)
    img = mix(img, '#C4673F', smooth(3, 0, np.abs(rad - 378) - 9) * .55)
    sc = p.start(img)
    x, y = p.at(0, c0)
    sc.s.arc(x + 12, y + 9, 60 * p.k, 0, 2 * math.pi)
    sc.s.fill()
    for r0, col in ((60, '#B9583A'), (50, '#E3C08C'), (47, '#EBCD9E')):
        sc.dot(x, y, r0 * p.k, col)
    p.person(4, c0, 0, 32, shirt='#F6F1E4', long=1.4)
    for r0, n, skip in ((124, 21, ()), (172, 29, (3,)), (220, 37, (8, 9)), (268, 45, (12,)), (316, 53, (15, 16, 17))):
        for i in range(n):
            if i in skip:
                continue
            t = i / n * 2 * math.pi + r0
            rr = r0 + RND.uniform(-6, 6)
            sx, sy = p.at(math.cos(t) * rr, c0 + math.sin(t) * rr)
            sc.person(sx, sy, math.atan2(sy - y, sx - x) + math.pi / 2, 27 * p.k, long=1.5)
    for s, v in [(-420, 190), (-392, 206), (410, 120), (190, 268), (216, 280), (-140, 262), (440, 214), (-560, 60), (590, 20)]:
        p.person(s, v, .3, 27)
    for s in range(-760, 800, 118):
        if s < -p.smax + 330 or abs(s) > 60:
            p.tree(s + RND.uniform(-12, 12), p.dmin + 62 + RND.uniform(-14, 14), RND.uniform(66, 84), '#24603F' if s < -300 else None)
    for s in range(-700, 760, 128):
        p.tree(s, p.dmin - 12, 76, '#1F5A40')
    for sign in (-1, 1):
        for v, r0 in ((-330, 62), (-200, 56), (-70, 60)):
            p.tree(sign * (p.smax - 34), v, r0)
    p.tree(-p.smax + 60, p.dmin + 130, 74, '#1F5A40')
    p.shade_logo()
    return p.finish()


# ---------------------------------------------------------------- matters (1200 x 900)

W, H = 1200, 900


def earth(stops, seed):
    n = noise(W, H, 260, 260, seed) + .35 * noise(W, H, 30, 30, seed + 1)
    return ramp(n, stops)


def environment():
    """Planting mangroves along a river."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    mid = 470 + 120 * np.sin(x / 210 + .5) - (x - 600) * .18
    wide = 118 + 30 * np.sin(x / 150 + 2)
    d = np.abs(y - mid) - wide + 10 * noise(W, H, 70, 70, 41)
    img = ramp(d, [(-130, '#14606B'), (-60, '#2A8689'), (-12, '#74BFB1'), (0, '#A98C60'), (26, '#B99D70'), (60, '#6E8A50'), (120, '#4C7A4C')])
    img *= 1 + (.05 * noise(W, H, 90, 14, 42))[..., None] * (d < 0)[..., None]
    sc = Scene(img)
    spots = [(RND.uniform(-20, W + 20), RND.uniform(-20, H + 20)) for _ in range(520)]
    for tx, ty in sorted(spots, key=lambda p: p[1]):
        xi = int(np.clip(tx, 0, W - 1))
        gap = abs(ty - mid[0, xi]) - wide[0, xi]
        if gap > 74:
            sc.tree(tx, ty, RND.uniform(24, 46), RND.choice(['#2C6A45', '#37784A', '#1F5A40', '#4C8A4F']), .5)
    for i in range(9):
        px = 330 + i * 62
        py = mid[0, px] + wide[0, px] + 26
        sc.person(px, py + 12, .1, 25)
        sc.tree(px + 26, py - 14, 9, '#5FA35A', .6)
    sc.boat(470, mid[0, 470] - 6, -.15, 150)
    sc.boat(880, mid[0, 880] + 20, .35, 120, '#E9A93A')
    return sc.image()


def education():
    """A lesson in the schoolyard."""
    sc = Scene(earth([(-1, '#D9B586'), (0, '#E2C295'), (1, '#EBD0A8')], 51))
    sc.roof(-60, -50, 1330, 215)
    sc.roof(-70, 100, 270, 860, '#A94F35')
    cx, cy = 690, 440
    sc.person(cx, cy - 20, 0, 36, '#F6F1E4')
    for r, n in ((130, 9), (200, 13), (270, 17)):
        for i in range(n):
            t = math.radians(12 + 156 * i / (n - 1))
            sc.person(cx + math.cos(t) * r, cy + math.sin(t) * r, t + math.pi / 2, 27, RND.choice(['#F6F1E4', '#F6F1E4', '#2E4B7A', '#DCE6EE']), 1.3)
    for i, (hx, hy) in enumerate([(0, 0), (0, 1), (-.5, 2), (.5, 2), (0, 3), (-.5, 4), (.5, 4)]):
        sc.col('#FBF6EA', .85)
        sc.c.set_line_width(4)
        sc.c.rectangle(300 + hx * 46, 300 + hy * 46, 46, 46)
        sc.c.stroke()
    sc.person(300, 540, 0, 25)
    sc.person(345, 575, .3, 25)
    sc.tree(1110, 330, 120, '#3B7D4A', .55)
    sc.tree(1130, 800, 92, '#2C6A45', .55)
    sc.tree(330, 830, 84, '#4C8A4F', .55)
    return sc.image()


def community():
    """One long table down a village lane."""
    sc = Scene(earth([(-1, '#D8BE95'), (0, '#E3CCA6'), (1, '#ECDABA')], 61))
    for x, y, w, h, c in [(-60, -70, 330, 250, '#B9583A'), (320, -90, 260, 270, '#A94F35'), (640, -60, 330, 230, '#C4673F'), (1020, -80, 280, 260, '#B0523A'),
                          (-90, 610, 300, 330, '#C4673F'), (260, 640, 310, 320, '#B9583A'), (630, 600, 250, 350, '#A94F35'), (930, 640, 340, 300, '#BE5F3C')]:
        sc.roof(x, y, w, h, c)
    table = [(150, 368), (1050, 368), (1050, 432), (150, 432)]
    sc.shadow_poly(table, 12)
    sc.poly(table, '#F6F1E4')
    sc.poly([(150, 392), (1050, 392), (1050, 408), (150, 408)], '#E9A93A', .9)
    for i in range(22):
        px = 176 + i * 40.5
        sc.dot(px, 381, 8, '#4C8A4F')
        sc.dot(px, 419, 8, '#C6492F' if i % 3 else '#4C8A4F')
        sc.person(px, 346 + RND.uniform(-4, 3), 0, 29, long=1.2)
        if i not in (13, 14):
            sc.person(px, 456 + RND.uniform(-3, 4), 0, 29, long=1.2)
    sc.person(716, 520, .3, 29)
    sc.person(752, 548, .3, 24)
    for x, y, r in [(292, 208, 50), (612, 214, 44), (996, 214, 54), (232, 588, 48), (596, 594, 40), (905, 590, 46)]:
        sc.tree(x, y, r, RND.choice(['#2C6A45', '#3B7D4A']), .6)
    return sc.image()


def civic():
    """People gathered in a circle in the town square."""
    sc = Scene(earth([(-1, '#D9CFBD'), (0, '#E3DACA'), (1, '#EBE4D6')], 71))
    cx, cy = 600, 450
    for r in range(60, 900, 60):
        sc.col('#B7A98F', .45)
        sc.c.set_line_width(2.5)
        sc.c.arc(cx, cy, r, 0, 2 * math.pi)
        sc.c.stroke()
        n = max(8, r // 10)
        for i in range(n):
            t = (i + (r // 60 % 2) / 2) / n * 2 * math.pi
            sc.line([(cx + math.cos(t) * r, cy + math.sin(t) * r), (cx + math.cos(t) * (r + 60), cy + math.sin(t) * (r + 60))], 2, '#B7A98F', .35)
    sc.dot(cx, cy, 58, '#C4673F', .9)
    sc.dot(cx, cy, 46, '#E3C08C')
    for r, n, skip in ((150, 20, ()), (212, 28, (4,)), (276, 36, (6, 7))):
        for i in range(n):
            if i in skip:
                continue
            t = i / n * 2 * math.pi + r
            sc.person(cx + math.cos(t) * (r + RND.uniform(-6, 6)), cy + math.sin(t) * (r + RND.uniform(-6, 6)), t + math.pi / 2, 28, long=1.5)
    sc.person(cx + 8, cy, .2, 32, '#F6F1E4', 1.5)
    for p in [(955, 640), (992, 668), (210, 300), (180, 620)]:
        sc.person(*p, .4, 28, long=1.5)
    for x, y, r in [(60, 70, 110), (1130, 60, 120), (70, 850, 120), (1150, 850, 105)]:
        sc.tree(x, y, r, RND.choice(['#2C6A45', '#3B7D4A']), .5)
    return sc.image()


def public_policy():
    """A safe crossing: people first, traffic waiting."""
    sc = Scene(earth([(-1, '#D3C7B0'), (0, '#DED3BE'), (1, '#E6DDCB')], 81))
    sc.poly([(0, 235), (W, 235), (W, 665), (0, 665)], '#F2ECDF')
    sc.poly([(0, 250), (W, 250), (W, 650), (0, 650)], '#4E5A63')
    for x in range(-20, W, 110):
        if not 380 < x < 790:
            sc.poly([(x, 446), (x + 60, 446), (x + 60, 454), (x, 454)], '#E9A93A')
    for i in range(8):
        yy = 262 + i * 48.5
        sc.poly([(470, yy), (730, yy), (730, yy + 28), (470, yy + 28)], '#F6F1E4')
    for x in (430, 762):
        sc.poly([(x, 262 if x > 600 else 458), (x + 9, 262 if x > 600 else 458), (x + 9, 442 if x > 600 else 640), (x, 442 if x > 600 else 640)], '#F6F1E4')

    def car(x, y, L, w, col, bus=False):
        pts = [(x, y), (x + L, y), (x + L, y + w), (x, y + w)]
        sc.shadow_poly(pts, 16)
        c = sc.c
        for inset, tone in ((0, col), (0.16, '#24323B'), (0.24, col)) if not bus else ((0, col), (.09, '#F6F1E4')):
            r = w * .24
            x0, y0, x1, y1 = x + L * inset, y + w * (inset * .55), x + L * (1 - inset), y + w * (1 - inset * .55)
            sc.col(tone)
            c.new_sub_path()
            for ax, ay, s in ((x1 - r, y0 + r, -.5), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, .5), (x0 + r, y0 + r, 1)):
                c.arc(ax, ay, r, s * math.pi, (s + .5) * math.pi)
            c.close_path()
            c.fill()
    car(120, 500, 270, 100, '#1E6E73', True)
    car(-110, 505, 180, 86, '#E9A93A')
    car(815, 306, 178, 88, '#C6492F')
    car(1045, 310, 180, 86, '#F6F1E4')
    for px, py in [(510, 300), (545, 345), (640, 322), (690, 372), (585, 410), (530, 455), (655, 460), (612, 505), (700, 540), (555, 560), (640, 600), (500, 620)]:
        sc.person(px, py, RND.uniform(-.2, .2), 32, long=1.7)
    for px, py in [(560, 205), (610, 190), (655, 212), (580, 712), (630, 700), (300, 200), (930, 720)]:
        sc.person(px, py, RND.uniform(-.3, .3), 32, long=1.7)
    for i in range(7):
        for y, r in ((90, 62), (822, 66)):
            if abs(i * 190 + 30 - 600) > 120:
                sc.tree(i * 190 + 30, y, r + RND.uniform(-6, 8), RND.choice(['#2C6A45', '#3B7D4A', '#4C8A4F']), .5)
    return sc.image()


def mark(path, width, colour):
    """The wave mark (assets/brand/wave-mark.svg) on a clear background."""
    k = width / 380
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, int(230 * k))
    c = cairo.Context(s)
    c.scale(k, k)
    c.translate(-66, -161)
    c.set_source_rgb(*(q / 255 for q in rgb(colour)))
    c.set_line_width(34)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for y in (236, 316):
        pts = [(96, y)]
        c.move_to(96, y)
        for ctrl, end in (((149, y - 50), 203), ((257, y + 50), 309), ((361, y - 50), 416)):
            p = pts[-1]
            c.curve_to(p[0] + 2 / 3 * (ctrl[0] - p[0]), p[1] + 2 / 3 * (ctrl[1] - p[1]),
                       end + 2 / 3 * (ctrl[0] - end), y + 2 / 3 * (ctrl[1] - y), end, y)
            pts.append((end, y))
    c.stroke()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    s.write_to_png(path)


if __name__ == '__main__':
    def fresh(seed):
        global RND
        RND = random.Random(seed)

    fresh(2)
    save(shoreline(1300, 1500, 'top', .53, 1.28, .60, [(.24, -430, -.28, 175), (.79, -335, .2, 130)], (.80, .985)), f'{ART}/welcome.jpg')
    fresh(4)
    save(shoreline(1700, 1700, 'left', .56, 1.25, .56, [(.24, -560, 1.2, 180), (.74, -400, 1.75, 140)], (.76, .99)), f'{ART}/welcome-wide.jpg', 82)
    for i, (name, draw) in enumerate([('rampon', rampon), ('paddies', paddies), ('river', river), ('lane', lane), ('square', square)]):
        for side, suffix in (('top', ''), ('left', '-wide')):
            fresh(40 + i)
            save(draw(side), f'{ART}/welcome-{name}{suffix}.jpg', 80)
    fresh(6)
    save(shoreline(1200, 600, 'top', .47, 1.0, .62, [(.17, -170, -.2, 130)], (.80, .99)), f'{EMAIL}/shore.jpg', 80)
    for i, (name, draw) in enumerate([('environment', environment), ('education', education), ('community', community), ('civic', civic), ('public-policy', public_policy)]):
        fresh(20 + i)
        save(draw(), f'{ART}/{name}.jpg', 80)
    mark(f'{EMAIL}/mark.png', 132, '#111111')
    mark(f'{ART}/mark-white.png', 192, '#FFFFFF')
