# 픽셀 아트 보스 환경미화원: boss.png (한 줄 = 한 동작, 한 칸 = 화면 330 x 270 = 110 x 90칸) + boss.json
# 생김새는 planning/preview/boss_ref.png: 흰머리 할아버지, 올리브 벙거지, 주황 조끼 + 회색 반사띠, 남회색 긴팔 셔츠,
# 진회색 바지, 흰 목장갑, 갈색 작업화, 싸리 빗자루(앞 손), 초록 쓰레받기(뒤 손)
# 완전한 옆모습으로 왼쪽을 봄 (게임은 오른쪽을 볼 때 좌우 뒤집음), 발 = 칸 아랫변, 몸 가운데 = 칸 가로 가운데 (55칸)
# 그림 1칸 = 화면 3px, 3단계 명암 + INK 외곽선
# 저장소 루트에서: python tools/pixelart/make_boss.py  -> resource/pixel/parts/boss.png, boss.json
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_city import INK, OUT, Canvas, hexc, write_png  # noqa: E402
from make_guard import limb  # noqa: E402
from make_items import ellipse, poly  # noqa: E402

CELL_W, CELL_H = 330, 270           # 화면 px
AW, AH = CELL_W // 3, CELL_H // 3   # 110 x 90칸
FOOT = AH - 1                       # 발이 닿는 줄 (89)

# 참고 그림에서 뽑은 색 (어둠 -> 밝음)
HAT = [hexc('55573d'), hexc('737655'), hexc('939670'), hexc('b0b28c')]
HAIR = [hexc('a9a9a6'), hexc('d2d2cf'), hexc('f0f0ec')]
SKIN = [hexc('b97c5c'), hexc('d99c78'), hexc('eebd96')]
ANGRY = hexc('e0786a')
VEST = [hexc('c4520f'), hexc('e66f18'), hexc('f78f2a'), hexc('ffb453')]
STRIPE = [hexc('8f969c'), hexc('bcc2c6'), hexc('dfe3e5')]
SHIRT = [hexc('39445a'), hexc('4d5a74'), hexc('66758f')]
PANTS = [hexc('35383d'), hexc('494d53'), hexc('5f646a')]
GLOVE = [hexc('bdbbb0'), hexc('dddbd0'), hexc('f8f6ec')]
SHOE = [hexc('3a271b'), hexc('553a27'), hexc('70503a')]
WOOD = [hexc('6e4426'), hexc('94613a'), hexc('b7834f')]
STRAW = [hexc('7d5e2c'), hexc('a3803f'), hexc('c4a25a'), hexc('dcc07c')]
BIND = hexc('3d3a36')
PAN = [hexc('465f3d'), hexc('5f7d52'), hexc('7e9c6e'), hexc('9cb88a')]
MOUTH = hexc('8a4a3a')
UNDER = hexc('e8e6e0')
BLUSH = hexc('e89a84')


# ---------- 부품 ----------

def broom(c, grip, angle, up=16, down=22, straw_len=21):
    # 빗자루: grip = 잡은 손 칸, angle = 자루 방향(라디안, 0 = 아래로 곧게, 양수 = 끝이 오른쪽으로)
    # 자루는 손에서 위로 up칸, 아래로 down칸, 그 끝에서 싸리 다발이 straw_len칸 퍼짐
    gx, gy = grip
    dx, dy = math.sin(angle), math.cos(angle)
    top = (gx - dx * up, gy - dy * up)
    bind = (gx + dx * down, gy + dy * down)
    limb(c, top, bind, 0.9, WOOD[1])
    limb(c, (top[0] - 0.6 * dy, top[1] + 0.6 * dx), (bind[0] - 0.6 * dy, bind[1] + 0.6 * dx), 0.3, WOOD[2])
    # 싸리 다발: 축 방향 u (0 = 묶음), 옆 방향 v, 끝으로 갈수록 넓게
    w0, w1 = 2.5, 8.5
    bx, by = bind
    span = straw_len + 10
    for y in range(math.floor(by - span), math.ceil(by + span)):
        for x in range(math.floor(bx - span), math.ceil(bx + span)):
            rx, ry = x - bx, y - by
            u = rx * dx + ry * dy
            v = rx * dy - ry * dx
            if 0 <= u <= straw_len and abs(v) <= w0 + (w1 - w0) * (u / straw_len) ** 0.8:
                strand = int(v * 1.4 + 20) % 4
                col = STRAW[[1, 2, 3, 2][strand]]
                if v > (w0 + (w1 - w0) * u / straw_len) * 0.45:
                    col = STRAW[0] if strand % 2 == 0 else STRAW[1]     # 오른쪽(그늘) 가닥
                if u > straw_len - 2 and strand % 2 == 1:
                    continue                                            # 끝이 들쭉날쭉
                c.put(x, y, col)
    # 묶은 끈 두 줄
    for k in (2, 5):
        for s in range(-4, 5):
            c.put(round(bx + dx * k + dy * s * 0.8), round(by + dy * k - dx * s * 0.8), BIND)


def glove(c, x, y, r=2.6):
    ellipse(c, x, y, r, r * 0.9, GLOVE[1])
    ellipse(c, x - 0.8, y - 0.8, r * 0.5, r * 0.45, GLOVE[2])
    c.put(round(x + r * 0.6), round(y + r * 0.5), GLOVE[0])


def arm(c, shoulder, elbow, hand, back):
    # 소매 (뒤 팔은 어둡게), 앞 팔은 앞쪽에 빛 줄
    col = SHIRT[0] if back else SHIRT[1]
    limb(c, shoulder, elbow, 2.5, col)
    limb(c, elbow, hand, 2.2, col)
    if not back:
        sx, sy = shoulder
        ex, ey = elbow
        limb(c, (sx - 1.2, sy), (ex - 1.2, ey), 0.5, SHIRT[2])


def dustpan(c, hx, hy, open_left=False):
    # 들고 있는 쓰레받기 (옆모습, 손 = 손잡이 위 끝), 몸통은 아래로 매달림, open_left면 입구가 앞(왼쪽)
    c.rect(hx - 1, hy, hx, hy + 5, PAN[1])                     # 손잡이
    c.rect(hx - 1, hy, hx - 1, hy + 5, PAN[2])
    top, bot = hy + 6, hy + 15
    if open_left:
        pts = [(hx - 8, top), (hx + 4, top), (hx + 5, bot), (hx - 6, bot)]
    else:
        pts = [(hx - 4, top), (hx + 8, top), (hx + 6, bot), (hx - 5, bot)]
    poly(c, pts, PAN[1])
    c.rect(pts[0][0] + 1, top, pts[1][0] - 1, top, PAN[3])
    c.rect(pts[0][0] + 1, top + 1, pts[1][0] - 2, top + 2, PAN[2])
    c.rect(pts[3][0] + 1, bot - 1, pts[2][0] - 1, bot - 1, PAN[0])
    for k in range(3):                                         # 골 무늬
        c.rect(pts[0][0] + 3 + k * 3, top + 4, pts[0][0] + 3 + k * 3, bot - 2, PAN[0])


def leg(c, hip, knee, foot, back):
    col = PANTS[0] if back else PANTS[1]
    limb(c, hip, knee, 3.3, col)
    limb(c, knee, foot, 2.9, col)
    if not back:
        limb(c, (hip[0] - 1.6, hip[1] + 1), (knee[0] - 1.6, knee[1]), 0.5, PANTS[2])
    fx, fy = foot
    # 작업화 (옆모습): 발끝이 왼쪽 (앞)
    shoe = SHOE[0] if back else SHOE[1]
    c.rect(fx - 6, fy + 1, fx + 3, fy + 3, shoe)
    c.rect(fx - 4, fy, fx + 2, fy, shoe)
    c.rect(fx - 6, fy + 3, fx + 3, fy + 3, SHOE[0])            # 밑창
    if not back:
        c.rect(fx - 5, fy + 1, fx - 3, fy + 1, SHOE[2])


def head(c, hx, hy, mood='calm'):
    # 옆모습 머리 (왼쪽을 봄): hx·hy = 머리 가운데, 얼굴 앞(코)이 왼쪽, 귀·흰 뒷머리가 오른쪽
    c.rect(hx, hy + 5, hx + 4, hy + 9, SKIN[0])                # 목
    face = ANGRY if mood == 'angry' else SKIN[1]
    ellipse(c, hx, hy, 6.4, 7.2, face)
    ellipse(c, hx - 3, hy - 3, 2.4, 1.6, SKIN[2])              # 이마 밝음
    c.rect(hx - 6, hy + 4, hx - 3, hy + 6, face)               # 턱 (앞으로)
    # 흰 뒷머리·옆머리 (모자 아래로 보임)
    poly(c, [(hx + 1, hy - 4), (hx + 6, hy - 4), (hx + 7, hy + 3), (hx + 4, hy + 5), (hx + 2, hy + 1)], HAIR[1])
    c.rect(hx + 5, hy - 3, hx + 6, hy + 2, HAIR[2])
    c.rect(hx + 7, hy - 1, hx + 7, hy + 3, HAIR[0])
    ellipse(c, hx + 2, hy + 1, 1.6, 2.2, SKIN[0])              # 귀
    c.put(hx + 2, hy + 1, SKIN[1])
    # 코 (앞으로 둥글게)
    c.rect(hx - 8, hy, hx - 6, hy + 2, face)
    c.put(hx - 8, hy + 2, SKIN[0])
    c.put(hx - 7, hy + 3, SKIN[0])
    # 눈썹(흰), 눈 하나, 볼, 입
    c.rect(hx - 5, hy - 2, hx - 3, hy - 2, HAIR[2])
    if mood == 'angry':
        c.put(hx - 2, hy - 2, HAIR[2])                         # 치켜올린 눈썹
        c.put(hx - 6, hy - 3, HAIR[2])
        c.rect(hx - 5, hy, hx - 4, hy, INK)
        c.rect(hx - 6, hy + 4, hx - 4, hy + 5, MOUTH)
        c.rect(hx - 6, hy + 4, hx - 4, hy + 4, hexc('ffffff'))
    elif mood == 'hurt':
        c.put(hx - 5, hy - 1, INK)                             # 질끈 감은 눈 (>)
        c.put(hx - 4, hy, INK)
        c.put(hx - 5, hy + 1, INK)
        c.rect(hx - 6, hy + 4, hx - 5, hy + 5, MOUTH)
    elif mood == 'down':
        c.rect(hx - 5, hy, hx - 3, hy, INK)                    # 감은 눈 (-)
        c.rect(hx - 6, hy + 5, hx - 4, hy + 5, MOUTH)
    else:
        c.put(hx - 6, hy + 1, INK)                             # 웃는 눈 (아래로 둥근 선)
        c.rect(hx - 5, hy, hx - 4, hy, INK)
        c.put(hx - 3, hy + 1, INK)
        c.rect(hx - 4, hy + 2, hx - 3, hy + 2, BLUSH)          # 볼
        c.rect(hx - 6, hy + 5, hx - 4, hy + 5, MOUTH)
        c.put(hx - 7, hy + 4, MOUTH)
    c.put(hx - 2, hy + 4, SKIN[0])                             # 팔자 주름


def hat(c, hx, hy, tilt=0):
    # 올리브 벙거지 (옆모습): 둥근 윗부분 + 앞뒤로 처진 챙, hx·hy = 머리 가운데 (tilt = 모자가 들썩이는 칸)
    y = hy - 4 - tilt
    ellipse(c, hx + 0.5, y - 4, 6.6, 3.8, HAT[1])
    ellipse(c, hx - 1.5, y - 6, 3.2, 1.6, HAT[3])
    ellipse(c, hx + 4, y - 3, 2.4, 2.0, HAT[0])
    c.rect(hx - 6, y - 2, hx + 7, y - 1, HAT[0])               # 띠
    c.put(hx - 4, y - 2, HAT[2])
    poly(c, [(hx - 11, y + 2), (hx - 7, y), (hx + 8, y), (hx + 11, y + 2), (hx + 9, y + 3), (hx - 9, y + 3)], HAT[2])
    c.rect(hx - 9, y + 2, hx + 9, y + 2, HAT[1])
    c.rect(hx - 8, y + 3, hx + 8, y + 3, HAT[0])


def torso(c, t, w, lean=0):
    # 옆모습 몸통 (왼쪽을 봄): 셔츠 위에 조끼, 앞(왼쪽)에 여밈과 반사띠, 등은 살짝 굽음
    # t = 어깨 줄, w = 허리 줄, lean = 위쪽이 앞으로 기운 칸
    L = lean
    poly(c, [(49 - L, t), (59 - L, t - 0.5), (62 - L, t + 3), (62, w), (47, w), (47 - L, t + 3)], SHIRT[1])
    poly(c, [(49 - L, t + 1), (58 - L, t + 0.5), (61 - L, t + 3), (61, w - 2), (47, w - 2), (47 - L, t + 4)], VEST[1])
    poly(c, [(57 - L, t + 1), (58 - L, t + 0.5), (61 - L, t + 3), (61, w - 2), (58, w - 2)], VEST[0])    # 등 (그늘)
    poly(c, [(48 - L, t + 3), (51 - L, t + 2), (50, w - 3), (47.5, w - 3)], VEST[2])                   # 앞 빛
    c.rect(49 - L, t + 1, 49 - L, t + 3, UNDER)                # 여밈 사이 흰 속옷
    sy = (t + w) // 2 + 1                                      # 반사띠
    c.rect(47, sy, 61, sy + 1, STRIPE[1])
    c.rect(47, sy, 61, sy, STRIPE[2])
    c.rect(58, sy, 61, sy + 1, STRIPE[0])
    poly(c, [(50 - L, t - 1), (54 - L, t - 1), (53 - L, t + 2), (50 - L, t + 2)], SHIRT[2])   # 칼라
    c.rect(47, w - 2, 62, w, SHIRT[0])                         # 셔츠 밑단


# 기본 자세: 다리 (무릎, 발), 팔 (팔꿈치, 손), 빗자루 (쥔 곳, 각도, 위 길이, 아래 길이)
BASE = {
    'bob': 0, 'lean': 0, 'mood': 'calm', 'hat_tilt': 0,
    'front_leg': ((51, 74), (49, FOOT - 3)),
    'back_leg': ((58, 74), (60, FOOT - 3)),
    'front_elbow': (55, 50), 'front_hand': (42, 52),
    'back_elbow': (59, 50), 'back_hand': (63, 58),
    'broom': ((41, 52), -0.03, 22, 17),
    'pan': 'hand',          # 'hand' 뒤 손에 듦, 'none' 없음 (바닥에 놓음)
    'drop': 0,              # 윗몸이 내려간 칸 (주저앉음)
    'hip': (57, 53),        # 엉덩이 x (뒤, 앞)
    'steam': -1,            # 0·1이면 머리 위 김 (화남, 장마다 모양이 다름)
}


def figure(pose):
    # 한 장: 뒤 다리 -> 뒤 팔·쓰레받기 -> 앞 다리 -> 몸통 -> 머리 -> 빗자루 -> 앞 팔 순서
    p = dict(BASE)
    p.update(pose)
    c = Canvas(CELL_W, CELL_H, 0, 0)
    b, L, d = p['bob'], p['lean'], p['drop']
    hip_y = 62 + d
    leg(c, (p['hip'][0], hip_y), *p['back_leg'], back=True)
    sx, sy = 57 - L, 40 + b + d                                # 어깨 (몸통 가운데 위)
    if p['pan'] == 'hand':
        hx, hy = p['back_hand']
        dustpan(c, hx, hy + 1)
    arm(c, (sx + 1, sy), p['back_elbow'], p['back_hand'], back=True)
    glove(c, *p['back_hand'], 2.3)
    leg(c, (p['hip'][1], hip_y), *p['front_leg'], back=False)
    torso(c, 38 + b + d, 62 + d, L)
    head(c, 54 - L, 29 + b + d, p['mood'])
    hat(c, 54 - L, 29 + b + d, p['hat_tilt'])
    if p['steam'] >= 0:
        steam(c, 54 - L, 29 + b + d - 16, p['steam'])
    if p['broom'] is not None:
        grip, angle, up, down = p['broom']
        broom(c, grip, angle, up=up, down=down)
    arm(c, (sx, sy), p['front_elbow'], p['front_hand'], back=False)
    glove(c, *p['front_hand'], 2.6)
    c.outline()
    return c


# ---------- 동작 ----------

def idle(f):
    # 빗자루를 앞 손에 세워 쥐고, 쓰레받기는 뒤 손에 늘어뜨림, 숨 쉬기 (2장째는 어깨·머리가 1칸 내려감)
    b = f % 2
    return figure({'bob': b, 'front_elbow': (55, 50 + b), 'front_hand': (42, 52 + b),
                   'broom': ((41, 52 + b), -0.03, 22, 17),
                   'back_elbow': (59, 50 + b), 'back_hand': (63, 58 + b)})


def dustpan_ground():
    # 바닥에 놓인 쓰레받기 (옆모습, 입구가 오른쪽): 20 x 14칸 (화면 60 x 42), 아랫변 = 바닥
    c = Canvas(60, 42, 0, 0)
    poly(c, [(1, 4), (6, 4), (6, 12), (19, 12), (19, 13), (1, 13)], PAN[1])      # 등판 + 바닥판
    c.rect(1, 4, 1, 12, PAN[2])
    c.rect(2, 12, 18, 12, PAN[2])
    c.rect(2, 13, 19, 13, PAN[0])
    poly(c, [(2, 5), (6, 5), (17, 11), (6, 11)], PAN[0])                           # 안쪽 그늘
    c.rect(3, 0, 4, 4, PAN[1])                                                    # 손잡이
    c.rect(3, 0, 3, 4, PAN[3])
    c.outline()
    c.save('dustpan')


def steam(c, x, y, f):
    # 화남: 모자 위로 오르는 김 두 줄기 (장마다 높이가 다름)
    for i, (ox, oy) in enumerate(((-4, 0), (4, -2))):
        k = (f + i) % 2
        ellipse(c, x + ox, y + oy - 2 * k, 2.2, 1.6, hexc('ffffff'))
        ellipse(c, x + ox + 1, y + oy - 4 - 2 * k, 1.6, 1.2, hexc('e8eef2'))


def lying(src):
    # 서 있는 그림을 뒤로 넘어지게 90도 돌림: 발은 왼쪽, 머리는 오른쪽, 등이 바닥
    c = Canvas(CELL_W, CELL_H, 0, 0)
    for y in range(-1, AH):
        for x in range(-1, AW):
            col = src.get(x, y)
            if col:
                c.put(30 + (FOOT - y), FOOT - 64 + x, col)
    return c


def walk(f):
    # 4장: 보폭 큼 -> 모음 -> 보폭 큼(다리 바뀜) -> 모음, 빗자루는 살짝 기울여 들고 쓰레받기는 흔들림
    stride = f % 2 == 0
    b = -1 if stride else 0
    if stride:
        fwd = ((48, 73), (44, FOOT - 3))
        rear = ((59, 74), (64, FOOT - 3))
        front_leg, back_leg = (rear, fwd) if f == 2 else (fwd, rear)
    else:
        front_leg, back_leg = ((52, 74), (52, FOOT - 3)), ((56, 74), (57, FOOT - 3))
    sw = 0 if not stride else (1 if f == 2 else -1)
    return figure({'bob': b, 'front_leg': front_leg, 'back_leg': back_leg,
                   'front_elbow': (55, 50 + b), 'front_hand': (43, 53 + b),
                   'broom': ((42, 53 + b), -0.18, 22, 15),
                   'back_elbow': (60 + sw, 50 + b), 'back_hand': (63 + 2 * sw, 58 + b)})


def sweep(f):
    # 0 예고: 빗자루를 뒤로 크게 젖힘 / 1·2 공격: 앞쪽 바닥을 쓸고 지나감 / 3 빈틈: 끝이 바닥에 닿은 채 멈춤
    poses = [
        {'lean': -2, 'front_elbow': (61, 49), 'front_hand': (62, 55), 'broom': ((62, 55), 0.95, 16, 14),
         'back_elbow': (61, 50), 'back_hand': (64, 57)},
        {'lean': 2, 'front_elbow': (52, 50), 'front_hand': (46, 58), 'broom': ((46, 58), -0.45, 16, 12),
         'front_leg': ((49, 74), (46, FOOT - 3))},
        {'lean': 4, 'front_elbow': (50, 50), 'front_hand': (40, 58), 'broom': ((40, 58), -1.05, 16, 12),
         'front_leg': ((48, 74), (44, FOOT - 3))},
        {'lean': 3, 'bob': 1, 'front_elbow': (51, 51), 'front_hand': (41, 62), 'broom': ((41, 62), -0.95, 16, 12),
         'front_leg': ((49, 74), (46, FOOT - 3))},
    ]
    return figure(poses[f])


def dustpan_anim(f):
    # 0 예고: 허리를 굽혀 쓰레받기를 내려놓음 / 1·2 공격: 쓰레받기 쪽으로 쓸어 담음 / 3 빈틈: 집어 들고 허리 폄
    poses = [
        {'lean': 5, 'bob': 2, 'pan': 'none', 'back_elbow': (54, 52), 'back_hand': (46, 63),
         'front_elbow': (52, 50), 'front_hand': (44, 54), 'broom': ((43, 54), -0.25, 20, 15)},
        {'lean': 4, 'bob': 1, 'pan': 'none', 'back_elbow': (57, 50), 'back_hand': (52, 56),
         'front_elbow': (52, 51), 'front_hand': (44, 60), 'broom': ((44, 60), -0.55, 18, 12),
         'front_leg': ((49, 74), (46, FOOT - 3))},
        {'lean': 4, 'bob': 1, 'pan': 'none', 'back_elbow': (57, 50), 'back_hand': (52, 58),
         'front_elbow': (51, 51), 'front_hand': (40, 60), 'broom': ((40, 60), -0.85, 18, 12),
         'front_leg': ((49, 74), (46, FOOT - 3))},
        {'lean': 2, 'bob': 1, 'back_elbow': (56, 52), 'back_hand': (54, 60),
         'front_elbow': (55, 50), 'front_hand': (43, 53), 'broom': ((42, 53), -0.05, 22, 17)},
    ]
    return figure(poses[f])


def slam(f):
    # 0 예고: 빗자루를 두 손으로 머리 위로 높이 듦 / 1 공격: 앞쪽 바닥을 내리찍음 / 2 빈틈: 박힌 빗자루를 뽑음
    poses = [
        {'lean': -2, 'pan': 'none', 'front_elbow': (52, 32), 'front_hand': (55, 25),
         'back_elbow': (58, 33), 'back_hand': (58, 26), 'broom': ((56, 26), 2.3, 12, 6)},
        {'lean': 5, 'bob': 2, 'pan': 'none', 'front_elbow': (48, 50), 'front_hand': (39, 60),
         'back_elbow': (52, 51), 'back_hand': (43, 59), 'broom': ((39, 60), -0.95, 12, 14),
         'front_leg': ((48, 74), (44, FOOT - 3))},
        {'lean': 3, 'bob': 1, 'pan': 'none', 'hat_tilt': 1, 'front_elbow': (51, 50), 'front_hand': (43, 58),
         'back_elbow': (55, 50), 'back_hand': (47, 57), 'broom': ((41, 59), -0.85, 12, 14)},
    ]
    return figure(poses[f])


def hit(f):
    # 휘청: 뒤로 젖혀지고 모자가 들썩, 눈을 질끈
    return figure({'lean': -3, 'mood': 'hurt', 'hat_tilt': 2,
                   'front_elbow': (56, 49), 'front_hand': (46, 50), 'broom': ((45, 50), 0.2, 22, 17)})


def angry(f):
    # 2장: 빗자루를 땅에 짚고 부르르 (얼굴 빨개짐 + 김)
    return figure({'mood': 'angry', 'bob': f % 2, 'hat_tilt': f % 2, 'steam': f,
                   'front_elbow': (55, 49), 'front_hand': (42, 48), 'broom': ((41, 48), 0.0, 18, 21)})


def down(f):
    # 0 휘청 / 1 주저앉음 (다리를 앞으로 뻗음) / 2 누움 (빗자루가 옆에 떨어짐)
    if f == 0:
        return figure({'lean': -4, 'mood': 'hurt', 'hat_tilt': 3, 'pan': 'none',
                       'front_elbow': (57, 49), 'front_hand': (50, 46), 'broom': ((40, 52), 0.55, 18, 17),
                       'back_elbow': (62, 47), 'back_hand': (66, 52)})
    if f == 1:
        c = figure({'drop': 20, 'mood': 'hurt', 'hat_tilt': 1, 'pan': 'none', 'broom': None, 'lean': -1,
                    'hip': (58, 55), 'front_leg': ((44, 80), (31, FOOT - 3)), 'back_leg': ((46, 82), (35, FOOT - 3)),
                    'front_elbow': (60, 69), 'front_hand': (64, 79), 'back_elbow': (62, 69), 'back_hand': (67, 80)})
        broom(c, (70, 87), 1.56, 0, 4)
        c.outline()
        return c
    body = figure({'mood': 'down', 'pan': 'none', 'broom': None,
                   'front_elbow': (52, 50), 'front_hand': (50, 58), 'back_elbow': (60, 50), 'back_hand': (61, 58)})
    c = lying(body)
    broom(c, (24, 87), -1.56, 10, 2)
    c.outline()
    return c


# 동작: (이름, 그리는 함수, 장수, fps) — 장 번호는 boss.py의 Boss.pose가 고름 (fps는 반복 동작만)
ANIMS = [('idle', idle, 2, 2), ('walk', walk, 4, 8), ('sweep', sweep, 4, 0), ('dustpan', dustpan_anim, 4, 6),
         ('slam', slam, 3, 0), ('hit', hit, 1, 0), ('angry', angry, 2, 8), ('down', down, 3, 0)]


def main():
    cols_n = max(n for _, _, n, _ in ANIMS)
    W, H = CELL_W * cols_n, CELL_H * len(ANIMS)
    rows = [bytearray(W * 4) for _ in range(H)]
    info = {'cell': [CELL_W, CELL_H], 'anchor': [CELL_W // 2, 0],
            'note': '한 줄 = 한 동작 (위에서부터), 왼쪽을 봄, anchor = 칸 왼쪽 아래에서 잰 발 가운데', 'anims': {}}
    for r, (name, fn, n, fps) in enumerate(ANIMS):
        info['anims'][name] = {'row': r, 'frames': n, 'fps': fps}
        for f in range(n):
            cv = fn(f)
            for Y in range(CELL_H):
                for X in range(CELL_W):
                    col = cv.pixel(X, Y)
                    if col:
                        x, y = f * CELL_W + X, r * CELL_H + Y
                        rows[y][x * 4:x * 4 + 4] = bytes(col)
    write_png(os.path.join(OUT, 'boss.png'), W, H, rows)
    with open(os.path.join(OUT, 'boss.json'), 'w', encoding='utf-8') as fp:
        json.dump(info, fp, ensure_ascii=False, indent=1)
    print('boss', (W, H), [a[0] for a in ANIMS])


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    main()
    dustpan_ground()
