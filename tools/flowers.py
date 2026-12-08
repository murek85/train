#!/usr/bin/env python3
"""Atlas kwiatów łąkowych (js/3d/world.js – pole trawy, WebGPU) rysowany w kodzie (bez plików źródłowych).

Użycie:
  python tools/flowers.py [--size 512]

Pola atlasu (4 × 1, nasada na dole pola, środek): 0 wrotycz (żółte guziczki w płaskim baldachu), 1 krwawnik (biały
baldach z drobnych kwiatków, pierzaste liście), 2 chaber i wyka (niebieskofioletowe), 3 jaskier (niski, żółte
pięciopłatkowe). Barwy własne (sRGB, nie jasność jak w grass.py), krycie w alfie; rysowane 2× większe i zmniejszone
(wygładzone krawędzie). Wynik: textures/foliage/flowers_color.webp.
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'textures', 'foliage')


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c) + (255,)


def stem(d, rnd, x0, y0, h, lean, w, col):
    """łodyga od (x0, y0) w górę na h px, wygięta o lean px; zwraca punkty i czubek"""
    pts = []
    for i in range(13):
        t = i / 12
        pts.append((x0 + lean * t * t + rnd.uniform(-1, 1), y0 - h * t))
    d.line(pts, fill=col, width=w, joint='curve')
    return pts


def leaf(d, x, y, ang, L, W, col):
    """liść – wydłużona elipsa obrócona o ang (rad) z nasadą w (x, y)"""
    pts = []
    for i in range(16):
        t = i / 15 * math.pi * 2
        u, v = (math.cos(t) + 1) / 2 * L, math.sin(t) * W / 2
        pts.append((x + u * math.cos(ang) - v * math.sin(ang), y - u * math.sin(ang) - v * math.cos(ang)))
    d.polygon(pts, fill=col)


def cell(kind, S, rnd):
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    green = (62, 92, 34)
    if kind == 0:  # wrotycz: 4–5 łodyg, na szczycie płaski baldach żółtych guziczków
        for _ in range(5):
            x0 = S / 2 + rnd.uniform(-0.06, 0.06) * S
            h = S * rnd.uniform(0.62, 0.92)
            pts = stem(d, rnd, x0, S - 2, h, rnd.uniform(-0.12, 0.12) * S, max(3, S // 110), shade(green, 0.9))
            for k in range(2, 10, 2):
                x, y = pts[k]
                for sg in (-1, 1):
                    leaf(d, x, y, math.pi / 2 - sg * 1.1, S * 0.11, S * 0.03, shade(green, rnd.uniform(0.75, 1.0)))
            tx, ty = pts[-1]
            for _ in range(22):
                a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, 0.09) * S
                x, y = tx + math.cos(a) * r, ty + math.sin(a) * r * 0.35
                rr = S * rnd.uniform(0.016, 0.022)
                d.line([(tx, ty + S * 0.03), (x, y)], fill=shade(green, 0.85), width=max(1, S // 260))
                d.ellipse([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], fill=shade((232, 178, 20), rnd.uniform(0.85, 1.05)))
                d.ellipse([x - rr * 0.45, y - rr * 0.5, x + rr * 0.45, y + rr * 0.2], fill=shade((250, 205, 60), 1))
    elif kind == 1:  # krwawnik: 3–4 łodygi, biały baldach z drobnych kwiatków, pierzaste liście nisko
        for _ in range(4):
            x0 = S / 2 + rnd.uniform(-0.07, 0.07) * S
            h = S * rnd.uniform(0.5, 0.8)
            pts = stem(d, rnd, x0, S - 2, h, rnd.uniform(-0.1, 0.1) * S, max(2, S // 140), shade(green, 0.95))
            for k in range(1, 6):
                x, y = pts[k]
                for sg in (-1, 1):
                    a = math.pi / 2 - sg * 1.2
                    for j in range(7):  # pierzasty liść – rząd drobnych listków
                        u = j / 6 * S * 0.09
                        leaf(d, x + u * math.cos(a), y - u * math.sin(a), a + sg * 0.9, S * 0.025, S * 0.008, shade(green, 0.8))
            tx, ty = pts[-1]
            for _ in range(60):
                a, r = rnd.uniform(0, 2 * math.pi), math.sqrt(rnd.random()) * 0.08 * S
                x, y = tx + math.cos(a) * r, ty + math.sin(a) * r * 0.3 - (0.08 * S - r) * 0.25
                rr = S * rnd.uniform(0.007, 0.011)
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=shade((240, 238, 226), rnd.uniform(0.85, 1.0)))
    elif kind == 2:  # chaber i wyka: cienkie łodygi z niebieskimi i fioletowymi kwiatami
        for i in range(7):
            x0 = S / 2 + rnd.uniform(-0.1, 0.1) * S
            h = S * rnd.uniform(0.38, 0.72)
            pts = stem(d, rnd, x0, S - 2, h, rnd.uniform(-0.18, 0.18) * S, max(2, S // 170), shade(green, 0.9))
            for k in range(2, 11, 3):
                x, y = pts[k]
                leaf(d, x, y, math.pi / 2 + rnd.choice((-1, 1)) * 1.0, S * 0.08, S * 0.012, shade(green, 0.85))
            blue = i % 2 == 0
            col = (70, 95, 215) if blue else (150, 70, 170)
            for k in ([12] if blue else [9, 10, 11, 12]):
                x, y = pts[k]
                n, R = (9, S * 0.035) if blue else (1, S * 0.016)
                for j in range(n):
                    a = j / n * 2 * math.pi
                    px, py = x + math.cos(a) * R * 0.6, y + math.sin(a) * R * 0.45
                    rr = R * (0.45 if blue else 1)
                    d.ellipse([px - rr, py - rr * 0.8, px + rr, py + rr * 0.8], fill=shade(col, rnd.uniform(0.85, 1.05)))
                if blue:
                    d.ellipse([x - R * 0.35, y - R * 0.3, x + R * 0.35, y + R * 0.3], fill=shade((60, 40, 110), 1))
    else:  # jaskier: niska rozeta liści, cienkie łodygi z żółtymi pięciopłatkowymi kwiatami
        for _ in range(9):
            a = rnd.uniform(0.35, math.pi - 0.35)
            leaf(d, S / 2 + rnd.uniform(-0.03, 0.03) * S, S - 2, a, S * rnd.uniform(0.12, 0.2), S * 0.05, shade(green, rnd.uniform(0.7, 0.95)))
        for _ in range(6):
            x0 = S / 2 + rnd.uniform(-0.05, 0.05) * S
            h = S * rnd.uniform(0.25, 0.5)
            pts = stem(d, rnd, x0, S - 2, h, rnd.uniform(-0.2, 0.2) * S, max(2, S // 180), shade(green, 0.95))
            x, y = pts[-1]
            R = S * 0.03
            for j in range(5):
                a = j / 5 * 2 * math.pi + rnd.uniform(0, 0.3)
                px, py = x + math.cos(a) * R * 0.55, y + math.sin(a) * R * 0.35
                d.ellipse([px - R * 0.55, py - R * 0.4, px + R * 0.55, py + R * 0.4], fill=shade((245, 200, 25), rnd.uniform(0.9, 1.05)))
            d.ellipse([x - R * 0.25, y - R * 0.2, x + R * 0.25, y + R * 0.2], fill=shade((200, 150, 20), 1))
    return im


def main():
    S = int(sys.argv[sys.argv.index('--size') + 1]) if '--size' in sys.argv else 512
    rnd = random.Random(23)
    col = Image.new('RGBA', (4 * S, S), (0, 0, 0, 0))
    for k in range(4):
        big = cell(k, S * 2, rnd).resize((S, S), Image.LANCZOS)
        col.paste(big, (k * S, 0))
    # kolor pod przezroczystymi pikselami – z sąsiadów (bez ciemnych obwódek przy filtrowaniu)
    rgb = col.convert('RGB')
    a = col.getchannel('A')
    blur = col.resize((col.width // 16, col.height // 16), Image.BOX).resize(col.size, Image.BILINEAR).convert('RGB')
    rgb = Image.composite(rgb, blur, a.point(lambda v: 255 if v > 8 else 0))
    rgb.putalpha(a)
    os.makedirs(OUT, exist_ok=True)
    rgb.save(os.path.join(OUT, 'flowers_color.webp'), quality=90, method=6, exact=True)
    print('zapisano flowers_color.webp')


if __name__ == '__main__':
    main()
