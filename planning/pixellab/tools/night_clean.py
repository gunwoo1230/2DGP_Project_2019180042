"""밤 방해물 PixelLab 결과 정리 (night.md '결과 정리' 규칙).

raw/<이름>_<번호>.png (API 결과 그대로, 0번 칸 = 넣은 기준 그림) ->
results/night/<이름>.png (생성된 칸만, 가로 한 줄, 칸 = 기준 그림 캔버스, 1칸 = 1px)

정리 내용 (그림의 색·모양은 바꾸지 않음)
- 알파 128 기준 0/255
- 몸과 떨어진 작은 덩어리(흩어진 점, 머리 위 표시 같은 이펙트 흔적) 지움
- 칸마다 바닥 y, 몸 가운데 x를 기준 그림에 맞춰 통째로 옮김 (드론은 x만, 위아래 흔들림은 그대로)

사용: python night_clean.py <동작> <번호>      예) python night_clean.py drunk_walk 2
      python night_clean.py --preview drunk_walk_1* drunk_walk_2 ...  (results/night/_preview.png, *= 고른 것)
"""
import os
import sys
from collections import deque

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.normpath(os.path.join(HERE, '..'))
RAW = os.path.join(BASE, 'results', 'night', 'raw')
OUT = os.path.join(BASE, 'results', 'night')
REFS = os.path.join(BASE, 'refs')

# 동작 -> (기준 그림, 바닥 맞춤 여부)
ANIMS = {
    'drunk_walk': ('drunk_ref', True),
    'drunk_sway': ('drunk_ref', True),
    'drunk_stomp': ('drunk_ref', True),
    'cat_sleep': ('cat_sleep_ref', True),
    'cat_wake': ('cat_sleep_ref', True),
    'cat_pounce': ('cat_stand_ref', False),
    'drone_hover': ('drone_ref', False),
    'drone_grab': ('drone_ref', False),
    'drone_carry': ('drone_ref', False),
}

KEEP_MIN = 20       # 이보다 작은 떨어진 덩어리는 지움 (점·반짝임·땀방울 표시)
NIGHT_BG = (22, 26, 48, 255)


def components(mask):
    """8방향 연결 덩어리 목록: [(픽셀 수, [(y, x), ...]), ...] 큰 순서."""
    h, w = mask.shape
    seen = np.zeros_like(mask)
    out = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        q = deque([(y0, x0)])
        seen[y0, x0] = True
        px = []
        while q:
            y, x = q.popleft()
            px.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        q.append((ny, nx))
        out.append((len(px), px))
    out.sort(key=lambda c: -c[0])
    return out


def clean_cell(rgba):
    """알파 0/255, 몸(가장 큰 덩어리)과 겹치지 않거나 작은 덩어리 지움."""
    a = rgba.copy()
    mask = a[:, :, 3] >= 128
    a[:, :, 3] = np.where(mask, 255, 0)
    comps = components(mask)
    if not comps:
        return a
    ys = [p[0] for p in comps[0][1]]
    xs = [p[1] for p in comps[0][1]]
    top, bot, left, right = min(ys), max(ys), min(xs), max(xs)
    for size, px in comps[1:]:
        cy = [p[0] for p in px]
        cx = [p[1] for p in px]
        inside = min(cy) >= top - 1 and max(cy) <= bot + 1 and min(cx) >= left - 1 and max(cx) <= right + 1
        if size < KEEP_MIN or not inside:
            for y, x in px:
                a[y, x, 3] = 0
    remove_bare_sparkles(a)
    a[a[:, :, 3] == 0] = 0
    return a


def remove_bare_sparkles(a):
    """윤곽선 없이 몸에 붙은 작은 흰 점(반짝임 '+')을 지움.
    흰 덩어리의 바깥 이웃이 절반 이상 투명이면 이펙트로 봄 (주둥이·셔츠의 흰색은 윤곽선 안쪽이라 해당 없음)."""
    h, w = a.shape[:2]
    opaque = a[:, :, 3] > 0
    white = opaque & (a[:, :, :3].min(axis=2) > 220)
    for size, px in components(white):
        if size >= KEEP_MIN:
            continue
        inside = set(px)
        nb = set()
        for y, x in px:
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ny, nx = y + dy, x + dx
                if (ny, nx) not in inside:
                    nb.add((ny, nx))
        clear = sum(1 for y, x in nb if not (0 <= y < h and 0 <= x < w) or not opaque[y, x])
        if clear * 2 >= len(nb):
            for y, x in px:
                a[y, x, 3] = 0


def body_metrics(rgba):
    m = rgba[:, :, 3] >= 128
    ys, xs = np.nonzero(m)
    return int(ys.max()), float(xs.mean())


def shift(rgba, dx, dy):
    h, w = rgba.shape[:2]
    out = np.zeros_like(rgba)
    ys0, ys1 = max(0, dy), min(h, h + dy)
    xs0, xs1 = max(0, dx), min(w, w + dx)
    out[ys0:ys1, xs0:xs1] = rgba[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return out


def build(anim, num, path=None, save=True):
    ref_name, align_floor = ANIMS[anim]
    ref = np.array(Image.open(os.path.join(REFS, ref_name + '.png')).convert('RGBA'))
    cell = ref.shape[0]
    ref_bot, ref_cx = body_metrics(ref)
    raw = np.array(Image.open(os.path.join(RAW, f'{anim}_{num}.png')).convert('RGBA'))
    n = raw.shape[1] // cell
    cells = []
    for k in range(1, n):  # 0번 칸 = 넣은 기준 그림
        c = clean_cell(raw[:, k * cell:(k + 1) * cell])
        bot, cx = body_metrics(c)
        dx = int(round(ref_cx - cx))
        dy = (ref_bot - bot) if align_floor else 0
        cells.append(shift(c, dx, dy))
    sheet = np.concatenate(cells, axis=1)
    if save:
        path = path or os.path.join(OUT, anim + '.png')
        Image.fromarray(sheet).save(path)
        print(f'{anim}_{num} -> {path} ({len(cells)}장)')
    return sheet


def preview(items):
    """items: 'drunk_walk_1' 처럼 raw 이름. 이름 끝에 '*'를 붙이면 고른 것으로 표시."""
    from PIL import ImageDraw
    rows = []
    for it in items:
        name = it.rstrip('*')
        anim, num = name.rsplit('_', 1)
        rows.append((it, Image.fromarray(build(anim, num, save=False))))
    sc, pad, label_w = 2, 8, 110
    W = label_w + max(r.width for _, r in rows) * sc + pad
    H = sum(r.height * sc + pad for _, r in rows) + pad
    img = Image.new('RGBA', (W, H), NIGHT_BG)
    draw = ImageDraw.Draw(img)
    y = pad
    for label, r in rows:
        draw.text((6, y + 4), label, fill=(255, 220, 120, 255) if label.endswith('*') else (200, 205, 230, 255))
        img.alpha_composite(r.resize((r.width * sc, r.height * sc), Image.NEAREST), (label_w, y))
        y += r.height * sc + pad
    path = os.path.join(OUT, '_preview.png')
    img.save(path)
    print('preview ->', path)


if __name__ == '__main__':
    if sys.argv[1] == '--preview':
        preview(sys.argv[2:])
    else:
        build(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
