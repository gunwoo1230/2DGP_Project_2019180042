# 픽셀 아트 경비원: guard_run.png (4장 x 159x170, 오른쪽을 봄, 아랫변 = 땅) + guard_hat.png (화면 밖 표시 모자 112x75)
# 그림 1칸 = 화면 3px, 순서: 보폭 큼 -> 모음 -> 보폭 큼(다리 바뀜) -> 모음 (resource/parts/guard.json 그대로)
# 저장소 루트에서: python tools/pixelart/make_guard.py
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_city import INK, OUT, Canvas, hexc, write_png  # noqa: E402
from make_items import ellipse, poly  # noqa: E402

CELL_W, CELL_H, FRAMES = 159, 170, 4
SKIN = [hexc('c98a68'), hexc('eab08c'), hexc('f6cfae')]
HAIR = [hexc('8e8e96'), hexc('bcbcc4')]
CAP = [hexc('1f2a4d'), hexc('2f3f6e'), hexc('46599a')]
BADGE = [hexc('d99a20'), hexc('ffd34a')]
SHIRT = [hexc('7d828d'), hexc('a3a8b1'), hexc('c6c9cf')]
PANTS = [hexc('3e2f25'), hexc('5b4636'), hexc('73594a')]
SHOE = [hexc('1e1b1d'), hexc('3a3538')]
BELT = hexc('2e2626')
MOUTH = [hexc('6a1e24'), hexc('d65c5c')]


def limb(c, p0, p1, r, col):
    # 두께 r인 막대 (양끝 둥글게)
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    L2 = dx * dx + dy * dy or 1
    for y in range(math.floor(min(y0, y1) - r), math.ceil(max(y0, y1) + r) + 1):
        for x in range(math.floor(min(x0, x1) - r), math.ceil(max(x0, x1) + r) + 1):
            t = max(0, min(1, ((x - x0) * dx + (y - y0) * dy) / L2))
            if (x - x0 - t * dx) ** 2 + (y - y0 - t * dy) ** 2 <= r * r:
                c.put(x, y, col)


def leg(c, hip, knee, foot, toe_dir, back):
    pants = PANTS[0] if back else PANTS[1]
    limb(c, hip, knee, 3, pants)
    limb(c, knee, foot, 2.6, pants)
    if not back:
        limb(c, (hip[0] + 1, hip[1] - 1), (knee[0] + 1, knee[1] - 1), 1, PANTS[2])
    fx, fy = foot
    # 신발: 발끝 방향으로 길게
    shoe = SHOE[0] if back else SHOE[1]
    c.rect(min(fx - 2, fx + 4 * toe_dir), fy + 1, max(fx + 2, fx + 4 * toe_dir), fy + 3, shoe)
    c.rect(min(fx - 2, fx + 4 * toe_dir), fy + 3, max(fx + 2, fx + 4 * toe_dir), fy + 3, SHOE[0])


def arm(c, shoulder, hand, back):
    col = SHIRT[0] if back else SHIRT[1]
    sx, sy = shoulder
    hx, hy = hand
    elbow = ((sx + hx) / 2 + 1, (sy + hy) / 2 + 2)
    limb(c, shoulder, elbow, 2.6, col)
    limb(c, elbow, (hx - 2, hy), 2.2, col)
    # 손 (손가락 벌림)
    ellipse(c, hx, hy, 2.4, 2.2, SKIN[0] if back else SKIN[1])
    for i in range(3):
        c.put(hx + 2 + (i % 2), hy - 2 + i * 2, SKIN[1] if not back else SKIN[0])


def guard_frame(f):
    c = Canvas(CELL_W, CELL_H, 0, CELL_H % 3)
    ground = (CELL_H - CELL_H % 3) // 3 - 1     # 마지막 칸 줄 = 땅에 닿는 줄 (55)
    stride = f in (0, 2)
    up = 2 if stride else 0                     # 보폭 큰 장은 살짝 떠 있음
    swap = f in (2, 3)
    bob = -1 if stride else 0
    hip = (26, 36 - up + bob)
    # 다리 자세: (무릎, 발, 발끝 방향)
    if stride:
        front = ((35, 43 - up), (41, 50 - up), 1)
        rear = ((19, 43 - up), (11, 46 - up), -1)
    else:
        front = ((31, 45), (30, ground - 3), 1)
        rear = ((23, 45), (17, 49), -1)
    # 다리 바뀜(3·4장): 몸 뒤쪽(어두운) 다리가 앞으로 나가고 밝은 다리가 뒤로
    back_leg, front_leg = (front, rear) if swap else (rear, front)
    leg(c, (hip[0] - 1, hip[1]), *back_leg[:2], back_leg[2], back=True)
    # 뒤 팔 (몸 뒤)
    arm(c, (31, 22 + bob), (45, 26 + bob + (1 if f % 2 else 0)), back=True)
    # 몸통 (앞으로 기움)
    poly(c, [(24, 20 + bob), (36, 20 + bob), (33, 36 + bob), (20, 36 + bob)], SHIRT[1])
    poly(c, [(31, 21 + bob), (36, 20 + bob), (33, 36 + bob), (29, 36 + bob)], SHIRT[0])
    poly(c, [(24, 21 + bob), (27, 21 + bob), (23, 34 + bob), (21, 34 + bob)], SHIRT[2])
    c.rect(26, 26 + bob, 28, 28 + bob, SHIRT[0])                 # 주머니
    c.rect(20, 34 + bob, 33, 35 + bob, BELT)                     # 허리띠
    c.rect(19, 33 + bob, 21, 39 + bob, SHOE[0])                  # 권총집
    c.put(32, 23 + bob, BADGE[1])                                # 가슴 배지
    leg(c, hip, *front_leg[:2], front_leg[2], back=False)
    # 머리
    hx, hy = 31, 13 + bob
    c.rect(hx - 1, hy + 5, hx + 2, hy + 8, SKIN[0])              # 목
    ellipse(c, hx, hy, 6.5, 6.5, SKIN[1])
    ellipse(c, hx + 1.5, hy - 1, 3.5, 3, SKIN[2])
    poly(c, [(hx - 7, hy - 3), (hx - 2, hy - 3), (hx - 3, hy + 4), (hx - 7, hy + 2)], HAIR[1])   # 옆머리
    c.rect(hx - 6, hy, hx - 5, hy + 1, HAIR[0])
    ellipse(c, hx - 2, hy + 1, 1.6, 2, SKIN[0])                  # 귀
    # 얼굴: 화난 눈썹, 눈, 코, 벌린 입
    c.rect(hx + 1, hy - 2, hx + 4, hy - 2, INK)
    c.put(hx + 1, hy - 3, INK)
    c.put(hx + 3, hy - 1, INK)
    c.rect(hx + 6, hy - 1, hx + 7, hy + 1, SKIN[1])
    c.put(hx + 7, hy + 1, SKIN[0])
    c.rect(hx + 2, hy + 3, hx + 5, hy + 5, MOUTH[0])
    c.rect(hx + 3, hy + 5, hx + 4, hy + 5, MOUTH[1])
    c.rect(hx + 2, hy + 3, hx + 5, hy + 3, hexc('ffffff'))       # 이
    # 모자 (앞챙이 오른쪽)
    ellipse(c, hx - 0.5, hy - 5, 7, 3.5, CAP[1])
    c.rect(hx - 7, hy - 5, hx + 6, hy - 4, CAP[1])
    ellipse(c, hx - 2, hy - 6.5, 3.5, 1.5, CAP[2])
    c.rect(hx + 3, hy - 4, hx + 10, hy - 3, CAP[0])              # 챙
    c.rect(hx - 7, hy - 3, hx + 4, hy - 3, CAP[0])
    c.rect(hx + 1, hy - 7, hx + 2, hy - 6, BADGE[1])             # 모자 배지
    c.put(hx + 2, hy - 6, BADGE[0])
    # 앞 팔 (몸 앞)
    arm(c, (33, 22 + bob), (48, 22 + bob - (1 if f % 2 else 0)), back=False)
    c.outline()
    return c


def guard_run():
    rows = [bytearray(CELL_W * FRAMES * 4) for _ in range(CELL_H)]
    for f in range(FRAMES):
        cv = guard_frame(f)
        for Y in range(CELL_H):
            for X in range(CELL_W):
                col = cv.pixel(X, Y)
                if col:
                    x = f * CELL_W + X
                    rows[Y][x * 4:x * 4 + 4] = bytes(col)
    write_png(os.path.join(OUT, 'guard_run.png'), CELL_W * FRAMES, CELL_H, rows)
    print('guard_run', (CELL_W * FRAMES, CELL_H))


def guard_hat():
    # 화면 밖 표시용 큰 모자 (그림 크기·중심은 원래와 비슷하게)
    c = Canvas(112, 75, 1, 0)
    cx, cy = 18, 13
    ellipse(c, cx - 1, cy - 1, 13, 8, CAP[1])
    c.rect(cx - 14, cy - 1, cx + 12, cy + 2, CAP[1])
    ellipse(c, cx - 5, cy - 4, 6, 3, CAP[2])
    c.rect(cx - 14, cy + 3, cx + 18, cy + 5, CAP[0])             # 챙 (오른쪽)
    c.rect(cx + 12, cy + 2, cx + 19, cy + 3, CAP[0])
    ellipse(c, cx + 2, cy - 3, 3, 3, BADGE[1])
    c.put(cx + 3, cy - 2, BADGE[0])
    c.put(cx + 2, cy - 2, BADGE[0])
    c.outline()
    c.save('guard_hat')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    guard_run()
    guard_hat()
