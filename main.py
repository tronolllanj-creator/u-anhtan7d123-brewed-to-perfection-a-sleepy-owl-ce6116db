import os
import math
import zlib
import struct

WIDTH = 1024
W = 1024
H = 1024

OUT_DIR = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
os.makedirs(OUT_DIR, exist_ok=True)
OUT_PATH = f"{OUT_DIR}{os.sep}entry.png"

pixels = bytearray(W * H * 4)

def set_pixel(x, y, r, g, b, a):
    if 0 <= x < W and 0 <= y < H:
        idx = (y * W + x) * 4
        if a == 255:
            pixels[idx] = r
            pixels[idx+1] = g
            pixels[idx+2] = b
            pixels[idx+3] = 255
        elif a > 0:
            fa = a / 255.0
            inv = 1.0 - fa
            pixels[idx] = int(pixels[idx] * inv + r * fa)
            pixels[idx+1] = int(pixels[idx+1] * inv + g * fa)
            pixels[idx+2] = int(pixels[idx+2] * inv + b * fa)
            pixels[idx+3] = 255

def fill_rect(x1, y1, x2, y2, color):
    r, g, b = color
    xmin = max(0, min(x1, x2))
    xmax = min(W, max(x1, x2))
    ymin = max(0, min(y1, y2))
    ymax = min(H, max(y1, y2))
    for y in range(ymin, ymax):
        idx = (y * W + xmin) * 4
        row_len = (xmax - xmin) * 4
        for i in range(idx, idx + row_len, 4):
            pixels[i] = r
            pixels[i+1] = g
            pixels[i+2] = b
            pixels[i+3] = 255

def fill_ellipse(cx, cy, rx, ry, color):
    r, g, b = color
    xmin = max(0, int(cx - rx))
    xmax = min(W, int(cx + rx + 1))
    ymin = max(0, int(cy - ry))
    ymax = min(H, int(cy + ry + 1))
    rx2 = rx * rx
    ry2 = ry * ry
    if rx2 == 0 or ry2 == 0:
        return
    for y in range(ymin, ymax):
        dy = y - cy
        dy2 = dy * dy
        if dy2 <= ry2:
            dx_limit = rx * math.sqrt(1.0 - dy2 / ry2)
            x_start = max(0, int(cx - dx_limit))
            x_end = min(W, int(cx + dx_limit + 1))
            for x in range(x_start, x_end):
                idx = (y * W + x) * 4
                pixels[idx] = r
                pixels[idx+1] = g
                pixels[idx+2] = b
                pixels[idx+3] = 255

def fill_circle(cx, cy, radius, color):
    fill_ellipse(cx, cy, radius, radius, color)

def ring(cx, cy, rx, ry, thickness, color):
    r, g, b = color
    xmin = max(0, int(cx - rx - thickness))
    xmax = min(W, int(cx + rx + thickness + 1))
    ymin = max(0, int(cy - ry - thickness))
    ymax = min(H, int(cy + ry + thickness + 1))
    in_rx2 = max(0, (rx - thickness)) ** 2
    in_ry2 = max(0, (ry - thickness)) ** 2
    out_rx2 = (rx + thickness) ** 2
    out_ry2 = (ry + thickness) ** 2
    if out_rx2 == 0 or out_ry2 == 0:
        return
    for y in range(ymin, ymax):
        dy = y - cy
        dy2 = dy * dy
        for x in range(xmin, xmax):
            dx = x - cx
            dx2 = dx * dx
            val = dx2 * out_ry2 + dy2 * out_rx2
            if val <= out_rx2 * out_ry2:
                in_val = dx2 * in_ry2 + dy2 * in_rx2
                if in_val >= in_ry2 * in_rx2:
                    set_pixel(x, y, r, g, b, 255)

def fill_polygon(pts, color):
    if len(pts) < 3:
        return
    r, g, b = color
    min_y = max(0, int(min(p[1] for p in pts)))
    max_y = min(H, int(max(p[1] for p in pts)) + 1)
    
    for y in range(min_y, max_y):
        nodes = []
        j = len(pts) - 1
        for i in range(len(pts)):
            yi, yj = pts[i][1], pts[j][1]
            xi, xj = pts[i][0], pts[j][0]
            if (yi < y and yj >= y) or (yj < y and yi >= y):
                if yi != yj:
                    x_intersection = xi + (y - yi) / (yj - yi) * (xj - xi)
                    nodes.append(x_intersection)
            j = i
        nodes.sort()
        for i in range(0, len(nodes), 2):
            if i + 1 < len(nodes):
                x_start = max(0, int(nodes[i]))
                x_end = min(W, int(nodes[i+1]) + 1)
                for x in range(x_start, x_end):
                    idx = (y * W + x) * 4
                    pixels[idx] = r
                    pixels[idx+1] = g
                    pixels[idx+2] = b
                    pixels[idx+3] = 255

def thick_line(x1, y1, x2, y2, thickness, color):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(1, int(dist * 2))
    radius = thickness / 2.0
    for i in range(steps + 1):
        t = i / steps
        cx = x1 + (x2 - x1) * t
        cy = y1 + (y2 - y1) * t
        fill_circle(int(cx), int(cy), int(radius + 0.5), color)

def heart(cx, cy, size, rot, color):
    cos_a = math.cos(rot)
    sin_a = math.sin(rot)
    
    def transform(lx, ly):
        tx = lx * cos_a - ly * sin_a + cx
        ty = lx * sin_a + ly * cos_a + cy
        return tx, ty
    
    r_lobe = size * 0.35
    fill_circle(int(transform(-size*0.25, -size*0.1)[0]), int(transform(-size*0.25, -size*0.1)[1]), int(r_lobe), color)
    fill_circle(int(transform(size*0.25, -size*0.1)[0]), int(transform(size*0.25, -size*0.1)[1]), int(r_lobe), color)
    
    pt1 = transform(0, size * 0.7)
    pt2 = transform(-size * 0.6, -size * 0.2)
    pt3 = transform(size * 0.6, -size * 0.2)
    fill_polygon([pt1, pt2, pt3], color)

BG_COLOR = (252, 240, 225)
WOOD_COLOR = (120, 75, 45)
BROWN_OUTLINE = (70, 45, 30)
TAUPE_OWL = (165, 145, 130)
CREAM_BELLY = (245, 235, 215)
DARK_WING = (140, 120, 105)
FACE_DISC = (245, 238, 220)
TEAL_APRON = (70, 130, 130)
CORAL_COLOR = (220, 100, 85)
ORANGE_BEAK = (235, 130, 60)
PINK_BLUSH = (230, 160, 160)
WHITE = (255, 255, 255)
PALE_SUN = (250, 230, 190)
WINDOW_HILL = (210, 190, 170)
GREY_PITCHER = (170, 175, 180)
COFFEE_DARK = (60, 35, 25)

fill_rect(0, 0, W, H, BG_COLOR)
fill_rect(0, 800, W, H, WOOD_COLOR)
fill_rect(0, 790, W, 800, (100, 60, 35))

fill_ellipse(250, 250, 110, 130, BROWN_OUTLINE)
fill_ellipse(250, 250, 105, 125, PALE_SUN)
fill_ellipse(220, 300, 80, 50, WINDOW_HILL)
fill_ellipse(300, 310, 90, 60, WINDOW_HILL)

thick_line(750, 0, 750, 180, 4, BROWN_OUTLINE)
fill_polygon([(710, 180), (790, 180), (830, 240), (670, 240)], BROWN_OUTLINE)
fill_polygon([(713, 183), (787, 183), (825, 237), (675, 237)], (220, 200, 170))
fill_circle(750, 260, 45, (255, 250, 210))

thick_line(880, 0, 880, 180, 4, BROWN_OUTLINE)
fill_polygon([(840, 180), (920, 180), (960, 240), (800, 240)], BROWN_OUTLINE)
fill_polygon([(843, 183), (917, 183), (955, 237), (805, 237)], (220, 200, 170))
fill_circle(880, 260, 45, (255, 250, 210))

fill_ellipse(364, 564, 196, 246, BROWN_OUTLINE)
fill_ellipse(360, 560, 190, 240, TAUPE_OWL)

fill_ellipse(180, 560, 55, 150, BROWN_OUTLINE)
fill_ellipse(185, 560, 50, 145, DARK_WING)
fill_ellipse(540, 560, 55, 150, BROWN_OUTLINE)
fill_ellipse(535, 560, 50, 145, DARK_WING)

fill_ellipse(360, 580, 120, 160, CREAM_BELLY)

fill_ellipse(364, 434, 156, 136, BROWN_OUTLINE)
fill_ellipse(360, 430, 150, 130, FACE_DISC)

fill_circle(280, 320, 30, BROWN_OUTLINE)
fill_circle(280, 320, 26, TAUPE_OWL)
fill_circle(360, 305, 35, BROWN_OUTLINE)
fill_circle(360, 305, 30, TAUPE_OWL)
fill_circle(440, 320, 30, BROWN_OUTLINE)
fill_circle(440, 320, 26, TAUPE_OWL)

thick_line(330, 270, 320, 250, 6, BROWN_OUTLINE)
thick_line(360, 265, 360, 245, 6, BROWN_OUTLINE)
thick_line(390, 270, 400, 250, 6, BROWN_OUTLINE)

fill_circle(305, 420, 38, BROWN_OUTLINE)
fill_circle(305, 420, 34, WHITE)
fill_ellipse(305, 410, 34, 20, FACE_DISC)
thick_line(265, 415, 345, 415, 4, BROWN_OUTLINE)

fill_circle(415, 420, 38, BROWN_OUTLINE)
fill_circle(415, 420, 34, WHITE)
fill_circle(420, 425, 12, BROWN_OUTLINE)
thick_line(375, 410, 455, 418, 5, BROWN_OUTLINE)

fill_polygon([(360, 440), (345, 470), (375, 470)], BROWN_OUTLINE)
fill_polygon([(360, 437), (348, 466), (372, 466)], ORANGE_BEAK)

fill_ellipse(265, 460, 22, 14, PINK_BLUSH)
fill_ellipse(455, 460, 22, 14, PINK_BLUSH)

thick_line(285, 395, 315, 385, 4, BROWN_OUTLINE)
thick_line(405, 385, 435, 395, 4, BROWN_OUTLINE)

thick_line(180, 220, 140, 180, 6, BROWN_OUTLINE)
thick_line(140, 190, 100, 150, 6, BROWN_OUTLINE)
thick_line(100, 160, 60, 120, 6, BROWN_OUTLINE)

thick_line(280, 520, 320, 480, 8, BROWN_OUTLINE)
thick_line(280, 520, 320, 480, 4, TEAL_APRON)
thick_line(440, 520, 400, 480, 8, BROWN_OUTLINE)
thick_line(440, 520, 400, 480, 4, TEAL_APRON)

fill_polygon([(270, 600), (450, 600), (480, 790), (240, 790)], BROWN_OUTLINE)
fill_polygon([(273, 603), (447, 603), (476, 785), (244, 785)], TEAL_APRON)

fill_rect(320, 660, 400, 740, BROWN_OUTLINE)
fill_rect(323, 663, 397, 737, (50, 100, 100))

heart(360, 640, 30, 0, CORAL_COLOR)

fill_ellipse(310, 800, 25, 12, ORANGE_BEAK)
fill_ellipse(410, 800, 25, 12, ORANGE_BEAK)

fill_polygon([(572, 432), (632, 432), (662, 592), (542, 592)], BROWN_OUTLINE)
fill_polygon([(575, 435), (629, 435), (658, 588), (546, 588)], GREY_PITCHER)
fill_polygon([(652, 472), (682, 512), (642, 512)], BROWN_OUTLINE)
fill_polygon([(652, 475), (678, 508), (645, 508)], WHITE)
ring(550, 510, 25, 35, 6, BROWN_OUTLINE)
fill_ellipse(602, 435, 27, 12, BROWN_OUTLINE)
fill_ellipse(602, 435, 24, 10, WHITE)

thick_line(650, 500, 675, 540, 14, WHITE)
thick_line(670, 535, 715, 580, 11, WHITE)
thick_line(710, 575, 765, 630, 9, WHITE)
thick_line(760, 625, 780, 660, 8, WHITE)

fill_ellipse(785, 825, 185, 45, BROWN_OUTLINE)
fill_ellipse(785, 825, 180, 40, (235, 225, 210))

fill_polygon([(617, 657), (953, 657), (913, 863), (657, 863)], BROWN_OUTLINE)
fill_polygon([(620, 660), (950, 660), (910, 860), (660, 860)], CORAL_COLOR)
ring(910, 750, 45, 65, 14, BROWN_OUTLINE)

fill_ellipse(785, 660, 179, 84, BROWN_OUTLINE)
fill_ellipse(785, 660, 175, 80, WHITE)

fill_ellipse(785, 660, 159, 72, BROWN_OUTLINE)
fill_ellipse(785, 660, 155, 68, COFFEE_DARK)

heart(775, 655, 110, 0.45, CREAM_BELLY)

fill_ellipse(880, 675, 25, 15, CREAM_BELLY)

thick_line(760, 580, 740, 510, 6, PALE_SUN)
thick_line(810, 570, 830, 500, 6, PALE_SUN)

fill_ellipse(150, 820, 65, 25, BROWN_OUTLINE)
fill_ellipse(150, 820, 60, 20, (220, 180, 140))

fill_ellipse(240, 830, 16, 10, COFFEE_DARK)
fill_ellipse(280, 815, 16, 10, COFFEE_DARK)
fill_ellipse(260, 840, 16, 10, COFFEE_DARK)

def save_png(path, w, h, px):
    row_stride = w * 4
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        start = y * row_stride
        raw.extend(px[start:start + row_stride])
    compressed = zlib.compress(raw, 9)
    
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    
    png = bytearray(b'\x89PNG\r\n\x1a\n')
    png.extend(chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)))
    png.extend(chunk(b'IDAT', compressed))
    png.extend(chunk(b'IEND', b''))
    
    with open(path, 'wb') as f:
        f.write(png)

save_png(OUT_PATH, W, H, pixels)

file_size = os.path.getsize(OUT_PATH)
print(f"{OUT_PATH} | {file_size} bytes | {W}x{H}")
