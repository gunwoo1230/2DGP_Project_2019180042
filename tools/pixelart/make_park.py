# 픽셀 아트 보스 무대 공원: 바닥(흙길 + 잔디 가장자리), 먼 나무숲, 가까운 겹(양옆 나무·벤치·가로등·울타리), 저녁빛 판
# 그림 1칸 = 화면 3px. 바닥은 road.png 자리(600 x 100, 윗변 = 도로 210, 좌우 이어짐),
# 배경 겹은 bg_city·bg_town 자리(아랫변 = 도로 210). 보스 무대는 카메라가 고정이라 배경 겹은 한 화면만 씀
# 저장소 루트에서: python tools/pixelart/make_park.py  -> resource/pixel/parts/
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_city import OUT, Canvas, dith, hexc  # noqa: E402

GRASS = [hexc('5d8a3e'), hexc('74a24d'), hexc('8fbb5f'), hexc('acd27a')]    # 어둠 -> 밝음
DIRT = [hexc('9c7650'), hexc('b08a60'), hexc('c49e72'), hexc('d6b488')]
SOIL = [hexc('6f5238'), hexc('85633f')]
FAR = [hexc('8fae8c'), hexc('a2bf9c'), hexc('b5cfad')]                      # 먼 숲 (흐리고 푸르게)
LEAF = [hexc('4f7d3a'), hexc('64944a'), hexc('7dad5c'), hexc('9cc679')]    # 가까운 나무
BARK = [hexc('5e4330'), hexc('7a5a40'), hexc('94704f')]
IRON = [hexc('3b3f47'), hexc('565b65'), hexc('767c87')]
BENCH = [hexc('8a5a32'), hexc('a8703e'), hexc('c48a52')]
LAMP = [hexc('ffe7a0'), hexc('fff6d8')]
FENCE = [hexc('b9a58c'), hexc('d4c2a8'), hexc('ece0cc')]


def park_ground():
    # 600 x 100 (200 x 34칸), 위 5줄 잔디 가장자리 -> 흙길 -> 아래 3줄 흙 그늘, 좌우 이어짐 (200칸 주기)
    W, H = 200, 34
    c = Canvas(600, 100, 0, 0)
    rng = random.Random(21)
    for y in range(H):
        for x in range(W):
            if y < 5:
                # 잔디: 윗줄 밝게, 아래로 갈수록 어둡게, 흙길과 만나는 줄은 들쭉날쭉
                col = GRASS[3] if y == 0 else GRASS[2] if y < 2 else GRASS[1]
                if y == 4 and (x * 7) % 5 < 2:
                    col = DIRT[0]
                elif dith(x, y, 0.25) and y > 1:
                    col = GRASS[0]
            elif y >= H - 3:
                col = SOIL[1] if y == H - 3 else SOIL[0]
            else:
                # 흙길: 잔디 바로 아래는 그늘, 잔돌·밝은 흙 점
                col = DIRT[1]
                r = rng.random()
                if y < 7 and dith(x, y, 0.5):
                    col = DIRT[0]
                elif r < 0.04:
                    col = DIRT[3]
                elif r < 0.12:
                    col = DIRT[2]
                elif r < 0.15:
                    col = DIRT[0]
            c.put(x, y, col)
    # 바퀴·발자국 자국 몇 줄, 작은 돌
    for x0, y0, n in ((20, 14, 30), (110, 20, 24), (150, 12, 18)):
        for i in range(n):
            c.put((x0 + i) % W, y0 + (i // 9) % 2, DIRT[0])
    for sx, sy in ((48, 24), (92, 10), (171, 26), (133, 17)):
        c.rect(sx, sy, sx + 1, sy, hexc('a7a39c'))
        c.put(sx, sy - 1, hexc('c9c5bd'))
    c.save('park_ground')


def wave(x, w, terms):
    return sum(a * math.sin(2 * math.pi * (k * x / w) + p) for a, k, p in terms)


def bg_park_far():
    # 1599 x 480 (533 x 160칸): 둥근 나무 꼭대기가 이어진 먼 숲 (아랫변 = 도로)
    W, H = 533, 160
    c = Canvas(1599, 480, 0, 0)
    tops = []
    for x in range(W):
        # 둥근 나무 머리: 큰 물결 + 나무마다 반원
        cell = x % 22
        bump = math.sqrt(max(0, 1 - ((cell - 11) / 11) ** 2)) * 6
        tops.append(round(104 - bump + wave(x, W, [(5, 3, 0.7), (3, 7, 2.2)])))
    for x in range(W):
        for y in range(tops[x], H):
            col = FAR[2] if y == tops[x] else FAR[1] if y < tops[x] + 3 else FAR[0]
            if y > tops[x] + 3 and (x * 5 + y * 3) % 19 == 0:
                col = FAR[1]
            c.put(x, y, col)
    c.save('bg_park_far')


def round_tree(c, cx, base, r, trunk_h):
    # 줄기 + 둥근 수관 (왼쪽 위 밝게, 오른쪽 아래 어둡게), 외곽선은 따로
    c.rect(cx - 2, base - trunk_h, cx + 2, base, BARK[1])
    c.rect(cx - 2, base - trunk_h, cx - 2, base, BARK[2])
    c.rect(cx + 2, base - trunk_h, cx + 2, base, BARK[0])
    cy = base - trunk_h - r + 3
    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 2, cx + r + 3):
            dx, dy = x - cx, y - cy
            bumpy = r + (1 if (x * 3 + y) % 7 == 0 else 0)
            if dx * dx + dy * dy <= bumpy * bumpy:
                d = (dx + dy) / r
                col = LEAF[3] if d < -0.9 else LEAF[2] if d < -0.1 else LEAF[1] if d < 0.7 else LEAF[0]
                if dith(x, y, 0.15) and col != LEAF[0]:
                    col = LEAF[max(LEAF.index(col) - 1, 0)]
                c.put(x, y, col)
    # 수관 안 그늘 덩어리 몇 개
    for ox, oy in ((-r // 2, r // 3), (r // 3, -r // 4), (r // 2, r // 2)):
        for y in range(-2, 2):
            for x in range(-3, 3):
                if x * x + y * y * 2 <= 6:
                    c.put(cx + ox + x, cy + oy + y, LEAF[0] if c.get(cx + ox + x, cy + oy + y) else None)


def bench(c, x, base):
    # 등받이 있는 나무 벤치 (옆에서 본 앞모습), 폭 24칸
    for lx in (x + 2, x + 21):
        c.rect(lx, base - 6, lx + 1, base, IRON[1])
    c.rect(x, base - 7, x + 23, base - 6, BENCH[1])       # 앉는 판
    c.rect(x, base - 7, x + 23, base - 7, BENCH[2])
    c.rect(x + 1, base - 13, x + 22, base - 12, BENCH[1])  # 등받이 판 두 줄
    c.rect(x + 1, base - 10, x + 22, base - 9, BENCH[0])
    c.rect(x + 1, base - 13, x + 22, base - 13, BENCH[2])
    for lx in (x + 2, x + 21):
        c.rect(lx, base - 13, lx, base - 7, IRON[0])


def lamp(c, x, base):
    # 공원 가로등: 가는 쇠기둥 + 둥근 등
    c.rect(x - 1, base - 48, x + 1, base, IRON[1])
    c.rect(x - 1, base - 48, x - 1, base, IRON[2])
    c.rect(x - 2, base - 3, x + 2, base, IRON[0])         # 받침
    c.rect(x - 3, base - 52, x + 3, base - 49, LAMP[0])   # 등
    c.rect(x - 2, base - 52, x, base - 51, LAMP[1])
    c.rect(x - 4, base - 53, x + 4, base - 53, IRON[0])   # 갓
    c.rect(x - 2, base - 54, x + 2, base - 54, IRON[1])


def fence(c, x0, x1, base):
    # 낮은 나무 울타리 (기둥 + 가로대 두 줄)
    for x in range(x0, x1 + 1):
        if (x - x0) % 8 == 0:
            c.rect(x, base - 10, x + 1, base, FENCE[1])
            c.put(x, base - 10, FENCE[2])
    c.rect(x0, base - 8, x1 + 1, base - 7, FENCE[1])
    c.rect(x0, base - 4, x1 + 1, base - 3, FENCE[0])
    c.rect(x0, base - 8, x1 + 1, base - 8, FENCE[2])


def hedge(c, x0, x1, base, h):
    for x in range(x0, x1 + 1):
        top = base - h + round(1.2 * math.sin(x * 0.8))
        for y in range(top, base + 1):
            col = GRASS[2] if y == top else GRASS[1] if y < top + 3 else GRASS[0]
            c.put(x, y, col)


def bg_park_near():
    # 1599 x 420 (533 x 140칸): 가운데(싸울 자리)는 비우고 양옆에 나무·벤치·가로등·울타리
    # 칸 x = 화면 x - 20 (보스 무대는 카메라가 고정이라 그림 왼쪽 끝 = 플레이 칸 왼쪽)
    c = Canvas(1599, 420, 0, 0)
    base = 139
    # 왼쪽 무리 (화면 20 ~ 약 470)
    hedge(c, 0, 150, base, 6)
    round_tree(c, 22, base, 21, 22)
    round_tree(c, 92, base, 17, 18)
    fence(c, 0, 120, base)
    bench(c, 112, base)
    lamp(c, 146, base)
    # 오른쪽 무리 (화면 약 1130 ~ 1580)
    hedge(c, 370, 532, base, 6)
    lamp(c, 384, base)
    bench(c, 396, base)
    fence(c, 424, 532, base)
    round_tree(c, 448, base, 18, 19)
    round_tree(c, 510, base, 22, 24)
    c.outline()
    c.save('bg_park_near')


def park_tint():
    # 저녁빛 판 (작은 주황 한 장, 게임이 그림 칸 크기로 늘리고 흐리게 그림)
    c = Canvas(4, 4, 0, 0, k=1)
    c.rect(0, 0, 3, 3, hexc('ff9a48'))
    c.save('park_tint')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    park_ground()
    bg_park_far()
    bg_park_near()
    park_tint()
