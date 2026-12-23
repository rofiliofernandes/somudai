#!/usr/bin/env python3
"""Draws Somudai's placeholder illustrations into assets/art/.

Flat, calm scenes in the brand palette: one for Welcome and one per matter.
They stand in until real photos exist. Re-run after editing:
    pip install cairocffi pillow
    python3 scripts/make-art.py
"""
import math
import os
import random

import cairocffi as cairo
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'art')

def hexc(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

P = {
    'sky': '#EEF2EE', 'skyWarm': '#F7EEDF', 'sun': '#F2D49B', 'sunRing': '#F6E3BE',
    'sea1': '#B7D3CF', 'sea2': '#8DBAB5', 'sea3': '#66A09A', 'foam': '#F4F7F3',
    'sand': '#EBDCC0', 'sand2': '#DFCBA6',
    'green': '#2F7D4F', 'dgreen': '#245E3C', 'mgreen': '#5F9C74', 'lgreen': '#9DC3A3', 'hill': '#7FA88C',
    'ink': '#1E2A24', 'terra': '#C27A57', 'terra2': '#A9644A', 'trunk': '#7A5B43',
    'wall1': '#F4E7CB', 'wall2': '#E3EFE6', 'wall3': '#DCE6EE', 'wall4': '#F3D9CC', 'white': '#FBFAF6',
    'paper': '#FFFFFF', 'line': '#D8D4CA', 'shadow': '#000000',
}

def canvas(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    c = cairo.Context(s)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    return s, c

def fill(c, col, a=1.0):
    c.set_source_rgba(*hexc(P.get(col, col), a))
    c.fill()

def rect(c, x, y, w, h, col, a=1.0):
    c.rectangle(x, y, w, h)
    fill(c, col, a)

def rrect(c, x, y, w, h, r, col, a=1.0):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()
    fill(c, col, a)

def circle(c, x, y, r, col, a=1.0):
    c.arc(x, y, r, 0, 2 * math.pi)
    fill(c, col, a)

def band(c, w, h, y, amp, waves, phase, col, a=1.0):
    """Area below a smooth wavy line at height y."""
    c.move_to(0, h)
    steps = 120
    for i in range(steps + 1):
        x = w * i / steps
        c.line_to(x, y + amp * math.sin(2 * math.pi * waves * i / steps + phase))
    c.line_to(w, h)
    c.close_path()
    fill(c, col, a)

def hill(c, w, h, base, peaks, col, a=1.0):
    """Rolling hill line through (x, y) peaks, filled to the bottom."""
    c.move_to(0, h)
    c.line_to(0, base)
    px, py = 0, base
    for x, y in peaks + [(w, base)]:
        mx = (px + x) / 2
        c.curve_to(mx, py, mx, y, x, y)
        px, py = x, y
    c.line_to(w, h)
    c.close_path()
    fill(c, col, a)

def tree(c, x, ground, size, canopy='mgreen', dark='dgreen'):
    rect(c, x - size * 0.06, ground - size * 0.9, size * 0.12, size * 0.9, 'trunk')
    circle(c, x, ground - size * 1.05, size * 0.5, canopy)
    circle(c, x - size * 0.32, ground - size * 0.85, size * 0.34, canopy)
    circle(c, x + size * 0.32, ground - size * 0.88, size * 0.36, canopy)
    circle(c, x + size * 0.12, ground - size * 1.25, size * 0.3, dark, 0.35)

def palm(c, x, ground, height, lean, frond='dgreen'):
    top_x, top_y = x + lean, ground - height
    c.move_to(x - 10, ground)
    c.curve_to(x - 6, ground - height * 0.4, top_x - 14, top_y + height * 0.3, top_x - 6, top_y)
    c.line_to(top_x + 6, top_y)
    c.curve_to(top_x - 2, top_y + height * 0.3, x + 6, ground - height * 0.4, x + 10, ground)
    c.close_path()
    fill(c, 'trunk')
    for ang, ln in [(-170, 1.0), (-140, 1.1), (-105, 0.8), (-70, 1.05), (-35, 1.1), (-5, 0.95), (-200, 0.8)]:
        a = math.radians(ang)
        L = height * 0.42 * ln
        ex, ey = top_x + math.cos(a) * L, top_y + math.sin(a) * L + L * 0.35
        nx, ny = -math.sin(a), math.cos(a)
        cx, cy = top_x + math.cos(a) * L * 0.5, top_y + math.sin(a) * L * 0.5 - L * 0.12
        wdt = L * 0.16
        c.move_to(top_x, top_y)
        c.curve_to(cx + nx * wdt, cy + ny * wdt, cx + nx * wdt, cy + ny * wdt, ex, ey)
        c.curve_to(cx - nx * wdt * 0.4, cy - ny * wdt * 0.4, cx - nx * wdt * 0.4, cy - ny * wdt * 0.4, top_x, top_y)
        fill(c, frond)
    circle(c, top_x, top_y + 4, height * 0.035, 'trunk')

def birds(c, pts, s):
    c.set_source_rgba(*hexc(P['ink'], 0.45))
    c.set_line_width(s * 0.14)
    for x, y in pts:
        c.move_to(x - s, y)
        c.curve_to(x - s * 0.6, y - s * 0.5, x - s * 0.2, y - s * 0.4, x, y)
        c.curve_to(x + s * 0.2, y - s * 0.4, x + s * 0.6, y - s * 0.5, x + s, y)
        c.stroke()

def window(c, x, y, w, h, frame='white', glass='#9FB8C2', arch=True):
    rrect(c, x - 6, y - 6, w + 12, h + 12, 6, frame)
    if arch:
        c.move_to(x, y + w / 2)
        c.arc(x + w / 2, y + w / 2, w / 2, math.pi, 0)
        c.line_to(x + w, y + h)
        c.line_to(x, y + h)
        c.close_path()
        fill(c, glass)
    else:
        rect(c, x, y, w, h, glass)

def roof(c, x, y, w, overhang, height, col='terra'):
    c.move_to(x - overhang, y)
    c.line_to(x + w / 2, y - height)
    c.line_to(x + w + overhang, y)
    c.close_path()
    fill(c, col)

def save(surface, name, w, h):
    os.makedirs(OUT, exist_ok=True)
    img = Image.frombuffer('RGBA', (w, h), bytes(surface.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')
    path = os.path.join(OUT, name)
    img.save(path, 'JPEG', quality=84, progressive=True)
    print(path, os.path.getsize(path) // 1024, 'KB')

# ---------------------------------------------------------------- scenes

def welcome():
    W = H = 1200
    s, c = canvas(W, H)
    rect(c, 0, 0, W, H, 'skyWarm')
    rect(c, 0, 0, W, 420, 'sky')
    circle(c, 640, 430, 150, 'sunRing')
    circle(c, 640, 430, 105, 'sun')
    hill(c, W, H, 560, [(140, 470), (330, 520), (520, 545)], 'hill')
    hill(c, W, H, 590, [(220, 540), (470, 575)], 'mgreen', 0.75)
    band(c, W, H, 575, 5, 3, 0.4, 'sea1')
    band(c, W, H, 640, 7, 2.5, 1.3, 'sea2')
    band(c, W, H, 725, 9, 2, 2.2, 'sea3')
    for i, (x, y) in enumerate([(170, 610), (620, 660), (930, 700), (380, 760)]):
        c.set_source_rgba(*hexc(P['foam'], 0.7))
        c.set_line_width(5)
        c.move_to(x, y)
        c.line_to(x + 70 + 20 * i, y)
        c.stroke()
    # boat
    c.move_to(470, 690); c.line_to(600, 690); c.line_to(578, 712); c.line_to(492, 712); c.close_path(); fill(c, 'terra2')
    c.move_to(532, 688); c.line_to(532, 610); c.line_to(578, 680); c.close_path(); fill(c, 'white')
    # beach
    c.move_to(0, H); c.line_to(0, 820)
    c.curve_to(300, 770, 700, 800, W, 860); c.line_to(W, H); c.close_path(); fill(c, 'sand')
    c.move_to(0, H); c.line_to(0, 930)
    c.curve_to(400, 880, 800, 940, W, 960); c.line_to(W, H); c.close_path(); fill(c, 'sand2', 0.6)
    c.set_source_rgba(*hexc(P['foam'], 0.9)); c.set_line_width(7)
    c.move_to(0, 822); c.curve_to(300, 772, 700, 802, W, 862); c.stroke()
    palm(c, 870, 905, 470, -70)
    palm(c, 990, 930, 380, -30, 'green')
    birds(c, [(300, 250), (350, 285), (420, 230)], 18)
    save(s, 'welcome.jpg', W, H)

def environment():
    W, H = 1200, 900
    s, c = canvas(W, H)
    rect(c, 0, 0, W, H, 'sky')
    circle(c, 950, 210, 85, 'sun')
    hill(c, W, H, 470, [(200, 360), (520, 430), (820, 330), (1050, 400)], 'lgreen')
    hill(c, W, H, 560, [(260, 480), (600, 540), (900, 470)], 'hill')
    hill(c, W, H, 640, [(300, 600), (700, 650), (1000, 590)], 'mgreen')
    # river
    c.move_to(470, 640); c.curve_to(560, 700, 380, 760, 520, 900); c.line_to(760, 900)
    c.curve_to(620, 790, 760, 700, 560, 640); c.close_path(); fill(c, 'sea2')
    c.set_source_rgba(*hexc(P['foam'], 0.6)); c.set_line_width(4)
    c.move_to(560, 760); c.line_to(620, 760); c.stroke()
    for x, g, sz in [(150, 700, 150), (300, 760, 190), (880, 720, 170), (1040, 790, 210), (720, 650, 90)]:
        tree(c, x, g, sz)
    rect(c, 0, 840, W, 60, 'dgreen', 0.25)
    birds(c, [(330, 200), (380, 230)], 16)
    save(s, 'environment.jpg', W, H)

def education():
    W, H = 1200, 900
    s, c = canvas(W, H)
    rect(c, 0, 0, W, H, 'sky')
    hill(c, W, H, 600, [(300, 560), (800, 590)], 'lgreen')
    rect(c, 0, 690, W, 210, 'mgreen')
    # schoolhouse
    x, y, w, h = 330, 380, 540, 330
    rect(c, x, y, w, h, 'wall1')
    roof(c, x, y, w, 40, 150)
    rect(c, x - 40, y - 6, w + 80, 14, 'terra2')
    for wx in (x + 50, x + 160, x + 330, x + 440):
        window(c, wx, y + 70, 60, 100)
    rrect(c, x + w / 2 - 50, y + 180, 100, 150, 8, 'terra2')
    circle(c, x + w / 2, y - 70, 28, 'white')
    c.set_source_rgba(*hexc(P['ink'], 0.6)); c.set_line_width(5)
    c.move_to(x + w / 2, y - 70); c.line_to(x + w / 2, y - 88); c.move_to(x + w / 2, y - 70); c.line_to(x + w / 2 + 14, y - 64); c.stroke()
    # path and steps
    c.move_to(x + w / 2 - 60, y + h); c.line_to(x + w / 2 + 60, y + h); c.line_to(x + w / 2 + 160, H); c.line_to(x + w / 2 - 160, H); c.close_path(); fill(c, 'sand')
    tree(c, 170, 720, 190)
    tree(c, 1040, 740, 170, 'lgreen', 'mgreen')
    # open book in the foreground
    bx, by = 860, 800
    c.move_to(bx, by); c.curve_to(bx + 60, by - 40, bx + 130, by - 30, bx + 170, by - 10); c.line_to(bx + 170, by + 50)
    c.curve_to(bx + 130, by + 30, bx + 60, by + 20, bx, by + 60); c.close_path(); fill(c, 'paper')
    c.move_to(bx, by); c.curve_to(bx - 60, by - 40, bx - 130, by - 30, bx - 170, by - 10); c.line_to(bx - 170, by + 50)
    c.curve_to(bx - 130, by + 30, bx - 60, by + 20, bx, by + 60); c.close_path(); fill(c, 'wall2')
    save(s, 'education.jpg', W, H)

def community():
    W, H = 1200, 900
    s, c = canvas(W, H)
    rect(c, 0, 0, W, H, 'skyWarm')
    rect(c, 0, 0, W, 360, 'sky')
    hill(c, W, H, 520, [(400, 470), (900, 500)], 'lgreen')
    rect(c, 0, 720, W, 180, 'sand')
    houses = [(40, 'wall3', 250, 300), (300, 'wall1', 270, 340), (580, 'wall4', 250, 300), (840, 'wall2', 280, 350)]
    for hx, col, hw, hh in houses:
        top = 720 - hh
        rect(c, hx, top, hw, hh, col)
        roof(c, hx, top, hw, 10, 95)
        rect(c, hx - 10, top - 5, hw + 20, 12, 'terra2')
        window(c, hx + 35, top + 60, 55, 90)
        window(c, hx + hw - 90, top + 60, 55, 90)
        rrect(c, hx + hw / 2 - 35, 720 - 130, 70, 130, 6, 'terra2')
        rect(c, hx, 712, hw, 8, 'white', 0.8)
    tree(c, 1120, 740, 210)
    # small figures, simple and faceless
    for px, col in [(250, 'green'), (290, 'terra'), (700, 'ink'), (735, 'mgreen')]:
        circle(c, px, 735, 11, col, 0.85)
        rrect(c, px - 12, 750, 24, 52, 10, col, 0.85)
    save(s, 'community.jpg', W, H)

def civic():
    W, H = 1200, 900
    s, c = canvas(W, H)
    rect(c, 0, 0, W, H, 'sky')
    circle(c, 1000, 180, 70, 'sun')
    rect(c, 0, 700, W, 200, 'mgreen')
    x, w = 280, 640
    rect(c, x, 360, w, 340, 'white')
    # pediment
    c.move_to(x - 30, 360); c.line_to(x + w / 2, 230); c.line_to(x + w + 30, 360); c.close_path(); fill(c, 'wall1')
    rect(c, x - 30, 350, w + 60, 22, 'line')
    circle(c, x + w / 2, 305, 26, 'wall3')
    # columns
    for i in range(6):
        cx = x + 40 + i * (w - 80) / 5
        rect(c, cx - 16, 375, 32, 285, 'wall3')
        rect(c, cx - 24, 372, 48, 12, 'line')
        rect(c, cx - 24, 655, 48, 12, 'line')
    rrect(c, x + w / 2 - 50, 520, 100, 140, 6, 'terra2')
    # steps
    for i in range(3):
        rect(c, x - 30 - i * 25, 667 + i * 13, w + 60 + i * 50, 13, 'line' if i % 2 == 0 else 'wall1')
    for tx, g, sz in [(150, 720, 170), (1060, 730, 180)]:
        tree(c, tx, g, sz)
    c.move_to(x + w / 2 - 70, 706); c.line_to(x + w / 2 + 70, 706); c.line_to(x + w / 2 + 170, H); c.line_to(x + w / 2 - 170, H); c.close_path(); fill(c, 'sand')
    save(s, 'civic.jpg', W, H)

def public_policy():
    W, H = 1200, 900
    s, c = canvas(W, H)
    rect(c, 0, 0, W, H, 'wall2')
    circle(c, 230, 220, 180, 'lgreen', 0.35)
    circle(c, 1010, 720, 220, 'sand', 0.6)
    # table
    rrect(c, 150, 640, 900, 40, 12, 'trunk', 0.9)
    # three papers, slightly rotated
    for ang, ox, oy, a in [(-0.10, 380, 250, 1), (0.06, 560, 230, 1), (-0.02, 470, 210, 1)]:
        c.save(); c.translate(ox + 150, oy + 200); c.rotate(ang); c.translate(-150, -200)
        rrect(c, 8, 12, 300, 400, 10, 'shadow', 0.06)
        rrect(c, 0, 0, 300, 400, 10, 'paper', a)
        rect(c, 36, 48, 150, 16, 'ink', 0.7)
        for i in range(7):
            rect(c, 36, 100 + i * 34, 228 - (i % 3) * 40, 10, 'line')
        c.restore()
    # tick in a green circle: "a decision people can stand with"
    circle(c, 790, 520, 62, 'green')
    c.set_source_rgba(*hexc(P['white'])); c.set_line_width(14)
    c.move_to(762, 522); c.line_to(782, 544); c.line_to(822, 498); c.stroke()
    # pen
    c.save(); c.translate(330, 600); c.rotate(-0.5)
    rrect(c, 0, 0, 230, 22, 10, 'ink'); rect(c, 230, 3, 26, 16, 'terra'); c.restore()
    save(s, 'public-policy.jpg', W, H)

if __name__ == '__main__':
    random.seed(7)
    welcome(); environment(); education(); community(); civic(); public_policy()
