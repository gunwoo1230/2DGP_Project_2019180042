# 보스 공격 이펙트를 크레용 그림으로 직접 그림 (도트 이펙트를 바꾸면 가는 선이 사라져 새로 그림)
# 저장소 루트에서: python tools/crayon/boss_fx.py [이름 ...]
#   resource/fx/sweep-dust       쓸기: 앞 땅에서 머리 위를 넘어 뒤로 휘는 큰 바람 ('ㄱ'자 판정을 덮음)
#   resource/fx/slam-impact      내려찍기: 찍은 자리에서 솟는 먼지 뭉치
#   resource/fx/slam-gust        내려찍기: 바닥을 따라 오른쪽으로 달리는 바람 띠 (왼쪽은 flip)
#   resource/fx/slam-gust-left   내려찍기: 무대 왼쪽 끝에서 솟구치는 회오리 바람
#   resource/fx/slam-gust-right  내려찍기: 무대 오른쪽 끝에서 솟구치는 회오리 바람
#   resource/ui_danger_hatch.png 예고 범위: 빨간 크레용 빗금 (이어 붙이는 타일)
# 이름·칸 크기·pivot·fps·장 수는 예전 pixelfx 시트와 같게 둠 (보스 코드·판정은 그대로)
# 시트는 화면 px 해상도로 그리고 meta.pixelfx.res = 2 (게임은 FX_SCALE 2배로 그리므로 칸 크기는 화면 px / 2)
# 좌표: 칸 왼쪽 위 기준 화면 px, 오른쪽 = 보스 앞 (보스가 왼쪽을 보면 게임이 좌우 뒤집음)
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crayon  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FX_DIR = os.path.join(ROOT, 'resource', 'fx')
RES = 2         # 화면 px / 이펙트 칸 px
SS = 2          # 매끈하게 그리려고 키워서 그린 뒤 줄임
MAX_SHEET = 4096    # 시트 한 변 최대 (그래픽 카드 텍스처 한도)

CREAM = (252, 244, 222)     # 바람·먼지 칠
DUST = (226, 206, 172)      # 먼지 그늘
LINE = (112, 84, 66)        # 갈색 크레용 선
RED = (214, 58, 48)         # 예고 빗금


def ease_out(t):
    t = min(max(t, 0), 1)
    return 1 - (1 - t) ** 2


def fade(t, start):
    # start 뒤로 1 -> 0
    return 1 if t <= start else max(0.0, 1 - (t - start) / (1 - start))


class Canvas:
    # 키워서 그리는 한 장 (좌표는 화면 px로 받음)
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new('RGBA', (w * SS, h * SS))
        self.d = ImageDraw.Draw(self.im)

    def line(self, pts, color, width, alpha=1.0):
        if len(pts) < 2 or alpha <= 0:
            return
        layer = Image.new('RGBA', self.im.size)
        d = ImageDraw.Draw(layer)
        p = [(x * SS, y * SS) for x, y in pts]
        c = (*color, int(255 * alpha))
        d.line(p, fill=c, width=max(1, int(width * SS)), joint='curve')
        r = width * SS / 2      # 끝을 둥글게
        for x, y in (p[0], p[-1]):
            d.ellipse((x - r, y - r, x + r, y + r), fill=c)
        self.im.alpha_composite(layer)

    def stroke(self, pts, width, alpha=1.0):
        # 갈색 테두리 + 크림색 속 (아이가 바람을 그린 두 겹 선)
        self.line(pts, LINE, width + 5, alpha)
        self.line(pts, CREAM, width, alpha)

    def puff(self, x, y, r, alpha=1.0):
        # 먼지 뭉치: 갈색 테두리 원 + 크림 속 + 아래쪽 그늘
        if r <= 0.5 or alpha <= 0:
            return
        layer = Image.new('RGBA', self.im.size)
        d = ImageDraw.Draw(layer)
        a = int(255 * alpha)
        R, X, Y = r * SS, x * SS, y * SS
        o = 2.5 * SS
        d.ellipse((X - R - o, Y - R - o, X + R + o, Y + R + o), fill=(*LINE, a))
        d.ellipse((X - R, Y - R, X + R, Y + R), fill=(*DUST, a))
        d.ellipse((X - R * 0.9, Y - R, X + R * 0.75, Y + R * 0.55), fill=(*CREAM, a))
        self.im.alpha_composite(layer)

    def done(self, seed=1):
        small = self.im.resize((self.w, self.h), Image.LANCZOS)
        return crayon.crayonize_soft(small, scale=1, seed=seed, blur_px=0, halo=0, wobble=0.7, gap=0.3,
                                     grain_size=1.3, angle=30)


def curl(cx, cy, r, turns=1.25, start=0.0, ccw=True, n=40):
    # 회오리 (안으로 감기는 나선)
    pts = []
    for i in range(n + 1):
        k = i / n
        a = start + (1 if ccw else -1) * 2 * math.pi * turns * k
        rr = r * (1 - 0.75 * k)
        pts.append((cx + rr * math.cos(a), cy - rr * math.sin(a)))
    return pts


def bezier(p0, p1, p2, p3, n=60):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        pts.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return pts


def part(pts, a, b):
    # 선의 a ~ b 비율 부분
    n = len(pts) - 1
    i0, i1 = int(round(min(a, b) * n)), int(round(max(a, b) * n))
    return pts[i0:i1 + 1]


# ---------- 쓸기 ----------
def sweep_frame(t):
    # 칸 544 x 472, 원점(보스 발밑) = (320, 464). 앞 땅(+150) -> 위로 -> 머리 위를 넘어 뒤(-290, 높이 300)
    W, H, ox, oy = 544, 472, 320, 464
    c = Canvas(W, H)
    P = lambda x, y: (ox + x, oy - y)
    head = ease_out(t / 0.35)               # 바람 머리가 따라가는 비율
    tail = max(0.0, (t - 0.25) / 0.6)       # 꼬리가 사라지는 비율
    a = fade(t, 0.55)
    for k, (dx, dy, w) in enumerate(((0, 0, 14), (34, 30, 9), (-30, -36, 8))):
        pts = bezier(P(150 + dx, 18), P(200 + dx, 330 + dy), P(40, 470 + dy), P(-290 + dx * 0.3, 300 + dy))
        lo = min(tail * (1.0 - 0.1 * k), head)
        c.stroke(part(pts, lo, head * (1 - 0.08 * k)), w, a)
    # 바람 끝 회오리 (머리를 따라감)
    if head > 0.15:
        pts = bezier(P(150, 18), P(200, 330), P(40, 470), P(-290, 300))
        hx, hy = pts[int(head * (len(pts) - 1))]
        c.stroke(curl(hx, hy, 30 * head, turns=1.1, start=t * 6), 7, a)
    # 땅에서 쓸려 올라가는 먼지
    for i, (x, r) in enumerate(((120, 22), (170, 17), (75, 15), (210, 12))):
        k = ease_out((t - 0.04 * i) / 0.5)
        c.puff(*P(x + 30 * k, 18 + 70 * k * (1 + 0.3 * i)), r * (0.5 + 0.6 * k), fade(t, 0.35 + 0.05 * i) * (k > 0))
    return c.done()


# ---------- 내려찍기 ----------
def impact_frame(t):
    # 칸 168 x 208, 원점 = (84, 200): 찍은 자리에서 먼지가 솟았다가 가라앉음
    W, H, ox, oy = 168, 208, 84, 200
    c = Canvas(W, H)
    up = ease_out(t / 0.4)
    a = fade(t, 0.5)
    for i, (dx, hy, r) in enumerate(((0, 120, 34), (-40, 70, 28), (42, 78, 27), (-18, 165, 22), (24, 150, 20),
                                     (-58, 22, 22), (60, 24, 22), (0, 30, 36))):
        c.puff(ox + dx * (0.6 + 0.4 * up), oy - 18 - (hy - 18) * up, r * (0.4 + 0.6 * up), a * fade(t, 0.45 + 0.04 * i))
    # 바닥 금 (짧은 선 양쪽)
    for s in (-1, 1):
        k = ease_out(t / 0.2)
        c.line([(ox + s * 30, oy - 3), (ox + s * (30 + 48 * k), oy - 6)], LINE, 4, fade(t, 0.3))
    return c.done(seed=2)


def gust_frame(t):
    # 칸 1140 x 52, 원점 = (8, 48): 바닥 높이 40 띠를 오른쪽으로 달려가는 바람 (머리 회오리 + 물결 선 세 줄 + 먼지)
    W, H, ox, oy = 1140, 52, 8, 48
    c = Canvas(W, H)
    head = ease_out(t / 0.45) * (W - 40)
    tail = max(0.0, (t - 0.25) / 0.7) * (W - 40)
    a = fade(t, 0.6)
    for k, (y, amp, w) in enumerate(((12, 4, 6), (24, 5, 7), (36, 3, 5))):
        x0, x1 = ox + tail, ox + head - 10 * k
        if x1 <= x0 + 4:
            continue
        pts = [(x, oy - y + amp * math.sin(x / 38 + k * 2 + t * 10)) for x in np.linspace(x0, x1, 80)]
        c.stroke(pts, w, a)
    if head > 30:
        c.stroke(curl(ox + head - 14, oy - 22, 17, turns=1.2, start=t * 9, ccw=False), 6, a)
    # 바람이 지나간 자리 먼지
    for i in range(int(head // 150)):
        x = ox + 90 + 150 * i
        if x > ox + tail:
            k = ease_out(min(1, (head - (x - ox)) / 220))
            c.puff(x, oy - 10 - 6 * k, 9 + 5 * k, a * fade(k, 0.5) if k < 1 else 0)
    return c.done(seed=3)


def wall_frame(t, width, height):
    # 칸 392 x 292, 원점 = (4, 286): 원점 오른쪽 width, 높이 height 안에서 솟구치는 회오리 기둥
    W, H, ox, oy = 392, 292, 4, 286
    c = Canvas(W, H)
    up = ease_out(t / 0.4)
    a = fade(t, 0.55)
    n = max(1, round(width / 95))
    for i in range(n):
        cx = ox + width * (i + 0.5) / n
        sway = 10 * math.sin(i * 1.7 + t * 8)
        top = height * up * (0.85 + 0.15 * ((i * 37) % 3) / 2)
        pts = [(cx + sway * math.sin(y / 40 + i) + 14 * math.sin(y / 23 + i * 2), oy - y)
               for y in np.linspace(6, max(8, top), 40)]
        c.stroke(pts, 7, a)
        if top > 40:
            c.stroke(curl(pts[-1][0], pts[-1][1] + 18, 18 * up, turns=1.1, start=t * 7 + i), 6, a)
        c.puff(cx, oy - 12, 16 * (0.5 + 0.5 * up), a)
    return c.done(seed=4)


# ---------- 시트 ----------
def save_sheet(name, frames, frame_w, frame_h, pivot, fps, source):
    # frames: 화면 px 장들 -> 격자 시트 (한 변 MAX_SHEET 이하, 텍스처 크기 한도) + Aseprite 형식 json
    #   칸 좌표는 화면 px, frameSize·pivot은 화면 px / RES
    cols = max(1, min(len(frames), MAX_SHEET // frame_w))
    rows = math.ceil(len(frames) / cols)
    sheet = Image.new('RGBA', (frame_w * cols, frame_h * rows))
    meta_frames = []
    for i, f in enumerate(frames):
        x, y = i % cols * frame_w, i // cols * frame_h
        sheet.paste(f, (x, y))
        meta_frames.append({
            'filename': f'{name} {i}', 'frame': {'x': x, 'y': y, 'w': frame_w, 'h': frame_h},
            'rotated': False, 'trimmed': False,
            'spriteSourceSize': {'x': 0, 'y': 0, 'w': frame_w, 'h': frame_h},
            'sourceSize': {'w': frame_w, 'h': frame_h}, 'duration': round(1000 / fps)})
    data = {'frames': meta_frames, 'meta': {
        'app': 'tools/crayon/boss_fx.py', 'image': f'{name}.png', 'format': 'RGBA8888',
        'size': {'w': sheet.width, 'h': sheet.height}, 'scale': '1',
        'pixelfx': {'id': source, 'fps': fps, 'loop': False, 'frames': len(frames),
                    'frameSize': [frame_w // RES, frame_h // RES], 'pivot': [pivot[0] // RES, pivot[1] // RES],
                    'res': RES}}}
    sheet.save(os.path.join(FX_DIR, f'{name}.png'))
    with open(os.path.join(FX_DIR, f'{name}.json'), 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    print('ok', name, len(frames), sheet.size)


def make_hatch():
    # 예고 범위: 빨간 크레용 빗금 96 x 96 (이어 붙여도 무늬가 이어짐), 알파는 DangerZone이 깜빡임
    n = 96
    rng = np.random.default_rng(6)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    wob = 1.6 * np.sin(2 * np.pi * (x + y) / n * 2 + 1.3) + 1.0 * np.sin(2 * np.pi * (x - y) / n * 3)
    d = ((x + y + wob) % 24) / 24                          # 대각선 4줄 (간격 24 → 96에 딱 맞음)
    stripe = np.clip(1 - np.abs(d - 0.5) * 2 / 0.32, 0, 1) ** 0.6
    g = crayon.standardize(crayon.blur(rng.random((n, n)).astype(np.float32), 0.8, True, True))
    a = stripe * np.clip(0.75 + 0.3 * g, 0.2, 1) * 0.85 + 0.12   # 빗금 사이도 옅게 칠함
    out = np.zeros((n, n, 4), np.uint8)
    out[..., :3] = RED
    out[..., 3] = np.clip(a * 255, 0, 255).astype(np.uint8)
    Image.fromarray(out, 'RGBA').save(os.path.join(ROOT, 'resource', 'ui_danger_hatch.png'))
    print('ok ui_danger_hatch.png')


JOBS = {
    'sweep-dust': lambda: save_sheet('sweep-dust', [sweep_frame(i / 24) for i in range(25)], 544, 472, (320, 464), 30,
                                     'crayon/boss-sweep'),
    'slam-impact': lambda: save_sheet('slam-impact', [impact_frame(i / 27) for i in range(28)], 168, 208, (84, 200), 30,
                                      'crayon/boss-slam'),
    'slam-gust': lambda: save_sheet('slam-gust', [gust_frame(i / 21) for i in range(22)], 1140, 52, (8, 48), 30,
                                    'crayon/boss-gust'),
    'slam-gust-left': lambda: save_sheet('slam-gust-left', [wall_frame(i / 24, 380, 280) for i in range(25)],
                                         392, 292, (4, 286), 30, 'crayon/boss-gust-wall'),
    'slam-gust-right': lambda: save_sheet('slam-gust-right', [wall_frame(i / 24, 80, 210) for i in range(25)],
                                          392, 292, (4, 286), 30, 'crayon/boss-gust-wall'),
    'hatch': make_hatch,
}


if __name__ == '__main__':
    for name in sys.argv[1:] or JOBS:
        JOBS[name]()
