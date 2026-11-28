# PixelLab 결과(planning/pixellab/results/box/)를 박스 게임 시트로 합침
# -> resource/box.png + box.json (칸 128x128, 1칸 = 화면 2px, 그리기 배율 1)
# 저장소 루트에서: python tools/pixelart/make_box_px.py [--hit 1|2] [--slam 1|2]
# 규칙: planning/pixellab/integration.md (발 기준 정렬, 반투명 정리, 흩어진 점 지우기)
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'pixelfx'))
from fx import read_png, write_png  # noqa: E402

RES = os.path.join(ROOT, 'planning', 'pixellab', 'results', 'box')
OUT_PNG = os.path.join(ROOT, 'resource', 'box.png')
OUT_JSON = os.path.join(ROOT, 'resource', 'box.json')
CELL = 128
FLOOR = 119             # 바닥 줄 (위에서 잰 y) = 기준 그림의 박스 바닥
ANCHOR = (64, CELL - 1 - FLOOR)     # pico2d 기준 (왼쪽 아래에서) -> (64, 8)
SNAP = 4                # 'keep' 동작: 바닥에서 이만큼 안쪽이면 바닥에 붙임 (그보다 높으면 그림 속 점프로 보고 둠)
DOT = 4                 # 이 픽셀 수 이하로 떨어진 점은 지움

# (게임 이름, 결과 파일, 정렬, 반복)  정렬: 'ground' = 모든 장 바닥에 붙임, 'keep' = 그림 속 높이 유지
ANIMS = [
    ('idle', 'box_idle.png', 'ground', True),
    ('walk', 'box_walk.png', 'keep', True),
    ('jump', 'box_jump.png', 'ground', False),
    ('fall', 'box_fall.png', 'ground', True),
    ('land', 'box_land.png', 'keep', False),
    ('recover', 'box_recover.png', 'ground', True),
    ('hit', 'box_hit{hit}.png', 'ground', False),
    ('slam', 'box_slam{slam}.png', 'ground', False),
    ('get', ['box_get.png', 'box_get_old3px.png'], 'keep', False),     # 새 그림이 없으면 예전 3px 그림
    ('caught', ['box_caught.png'], 'ground', False),                    # 없으면 시트에서 빠짐 (코드가 hit로 대신)
]

# 그림 안에 그려진 이펙트 지우기: (파일, 장 번호, (x0, y0, x1, y1)) 안의 밝은 픽셀을 주변 몸통 색으로
ERASE = [
    ('box_recover.png', 3, (76, 76, 90, 94)),     # 4번째 장 오른쪽 아래 반짝임
]
# 그림에 그려진 바닥선 지우기: (파일, 장 번호, 첫 줄, 끝 줄) 줄 전체를 비움
GROUND_LINE = [
    ('box_land.png', 0, 114, 116),
    ('box_land.png', 3, 118, 119),
]


def lum(p):
    return (p[0] + p[1] + p[2]) // 3


def cut_frames(path):
    # 가로 한 줄 시트 -> 장마다 128x128 픽셀 목록 [[(r,g,b,a) x128] x128]
    w, h, rows = read_png(path)
    assert h == CELL and w % CELL == 0, (path, w, h)
    frames = []
    for k in range(w // CELL):
        f = []
        for y in range(CELL):
            r = rows[y]
            line = []
            for x in range(k * CELL, (k + 1) * CELL):
                p = tuple(r[x * 4:x * 4 + 4])
                line.append(p[:3] + (255,) if p[3] >= 128 else (0, 0, 0, 0))   # 반투명 -> 0/255
            f.append(line)
        frames.append(f)
    return frames


def remove_dots(f):
    seen = set()
    for y in range(CELL):
        for x in range(CELL):
            if f[y][x][3] and (x, y) not in seen:
                stack, comp = [(x, y)], []
                seen.add((x, y))
                while stack:
                    cx, cy = stack.pop()
                    comp.append((cx, cy))
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            nx, ny = cx + dx, cy + dy
                            if 0 <= nx < CELL and 0 <= ny < CELL and (nx, ny) not in seen and f[ny][nx][3]:
                                seen.add((nx, ny))
                                stack.append((nx, ny))
                if len(comp) <= DOT:
                    for cx, cy in comp:
                        f[cy][cx] = (0, 0, 0, 0)


def erase_bright(f, box):
    x0, y0, x1, y1 = box
    body = {}
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            p = f[y][x]
            if p[3] and lum(p) <= 130:
                body[p] = body.get(p, 0) + 1
    fill = max(body, key=body.get)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if f[y][x][3] and lum(f[y][x]) > 130:
                f[y][x] = fill


def bottom_of(f):
    for y in range(CELL - 1, -1, -1):
        if any(p[3] for p in f[y]):
            return y
    return None


def shift_y(f, dy):
    empty = [(0, 0, 0, 0)] * CELL
    if dy > 0:
        return [list(empty) for _ in range(dy)] + f[:CELL - dy]
    if dy < 0:
        return f[-dy:] + [list(empty) for _ in range(-dy)]
    return f


def find(names):
    for n in names if isinstance(names, list) else [names]:
        if os.path.exists(os.path.join(RES, n)):
            return n
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--hit', type=int, default=1, choices=(1, 2))
    ap.add_argument('--slam', type=int, default=1, choices=(1, 2))
    args = ap.parse_args()

    rows = []   # (이름, 파일, 반복, 장 목록)
    for name, src, mode, loop in ANIMS:
        if isinstance(src, str):
            src = src.format(hit=args.hit, slam=args.slam)
        fname = find(src)
        if fname is None:
            print(f'{name}: 결과 없음, 건너뜀')
            continue
        frames = cut_frames(os.path.join(RES, fname))
        for i, f in enumerate(frames):
            for ef, ei, box in ERASE:
                if ef == fname and ei == i:
                    erase_bright(f, box)
            for lf, li, y0, y1 in GROUND_LINE:
                if lf == fname and li == i:
                    for y in range(y0, y1 + 1):
                        f[y] = [(0, 0, 0, 0)] * CELL
            remove_dots(f)
            b = bottom_of(f)
            if mode == 'ground' or FLOOR - b <= SNAP:
                frames[i] = shift_y(f, FLOOR - b)
        rows.append((name, fname, loop, frames))
        print(f'{name}: {fname} {len(frames)}장')

    cols = max(len(r[3]) for r in rows)
    W, H = cols * CELL, len(rows) * CELL
    out = [bytearray(W * 4) for _ in range(H)]
    anim = {}
    for ri, (name, fname, loop, frames) in enumerate(rows):
        top = ri * CELL     # 위에서 잰 줄 시작
        anim[name] = {'bottom': H - top - CELL, 'frames': len(frames), 'loop': loop, 'src': fname}
        for k, f in enumerate(frames):
            for y in range(CELL):
                line = out[top + y]
                for x, p in enumerate(f[y]):
                    i = (k * CELL + x) * 4
                    line[i:i + 4] = bytes(p)
    write_png(OUT_PNG, W, H, out)
    info = {
        'cell': [CELL, CELL], 'anchor': list(ANCHOR), 'scale': 1, 'grid_px': 2,
        'note': 'pico2d 기준(왼쪽 아래 0,0). anchor = 칸 왼쪽 아래에서 잰 박스 바닥 가운데. 그리기 배율 1. '
                'tools/pixelart/make_box_px.py가 planning/pixellab/results/box/에서 만듦',
        'anim': anim,
    }
    with open(OUT_JSON, 'w', encoding='utf-8') as fp:
        json.dump(info, fp, ensure_ascii=False, indent=1)
    print(f'-> {OUT_PNG} ({W}x{H}), {OUT_JSON}')


if __name__ == '__main__':
    main()
