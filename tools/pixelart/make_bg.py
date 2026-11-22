# 픽셀 아트 배경: 하늘·구름·먼 산·도시 실루엣·가까운 동네 (resource/parts/bg_*.png와 같은 역할·배치)
# 그림 1칸 = 화면 3px. 띠는 폭 1599 (533칸)로 만들어 좌우가 이어짐 (scenery.py는 그림 실제 폭으로 반복)
# 멀수록 밝고 푸르게, 동네는 채도를 낮춰 앞 건물이 돋보이게, 하늘이 넓게 보이도록 산·도시·동네를 낮게
# 저장소 루트에서: python tools/pixelart/make_bg.py  -> resource/pixel/parts/bg_*.png
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_city import OUT, Canvas, dith, hexc  # noqa: E402

W = 533                     # 띠 폭 (칸), 화면 1599


def wput(c, x, y, col):
    c.put(x % W, y, col)


def wrect(c, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            wput(c, x, y, col)


def wave(x, terms):
    # 띠 폭으로 주기가 딱 맞는 사인 합 (좌우 이음새 없음)
    return sum(a * math.sin(2 * math.pi * (k * x / W) + p) for a, k, p in terms)


# ---------- 하늘 ----------

SKY = [hexc('5a9fdc'), hexc('74b3e6'), hexc('91c6ee'), hexc('b2d9f4'), hexc('d3ebf8')]


def sky():
    c = Canvas(1560, 702, 0, 0)
    AW, AH = 520, 234
    band = AH / (len(SKY) - 1)                  # 색 띠 하나의 줄 수
    for y in range(AH):
        t = y / band                            # 위 진한 파랑 -> 아래 밝은 하늘
        i = min(int(t), len(SKY) - 2)
        left = (i + 1) * band - y               # 다음 띠까지 남은 줄
        for x in range(AW):
            # 띠 경계 바로 위 3줄만 디더로 섞음 (넓은 체크무늬 줄이 생기지 않게)
            k = 0 if left > 3 else (4 - left) / 4
            c.put(x, y, SKY[i + 1] if dith(x, y, k) else SKY[i])
    c.save('bg_sky')


# ---------- 구름 ----------

CLOUD = [hexc('c9def0'), hexc('e6f1fa'), hexc('ffffff')]


def cloud(name, w, h, blobs):
    c = Canvas(w, h, 0, 0)
    AW, AH = w // 3, h // 3
    for y in range(AH):
        for x in range(AW):
            inside = False
            for bx, by, r in blobs:
                if (x - bx) ** 2 + ((y - by) * 1.15) ** 2 <= r * r:
                    inside = True
                    break
            if not inside or y > AH - 3:
                continue
            # 아래쪽 그늘, 위 왼쪽 밝음
            # 단색 명암 (체크무늬 디더 없이)
            col = CLOUD[0] if y > AH * 0.68 else (CLOUD[1] if y > AH * 0.5 else CLOUD[2])
            c.put(x, y, col)
    c.save(name)


# ---------- 먼 산 ----------

MOUNT_FAR = [hexc('c9cfe6'), hexc('d9ddef')]
MOUNT_NEAR = [hexc('aab3d6'), hexc('b9c1de'), hexc('cdd3ea')]


def mountain():
    c = Canvas(1599, 549, 0, 0)
    AH = 183
    far = [round(70 + wave(x, [(9, 2, 0.4), (5, 5, 1.7), (2, 11, 0.2)])) for x in range(W)]
    near = [round(90 + wave(x, [(10, 3, 2.1), (4, 7, 0.9), (2, 13, 2.6)])) for x in range(W)]
    for x in range(W):
        for y in range(far[x], AH):
            c.put(x, y, MOUNT_FAR[1] if y == far[x] else MOUNT_FAR[0])
        for y in range(near[x], AH):
            if y == near[x]:
                col = MOUNT_NEAR[2]
            elif y < near[x] + 3 and near[x - 1] > near[x]:     # 왼쪽(빛) 비탈 밝게
                col = MOUNT_NEAR[2] if dith(x, y, 0.5) else MOUNT_NEAR[1]
            else:
                col = MOUNT_NEAR[1] if y < near[x] + 10 or dith(x, y, 0.15) else MOUNT_NEAR[0]
            c.put(x, y, col)
    c.save('bg_mountain')


# ---------- 도시 실루엣 ----------

CITY = [hexc('a897ba'), hexc('b9a9c9'), hexc('c7b9d4'), hexc('d6cbe0')]


def city():
    c = Canvas(1599, 498, 0, 0)
    AH = 166
    rng = random.Random(5)
    ground = 90                 # 실루엣 바닥 (그 아래는 칠해 메움), 하늘이 넓게 보이도록 낮춤
    wrect(c, 0, ground, W - 1, AH - 1, CITY[1])
    x = 0
    while x < W:
        kind = rng.random()
        if kind < 0.45:         # 네모 건물 (창문 점)
            bw, bh = rng.randint(14, 30), rng.randint(14, 38)
            top = ground - bh
            wrect(c, x, top, x + bw - 1, ground, CITY[1])
            wrect(c, x, top, x + bw - 1, top, CITY[3])
            for wy in range(top + 3, ground - 2, 5):
                for wx in range(x + 3, x + bw - 3, 5):
                    if rng.random() < 0.6:
                        wrect(c, wx, wy, wx + 1, wy + 1, CITY[2])
        elif kind < 0.8:        # 박공지붕 집
            bw = rng.randint(12, 20)
            top = ground - rng.randint(7, 11)
            wrect(c, x, top, x + bw - 1, ground, CITY[1])
            for i in range(bw // 2 + 2):
                wrect(c, x - 1 + i, top - i, x + bw - i, top - i, CITY[0] if i == 0 else CITY[1])
            wrect(c, x + bw // 2 - 1, top + 3, x + bw // 2, top + 4, CITY[2])
        elif kind < 0.9:        # 교회 첨탑
            bw = 10
            top = ground - 18
            wrect(c, x, top, x + bw - 1, ground, CITY[1])
            for i in range(10):
                wrect(c, x + 2 + i // 3, top - i, x + bw - 3 - i // 3, top - i, CITY[1])
            wrect(c, x + 4, top - 15, x + 5, top - 10, CITY[0])
            wrect(c, x + 3, top - 13, x + 6, top - 13, CITY[0])
        else:                   # 물탱크
            top = ground - 22
            wrect(c, x + 1, top, x + 10, top + 7, CITY[1])
            wrect(c, x, top - 1, x + 11, top - 1, CITY[3])
            for i in range(14):
                wput(c, x + 2 + i // 3, top + 8 + i, CITY[0])
                wput(c, x + 9 - i // 3, top + 8 + i, CITY[0])
        x += rng.randint(14, 34) if kind >= 0.45 else rng.randint(8, 20)
        x = min(x, W) if x > W - 10 else x
    c.save('bg_city')


# ---------- 가까운 동네 ----------

LINE = hexc('8f7a72')           # 동네 외곽선 (앞 건물보다 옅게)
ROOFS = [(hexc('c98a6e'), hexc('dba184')), (hexc('9397b8'), hexc('aeb1cc')), (hexc('b88f7c'), hexc('cfa895'))]
HOUSE = [hexc('e6d8c0'), hexc('eadfcf'), hexc('ddd0bd')]
TREE = [hexc('7d9f5e'), hexc('93b571'), hexc('abc98b')]
POLE = [hexc('a39088'), hexc('bba89e')]
WALLS = [(hexc('cdbfb6'), hexc('ddd1c8')), (hexc('d6a088'), hexc('e2b49e')),
         (hexc('d9cbb0'), hexc('e6dbc4')), (hexc('a9b3b8'), hexc('c0c9cd'))]


def tree(c, cx, base, r):
    for y in range(base - 2 * r, base + 1):
        for x in range(cx - r - 2, cx + r + 3):
            dx, dy = x - cx, y - (base - r)
            bumpy = r + (1 if (x + y) % 5 == 0 else 0)
            if dx * dx + dy * dy <= bumpy * bumpy:
                col = TREE[2] if dy < -r / 3 and dx < r / 3 else (TREE[0] if dy > r / 3 else TREE[1])
                if dith(x, y, 0.2):
                    col = TREE[1] if col == TREE[2] else col
                wput(c, x, y, col)


def house(c, x, base, bw, bh, rng):
    top = base - bh
    body = rng.choice(HOUSE)
    wrect(c, x, top, x + bw - 1, base, body)
    # 창문 두어 개
    for wx in range(x + 4, x + bw - 6, 9):
        wrect(c, wx, top + 4, wx + 3, top + 7, LINE)
        wrect(c, wx + 1, top + 5, wx + 2, top + 6, hexc('b7d3e3'))
    roof, roof_hi = rng.choice(ROOFS)
    rh = rng.randint(6, 9)
    for i in range(rh):     # 사다리꼴 지붕
        wrect(c, x - 2 + i, top - 1 - i, x + bw + 1 - i, top - 1 - i, roof_hi if i == rh - 1 else roof)
    wrect(c, x - 2, top - 1, x + bw + 1, top - 1, LINE)
    for i in range(rh):     # 지붕 외곽선
        wput(c, x - 3 + i, top - 1 - i, LINE)
        wput(c, x + bw + 2 - i, top - 1 - i, LINE)
    wrect(c, x - 2 + rh, top - rh - 1, x + bw + 1 - rh, top - rh - 1, LINE)
    for y in range(top, base + 1):
        wput(c, x - 1, y, LINE)
        wput(c, x + bw, y, LINE)


def apartment(c, x, base, bw, bh):
    top = base - bh
    wrect(c, x, top, x + bw - 1, base, HOUSE[2])
    wrect(c, x, top, x + bw - 1, top + 1, HOUSE[1])
    for wy in range(top + 5, base - 2, 8):
        for wx in range(x + 4, x + bw - 5, 8):
            wrect(c, wx, wy, wx + 3, wy + 2, LINE)
            wrect(c, wx + 1, wy + 1, wx + 2, wy + 1, hexc('b7d3e3'))
    wrect(c, x - 1, top - 1, x + bw, top - 1, LINE)
    for y in range(top, base + 1):
        wput(c, x - 1, y, LINE)
        wput(c, x + bw, y, LINE)


def bush(c, x0, x1, top, rng):
    # 담장 위로 넘어온 덤불 (울퉁불퉁한 윗변)
    for x in range(x0, x1 + 1):
        h = 3 + round(2 * math.sin((x - x0) * 0.9) + rng.random())
        for y in range(top - h, top + 2):
            col = TREE[2] if y < top - h + 2 else TREE[1] if y < top else TREE[0]
            wput(c, x, y, col)
        wput(c, x, top - h - 1, TREE[0])


def town():
    c = Canvas(1599, 450, 0, 0)
    AH = 150
    rng = random.Random(11)
    base = 118                  # 집·나무 바닥 (담장 뒤로 숨음)
    wall_top = 114              # 담장 윗변 (사람 키 정도, 화면 약 100px), 구간마다 조금씩 다름
    poles = [20, 153, 286, 419]
    # 전깃줄 (전봇대 사이 처짐) — 집보다 먼저, 집·나무가 가림
    for i, px in enumerate(poles):
        nx = poles[(i + 1) % len(poles)] + (W if i == len(poles) - 1 else 0)
        for line in range(2):
            y0 = 45 + line * 4
            for x in range(px, nx + 1):
                t = (x - px) / (nx - px)
                wput(c, x, round(y0 + 14 * 4 * t * (1 - t)), POLE[1])
    # 맨 뒤 이어진 나무 줄 (집 사이 빈틈으로 도시 실루엣 면이 보이지 않게, 흐린 초록)
    far = [hexc('a9bf98'), hexc('b9cca8'), hexc('c8d8b8')]
    for x in range(W):
        top = round(86 + wave(x, [(3, 17, 0.5), (2, 41, 1.9), (1.5, 89, 0.3)]))
        for y in range(top, base + 1):
            col = far[2] if y == top else far[1] if y < top + 4 else far[0]
            if (x * 7 + y * 3) % 23 == 0 and y > top + 1:
                col = far[1]
            wput(c, x, y, col)
    # 뒤쪽 아파트 몇 채
    for ax in (60, 230, 470):
        apartment(c, ax, base, rng.randint(26, 34), rng.randint(40, 50))
    # 나무와 집을 번갈아 (담장 위로 지붕·위층·나무가 보임)
    x = 0
    while x < W - 10:
        if rng.random() < 0.4:
            r = rng.randint(9, 13)
            tree(c, x + r, base - 2, r)
            x += 2 * r + rng.randint(0, 4)
        else:
            bw = rng.randint(28, 44)
            house(c, x + 3, base, bw, rng.randint(30, 40), rng)
            x += bw + rng.randint(6, 12)
    # 전봇대 (집 앞)
    for px in poles:
        wrect(c, px - 1, 40, px + 1, base, POLE[0])      # 전봇대도 낮춤 (꼭대기 도로 위 약 330px)
        wrect(c, px - 1, 40, px - 1, base, POLE[1])
        wrect(c, px - 6, 44, px + 6, 45, POLE[0])
        wrect(c, px - 4, 49, px + 4, 49, POLE[0])
    # 앞쪽 담장 (구간마다 재료·높이가 다름, 이음새에 기둥)
    x = 0
    seg = 0
    while x < W:
        sw = min(rng.randint(50, 100), W - x)
        if W - x - sw < 30:
            sw = W - x
        dark, light = WALLS[seg % len(WALLS)]
        top = wall_top - rng.randint(0, 5)
        wrect(c, x, top, x + sw - 1, AH - 1, dark)
        wrect(c, x, top, x + sw - 1, top + 1, light)        # 갓돌
        if seg % len(WALLS) == 3:       # 골함석: 세로 줄
            for gx in range(x + 1, x + sw - 1, 3):
                wrect(c, gx, top + 2, gx, AH - 1, light)
        else:                           # 블록 줄눈
            for gy in range(top + 6, AH, 8):
                wrect(c, x, gy, x + sw - 1, gy, light)
                off = 0 if (gy // 8) % 2 else 8
                for gx in range(x + off, x + sw, 16):
                    wrect(c, gx, gy - 7, gx, gy, light)
        wrect(c, x, top - 1, x + sw - 1, top - 1, LINE)
        # 대문 (가끔): 어두운 철문 + 문틀
        if rng.random() < 0.45 and sw > 40:
            gx = x + rng.randint(10, sw - 24)
            wrect(c, gx - 1, top + 4, gx + 12, AH - 1, LINE)
            wrect(c, gx, top + 5, gx + 11, AH - 1, hexc('7a5a4a'))
            for bx in range(gx + 1, gx + 11, 2):
                wrect(c, bx, top + 6, bx, AH - 2, hexc('94705c'))
            wput(c, gx + 9, top + 20, hexc('e0c060'))
        # 담장 위 덤불 (가끔)
        if rng.random() < 0.5:
            bx = x + rng.randint(3, max(4, sw - 25))
            bush(c, bx, bx + rng.randint(12, 22), top - 1, rng)
        # 이음새 기둥 (조금 높고 갓돌)
        wrect(c, x, top - 3, x + 2, AH - 1, dark)
        wrect(c, x - 1, top - 4, x + 3, top - 3, light)
        wrect(c, x - 1, top - 5, x + 3, top - 5, LINE)
        for y in range(top - 5, AH):
            wput(c, x - 1, y, LINE)
            wput(c, x + 3, y, LINE)
        x += sw
        seg += 1
    # 땅에 닿는 그림자 (맨 아래 두 줄)
    for x in range(W):
        for y in (AH - 2, AH - 1):
            wput(c, x, y, LINE if y == AH - 1 else hexc('a89890'))
    c.save('bg_town')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    sky()
    cloud('bg_cloud_1', 204, 117, [(18, 24, 14), (34, 20, 17), (50, 26, 12)])
    cloud('bg_cloud_2', 258, 117, [(18, 26, 13), (36, 20, 17), (56, 22, 15), (72, 28, 10)])
    cloud('bg_cloud_3', 177, 102, [(16, 22, 12), (30, 18, 14), (44, 23, 11)])
    mountain()
    city()
    town()
