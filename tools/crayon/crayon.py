# 도트 그림 -> 크레용 느낌 (시험용 필터)
# 저장소 루트에서:
#   python tools/crayon/crayon.py resource/box.png --cell 128 128 --out OUT_DIR
#   python tools/crayon/crayon.py resource/parts/road.png --tile --out OUT_DIR
# 처리 순서 (안에서는 UP배로 키워 작업하고 마지막에 원래 크기로 줄임)
#   1. 계단 테두리 다듬기: 모양(알파)은 흐린 뒤 반으로 자르고, 색 경계는 주변 도트 색 중 가까운 색으로 (새 색이 생기지 않음)
#   2. 선 흔들기: 부드러운 노이즈로 그림 전체를 살짝 밀어 바깥선·안쪽 선이 손으로 그은 듯 구불구불하게
#   3. 크레용 결: 대각선 결 + 종이 알갱이로 칠이 군데군데 빠져 종이색이 보임 (어두운 색일수록 꾹 눌러 덜 빠짐), 테두리도 거칠게
#   4. 줄이기: 원래 크기(× --scale)로 평균 내어 줄임
# --cell W H: 시트 칸 크기. 노이즈가 칸마다 똑같이 반복돼 장이 바뀌어도 질감이 튀지 않음
# --tile: 가로로 이어 붙이는 그림 (도로·배경). 노이즈·흔들기가 좌우 끝에서 이어짐
# --seed: 다른 값이면 결·흔들림이 달라짐 (선 떨림용 여러 벌)
import argparse
import os

import numpy as np
from PIL import Image

UP = 4                                      # 안에서 키우는 배율
PAPER = np.array([251, 247, 236], np.float32)   # 칠이 빠진 곳에 보이는 종이색


def value_noise(h, w, period, rng):
    # 주기 노이즈 (0 ~ 1): 격자 칸 크기 ≈ period px, 위아래·좌우 끝이 이어짐
    gy, gx = max(1, round(h / period)), max(1, round(w / period))
    grid = rng.random((gy, gx)).astype(np.float32)
    ys, xs = np.arange(h) * gy / h, np.arange(w) * gx / w
    y0, x0 = np.floor(ys).astype(int), np.floor(xs).astype(int)
    fy, fx = ys - y0, xs - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    y1, x1 = (y0 + 1) % gy, (x0 + 1) % gx
    y0, x0 = y0 % gy, x0 % gx
    top = grid[y0][:, x0] + (grid[y0][:, x1] - grid[y0][:, x0]) * fx[None]
    bot = grid[y1][:, x0] + (grid[y1][:, x1] - grid[y1][:, x0]) * fx[None]
    return (top + (bot - top) * fy[:, None]).astype(np.float32)


def standardize(a):
    return (a - a.mean()) / (a.std() + 1e-6)


def grain(h, w, rng, angle, size=1.0):
    # 크레용 결 (평균 0, 표준편차 약 1): 대각선으로 길게 늘인 결 + 고운 종이 알갱이 + 큰 얼룩(누르는 힘)
    # size: 알갱이 굵기 배율 (1 = 안쪽 px 하나, 클수록 굵고 거친 결)
    base = rng.random((h, w)).astype(np.float32)
    if size > 1:
        base = standardize(blur(base, 0.6 * size, True, True))
    rad = np.deg2rad(angle)
    length = int(5 * UP * max(1.0, size * 0.6))
    acc = np.zeros_like(base)
    steps = range(-length, length + 1, max(1, UP // 2))
    for k in steps:
        acc += np.roll(base, (round(k * np.sin(rad)), round(k * np.cos(rad))), axis=(0, 1))
    streak = acc / len(steps)
    tooth = (base + np.roll(base, 1, 0) + np.roll(base, 1, 1) + np.roll(base, (1, 1), (0, 1))) / 4
    blotch = value_noise(h, w, 12 * UP, rng)
    return standardize(0.7 * standardize(streak) + 0.45 * standardize(tooth) + 0.45 * standardize(blotch))


def periodic_field(h, w, cell, maker):
    # cell이 있으면 칸 크기로 만들어 시트 전체에 반복
    if cell is None:
        return maker(h, w)
    ch, cw = cell[1] * UP, cell[0] * UP
    one = maker(ch, cw)
    return np.tile(one, (h // ch + 1, w // cw + 1))[:h, :w]


def blur(a, sigma, wrap_x, wrap_y=False):
    # 가로세로 나눠 가우시안 (가로는 --tile이면 이어지게)
    r = int(3 * sigma)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2).astype(np.float32)
    k /= k.sum()
    for axis in (0, 1):
        mode = 'wrap' if (axis == 1 and wrap_x) or (axis == 0 and wrap_y) else 'edge'
        pad = [(0, 0)] * a.ndim
        pad[axis] = (r, r)
        p = np.pad(a, pad, mode=mode)
        out = np.zeros_like(a)
        n = a.shape[axis]
        for i, kv in enumerate(k):
            out += kv * np.take(p, np.arange(i, i + n), axis=axis)
        a = out
    return a


def snap_colors(blurred, src_rgb, src_a, dot, wrap_x):
    # 흐린 색을 주변 도트(자기 + 8방향, 한 도트 떨어진) 색 중 가장 가까운 색으로: 계단이 둥글어지고 새 색은 안 생김
    h, w = src_a.shape
    offs = [(dy, dx) for dy in (-dot, 0, dot) for dx in (-dot, 0, dot)]
    cand = np.stack([np.roll(src_rgb, (dy, dx), (0, 1)) for dy, dx in offs]).astype(np.float32)
    valid = np.stack([np.roll(src_a, (dy, dx), (0, 1)) for dy, dx in offs])
    if not wrap_x:      # 가장자리 넘어 반대편 색을 가져오지 않게
        for i, (dy, dx) in enumerate(offs):
            if dx > 0:
                valid[i, :, :dx] = False
            elif dx < 0:
                valid[i, :, dx:] = False
    for i, (dy, dx) in enumerate(offs):
        if dy > 0:
            valid[i, :dy] = False
        elif dy < 0:
            valid[i, dy:] = False
    H, W = h * UP, w * UP
    cols = np.arange(W) // UP
    out = np.empty((H, W, 3), np.float32)
    for r0 in range(0, H, 128):
        rows = np.arange(r0, min(r0 + 128, H)) // UP
        c = cand[:, rows][:, :, cols]                   # (9, ch, W, 3)
        v = valid[:, rows][:, :, cols]
        d = ((c - blurred[None, r0:r0 + len(rows)]) ** 2).sum(-1) + (~v) * 1e9
        best = d.argmin(0)
        out[r0:r0 + len(rows)] = np.take_along_axis(c, best[None, ..., None], 0)[0]
    return out


def dilate(mask, r, wrap_x):
    # 원 모양으로 r px 넓힘
    out = mask.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if (dy or dx) and dy * dy + dx * dx <= r * r:
                s = np.roll(mask, (dy, dx), (0, 1))
                if dy > 0:
                    s[:dy] = False
                elif dy < 0:
                    s[dy:] = False
                if not wrap_x:
                    if dx > 0:
                        s[:, :dx] = False
                    elif dx < 0:
                        s[:, dx:] = False
                out |= s
    return out


def crayonize(img, cell=None, tile=False, seed=1, scale=1, dot=2, wobble=1.0, gap=0.7, angle=32,
              grain_size=1.0, outline=0.0, line_lum=0.28):
    rng = np.random.default_rng(seed)
    src = np.asarray(img.convert('RGBA'))
    src_rgb, src_a = src[..., :3], src[..., 3] > 127
    h, w = src_a.shape
    H, W = h * UP, w * UP

    # 1. 키우고 계단 다듬기
    m = np.repeat(np.repeat(src_a.astype(np.float32), UP, 0), UP, 1)
    col = np.repeat(np.repeat(src_rgb.astype(np.float32), UP, 0), UP, 1)
    soft = blur(m, 0.5 * dot * UP, tile)
    sc = 0.4 * dot * UP
    wm = blur(m, sc, tile)
    colb = blur(col * m[..., None], sc, tile) / np.maximum(wm, 1e-4)[..., None]
    col = snap_colors(colb, src_rgb, src_a, dot, tile)
    del colb, wm, m

    # 2. 선 흔들기 (출력 px 기준: 큰 굽이 + 잔떨림)
    amp = wobble * UP
    def wob(hh, ww):
        return (value_noise(hh, ww, 22 * UP, rng) - 0.5) * 2 * amp + (value_noise(hh, ww, 5 * UP, rng) - 0.5) * 0.7 * amp
    dy = periodic_field(H, W, cell, wob)
    dx = periodic_field(H, W, cell, wob)
    yy = np.clip(np.round(np.arange(H)[:, None] + dy).astype(int), 0, H - 1)
    xx = np.round(np.arange(W)[None, :] + dx).astype(int)
    xx = xx % W if tile else np.clip(xx, 0, W - 1)
    col, soft = col[yy, xx], soft[yy, xx]

    # 3. 크레용 결
    g = periodic_field(H, W, cell, lambda hh, ww: grain(hh, ww, rng, angle, grain_size))
    edge = periodic_field(H, W, cell, lambda hh, ww: standardize(value_noise(hh, ww, 3 * UP, rng)))
    alpha = (soft + 0.07 * edge + 0.05 * g > 0.5)
    lum = (col @ np.array([0.299, 0.587, 0.114], np.float32)) / 255
    line = alpha & (lum < line_lum)                 # 어두운 선 (바깥선·안쪽 선)
    if outline > 0:
        # 선을 outline px 굵게: 넓어진 자리는 그림 안쪽이든 바깥이든 선 색으로 (바깥 테두리도 굵어짐)
        line_col = np.median(col[line], axis=0) if line.any() else np.zeros(3, np.float32)
        r = max(1, round(outline * UP))
        thick = dilate(line, r, tile) & (soft + 0.07 * edge > 0.5 - 0.25 * outline)
        col[thick & ~line] = line_col
        alpha |= thick
        line = thick
        lum = (col @ np.array([0.299, 0.587, 0.114], np.float32)) / 255
    alpha = alpha.astype(np.float32)
    thresh = -1.7 + 1.1 * lum                       # 밝은 색일수록 많이 빠짐
    if outline > 0:
        thresh = np.where(line, -2.6, thresh)       # 선은 꾹 눌러 그어 거의 안 빠짐
    cover = np.clip((g - thresh) / 0.6 + 0.5, 0, 1)
    keep = 1 - gap * (1 - cover)
    col = col * (1 + 0.05 * g[..., None])           # 누르는 힘에 따라 살짝 진하고 옅음
    col = PAPER + (col - PAPER) * keep[..., None]
    col = np.clip(col, 0, 255)

    # 4. 줄이기 (알파를 곱한 채로 평균 -> 테두리 반투명이 자연스러움)
    out_size = (w * scale, h * scale)
    pre = Image.fromarray(np.dstack([col * alpha[..., None], alpha * 255]).round().astype(np.uint8), 'RGBa')
    return pre.resize(out_size, Image.BOX).convert('RGBA')


def crayonize_soft(img, scale=2, seed=1, angle=32, grain_size=1.5, gap=0.35, wobble=0.4, blur_px=0.4, halo=0.18):
    # 이펙트용: 반투명(빛·흐려지는 먼지)을 그대로 살리고 크레용 결만 입힘
    #   crayonize는 알파를 반으로 잘라 반투명 부분이 사라지므로 이펙트에는 이것을 씀
    #   1. scale배로 키우고 도트 계단을 살짝 흐림 (출력 px 기준 blur_px)
    #   2. 가장자리를 부드러운 노이즈로 밀어 손으로 칠한 듯 구불구불
    #   3. 결을 따라 알파가 군데군데 빠짐 (gap: 빠지는 세기), 색도 결 따라 조금 진하고 옅음
    #   halo: 이 알파 아래의 옅은 빛 번짐은 지움 (도트 이펙트의 디지털 느낌), 그 위는 다시 0 ~ 1로 늘림
    rng = np.random.default_rng(seed)
    src = np.asarray(img.convert('RGBA')).astype(np.float32)
    h, w = src.shape[:2]
    H, W = h * scale, w * scale
    big = np.repeat(np.repeat(src, scale, 0), scale, 1)
    a = np.clip((big[..., 3] / 255 - halo) / (1 - halo), 0, 1)
    rgb = big[..., :3] * a[..., None]                   # 알파를 곱해 흐려야 테두리 색이 검게 번지지 않음
    if blur_px > 0:
        a = blur(a, blur_px * scale / 2, False)
        rgb = blur(rgb, blur_px * scale / 2, False)
        a_gain = 1.4                                    # 흐리며 옅어진 가는 선을 다시 진하게
    else:
        a_gain = 1.0
    rgb = rgb / np.maximum(a, 1e-4)[..., None]
    a = np.clip(a * a_gain, 0, 1)
    amp = wobble * scale
    dy = (value_noise(H, W, 9 * scale, rng) - 0.5) * 2 * amp
    dx = (value_noise(H, W, 9 * scale, rng) - 0.5) * 2 * amp
    yy = np.clip(np.round(np.arange(H)[:, None] + dy).astype(int), 0, H - 1)
    xx = np.clip(np.round(np.arange(W)[None, :] + dx).astype(int), 0, W - 1)
    a, rgb = a[yy, xx], rgb[yy, xx]
    g = grain(H, W, rng, angle, grain_size)
    keep = np.clip(1 - gap * np.clip(0.5 - 0.5 * g, 0, 1), 0, 1)
    a = a * keep
    rgb = np.clip(rgb * (1 + 0.06 * g[..., None]), 0, 255)
    out = np.dstack([rgb, np.clip(a, 0, 1) * 255]).round().astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def main():
    ap = argparse.ArgumentParser(description='도트 그림을 크레용 느낌으로')
    ap.add_argument('inputs', nargs='+')
    ap.add_argument('--out', required=True, help='저장 폴더 (입력 파일 이름 그대로 저장)')
    ap.add_argument('--cell', nargs=2, type=int, metavar=('W', 'H'))
    ap.add_argument('--tile', action='store_true')
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--scale', type=int, default=1, help='출력 배율 (1 = 원래 크기)')
    ap.add_argument('--dot', type=int, default=2, help='원본 도트 한 칸 px')
    ap.add_argument('--wobble', type=float, default=1.0, help='선 흔들림 (출력 px)')
    ap.add_argument('--gap', type=float, default=0.7, help='칠이 빠지는 세기 (0 ~ 1)')
    ap.add_argument('--grain', type=float, default=1.0, help='크레용 결 굵기 배율 (클수록 거침)')
    ap.add_argument('--outline', type=float, default=0.0, help='어두운 선을 이만큼 굵게 (출력 px, 0이면 그대로)')
    ap.add_argument('--angle', type=float, default=32, help='크레용 결 방향 (도, 0 = 가로)')
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    def run(im):
        return crayonize(im, None, args.tile, args.seed, args.scale, args.dot, args.wobble, args.gap, args.angle,
                         grain_size=args.grain, outline=args.outline)

    for path in args.inputs:
        src = Image.open(path).convert('RGBA')
        if args.cell:
            # 칸마다 따로 (큰 시트도 메모리 걱정 없음), 칸마다 같은 시드 -> 모든 장이 같은 결
            cw, ch = args.cell
            img = Image.new('RGBA', (src.width * args.scale, src.height * args.scale))
            for y in range(0, src.height, ch):
                for x in range(0, src.width, cw):
                    piece = src.crop((x, y, x + cw, y + ch))
                    if piece.getbbox():
                        img.paste(run(piece), (x * args.scale, y * args.scale))
        else:
            img = run(src)
        dst = os.path.join(args.out, os.path.basename(path))
        img.save(dst)
        print(dst, img.size)


if __name__ == '__main__':
    main()
