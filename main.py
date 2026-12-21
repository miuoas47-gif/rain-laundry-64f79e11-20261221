#!/usr/bin/env python3
"""One image: rain starts the second the laundry goes out.

Stdlib only. Renders a bold, flat 1024x1024 PNG deterministically.
"""
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, x0), min(W, x1)
    y0, y1 = max(0, y0), min(H, y1)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        if not (0 <= y < H):
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * (1 - t * t) ** 0.5)
        rect(cx - dx, y, cx + dx + 1, y + 1, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def ring(cx, cy, r, thick, c):
    for y in range(cy - r - thick, cy + r + thick + 1):
        for x in range(cx - r - thick, cx + r + thick + 1):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if r - thick / 2 <= d <= r + thick / 2:
                px(x, y, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, c)


def line(x1, y1, x2, y2, thick, c):
    steps = max(abs(x2 - x1), abs(y2 - y1), 1)
    r = thick // 2
    for i in range(steps + 1):
        x = x1 + (x2 - x1) * i // steps
        y = y1 + (y2 - y1) * i // steps
        ellipse(x, y, r, r, c)


def outline(points, thick, c):
    n = len(points)
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        line(x1, y1, x2, y2, thick, c)


# Palette
INK = (31, 41, 55)
SKY_SUN = (125, 211, 252)
SKY_RAIN = (148, 170, 196)
SUN = (253, 224, 71)
CLOUD = (51, 65, 85)
CLOUD_HI = (71, 85, 105)
GRASS = (74, 222, 128)
GRASS_D = (22, 163, 74)
WHITE = (255, 255, 255)
DROP = (37, 99, 235)
DROP_HI = (147, 197, 253)
SKIN = (255, 205, 170)
HAIR = (92, 51, 28)
BASKET = (217, 164, 65)
BASKET_D = (160, 110, 35)


def draw():
    # Split sky: sunny left, grey right
    rect(0, 0, 512, H, SKY_SUN)
    rect(512, 0, W, H, SKY_RAIN)

    # Sun with chunky rays
    import math
    for k in range(8):
        a = k * math.pi / 4
        line(int(150 + 105 * math.cos(a)), int(160 + 105 * math.sin(a)),
             int(150 + 155 * math.cos(a)), int(160 + 155 * math.sin(a)), 22, SUN)
    circle(150, 160, 92, SUN)
    ring(150, 160, 92, 8, (245, 158, 11))

    # One huge dark cloud parked over the laundry (right half)
    ellipse(700, 190, 330, 150, CLOUD)
    ellipse(560, 150, 180, 120, CLOUD)
    ellipse(850, 140, 200, 130, CLOUD)
    rect(420, 170, 1024, 300, CLOUD)
    # flat cloud bottom bumps
    for cx in (480, 620, 760, 900):
        ellipse(cx, 300, 95, 42, CLOUD)

    # Grass
    rect(0, 880, W, H, GRASS)
    rect(0, 880, W, 900, GRASS_D)
    for x in range(15, 1024, 70):
        poly([(x, 1024), (x + 10, 965), (x + 20, 1024)], GRASS_D)
        poly([(x + 28, 1024), (x + 38, 975), (x + 48, 1024)], GRASS_D)

    # Flowers enjoying the sunshine on the dry side
    for fx, fy, fc in ((150, 945, (239, 68, 68)), (255, 970, (255, 255, 255)),
                       (365, 940, (249, 115, 22)), (470, 972, (239, 68, 68))):
        line(fx, fy + 8, fx, fy + 42, 6, GRASS_D)
        for dx, dy in ((-14, 0), (14, 0), (0, -14), (0, 14)):
            circle(fx + dx, fy + dy, 11, fc)
        circle(fx, fy, 9, SUN)

    # Clothesline poles
    rect(78, 390, 104, 900, (120, 72, 40))
    rect(920, 390, 946, 900, (120, 72, 40))
    circle(91, 390, 18, (120, 72, 40))
    circle(933, 390, 18, (120, 72, 40))

    # Sagging line
    prev = None
    for x in range(91, 934, 8):
        t = (x - 91) / (933 - 91)
        y = int(405 + 55 * 4 * t * (1 - t))
        if prev:
            line(prev[0], prev[1], x, y, 7, INK)
        prev = (x, y)

    def line_y(x):
        t = (x - 91) / (933 - 91)
        return int(405 + 55 * 4 * t * (1 - t))

    def pin(x):
        y = line_y(x)
        rect(x - 9, y - 18, x + 9, y + 26, (245, 158, 11))
        rect(x - 9, y - 18, x + 9, y - 6, INK)

    # --- Clothes ---
    # Red shirt (left, in sunshine)
    shirt = [(150, 430), (205, 415), (245, 440), (300, 415), (355, 445),
             (320, 505), (305, 490), (305, 640), (200, 640), (200, 490),
             (185, 505)]
    poly(shirt, (239, 68, 68))
    outline(shirt, 8, INK)
    ellipse(252, 428, 34, 16, SKY_SUN)

    # Teal trousers
    pants = [(360, 445), (455, 455), (465, 660), (420, 660), (408, 540),
             (396, 660), (352, 660)]
    poly(pants, (20, 184, 166))
    outline(pants, 8, INK)
    rect(360, 445, 456, 478, (13, 148, 136))

    # HUGE white shirt, centre — the victim
    white = [(480, 465), (545, 445), (585, 472), (625, 445), (700, 475),
             (660, 550), (640, 530), (640, 730), (540, 730), (540, 530),
             (518, 550)]
    poly(white, WHITE)
    outline(white, 10, INK)
    ellipse(585, 458, 42, 20, SKY_RAIN)
    # faint fold lines
    line(565, 540, 560, 710, 5, (203, 213, 225))
    line(615, 540, 620, 710, 5, (203, 213, 225))

    # Purple dress (right)
    dress = [(715, 450), (770, 438), (800, 455), (845, 640), (700, 640),
             (745, 455)]
    poly(dress, (168, 85, 247))
    outline(dress, 8, INK)
    circle(772, 545, 16, WHITE)
    circle(740, 600, 13, WHITE)
    circle(805, 600, 13, WHITE)

    # Orange shorts (far right)
    shorts = [(855, 435), (935, 430), (945, 565), (905, 565), (895, 500),
              (885, 565), (845, 565)]
    poly(shorts, (249, 115, 22))
    outline(shorts, 8, INK)

    for x in (215, 290, 375, 440, 555, 625, 730, 815, 870, 920):
        pin(x)

    # --- Oversized fat raindrops, ONLY over the laundry ---
    def drop(cx, cy, s):
        poly([(cx, cy - s), (cx - int(s * 0.62), cy + int(s * 0.35)),
              (cx + int(s * 0.62), cy + int(s * 0.35))], DROP)
        ellipse(cx, cy + int(s * 0.35), int(s * 0.62), int(s * 0.58), DROP)
        ellipse(cx - int(s * 0.22), cy + int(s * 0.30), int(s * 0.16),
                int(s * 0.26), DROP_HI)

    drop(545, 345, 62)
    drop(675, 320, 72)
    drop(795, 355, 58)
    drop(905, 330, 66)
    drop(470, 380, 44)

    # Splat ON the white shirt — first hit
    ellipse(592, 560, 34, 26, DROP)
    for dx, dy, r in ((-42, -14, 10), (44, -6, 9), (-30, 34, 8),
                      (34, 30, 9), (2, -42, 8)):
        circle(592 + dx, 560 + dy, r, DROP)
    ellipse(580, 550, 12, 8, DROP_HI)
    # a second, smaller fresh spot lower down
    ellipse(575, 665, 17, 13, DROP)
    circle(605, 645, 7, DROP)

    # --- Owner, foreground bottom-right, frozen mid-step under the cloud ---
    # legs: one planted, one stepping forward (left)
    poly([(720, 905), (782, 905), (775, 1024), (705, 1024)], (37, 99, 235))
    poly([(800, 905), (862, 905), (930, 1024), (855, 1024)], (30, 80, 200))
    # body (mustard sweater), leaning back slightly
    body = [(685, 790), (880, 790), (905, 935), (660, 935)]
    poly(body, (234, 179, 8))
    outline(body, 9, INK)
    # arms reaching down-forward to the basket handles
    line(700, 825, 620, 920, 54, INK)
    line(700, 825, 620, 920, 42, (234, 179, 8))
    line(868, 825, 905, 915, 54, INK)
    line(868, 825, 905, 915, 42, (234, 179, 8))
    circle(615, 925, 25, SKIN)
    circle(908, 920, 25, SKIN)

    # head, tilted up toward the cloud
    circle(782, 688, 102, SKIN)
    ring(782, 688, 102, 8, INK)
    # hair cap swept back
    ellipse(765, 610, 100, 52, HAIR)
    ellipse(692, 668, 32, 66, HAIR)
    ellipse(760, 600, 102, 46, HAIR)
    # raised brows: high arcs (betrayed, not angry)
    line(712, 662, 738, 648, 11, INK)
    line(738, 648, 766, 660, 11, INK)
    line(800, 660, 828, 648, 11, INK)
    line(828, 648, 854, 662, 11, INK)
    # eyes looking UP at the cloud
    ellipse(740, 690, 23, 27, WHITE)
    ellipse(828, 690, 23, 27, WHITE)
    circle(748, 674, 11, INK)
    circle(836, 674, 11, INK)
    # nose + flat, slightly downturned mouth
    line(788, 700, 778, 728, 7, (217, 150, 110))
    line(742, 762, 784, 756, 11, INK)
    line(784, 756, 826, 762, 11, INK)
    # cheek flush
    ellipse(708, 738, 24, 14, (252, 165, 165))
    ellipse(860, 738, 24, 14, (252, 165, 165))

    # first drop already splatted on the forehead, trickling down
    ellipse(852, 642, 16, 22, DROP)
    circle(828, 628, 8, DROP)
    circle(872, 668, 7, DROP)
    ellipse(846, 634, 6, 9, DROP_HI)

    # Empty laundry basket held in front, low
    basket = [(590, 918), (930, 918), (890, 1024), (630, 1024)]
    poly(basket, BASKET)
    outline(basket, 9, INK)
    rect(575, 900, 945, 932, BASKET_D)
    outline([(575, 900), (945, 900), (945, 932), (575, 932)], 7, INK)
    for x in range(650, 900, 46):
        line(x, 934, x - 10, 1020, 8, BASKET_D)
    line(608, 978, 912, 978, 8, BASKET_D)
    # hands gripping the rim
    circle(615, 918, 24, SKIN)
    ring(615, 918, 24, 6, INK)
    circle(908, 914, 24, SKIN)
    ring(908, 914, 24, 6, INK)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    draw()
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
