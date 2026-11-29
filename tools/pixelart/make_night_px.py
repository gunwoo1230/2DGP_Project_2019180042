# PixelLab 밤 방해물 결과(planning/pixellab/results/night/)를 게임 시트로
# -> 도트 시트 planning/pixel_src/parts/night_drunk·night_cat·night_drone.png (크레용 변환 원본)
#    + resource/parts/같은 이름.json
# 저장소 루트에서: python tools/pixelart/make_night_px.py [--debug 폴더]
#   그다음 python tools/crayon/build.py --only night  -> resource/parts/night_*.png (게임이 쓰는 크레용 그림)
# 규칙: planning/pixellab/integration.md, night.md
#   - 원본 1칸 = 1px -> NEAREST 정확히 2배 (게임 도트 1칸 = 화면 2px)
#   - 원본은 이미 칸마다 바닥선·몸 가운데가 맞춰져 있음 -> 그림(색·모양·위치)은 그대로 옮기고 기준점만 잼
#   - 한 줄 = 한 동작 (위에서부터), 칸 = 원본 칸 × 2, 모두 오른쪽을 봄 (json face = right, 왼쪽은 코드가 뒤집음)
#   - anchor = 칸 왼쪽 아래에서 잰 기준점 (pico2d 기준): 취객·고양이 = 발(바닥) 가운데, 드론 = 몸 가운데
#   - 드론은 렌즈(몸 아래 가운데 크림색) 아래 끝도 잼 -> 'lens' = anchor에서 렌즈 아래 끝까지 (화면 px)
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'pixelfx'))
from fx import read_png, write_png  # noqa: E402

SRC = os.path.join(ROOT, 'planning', 'pixellab', 'results', 'night')
OUT = os.path.join(ROOT, 'resource', 'parts')                  # json
OUT_PX = os.path.join(ROOT, 'planning', 'pixel_src', 'parts')   # 도트 시트 (크레용 변환 원본)
K = 2                   # 원본 1px -> 화면 2px
TORSO = (0.30, 0.65)    # 몸 가운데를 재는 높이 (발에서 키의 비율)
DENSE = 0.7             # 그 높이에서 이 비율 이상 채워진 열만 몸으로 봄 (가방·팔·꼬리는 빠짐)

# 시트 이름: (원본 칸, 기준점 종류, [(동작, 원본 파일, fps, 반복)])
# 고양이 wake: 게임은 CAT_WAKE_TIME(1.0초)에 16장을 정/역방향으로 재생 -> fps 16은 같은 값의 기록
SHEETS = {
    'night_drunk': (128, 'foot', [('walk', 'drunk_walk.png', 8, True),
                                  ('sway', 'drunk_sway.png', 8, True)]),
    'night_cat': (64, 'foot', [('sleep', 'cat_sleep.png', 8, True),
                               ('wake', 'cat_wake.png', 16, False)]),
    'night_drone': (128, 'body', [('hover', 'drone_hover.png', 12, True)]),
}


def load_frames(path, cell):
    # 한 줄 시트 -> 장 목록, 장 = {(x, y): (r, g, b, a)} 칸 안 원본 좌표 (위가 0)
    w, h, rows = read_png(path)
    assert h == cell and w % cell == 0, (path, w, h)
    frames = []
    for k in range(w // cell):
        fr = {}
        for y in range(h):
            for x in range(cell):
                p = tuple(rows[y][(k * cell + x) * 4:(k * cell + x) * 4 + 4])
                if p[3] >= 128:
                    fr[(x, y)] = p[:3] + (255,)
        frames.append(fr)
    return frames


def foot_center(frame):
    # 발 줄(가장 아래 줄)과 몸 가운데 x (몸통 높이의 빽빽한 열, 원본 좌표·픽셀 경계 기준)
    foot = max(y for _, y in frame)
    top = min(y for _, y in frame)
    tall = foot - top
    y0, y1 = foot - int(tall * TORSO[1]), foot - int(tall * TORSO[0])
    cols = {}
    for x, y in frame:
        if y0 <= y <= y1:
            cols[x] = cols.get(x, 0) + 1
    dense = [x for x, n in cols.items() if n >= DENSE * (y1 - y0 + 1)]
    return foot, (min(dense) + max(dense) + 1) / 2


def is_orange(p):
    return p[0] > 200 and 60 < p[1] < 190 and p[2] < 40


def is_cream(p):
    # 렌즈 (f4ddab, eee5d8): 밝고 노란 기운, 프로펠러 회색·흰색(r ≈ b)은 빠짐
    return p[0] > 220 and p[1] > 200 and p[2] > 150 and p[0] - p[2] > 15


def bbox(pts):
    xs = [x for x, _ in pts]
    ys = [y for _, y in pts]
    return min(xs), min(ys), max(xs), max(ys)


def median(v):
    v = sorted(v)
    return v[len(v) // 2]


def measure(kind, frames, cell):
    # 기준점 (화면 px, 칸 왼쪽 아래에서) + 드론 렌즈
    extra = {}
    if kind == 'foot':
        feet, centers = zip(*(foot_center(f) for f in frames))
        assert len(set(feet)) == 1, f'바닥 줄이 장마다 다름: {feet}'
        ax = round(median(centers) * K)
        ay = (cell - 1 - feet[0]) * K
    else:
        f = frames[0]
        x0, y0, x1, y1 = bbox([q for q, p in f.items() if is_orange(p)])
        ax = (x0 + x1 + 1) * K // 2
        ay = cell * K - (y0 + y1 + 1) * K // 2
        lx0, _, lx1, ly1 = bbox([q for q, p in f.items() if is_cream(p)])
        bottom = ly1 + 1 if (round((lx0 + lx1) / 2), ly1 + 1) in f else ly1    # 렌즈 아래 윤곽선 한 줄까지
        lens_x = (lx0 + lx1 + 1) * K // 2
        lens_y = cell * K - (bottom + 1) * K     # 렌즈 아래 끝 (화면 px, 칸 아래에서)
        extra['lens'] = [lens_x - ax, lens_y - ay]
        for g in frames[1:]:     # 몸·렌즈는 장마다 같은 자리 (프로펠러만 돎)
            assert [q for q, p in g.items() if is_cream(p)] and bbox([q for q, p in g.items() if is_cream(p)])[3] == ly1
    return ax, ay, extra


def build(name, debug_dir=None):
    cell, kind, anims = SHEETS[name]
    loaded = [(a, load_frames(os.path.join(SRC, f), cell), fps, loop) for a, f, fps, loop in anims]
    ax, ay, extra = measure(kind, loaded[0][1], cell)
    cw = ch = cell * K
    cols = max(len(fr) for _, fr, _, _ in loaded)
    W, H = cw * cols, ch * len(loaded)
    out = [bytearray(W * 4) for _ in range(H)]
    info_anims = {}
    for row, (anim, frames, fps, loop) in enumerate(loaded):
        for k, fr in enumerate(frames):
            for (x, y), p in fr.items():
                for dy in range(K):
                    for dx in range(K):
                        px, py = k * cw + x * K + dx, row * ch + y * K + dy
                        out[py][px * 4:px * 4 + 4] = bytes(p)
        info_anims[anim] = {'row': row, 'frames': len(frames), 'fps': fps, 'loop': loop}
    write_png(os.path.join(OUT_PX, name + '.png'), W, H, out)
    info = {
        'cell': [cw, ch], 'anchor': [ax, ay], 'face': 'right', 'grid_px': K,
        'note': '한 줄 = 한 동작 (위에서부터), 오른쪽을 봄, anchor = 칸 왼쪽 아래에서 잰 '
                + ('발(바닥) 가운데' if kind == 'foot' else '몸 가운데, lens = anchor에서 렌즈 아래 끝까지')
                + '. tools/pixelart/make_night_px.py가 planning/pixellab/results/night/에서 만듦',
        'anims': info_anims,
    }
    info.update(extra)
    with open(os.path.join(OUT, name + '.json'), 'w', encoding='utf-8') as fp:
        json.dump(info, fp, ensure_ascii=False, indent=1)
    print(f'{name}: {W}x{H}, 칸 {cw}x{ch}, anchor {ax},{ay} {extra}, '
          + ', '.join(f'{a} {len(fr)}장' for a, fr, _, _ in loaded))

    if debug_dir:
        # 기준점 세로선(빨강)·가로선(파랑), 렌즈 아래 끝(초록)
        dbg = [bytearray(r) for r in out]
        for row in range(len(loaded)):
            for k in range(cols):
                x0, yb = k * cw, (row + 1) * ch - 1      # 칸 왼쪽, 칸 맨 아래 줄 (위에서 잰)
                for y in range(row * ch, (row + 1) * ch):
                    dbg[y][(x0 + ax) * 4:(x0 + ax) * 4 + 4] = bytes((255, 0, 0, 255))
                for x in range(x0, x0 + cw):
                    dbg[yb - ay][x * 4:x * 4 + 4] = bytes((0, 0, 255, 255))
                    if 'lens' in extra:
                        dbg[yb - ay - extra['lens'][1]][x * 4:x * 4 + 4] = bytes((0, 200, 0, 255))
        write_png(os.path.join(debug_dir, name + '_debug.png'), W, H, dbg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--debug', help='기준점을 그린 미리보기 PNG를 둘 폴더')
    args = ap.parse_args()
    for name in SHEETS:
        build(name, args.debug)


if __name__ == '__main__':
    main()
