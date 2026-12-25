#!/usr/bin/env python3
# Draft notes -- ai-shopfront (Draw Your AI's Shopfront, 600x800 portrait)
# 1. The building IS a giant coffee cup: it says what is sold at a glance.
# 2. Lid is the roof, handle bulges right, steam curls into a teal dusk.
# 3. The coral cup-sleeve is the sign: STEAM CIRCUIT in two big lines.
# 4. The lid band reads COFFEE TEA CAKE in amber, menu on the building.
# 5. "Circuit" is the AI twist: circuit traces dot the sleeve corners.
# 6. A scalloped mint-and-teal awning trims the sleeve, not a plain box.
# 7. Arched amber windows show a cake stand and a steaming mug inside.
# 8. The teal arched door is centred, brass knob, amber glass panes.
# 9. A round amber plaque over the door carries the number 42, big.
# 10. The cup stands on a mint saucer resting on slabbed pavement.
# 11. Lamp posts flank the shop; string lights sag from the lid corners.
# 12. A menu A-board (left) and a sitting cat (right) give street scale.
# 13. Coffee beans pattern the cream cup wall below the windows.
# 14. Bold palette -- teal, coral, cream, mint, amber -- for thumbnails.
# 15. Drawn at twice size, box-downscaled to 600x800 for anti-aliasing.
# 16. Standard library only: scanline fills, hand-encoded PNG via zlib.
# 17. Text is a hand-drawn 5x7 bitmap font, scaled in crisp blocks.
# 18. Nothing touches the frame edges; the whole building is in shot.

import math
import os
import struct
import zlib

W, H = 600, 800          # final portrait size required by the brief
SS = 2                   # supersampling factor for anti-aliasing
CW, CH = W * SS, H * SS  # canvas size

# ---------------------------------------------------------------- palette
SKY_TOP = (16, 42, 67)
SKY_BOT = (38, 92, 110)
MOON = (250, 230, 170)
STAR = (255, 244, 200)
CREAM = (252, 240, 214)
CREAM_SH = (238, 216, 178)
CORAL = (232, 84, 62)
CORAL_DK = (196, 58, 44)
TEAL = (18, 96, 104)
TEAL_DK = (12, 64, 74)
MINT = (126, 211, 183)
AMBER = (255, 190, 84)
AMBER_LT = (255, 220, 140)
BROWN = (110, 66, 38)
INK = (24, 34, 48)
PAVE = (86, 92, 116)
PAVE_DK = (64, 70, 92)
KERB = (52, 56, 76)
GLOW = (255, 214, 120)

canvas = bytearray(CW * CH * 3)


def _span(y, x0, x1, col):
    """Fill one canvas row segment (canvas coords, clipped)."""
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    n = x1 - x0 + 1
    canvas[i:i + n * 3] = bytes(col) * n


def rect(x, y, w, h, col):
    for yy in range(int(y * SS), int((y + h) * SS)):
        _span(yy, int(x * SS), int((x + w) * SS) - 1, col)


def ellipse(cx, cy, rx, ry, col):
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        t = ((yy / SS - cy) / ry) ** 2
        if t >= 1:
            continue
        dx = rx * math.sqrt(1 - t)
        _span(yy, int((cx - dx) * SS), int((cx + dx) * SS), col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def polygon(pts, col):
    """Scanline polygon fill, points in logical coords."""
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _span(yy, int(nodes[i] * SS), int(nodes[i + 1] * SS), col)


def thick_line(x1, y1, x2, y2, width, col):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, col)


def ring(cx, cy, r, width, col, a0=0.0, a1=360.0):
    """Arc band: stamp circles along the arc."""
    steps = max(8, int(abs(a1 - a0) / 2))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        circle(cx + r * math.cos(a), cy + r * math.sin(a), width / 2, col)


def rounded_rect(x, y, w, h, r, col):
    rect(x + r, y, w - 2 * r, h, col)
    rect(x, y + r, w, h - 2 * r, col)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, col)


def arch(x, y, w, h, col):
    """Rectangle with a semicircular top; (x, y) is the top-left."""
    r = w / 2
    ellipse(x + r, y + r, r, r, col)
    rect(x, y + r, w, h - r, col)


# ------------------------------------------------------------------- font
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11100 10010 10001 10001 10001 10010 11100",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110",
    "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 10101 01010",
    "X": "10001 01010 00100 00100 00100 01010 10001",
    "Y": "10001 01010 00100 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111",
    "3": "11111 00010 00100 00010 00001 10001 01110",
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00010 01100",
    " ": "00000 00000 00000 00000 00000 00000 00000",
    "&": "01100 10010 10100 01000 10101 10010 01101",
    "-": "00000 00000 00000 01110 00000 00000 00000",
    ".": "00000 00000 00000 00000 00000 01100 01100",
    "!": "00100 00100 00100 00100 00100 00000 00100",
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(s, cx, y, scale, col):
    """Centred text; y is the top of the glyphs."""
    x = cx - text_width(s, scale) / 2
    for ch in s:
        rows = FONT[ch].split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    rect(x + rx * scale, y + ry * scale, scale, scale, col)
        x += 6 * scale


# ------------------------------------------------------------------ scene
def sky():
    for yy in range(CH):
        t = yy / CH
        col = tuple(int(SKY_TOP[i] + (SKY_BOT[i] - SKY_TOP[i]) * t)
                    for i in range(3))
        _span(yy, 0, CW - 1, col)
    # deterministic stars
    seed = 12345
    for _ in range(90):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % 580 + 10
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = seed % 430 + 12
        r = 1.6 if seed % 5 else 2.6
        circle(x, y, r, STAR)
    # crescent moon, top left
    circle(66, 78, 34, MOON)
    circle(84, 66, 30, (20, 52, 79))


def pavement():
    rect(0, 652, W, H - 652, PAVE)
    rect(0, 652, W, 10, PAVE_DK)
    # slab lines fanning out for a hint of perspective
    for x in range(-200, 801, 100):
        thick_line(300 + (x - 300) * 0.55, 662, x, 800, 3, PAVE_DK)
    for y in (700, 748):
        rect(0, y, W, 3, PAVE_DK)
    rect(0, 786, W, 14, KERB)


def steam():
    for cx, phase in ((185, 0.0), (262, 1.6), (340, 3.1)):
        pts = []
        for i in range(41):
            t = i / 40
            pts.append((cx + 16 * math.sin(phase + t * 4.6),
                        128 - t * 92))
        for i in range(len(pts) - 1):
            thick_line(pts[i][0], pts[i][1], pts[i + 1][0],
                       pts[i + 1][1], 11 - 5 * i / len(pts), (214, 238, 234))


def lamp(x):
    circle(x, 402, 36, (52, 116, 124))           # soft halo (drawn first)
    rect(x - 4, 420, 8, 240, INK)                 # post
    polygon([(x - 20, 660), (x + 20, 660), (x + 9, 632), (x - 9, 632)], INK)
    circle(x, 402, 21, GLOW)                      # globe
    circle(x, 402, 21, GLOW)
    ring(x, 402, 21, 5, INK)
    polygon([(x - 24, 392), (x + 24, 392), (x, 362)], TEAL_DK)  # cap
    circle(x, 360, 5, AMBER)


def string_lights(x1, y1, x2, y2, sag):
    cols = [CORAL, AMBER, MINT, (255, 140, 170)]
    for i in range(13):
        t = i / 12
        x = x1 + (x2 - x1) * t
        y = y1 + (y2 - y1) * t + sag * 4 * t * (1 - t)
        if i:
            pt = (i - 1) / 12
            thick_line(x1 + (x2 - x1) * pt,
                       y1 + (y2 - y1) * pt + sag * 4 * pt * (1 - pt),
                       x, y, 2.5, INK)
        circle(x, y + 7, 6, cols[i % 4])
        circle(x - 2, y + 5, 2, (255, 255, 255))


def bean(cx, cy, tilt):
    ellipse(cx, cy, 11, 15, BROWN)
    pts = []
    for i in range(13):
        t = i / 12
        pts.append((cx + 5 * math.sin(t * math.pi) * tilt,
                    cy - 12 + t * 24))
    for i in range(len(pts) - 1):
        thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                   3.5, CREAM_SH)


def circuit_trace(pts, col):
    for i in range(len(pts) - 1):
        thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                   4, col)
    for x, y in (pts[0], pts[-1]):
        circle(x, y, 6, col)
        circle(x, y, 2.6, CORAL)


def window(x, kind):
    arch(x - 7, 398, 86, 152, TEAL_DK)            # frame
    arch(x, 405, 72, 138, AMBER)                  # warm glass
    rect(x + 33, 405, 6, 138, TEAL_DK)            # mullion
    if kind == "cake":
        # cake stand with a layered cake
        rect(x + 12, 512, 48, 6, TEAL_DK)
        rect(x + 33, 518, 6, 16, TEAL_DK)
        rect(x + 22, 534, 28, 5, TEAL_DK)
        polygon([(x + 12, 512), (x + 60, 512), (x + 54, 476),
                 (x + 18, 476)], (255, 140, 170))
        rect(x + 18, 476, 36, 10, CREAM)
        rect(x + 14, 494, 44, 6, CREAM)
        circle(x + 36, 468, 8, CORAL)             # cherry
        thick_line(x + 36, 462, x + 44, 450, 3, TEAL_DK)
    else:
        # big mug with its own steam curl
        rounded_rect(x + 14, 470, 42, 44, 8, TEAL)
        ring(x + 60, 492, 13, 7, TEAL, -80, 80)
        rect(x + 14, 470, 42, 10, BROWN)
        pts = [(x + 35 + 7 * math.sin(t * 4.0), 458 - t * 34)
               for t in (i / 16 for i in range(17))]
        for i in range(len(pts) - 1):
            thick_line(pts[i][0], pts[i][1], pts[i + 1][0],
                       pts[i + 1][1], 5, CREAM)
        rect(x + 10, 520, 52, 6, TEAL_DK)         # shelf


def shop():
    cx = 262                                      # cup centre line
    # handle first, so the cup wall overlaps its roots: a fat curve that
    # leaves the cup wall, bulges out to the right and rejoins lower down
    p0, p1, p2, p3 = (402, 316), (548, 326), (548, 498), (396, 514)
    handle = []
    for i in range(41):
        t = i / 40
        u = 1 - t
        handle.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] +
                       3 * u * t * t * p2[0] + t ** 3 * p3[0],
                       u ** 3 * p0[1] + 3 * u * u * t * p1[1] +
                       3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    for width, col in ((42, CREAM_SH), (30, CREAM)):
        for i in range(len(handle) - 1):
            thick_line(handle[i][0], handle[i][1], handle[i + 1][0],
                       handle[i + 1][1], width, col)
    # saucer on the pavement
    ellipse(cx, 672, 218, 30, TEAL_DK)
    ellipse(cx, 664, 218, 30, MINT)
    ellipse(cx, 662, 150, 19, (160, 226, 199))
    # cup body: tapered trapezoid, cream with a shaded right wall
    polygon([(98, 172), (426, 172), (398, 656), (126, 656)], CREAM)
    polygon([(386, 172), (426, 172), (398, 656), (362, 656)], CREAM_SH)
    polygon([(98, 172), (132, 172), (156, 656), (126, 656)],
            (255, 248, 230))
    # lid: the roof
    rounded_rect(84, 138, 356, 40, 16, TEAL)
    rect(84, 166, 356, 12, TEAL_DK)
    rounded_rect(196, 118, 132, 26, 12, TEAL_DK)  # sip-lid bump
    draw_text("COFFEE TEA CAKE", cx, 148, 3, AMBER_LT)
    # coral sleeve = the sign
    polygon([(106, 204), (418, 204), (410, 352), (114, 352)], CORAL)
    polygon([(106, 204), (418, 204), (416, 226), (108, 226)], CORAL_DK)
    polygon([(114, 330), (410, 330), (410, 352), (114, 352)], CORAL_DK)
    circuit_trace([(122, 224), (146, 224), (146, 248)], AMBER_LT)
    circuit_trace([(402, 224), (378, 224), (378, 248)], AMBER_LT)
    draw_text("STEAM", cx, 214, 7, CREAM)
    draw_text("CIRCUIT", cx, 276, 7, CREAM)
    # scalloped awning under the sleeve
    for i in range(9):
        x = 112 + i * 33.5
        col = MINT if i % 2 == 0 else TEAL
        polygon([(x, 352), (x + 33.5, 352), (x + 33.5, 376), (x, 376)], col)
        ellipse(x + 16.75, 376, 16.75, 12, col)
    rect(112, 348, 302, 6, TEAL_DK)
    # windows and door
    window(138, "cake")
    window(320, "mug")
    arch(224, 452, 80, 204, TEAL_DK)              # door frame
    arch(231, 459, 66, 197, TEAL)                 # door
    arch(242, 472, 44, 84, AMBER_LT)              # door glass
    rect(261, 472, 6, 84, TEAL_DK)
    circle(286, 578, 7, AMBER)                    # knob
    rect(216, 650, 96, 10, TEAL_DK)               # step
    # number plaque over the door, big and unmissable
    circle(cx, 430, 38, TEAL_DK)
    circle(cx, 430, 32, AMBER)
    draw_text("42", cx, 430 - 17, 5, INK)
    # coffee-bean pattern on the lower cup wall
    bean(348, 588, 1)
    bean(188, 570, -1)
    # planters flanking the step
    for px in (128, 372):
        polygon([(px, 622), (px + 44, 622), (px + 38, 656),
                 (px + 6, 656)], CORAL_DK)
        for dx, dy, r in ((8, 612, 13), (22, 600, 16), (36, 612, 13)):
            circle(px + dx, dy, r, (46, 140, 96))
        circle(px + 22, 596, 6, (255, 140, 170))


def menu_board():
    polygon([(52, 676), (124, 676), (132, 762), (44, 762)], BROWN)
    polygon([(60, 684), (116, 684), (122, 754), (54, 754)], TEAL_DK)
    draw_text("MENU", 88, 692, 3, AMBER_LT)
    for i, wdt in enumerate((44, 36, 44, 28)):
        rect(88 - wdt / 2, 722 + i * 10, wdt, 4, CREAM)


def cat():
    x, y = 492, 716
    ellipse(x, y + 22, 26, 30, INK)               # body
    circle(x, y - 18, 19, INK)                    # head
    polygon([(x - 17, y - 28), (x - 20, y - 50), (x - 4, y - 36)], INK)
    polygon([(x + 17, y - 28), (x + 20, y - 50), (x + 4, y - 36)], INK)
    ring(x + 30, y + 34, 22, 9, INK, -30, 150)    # tail curl
    circle(x - 7, y - 20, 3, AMBER)               # eyes
    circle(x + 7, y - 20, 3, AMBER)


def draw():
    sky()
    pavement()
    lamp(48)
    lamp(552)
    steam()
    shop()
    string_lights(96, 150, 52, 388, 34)
    string_lights(428, 150, 548, 388, 34)
    menu_board()
    cat()


# ------------------------------------------------------------------- PNG
def downscale():
    out = bytearray(W * H * 3)
    for y in range(H):
        r0 = (2 * y) * CW * 3
        r1 = (2 * y + 1) * CW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            for c in range(3):
                out[j + c] = (canvas[i0 + c] + canvas[i0 + 3 + c] +
                              canvas[i1 + c] + canvas[i1 + 3 + c]) // 4
    return bytes(out)


def png_bytes(rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes(downscale())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        with open(path, "wb") as fh:
            fh.write(data)
    except OSError:
        path = "entry.png"
        with open(path, "wb") as fh:
            fh.write(data)
    print(f"wrote {path}: {W}x{H} PNG, {len(data)} bytes")


if __name__ == "__main__":
    main()
