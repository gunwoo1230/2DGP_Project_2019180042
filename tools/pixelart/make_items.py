# 픽셀 아트 비둘기·느낌표·물웅덩이 (resource/parts/, 그림 1칸 = 화면 3px)
# + item_sheet.png (테이프·생명 칸 테이프·줍기 반짝임·어지러움 별): sprite_data.ITEM_RECT의 칸 위치 그대로
#   시트는 0.6배로 그리므로 1칸 = 시트 5px (화면 3px), 생명 칸 테이프만 1배라서 1칸 = 3px
# 저장소 루트에서: python tools/pixelart/make_items.py
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_city import INFO, INK, OUT, ROOT, Canvas, hexc, write_png  # noqa: E402

PIXEL_RES = os.path.join(ROOT, 'resource', 'pixel')

# ---------- 공용 도형 ----------


def ellipse(c, cx, cy, rx, ry, col):
    for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
        for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                c.put(x, y, col)


def poly(c, pts, col):
    # 볼록·오목 다각형 채우기 (칸 가운데 기준)
    ys = [p[1] for p in pts]
    for y in range(math.floor(min(ys)), math.ceil(max(ys)) + 1):
        yc = y + 0.5
        xs = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= yc < y1) or (y1 <= yc < y0):
                xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            for x in range(math.ceil(a - 0.5), math.floor(b - 0.5) + 1):
                c.put(x, y, col)


# ---------- 비둘기 (왼쪽을 봄) ----------

G = [hexc('6f6c80'), hexc('9592a6'), hexc('b5b2c4'), hexc('d6d4e0')]     # 어둠 -> 밝음
NECK = [hexc('5fa585'), hexc('9479b8')]
EYE = hexc('f08a3a')
BEAK = hexc('4a4050')
CERE = hexc('eeeaf2')
FEET = hexc('e07a62')


def pigeon_head(c, hx, hy):
    ellipse(c, hx, hy, 4, 3.6, G[2])
    ellipse(c, hx - 0.5, hy - 1, 2.5, 1.8, G[3])
    c.rect(hx - 1, hy - 1, hx - 1, hy - 1, EYE)
    c.put(hx - 1, hy - 1, EYE)
    c.put(hx - 2, hy - 1, INK)
    c.rect(hx - 6, hy + 1, hx - 4, hy + 1, BEAK)
    c.put(hx - 4, hy, CERE)
    # 목 무지개빛 띠
    for i, col in enumerate((NECK[0], NECK[1], NECK[0])):
        c.rect(hx - 2 + i, hy + 3, hx + 1 + i, hy + 3, col)
    c.rect(hx - 1, hy + 4, hx + 3, hy + 4, NECK[1])


def pigeon_sit():
    w, h = INFO['pigeon_sit']['size']
    c = Canvas(w, h, 1, h % 3)
    base = (h - h % 3) // 3 - 1         # 마지막 칸 줄 = 발
    # 꼬리 (오른쪽)
    poly(c, [(17, base - 9), (25, base - 8), (25, base - 5), (17, base - 4)], G[0])
    # 몸
    ellipse(c, 13, base - 7, 9, 6, G[1])
    ellipse(c, 11, base - 5, 6, 3.5, G[2])          # 배 밝게
    ellipse(c, 15, base - 8, 6, 3.6, G[0])          # 날개
    ellipse(c, 14, base - 9, 4.5, 2, G[1])
    for x in (13, 17):                              # 날개 줄무늬
        c.rect(x, base - 7, x + 1, base - 7, hexc('4f4c60'))
    pigeon_head(c, 6, base - 13)
    c.rect(4, base - 11, 8, base - 9, G[2])         # 목
    pigeon_head(c, 6, base - 13)
    # 발
    for fx in (10, 14):
        c.rect(fx, base - 1, fx, base, FEET)
        c.put(fx - 1, base, FEET)
    c.outline()
    c.save('pigeon_sit')


def pigeon_fly(name, wings_up):
    w, h = INFO[name]['size']
    c = Canvas(w, h, w % 3 // 2, h % 3)
    AW, AH = w // 3, h // 3
    cy = AH // 2 + (3 if wings_up else -2)
    # 뒤 날개
    if wings_up:
        poly(c, [(13, cy - 2), (19, cy - 14), (24, cy - 15), (21, cy - 2)], G[0])
    else:
        poly(c, [(13, cy + 1), (22, cy + 9), (26, cy + 9), (21, cy)], G[0])
    # 꼬리
    poly(c, [(20, cy - 2), (AW - 2, cy - 3), (AW - 2, cy + 2), (20, cy + 2)], G[0])
    # 몸 (가로로 길게)
    ellipse(c, 14, cy, 9, 4.5, G[1])
    ellipse(c, 12, cy + 1.5, 6, 2.5, G[2])
    pigeon_head(c, 5, cy - 3)
    # 앞 날개
    if wings_up:
        poly(c, [(10, cy - 1), (12, cy - 13), (17, cy - 17), (19, cy - 15), (17, cy - 1)], G[2])
        poly(c, [(12, cy - 11), (17, cy - 17), (19, cy - 15), (16, cy - 10)], G[3])
        for i in range(3):
            c.put(17 + i, cy - 15 + i * 2, G[0])
    else:
        poly(c, [(10, cy), (14, cy + 9), (20, cy + 12), (22, cy + 10), (17, cy)], G[2])
        poly(c, [(15, cy + 8), (20, cy + 12), (22, cy + 10), (19, cy + 7)], G[3])
    # 접은 발
    c.rect(15, cy + 4, 17, cy + 4, FEET)
    c.outline()
    c.save(name)


# ---------- 느낌표 ----------

RED = [hexc('b8302a'), hexc('e0412f'), hexc('ff7a5c')]
YEL = [hexc('f0b030'), hexc('ffe066')]


def alert():
    w, h = INFO['alert']['size']
    c = Canvas(w, h, w % 3 // 2, h % 3)
    AW = w // 3
    mx = AW // 2
    poly(c, [(mx - 3, 1), (mx + 3, 1), (mx + 2, 10), (mx - 2, 10)], RED[1])
    c.rect(mx - 2, 2, mx - 1, 6, RED[2])
    c.rect(mx + 1, 7, mx + 1, 9, RED[0])
    ellipse(c, mx - 0.5, 13.5, 2.2, 1.8, RED[1])
    c.put(mx - 1, 13, RED[2])
    c.outline()
    # 양옆 놀람 선 (외곽선 밖)
    for sx, d in ((mx - 7, -1), (mx + 6, 1)):
        for i in range(3):
            c.put(sx + d * i, 2 + i, YEL[1])
        c.rect(sx + d, 7, sx + d * 3, 7, YEL[0])
    c.save('alert')


# ---------- 물웅덩이 ----------

WATER = [hexc('3f78a8'), hexc('6fa8d6'), hexc('97c9ec'), hexc('d8f0fd')]


def puddle(name, phase):
    w, h = INFO[name]['size']
    c = Canvas(w, h, 0, 0)
    cx, cy = 24.5, 7.5
    ellipse(c, cx, cy, 23.5, 4.2, WATER[1])
    ellipse(c, cx - 1, cy - 0.6, 21, 3, WATER[2])
    # 반짝이는 줄 (두 장이 번갈아 움직임)
    for i, (x, y, n) in enumerate(((8, 6, 6), (28, 5, 9), (38, 8, 4))):
        x += 3 if (phase + i) % 2 else 0
        c.rect(x, y, x + n - 1, y, WATER[3])
    # 동심원 물결
    rx = 5 + 2 * phase
    for t in range(0, 360, 8):
        a = math.radians(t)
        c.put(round(18 + rx * math.cos(a)), round(cy + 0.5 + rx * 0.3 * math.sin(a)), WATER[3] if t > 180 else WATER[1])
    c.outline(WATER[0])
    c.save(name)


# ---------- item_sheet ----------

TAPE = [hexc('8a5418'), hexc('b8741f'), hexc('d8952f'), hexc('f0bd62')]
CORE = [hexc('c9a96e'), hexc('e9d3a0')]
SPARK = [hexc('f0a830'), hexc('ffd84a'), hexc('fff6b8')]


def tape_roll(c, cx, cy, r, inner, tail):
    # 테이프 롤 (가운데 구멍은 비움) + 오른쪽 아래로 풀린 끝
    if tail:
        x0, y0, n, t = tail
        for i in range(n):
            c.rect(x0 + i, y0 + i // 4, x0 + i, y0 + i // 4 + t - 1, TAPE[2] if i % 5 else TAPE[1])
    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            d = math.hypot(x - cx, y - cy)
            if d > r + 0.3 or d < inner - 0.3:
                continue
            if d < inner + 1:
                col = CORE[1] if x + y < cx + cy else CORE[0]
            elif d > r - 1.2:
                col = TAPE[1] if x + y > cx + cy else TAPE[3]
            else:
                col = TAPE[2] if (x - cx) + (y - cy) > -r * 0.5 else TAPE[3]
            c.put(x, y, col)
    c.outline()


def star(c, x, y, col, edge):
    for dx, dy in ((0, -2), (-1, -1), (0, -1), (1, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0),
                   (-1, 1), (1, 1), (-2, 2), (2, 2)):
        c.put(x + dx, y + dy, col)
    c.put(x, y, edge)


def sparkle(frame):
    c = Canvas(234, 193, 0, 0, k=5)
    cx, cy = 23, 19
    for i in range(8):
        a = math.radians(i * 45 + (22.5 if frame else 0))
        r0, r1 = (12, 17) if frame else (14, 18)
        for r in range(r0, r1):
            x, y = round(cx + r * math.cos(a)), round(cy + r * math.sin(a) * 0.85)
            c.put(x, y, SPARK[2] if r < r0 + 2 else SPARK[1])
    for x, y in ((8, 6), (38, 9), (34, 32), (10, 30)) if frame == 0 else ((15, 4), (42, 20), (24, 35), (4, 18)):
        c.put(x, y, SPARK[2])
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c.put(x + dx, y + dy, SPARK[1])
    return c


def dizzy(frame):
    c = Canvas(194, 116, 0, 0, k=5)
    cx, cy, rx, ry = 19, 11, 15, 6
    for t in range(0, 360, 12):     # 점선 궤도
        if (t // 12) % 2:
            a = math.radians(t + frame * 12)
            c.put(round(cx + rx * math.cos(a)), round(cy + ry * math.sin(a)), SPARK[0])
    for i in range(4):
        a = math.radians(i * 90 + frame * 36 + 20)
        star(c, round(cx + rx * math.cos(a)), round(cy + ry * math.sin(a)), SPARK[1], SPARK[2])
    return c


def item_sheet():
    W, H = 468, 421
    sys.path.insert(0, os.path.join(ROOT, 'project'))
    rects = {
        'sparkle': [(0, 228, 234, 193), (234, 228, 234, 193)],
        'dizzy': [(0, 112, 194, 116), (194, 112, 194, 116)],
        'tape': [(0, 0, 130, 112)],
        'tape_ui': [(130, 71, 48, 41)],
    }
    regions = []
    for f in range(2):
        regions.append((rects['sparkle'][f], sparkle(f)))
        regions.append((rects['dizzy'][f], dizzy(f)))
    t = Canvas(130, 112, 0, 2, k=5)
    tape_roll(t, 11, 10, 9, 4, (14, 16, 10, 3))
    regions.append((rects['tape'][0], t))
    u = Canvas(48, 41, 0, 1, k=3)
    tape_roll(u, 6, 6, 5, 2, (8, 9, 6, 2))
    regions.append((rects['tape_ui'][0], u))
    rows = [bytearray(W * 4) for _ in range(H)]
    for (l, b, w, h), cv in regions:
        top = H - b - h                 # pico2d bottom -> 이미지 위에서 잰 줄
        for Y in range(h):
            for X in range(w):
                col = cv.pixel(X, Y)
                if col:
                    rows[top + Y][(l + X) * 4:(l + X) * 4 + 4] = bytes(col)
    write_png(os.path.join(PIXEL_RES, 'item_sheet.png'), W, H, rows)
    print('item_sheet', (W, H))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    pigeon_sit()
    pigeon_fly('pigeon_fly1', True)
    pigeon_fly('pigeon_fly2', False)
    alert()
    puddle('puddle_1', 0)
    puddle('puddle_2', 1)
    item_sheet()
