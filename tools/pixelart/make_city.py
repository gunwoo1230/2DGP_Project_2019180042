# 픽셀 아트 도로·건물·창문·창틀: resource/parts/의 그림과 같은 크기·기준 줄 (parts.json 그대로 씀)
# 그림 1칸 = 화면 3px (상자와 같음), 기준 줄(지붕·바닥·발판)이 3px 격자 경계에 오도록 격자를 밀어 맞춤
# 저장소 루트에서: python tools/pixelart/make_city.py  -> resource/pixel/parts/*.png
import json
import os
import random
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'resource', 'pixel', 'parts')
INFO = json.load(open(os.path.join(ROOT, 'resource', 'parts', 'parts.json'), encoding='utf-8'))
K = 3


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


INK = hexc('2b1a16')
BRICK = [hexc('a5452f'), hexc('b5523a'), hexc('c25f43')]       # 벽돌 세 가지 톤
BRICK_HI = hexc('d47552')                                       # 벽돌 윗줄 밝은 면
BRICK_DK = hexc('8a3826')                                       # 아래·오른쪽 그늘
MORTAR = hexc('e2b08f')
MORTAR_DK = hexc('c48f70')
CAP = [hexc('6e4e45'), hexc('8d6a5e'), hexc('a98778'), hexc('c4a291')]   # 지붕 판: 어둠 -> 밝음
BAND = [hexc('9c7a6a'), hexc('c9a690'), hexc('dcbfa8')]
DOOR_FRAME = [hexc('4a3a38'), hexc('66524d')]
GLASS = [hexc('6fb0cf'), hexc('9fd6ec'), hexc('d9f2fb')]
LAMP = [hexc('f2b33d'), hexc('ffe08a')]
WOOD = [hexc('a8642b'), hexc('d08a3e'), hexc('eeb45e'), hexc('f8d48c')]
FRAME = [hexc('b8a89a'), hexc('e6dccd'), hexc('fbf5ea')]
LIT = [hexc('f0b545'), hexc('ffd76a'), hexc('fff0b0')]
ROOM_DK = hexc('3a2a2a')
CONCRETE = [hexc('9c958d'), hexc('c2bab0'), hexc('dcd5ca')]
ASPHALT = [hexc('6a6570'), hexc('7a7580'), hexc('85808b'), hexc('938e98')]

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def dith(x, y, k):
    return BAYER[y % 4][x % 4] < k * 16


def hash2(x, y, seed=0):
    return ((x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)) & 0xffff


class Canvas:
    """그림 칸 단위로 그리고 화면 px로 키워 저장. (ox, oy) = 칸 격자가 시작되는 화면 px (기준 줄 맞춤)"""

    def __init__(self, w, h, ox=0, oy=0, k=K):
        self.w, self.h, self.ox, self.oy, self.k = w, h, ox, oy, k
        # 격자 칸 범위: 왼쪽·위로 한 칸 더 (ox·oy만큼 남는 화면 px)
        self.aw = (w - ox + k - 1) // k + 1
        self.ah = (h - oy + k - 1) // k + 1
        self.px = [[None] * self.aw for _ in range(self.ah)]

    def put(self, x, y, c):
        # x, y = 칸 좌표 (화면 px = ox + x*K), -1까지 허용
        if -1 <= x < self.aw - 1 and -1 <= y < self.ah - 1:
            self.px[y + 1][x + 1] = c

    def get(self, x, y):
        if -1 <= x < self.aw - 1 and -1 <= y < self.ah - 1:
            return self.px[y + 1][x + 1]
        return None

    def rect(self, x0, y0, x1, y1, c):
        # 양 끝 포함
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, c)

    def outline(self, color=INK):
        add = []
        for y in range(-1, self.ah - 1):
            for x in range(-1, self.aw - 1):
                if self.get(x, y) is None and any(self.get(x + dx, y + dy) is not None
                                                  for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    add.append((x, y))
        for x, y in add:
            self.put(x, y, color)

    def pixel(self, X, Y):
        # 화면(이미지) px의 색, 없으면 None
        return self.get((X - self.ox) // self.k, (Y - self.oy) // self.k)

    def save(self, name, out=None):
        rows = []
        for Y in range(self.h):
            row = bytearray(self.w * 4)
            for X in range(self.w):
                c = self.pixel(X, Y)
                if c:
                    row[X * 4:X * 4 + 4] = bytes(c)
            rows.append(row)
        write_png(os.path.join(out or OUT, name + '.png'), self.w, self.h, rows)
        print(name, (self.w, self.h))


def write_png(path, w, h, rows):
    raw = b''.join(b'\x00' + bytes(r) for r in rows)

    def chunk(t, data):
        return struct.pack('>I', len(data)) + t + data + struct.pack('>I', zlib.crc32(t + data) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)


def row_of(screen_row, oy):
    # 화면 줄 -> 칸 줄 (기준 줄은 격자 경계에 오도록 oy를 골라 둠)
    assert (screen_row - oy) % K == 0, (screen_row, oy)
    return (screen_row - oy) // K


# ---------- 건물 ----------

def brick_wall(c, x0, x1, top_of, bottom, seed):
    # 벽돌: 한 줄 = 벽돌 3칸 + 줄눈 1칸, 벽돌 길이 8칸 + 줄눈 1칸, 줄마다 반 칸 어긋남
    for x in range(x0, x1 + 1):
        for y in range(top_of(x), bottom + 1):
            course, ry = divmod(y - 0, 4)
            shift = 0 if course % 2 == 0 else 4
            bx, rx = divmod(x - x0 + shift, 9)
            if ry == 3 or rx == 8:
                col = MORTAR_DK if (y > bottom - 10 and dith(x, y, 0.5)) else MORTAR
            else:
                tone = BRICK[hash2(bx, course, seed) % 3]
                col = BRICK_HI if ry == 0 and rx < 7 else tone
                # 아래쪽 1/5 과 오른쪽 끝 두 칸은 그늘
                if (y > bottom - (bottom - top_of(x)) // 5 and dith(x, y, 0.45)) or x >= x1 - 1:
                    col = BRICK_DK
            c.put(x, y, col)


def building(name):
    info = INFO[name]
    w, h = info['size']
    oy = 1
    c = Canvas(w, h, 0, oy)
    W = w // K
    if 'roof_top_row' in info:
        rl = rr = row_of(info['roof_top_row'], oy)
    else:
        rl, rr = row_of(info['roof_left_top_row'], oy), row_of(info['roof_right_top_row'], oy)
    base = row_of(info['base_row'], oy)        # 땅 줄 (이 줄부터 도로 뒤)

    def roof(x):
        return round(rl + (rr - rl) * x / max(W - 1, 1))

    CAP_H = 7
    wall_x0, wall_x1 = 3, W - 4
    seed = len(name)
    # 벽 (지붕 판 아래부터 땅 줄 + 1까지: 도로 뒤로 살짝 들어감)
    brick_wall(c, wall_x0, wall_x1, lambda x: roof(x) + CAP_H, base, seed)
    # 지붕 판 밑 그림자 2줄
    for x in range(wall_x0, wall_x1 + 1):
        for i in range(2):
            y = roof(x) + CAP_H + i
            if i == 0 or dith(x, y, 0.5):
                c.put(x, y, BRICK_DK)
    # 가운데 띠 (층 경계): 낮은 쪽 지붕 기준 벽 높이의 0.58 지점, 가속 지붕에서도 수평
    low_top = max(rl, rr) + CAP_H
    by = low_top + round((base - low_top) * 0.58)
    for x in range(wall_x0, wall_x1 + 1):
        c.put(x, by, BAND[2])
        c.put(x, by + 1, BAND[1])
        c.put(x, by + 2, BAND[0])
    # 지붕 판 (밝은 윗면 -> 어두운 밑면), 양옆으로 벽보다 3칸 튀어나옴
    for x in range(0, W):
        t = roof(x)
        for i in range(CAP_H):
            col = CAP[3] if i == 0 else CAP[2] if i < 3 else CAP[1] if i < CAP_H - 1 else CAP[0]
            if 0 < i < CAP_H - 1 and hash2(x, i, 7) % 11 == 0:
                col = CAP[1]
            c.put(x, t + i, col)
    # 출입문 (가운데, 차양 + 등)
    door_w = 30 if W > 140 else 22
    dx0 = W // 2 - door_w // 2
    dx1 = dx0 + door_w - 1
    door_top = base - 34
    c.rect(dx0 - 2, door_top - 1, dx1 + 2, base, DOOR_FRAME[0])
    c.rect(dx0, door_top, dx1, base, DOOR_FRAME[1])
    mid = (dx0 + dx1) // 2
    for side in ((dx0 + 1, mid - 1), (mid + 1, dx1 - 1)):
        a, b = side
        for y in range(door_top + 2, base + 1):
            for x in range(a, b + 1):
                k = (x - a) + (y - door_top)
                col = GLASS[2] if 6 <= k % 14 <= 7 else (GLASS[0] if y > base - 4 else GLASS[1])
                c.put(x, y, col)
        c.put(b if a < mid else a, door_top + 18, DOOR_FRAME[0])      # 손잡이
    c.rect(mid, door_top, mid, base, DOOR_FRAME[0])
    # 차양
    aw0, aw1 = dx0 - 6, dx1 + 6
    c.rect(aw0, door_top - 5, aw1, door_top - 5, CAP[3])
    c.rect(aw0, door_top - 4, aw1, door_top - 3, CAP[2])
    c.rect(aw0, door_top - 2, aw1, door_top - 2, CAP[0])
    c.rect(aw0 - 1, door_top - 5, aw0 - 1, door_top - 2, INK)
    c.rect(aw1 + 1, door_top - 5, aw1 + 1, door_top - 2, INK)
    c.rect(aw0 - 1, door_top - 6, aw1 + 1, door_top - 6, INK)
    c.rect(aw0 - 1, door_top - 1, aw1 + 1, door_top - 1, INK)
    c.rect(mid - 2, door_top, mid + 2, door_top, LAMP[0])
    c.rect(mid - 1, door_top, mid + 1, door_top, LAMP[1])
    # 외곽선: 지붕 판·벽 둘레 (땅 아래는 잘림)
    c.outline()
    for x in range(wall_x0, wall_x1 + 1):       # 지붕 판 아랫선
        c.put(x, roof(x) + CAP_H - 1, INK) if c.get(x, roof(x) + CAP_H - 1) == CAP[0] else None
    c.save(name)


# ---------- 창문·창틀 ----------

def window(name):
    w, h = INFO[name]['size']
    lit = name == 'window_lit'
    is_open = name == 'window_open'
    c = Canvas(w, h, 0, h % K)      # 아랫변이 격자 경계에 오게
    W, H = w // K, (h - h % K) // K
    fx0 = (W - 30) // 2 if is_open else 0     # 창 몸통 30칸 (화면 90)
    fx1 = fx0 + 29
    # 틀
    c.rect(fx0, 0, fx1, H - 1, FRAME[1])
    c.rect(fx0, 0, fx1, 0, FRAME[2])
    c.rect(fx0, H - 1, fx1, H - 1, FRAME[0])
    gx0, gx1, gy0, gy1 = fx0 + 2, fx1 - 2, 2, H - 3
    if is_open:
        # 열린 창: 불 켜진 방 + 사람 그림자, 문짝은 양옆 바깥으로
        for y in range(gy0, gy1 + 1):
            for x in range(gx0, gx1 + 1):
                c.put(x, y, LIT[1] if y < gy1 - 3 or dith(x, y, 0.5) else LIT[0])
        cx = (gx0 + gx1) // 2
        for y in range(gy0 + 7, gy1 + 1):         # 머리·어깨 실루엣
            half = 3 if y < gy0 + 13 else min(9, 3 + (y - gy0 - 12) * 2)
            if y < gy0 + 13 and (y - gy0 - 7) in (0, 5):
                half = 2
            c.rect(cx - half, y, cx + half, y, ROOM_DK)
        for sx0 in (fx0 - 10, fx1 + 1):         # 문짝 (10칸 폭)
            c.rect(sx0, 1, sx0 + 9, H - 2, GLASS[1])
            c.rect(sx0, 1, sx0 + 9, 1, FRAME[2])
            c.rect(sx0, H - 2, sx0 + 9, H - 2, FRAME[0])
            c.rect(sx0 + 1, 2, sx0 + 8, H - 3, GLASS[0])
            for i in range(4):
                c.put(sx0 + 2 + i, 4 + i, GLASS[2])
    else:
        glass = LIT if lit else GLASS
        for y in range(gy0, gy1 + 1):
            for x in range(gx0, gx1 + 1):
                k = (x - gx0) - (gy1 - y)
                col = glass[2] if 0 <= k % 22 <= 2 else (glass[0] if y > gy1 - 3 else glass[1])
                c.put(x, y, col)
        # 십자 창살
        mx = (gx0 + gx1) // 2
        c.rect(mx, gy0, mx, gy1, FRAME[1])
        c.rect(gx0, gy0 + (gy1 - gy0) // 2, gx1, gy0 + (gy1 - gy0) // 2, FRAME[1])
        c.rect(gx0, gy0, gx1, gy0, FRAME[0])
    c.outline()
    c.save(name)


def sill():
    info = INFO['sill']
    w, h = info['size']
    oy = info['plank_top_row'] % K
    c = Canvas(w, h, info['plank_left'] % K, oy)
    top = row_of(info['plank_top_row'], oy)
    x0 = (info['plank_left'] - c.ox) // K
    x1 = (info['plank_right'] - c.ox) // K - 1
    # 판자 윗면 = 발판 선, 두께 4칸, 양끝 1칸 더 튀어나옴 (외곽선은 바깥에)
    c.rect(x0 - 1, top, x1 + 1, top, WOOD[3])
    c.rect(x0 - 1, top + 1, x1 + 1, top + 2, WOOD[2])
    c.rect(x0 - 1, top + 3, x1 + 1, top + 3, WOOD[1])
    c.rect(x0 + 1, top + 4, x1 - 1, top + 4, WOOD[0])
    for x in range(x0, x1 + 1, 7):
        c.put(x, top + 2, WOOD[1])
    c.outline()
    c.save('sill')


# ---------- 도로 ----------

def road():
    w, h = 600, 100                 # 타일 폭 그대로, 윗변 = 도로 윗면
    c = Canvas(w, h, 0, 0)
    W, H = w // K, (h + K - 1) // K
    rng = random.Random(3)
    CURB = 6
    for y in range(H):
        for x in range(W):
            if y < CURB:            # 위 인도 블록
                col = CONCRETE[2] if y == 0 else CONCRETE[1]
                if y == CURB - 1 or x % 50 == 0:
                    col = CONCRETE[0]
            elif y >= H - 4:        # 아래 연석
                col = CONCRETE[1] if y > H - 4 else CONCRETE[0]
                if x % 50 == 25 and y > H - 4:
                    col = CONCRETE[0]
            else:                   # 아스팔트: 위가 살짝 어둡고 (인도 그늘), 잔돌 점
                r = rng.random()
                col = ASPHALT[1]
                if y < CURB + 2 and dith(x, y, 0.6):
                    col = ASPHALT[0]
                elif r < 0.03:
                    col = ASPHALT[3]
                elif r < 0.09:
                    col = ASPHALT[2]
                elif r < 0.11:
                    col = ASPHALT[0]
            c.put(x, y, col)
    # 차선 대신 땜질 자국·금 몇 개 (타일마다 같음)
    for cx, cy in ((40, 16), (130, 22), (170, 13)):
        c.rect(cx, cy, cx + 6, cy + 2, ASPHALT[0])
        c.rect(cx + 1, cy, cx + 5, cy, ASPHALT[2])
    for x, y in ((80, 25), (81, 24), (82, 24), (83, 23), (84, 23)):
        c.put(x, y, ASPHALT[0])
    c.save('road')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name in ('building_wide_a', 'building_narrow_a', 'building_accel_a'):
        building(name)
    for name in ('window', 'window_lit', 'window_open'):
        window(name)
    sill()
    road()
