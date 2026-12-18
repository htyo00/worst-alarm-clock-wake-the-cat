#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

One caption-free 1024x1024 PNG, drawn entirely with code (Pillow):
a frantic red alarm clock — bells clanging, megaphone, cymbal, hammer,
sweat flying — screaming at a huge orange cat that sleeps on in total
bliss, one paw folded over its ear. No text anywhere in the picture.
Deterministic; writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""
import math
import os

from PIL import Image, ImageDraw

S = 2                      # supersample, then downscale for smooth edges
W = 1024 * S
INK = (43, 32, 48)
WALL_TOP = (38, 74, 96)
WALL_BOT = (86, 140, 150)
CREAM = (255, 243, 214)
RED = (224, 62, 52)
RED_D = (178, 38, 36)
GOLD = (250, 190, 60)
GOLD_D = (214, 148, 32)
ORANGE = (246, 145, 42)
ORANGE_D = (214, 106, 24)
ORANGE_L = (255, 186, 96)
PINK = (255, 150, 150)
TEAL = (24, 128, 128)
TEAL_D = (16, 96, 104)
WHITE = (255, 252, 244)


def sc(v):
    return v * S


def box(cx, cy, rx, ry):
    return [sc(cx - rx), sc(cy - ry), sc(cx + rx), sc(cy + ry)]


def ell(d, cx, cy, rx, ry, fill, outline=None, width=0):
    d.ellipse(box(cx, cy, rx, ry), fill=fill, outline=outline,
              width=sc(width) if width else 1)


def circ(d, cx, cy, r, fill, outline=None, width=0):
    ell(d, cx, cy, r, r, fill, outline, width)


def line(d, pts, fill, width, joint="curve"):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill,
           width=sc(width), joint=joint)
    for x, y in (pts[0], pts[-1]):          # round caps
        circ(d, x, y, width / 2, fill)


def poly(d, pts, fill, outline=None, width=0):
    p = [(sc(x), sc(y)) for x, y in pts]
    d.polygon(p, fill=fill)
    if outline and width:
        d.line(p + [p[0]], fill=outline, width=sc(width), joint="curve")


def arc(d, cx, cy, rx, ry, a0, a1, fill, width):
    d.arc(box(cx, cy, rx, ry), a0, a1, fill=fill, width=sc(width))


def layer():
    return Image.new("RGBA", (W, W), (0, 0, 0, 0))


def paste_rot(base, lay, angle, center):
    rot = lay.rotate(angle, resample=Image.BICUBIC, center=(sc(center[0]), sc(center[1])))
    base.alpha_composite(rot)


def background(img):
    d = ImageDraw.Draw(img)
    for y in range(1024):                   # dawn gradient wall
        t = y / 1023
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t) for i in range(3))
        d.line([(0, sc(y)), (W, sc(y) + S)], fill=c, width=S)
    # rising sun disc behind the cat, low-key rays
    circ(d, 862, 168, 104, (255, 205, 110))
    circ(d, 862, 168, 104, None, (255, 224, 150), 6)
    for a in range(0, 360, 30):
        r = math.radians(a)
        line(d, [(862 + 120 * math.cos(r), 168 + 120 * math.sin(r)),
                 (862 + 146 * math.cos(r), 168 + 146 * math.sin(r))],
             (255, 214, 130), 10)
    # floor
    d.rectangle([0, sc(880), W, W], fill=(112, 74, 58))
    d.rectangle([0, sc(880), W, sc(896)], fill=(140, 96, 70))


def bed(img):
    d = ImageDraw.Draw(img)
    # headboard + mattress
    d.rounded_rectangle([sc(360), sc(470), sc(1010), sc(880)], radius=sc(36),
                        fill=(122, 80, 58), outline=INK, width=sc(7))
    d.rounded_rectangle([sc(330), sc(700), sc(1024), sc(905)], radius=sc(34),
                        fill=WHITE, outline=INK, width=sc(7))
    # pillow under cat head
    ell(d, 790, 560, 215, 92, CREAM, INK, 7)
    ell(d, 790, 548, 190, 74, WHITE)
    # blanket with wavy top edge
    pts = []
    for x in range(330, 1025, 8):
        pts.append((x, 812 + 20 * math.sin((x - 330) / 95.0)))
    poly(d, pts + [(1024, 920), (330, 920)], TEAL)
    line(d, pts, TEAL_D, 10)
    for x in range(420, 1000, 110):         # blanket dots
        circ(d, x, 862, 13, (70, 170, 168))


def cat(img):
    lay = layer()
    d = ImageDraw.Draw(lay)
    # tail curling up at far right, striped
    # (tail drawn later, over the blanket)
    # huge body sprawled diagonally
    ell(d, 700, 700, 330, 185, ORANGE, INK, 8)
    ell(d, 700, 735, 235, 128, (255, 224, 178))          # belly
    for i, x in enumerate(range(500, 920, 84)):          # back stripes
        arc(d, x, 585, 34, 62, 200, 340, ORANGE_D, 17)
    arc(d, 706, 742, 20, 14, 20, 160, ORANGE_D, 7)      # belly button
    # hind paw dangling off the bed, toes up
    line(d, [(520, 800), (470, 900)], ORANGE, 78)
    ell(d, 462, 918, 58, 44, ORANGE, INK, 7)
    for dx in (-32, 0, 32):
        ell(d, 462 + dx, 888, 15, 20, PINK, INK, 4)
    ell(d, 462, 928, 24, 16, PINK, INK, 4)
    # head: big, sunk into pillow
    circ(d, 800, 455, 168, ORANGE, INK, 8)
    # ears (far ear up, near ear folded flat against the noise)
    poly(d, [(688, 360), (668, 232), (782, 300)], ORANGE, INK, 8)
    poly(d, [(700, 338), (692, 268), (754, 306)], PINK)
    poly(d, [(872, 318), (968, 252), (946, 392)], ORANGE, INK, 8)
    poly(d, [(884, 330), (936, 290), (926, 362)], PINK)
    # forehead stripes
    for dx in (-52, 0, 52):
        line(d, [(800 + dx, 300), (800 + dx, 348)], ORANGE_D, 15)
    # blissful face: shut curved eyes, tiny smile, tongue tip
    arc(d, 738, 452, 42, 30, 15, 165, INK, 11)
    arc(d, 872, 452, 42, 30, 15, 165, INK, 11)
    ell(d, 805, 540, 62, 42, (255, 224, 178))            # muzzle
    poly(d, [(786, 504), (824, 504), (805, 528)], (214, 84, 96), INK, 4)  # nose
    arc(d, 778, 518, 28, 24, 300, 90, INK, 8)
    arc(d, 832, 518, 28, 24, 90, 240, INK, 8)
    ell(d, 806, 562, 21, 27, PINK, INK, 5)               # tongue
    line(d, [(806, 542), (806, 578)], (214, 100, 110), 5)
    circ(d, 690, 520, 30, (255, 170, 130))               # cheeks
    circ(d, 922, 520, 30, (255, 170, 130))
    for sgn, x0 in ((-1, 700), (1, 912)):                # whiskers, drooping
        for dy in (-16, 8, 32):
            line(d, [(x0, 505 + dy // 2), (x0 + sgn * 105, 520 + dy)], INK, 5)
    # front paw folded over the ear facing the clock
    line(d, [(648, 648), (618, 502), (662, 388)], ORANGE, 86)
    ell(d, 668, 368, 60, 52, ORANGE, INK, 7)
    for dx in (-32, 0, 32):
        line(d, [(668 + dx, 332), (668 + dx, 362)], ORANGE_D, 8)
    # other front paw tucked under chin
    ell(d, 742, 618, 74, 44, ORANGE, INK, 7)
    for dx in (-34, 0, 34):
        line(d, [(742 + dx, 592), (742 + dx, 618)], ORANGE_D, 8)
    # striped tail draped over the blanket, tip flicking in its sleep
    line(d, [(872, 832), (950, 816), (978, 750)], ORANGE, 56)
    for (x, y) in [(928, 820), (962, 786)]:
        line(d, [(x - 10, y - 26), (x + 12, y + 24)], ORANGE_D, 15)
    circ(d, 976, 744, 29, ORANGE_L, INK, 6)
    paste_rot(img, lay, 0, (512, 512))
    # sleep bubbles drifting up (no letters, just bubbles)
    d2 = ImageDraw.Draw(img)
    for (x, y, r) in [(905, 300, 16), (945, 238, 24), (975, 158, 34)]:
        circ(d2, x, y, r, (210, 240, 250), (140, 200, 220), 5)
        circ(d2, x - r // 3, y - r // 3, max(4, r // 4), WHITE)


def clock(img):
    lay = layer()
    d = ImageDraw.Draw(lay)
    cx, cy, r = 278, 462, 150
    # legs straining, feet skidding
    line(d, [(cx - 70, cy + 130), (cx - 118, cy + 238)], INK, 26)
    line(d, [(cx + 70, cy + 130), (cx + 40, cy + 240)], INK, 26)
    ell(d, cx - 132, cy + 248, 52, 22, RED_D, INK, 6)
    ell(d, cx + 52, cy + 250, 52, 22, RED_D, INK, 6)
    # arms: left bangs a cymbal, right aims megaphone at the cat,
    # a third desperate arm waves a hammer at its own bell
    line(d, [(cx - 138, cy + 30), (cx - 190, cy - 52)], INK, 24)
    ell(d, cx - 198, cy - 78, 58, 58, GOLD, INK, 7)      # cymbal
    circ(d, cx - 198, cy - 78, 19, GOLD_D, INK, 5)
    arc(d, cx - 198, cy - 78, 82, 82, 120, 240, GOLD, 10)
    line(d, [(cx + 118, cy - 96), (cx + 196, cy - 262)], INK, 22)
    line(d, [(cx + 196, cy - 262), (cx + 238, cy - 330)], (150, 96, 58), 20)
    d.rounded_rectangle([sc(cx + 196), sc(cy - 372), sc(cx + 292), sc(cy - 312)],
                        radius=sc(14), fill=(150, 96, 58), outline=INK, width=sc(6))
    line(d, [(cx + 138, cy + 40), (cx + 232, cy - 6)], INK, 24)
    # megaphone cone pointing at cat's covered ear
    poly(d, [(cx + 228, cy - 34), (cx + 352, cy - 108), (cx + 352, cy + 52),
             (cx + 228, cy + 22)], (255, 214, 64), INK, 7)
    ell(d, cx + 352, cy - 28, 26, 80, (255, 236, 150), INK, 7)
    ell(d, cx + 352, cy - 28, 13, 52, (214, 148, 32))
    # bells + hammer between them, motion arcs
    line(d, [(cx - 92, cy - 118), (cx - 138, cy - 196)], INK, 20)
    line(d, [(cx + 92, cy - 118), (cx + 138, cy - 196)], INK, 20)
    ell(d, cx - 150, cy - 214, 76, 52, GOLD, INK, 7)
    ell(d, cx + 150, cy - 214, 76, 52, GOLD, INK, 7)
    line(d, [(cx, cy - 148), (cx + 44, cy - 238)], INK, 18)
    circ(d, cx + 52, cy - 248, 24, RED, INK, 6)
    for rr in (104, 140):
        arc(d, cx - 150, cy - 214, rr, rr * 0.72, 130, 250, GOLD, 11)
        arc(d, cx + 150, cy - 214, rr, rr * 0.72, 290, 50, GOLD, 11)
    # body + face
    circ(d, cx, cy, r, RED, INK, 9)
    circ(d, cx, cy, r - 30, CREAM, INK, 6)
    for a in range(0, 360, 30):                          # hour ticks, no numerals
        t = math.radians(a)
        big = a % 90 == 0
        r1 = r - (58 if big else 48)
        line(d, [(cx + r1 * math.cos(t), cy + r1 * math.sin(t)),
                 (cx + (r - 38) * math.cos(t), cy + (r - 38) * math.sin(t))],
             INK, 11 if big else 7)
    # hands: both pointing accusingly at the cat / straight up
    line(d, [(cx, cy), (cx + 88, cy - 18)], INK, 15)
    line(d, [(cx, cy), (cx + 10, cy - 96)], INK, 15)
    circ(d, cx, cy, 15, RED, INK, 5)
    # desperate face over the dial: bulging eyes toward cat, shouting mouth
    for dx in (-52, 52):
        ell(d, cx + dx, cy - 58, 34, 40, WHITE, INK, 6)
        circ(d, cx + dx + 16, cy - 52, 13, INK)
        circ(d, cx + dx + 20, cy - 57, 4, WHITE)
    line(d, [(cx - 88, cy - 112), (cx - 24, cy - 92)], INK, 11)   # brows
    line(d, [(cx + 88, cy - 112), (cx + 24, cy - 92)], INK, 11)
    ell(d, cx + 18, cy + 62, 44, 54, (120, 30, 40), INK, 7)       # open shout
    ell(d, cx + 18, cy + 88, 28, 22, PINK)
    # sweat drops flying off
    for (x, y, a) in [(cx - 178, cy - 120, -30), (cx - 196, cy - 30, -60),
                      (cx + 168, cy - 150, 30), (cx - 172, cy + 78, -110)]:
        t = math.radians(a)
        tip = (x + 34 * math.sin(t), y - 34 * math.cos(t))
        poly(d, [tip, (x - 15, y + 12), (x + 15, y + 12)], (120, 205, 245), INK, 4)
        circ(d, x, y + 10, 16, (120, 205, 245))
    paste_rot(img, lay, -7, (cx, cy))        # leaning into the effort
    # sound waves from megaphone to the cat's paw-covered ear
    d2 = ImageDraw.Draw(img)
    for rr in (40, 76, 112):
        arc(d2, 636, 392, rr, rr, -48, 48, (255, 214, 64), 13)


def main():
    img = Image.new("RGBA", (W, W), WALL_TOP + (255,))
    background(img)
    bed(img)
    cat(img)
    # bedside table the clock is bouncing on
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([sc(38), sc(724), sc(392), sc(762)], radius=sc(12),
                        fill=(122, 80, 58), outline=INK, width=sc(7))
    for x in (74, 356):
        d.rectangle([sc(x), sc(762), sc(x + 30), sc(884)], fill=(104, 66, 46), outline=INK, width=sc(6))
    ell(d, 215, 728, 150, 16, (90, 58, 40))
    clock(img)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img.convert("RGB").resize((1024, 1024), Image.LANCZOS).save(
        os.path.join(out_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
