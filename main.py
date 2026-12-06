"""Draw ONE cute puppy image, with code only: shapes, pixels and
procedural drawing, no photo, no copied artwork, no network.
Pure standard library, offline, deterministic: own canvas and own
PNG encoder. Writes entry.png into $MAKEFUN_OUTPUT_DIR
(default "out"), and nothing else."""

import os
import struct
import zlib

W = 1024
H = 1024

SKY = (188, 224, 242)
GRASS = (126, 192, 112)
GRASS_DK = (104, 172, 94)
CREAM = (255, 248, 234)
FUR = (233, 179, 110)
FUR_DK = (146, 94, 52)
FUR_DK2 = (118, 74, 40)
MUZZLE = (255, 244, 224)
NOSE = (52, 38, 34)
TONGUE = (240, 130, 150)
TONGUE_DK = (214, 96, 122)
RED = (214, 64, 64)
GOLD = (240, 190, 60)
WHITE = (255, 255, 255)
BLUSH = (246, 178, 178)
INK = (40, 30, 26)


def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(rgb, w, h):
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += rgb[y * w * 3:(y + 1) * w * 3]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + _chunk(b"IEND", b""))


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.px[base:base + (x1 - x0) * 3] = bytes(color) * (x1 - x0)

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            rest = r * r - dy * dy
            dx = int(rest ** 0.5) if rest >= 0 else 0
            self.rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for yy in range(cy - ry, cy + ry + 1):
            dy = (yy - cy) / float(ry)
            dx = int(rx * (max(0.0, 1.0 - dy * dy)) ** 0.5)
            self.rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, t, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - t <= d <= r:
                    self.set(xx, yy, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = x1 - x0, y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for s in range(steps + 1):
            self.disc(x0 + dx * s // steps, y0 + dy * s // steps,
                      max(0, t // 2), color)

    def poly(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / float(y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, color)

    def arc(self, cx, cy, r, a0, a1, color, t=3):
        import math
        steps = max(8, int(r * (a1 - a0)))
        prev = None
        for s in range(steps + 1):
            a = a0 + (a1 - a0) * s / steps
            p = (int(cx + r * math.cos(a)), int(cy + r * math.sin(a)))
            if prev is not None:
                self.line(prev[0], prev[1], p[0], p[1], color, t)
            prev = p


def cloud(cv, x, y, s):
    for dx, dy, r in ((0, 0, 26), (30, -8, 32), (62, 0, 26), (30, 10, 30)):
        cv.disc(x + dx * s // 10, y + dy * s // 10, r * s // 10, WHITE)


def heart(cv, cx, cy, s, color):
    cv.disc(cx - s // 2, cy - s // 4, s // 2, color)
    cv.disc(cx + s // 2, cy - s // 4, s // 2, color)
    cv.poly([(cx - s, cy), (cx + s, cy), (cx, cy + s)], color)

def draw_puppy(cv):
    # background: sky, sun, clouds, grass
    cv.rect(0, 0, W, H, SKY)
    cv.disc(128, 128, 58, GOLD)
    cv.disc(128, 128, 44, (250, 210, 90))
    for ang in range(0, 360, 30):
        import math
        a = math.radians(ang)
        cv.line(int(128 + 72 * math.cos(a)), int(128 + 72 * math.sin(a)),
                int(128 + 96 * math.cos(a)), int(128 + 96 * math.sin(a)),
                GOLD, 5)
    cloud(cv, 700, 110, 12)
    cloud(cv, 120, 300, 8)
    cloud(cv, 850, 320, 9)
    cv.rect(0, 800, W, 224, GRASS)
    cv.rect(0, 800, W, 8, GRASS_DK)
    # grass tufts
    for gx in range(30, 1000, 74):
        cv.poly([(gx, 812), (gx + 8, 786), (gx + 16, 812)], GRASS_DK)
    # butterfly
    cv.ellipse(736, 286, 16, 10, (226, 140, 200))
    cv.ellipse(764, 286, 16, 10, (226, 140, 200))
    cv.ellipse(738, 304, 12, 8, (200, 120, 190))
    cv.ellipse(762, 304, 12, 8, (200, 120, 190))
    cv.line(750, 282, 750, 312, INK, 3)
    # tail, wagging up on the right (drawn first, behind the body)
    for tx, ty, tr in ((688, 700, 30), (716, 656, 28), (748, 620, 26),
                       (778, 592, 24)):
        cv.disc(tx, ty, tr, FUR)
    cv.disc(800, 572, 22, WHITE)
    # body, sitting
    cv.ellipse(512, 730, 205, 165, FUR)
    cv.ellipse(512, 770, 130, 120, MUZZLE)
    # back paws peeking out at the sides
    cv.ellipse(322, 838, 62, 34, FUR)
    cv.ellipse(702, 838, 62, 34, FUR)
    cv.line(322, 822, 322, 852, FUR_DK2, 3)
    cv.line(702, 822, 702, 852, FUR_DK2, 3)
    # red collar with a gold tag
    cv.rect(392, 606, 240, 26, RED)
    cv.disc(392, 619, 13, RED)
    cv.disc(632, 619, 13, RED)
    cv.disc(512, 652, 22, GOLD)
    cv.ring(512, 652, 22, 3, (200, 150, 30))
    cv.disc(512, 652, 6, RED)
    # floppy ears (behind the head)
    cv.poly([(316, 330), (392, 322), (408, 470), (372, 566),
             (306, 520), (288, 410)], FUR_DK)
    cv.poly([(708, 330), (632, 322), (616, 470), (652, 566),
             (718, 520), (736, 410)], FUR_DK)
    cv.poly([(330, 360), (380, 356), (388, 460), (360, 520),
             (322, 470), (312, 400)], FUR_DK2)
    cv.poly([(694, 360), (644, 356), (636, 460), (664, 520),
             (702, 470), (712, 400)], FUR_DK2)
    # head
    cv.disc(512, 440, 185, FUR)
    # brown patch over the left eye
    cv.ellipse(436, 396, 74, 58, FUR_DK)
    # eyes: big, round, shiny
    for ex in (440, 590):
        cv.disc(ex, 412, 27, NOSE)
        cv.disc(ex - 9, 402, 9, WHITE)
        cv.disc(ex + 8, 420, 4, WHITE)
    # brows
    cv.arc(440, 372, 34, 3.5, 5.9, FUR_DK2, 5)
    cv.arc(590, 372, 34, 3.5, 5.9, FUR_DK2, 5)
    # blush
    cv.disc(372, 512, 22, BLUSH)
    cv.disc(652, 512, 22, BLUSH)
    # muzzle
    cv.ellipse(512, 522, 122, 76, MUZZLE)
    # nose
    cv.ellipse(512, 482, 44, 30, NOSE)
    cv.ellipse(498, 472, 12, 7, (120, 100, 96))
    # smile + tongue
    cv.arc(512, 500, 46, 0.35, 1.25, NOSE, 4)
    cv.arc(512, 500, 46, 1.89, 2.79, NOSE, 4)
    cv.ellipse(512, 580, 36, 50, TONGUE)
    cv.ellipse(512, 566, 36, 26, TONGUE)
    cv.line(512, 556, 512, 612, TONGUE_DK, 3)
    cv.disc(512, 622, 8, TONGUE_DK)
    # front paws
    cv.ellipse(442, 832, 56, 40, WHITE)
    cv.ellipse(582, 832, 56, 40, WHITE)
    for px in (442, 582):
        cv.line(px - 14, 812, px - 14, 848, (200, 190, 175), 3)
        cv.line(px + 14, 812, px + 14, 848, (200, 190, 175), 3)
    # ball and bone on the grass
    cv.disc(838, 884, 46, RED)
    cv.disc(838, 884, 46, RED)
    cv.line(800, 856, 876, 912, WHITE, 8)
    cv.line(800, 912, 876, 856, WHITE, 8)
    cv.disc(824, 868, 10, WHITE)
    cv.rect(160, 880, 90, 22, MUZZLE)
    for bx, by in ((160, 880), (250, 880), (160, 902), (250, 902)):
        cv.disc(bx, by, 15, MUZZLE)
    # little hearts floating by the puppy
    heart(cv, 724, 226, 16, (240, 130, 150))
    heart(cv, 300, 200, 12, (240, 130, 150))


def main():
    cv = Canvas(W, H, CREAM)
    draw_puppy(cv)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    os.umask(0o022)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(encode_png(cv.px, W, H))
    os.chmod(path, 0o644)
    print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
# Revision: header wording reviewed once more before submission; entry content unchanged.
