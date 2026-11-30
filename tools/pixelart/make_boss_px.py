# PixelLab 환경미화원 결과(planning/pixellab/results/janitor/final/)를 보스 게임 시트로 합침
# -> resource/parts/boss.png + boss.json (원본 1칸 = 1px -> NEAREST 2배, 게임 도트 1칸 = 화면 2px)
# 저장소 루트에서: python tools/pixelart/make_boss_px.py [--debug 미리보기.png]
#   만든 뒤 planning/pixel_src/parts/로 옮기고 python tools/pixelart/seat_fix.py (누움 장 엉덩이를 바닥에)
# 규칙: planning/pixellab/integration.md
#   - 원본 시트는 칸 128이지만 빈 칸이 섞여 있고 빗자루가 옆 칸으로 넘어가기도 함
#     -> 칸 번호가 아니라 그림 덩어리(이어진 픽셀 묶음)로 자름: 큰 덩어리 = 몸 1장, 작은 덩어리(쓰레받기·모자)는 가장 가까운 몸에 묶음
#   - 발(바닥) y와 몸 가운데 x를 모든 장에서 맞춤 (몸 가운데는 몸통 높이에서 빽빽한 열로 정함 -> 빗자루 자루는 빠짐)
#   - 왼쪽을 보는 그림 그대로, json face = left
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'pixelfx'))
from fx import read_png, write_png  # noqa: E402

SRC = os.path.join(ROOT, 'planning', 'pixellab', 'results', 'janitor', 'final')
OUT_PNG = os.path.join(ROOT, 'resource', 'parts', 'boss.png')
OUT_JSON = os.path.join(ROOT, 'resource', 'parts', 'boss.json')
OUT_GLOW = os.path.join(ROOT, 'resource', 'parts', 'boss_glow.png')   # 같은 배치의 흰 실루엣 (예고 테두리 빛)
K = 2                   # 원본 1px -> 화면 2px
BODY_MIN = 1500         # 이 픽셀 수 이상인 덩어리 = 몸 (한 장)
DOT = 8                 # 이 픽셀 수 이하로 떨어진 점은 지움 (어지러움 표시 같은 이펙트 흔적)
TORSO = (0.30, 0.65)    # 몸 가운데를 재는 높이 (발에서 키의 비율), 빗자루 자루는 듬성듬성해서 빠짐
DENSE = 0.7             # 그 높이에서 이 비율 이상 채워진 열만 몸으로 봄
MARGIN = 4              # 칸 가장자리 여백 (화면 px)

# (게임 이름, 원본 파일들, 반복 fps, 장마다 단계) 단계: T = telegraph(예고), A = active(공격), R = recover(빈틈), '-' = 패턴 아님
ANIMS = [
    ('idle', ['janitor_idle.png'], 3, '--'),
    ('walk', ['janitor_walk.png'], 8, '----'),
    ('sweep', ['janitor_sweep1.png', 'janitor_sweep2.png'], 0, 'TAAAAARR'),
    ('dustpan', ['janitor_dustpan1.png', 'janitor_dustpan2.png'], 6, 'TTAARR'),
    ('slam', ['janitor_slam1.png', 'janitor_slam2.png'], 0, 'TAAAARR'),
    ('hit', ['janitor_hit.png'], 10, '----'),
    ('down', ['janitor_down.png'], 0, '---'),
]
STEP_NAME = {'T': 'telegraph', 'A': 'active', 'R': 'recover'}


def components(w, h, rows):
    seen = [[False] * w for _ in range(h)]
    comps = []
    for y in range(h):
        for x in range(w):
            if rows[y][x * 4 + 3] >= 128 and not seen[y][x]:
                stack, pts = [(x, y)], []
                seen[y][x] = True
                while stack:
                    cx, cy = stack.pop()
                    pts.append((cx, cy))
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            nx, ny = cx + dx, cy + dy
                            if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] and rows[ny][nx * 4 + 3] >= 128:
                                seen[ny][nx] = True
                                stack.append((nx, ny))
                comps.append(pts)
    return comps


def x_range(pts):
    xs = [p[0] for p in pts]
    return min(xs), max(xs)


def gap(a, b):
    # 두 가로 범위 사이 거리 (겹치면 0)
    return max(a[0] - b[1], b[0] - a[1], 0)


def frames_of(path):
    # 한 줄 시트 -> 장 목록 (왼쪽부터), 장 = {(x, y): (r, g, b, 255)} 원본 좌표
    w, h, rows = read_png(path)
    comps = [c for c in components(w, h, rows) if len(c) > DOT]
    bodies = sorted([c for c in comps if len(c) >= BODY_MIN], key=lambda c: x_range(c)[0])
    groups = [list(b) for b in bodies]
    ranges = [x_range(b) for b in bodies]
    for c in comps:
        if len(c) >= BODY_MIN:
            continue
        r = x_range(c)
        i = min(range(len(bodies)), key=lambda k: (gap(r, ranges[k]), abs(sum(r) - sum(ranges[k]))))
        groups[i] += c
    frames = []
    for g in groups:
        frames.append({(x, y): tuple(rows[y][x * 4:x * 4 + 3]) + (255,) for x, y in g})
    return frames


def body_center(frame):
    # 발 y와 몸 가운데 x (원본 좌표)
    foot = max(y for _, y in frame)
    top = min(y for _, y in frame)
    tall = foot - top
    y0, y1 = foot - int(tall * TORSO[1]), foot - int(tall * TORSO[0])
    cols = {}
    for x, y in frame:
        if y0 <= y <= y1:
            cols[x] = cols.get(x, 0) + 1
    dense = [x for x, n in cols.items() if n >= DENSE * (y1 - y0 + 1)]
    if not dense:       # 누운 자세 등: 가장 빽빽한 열들의 가운데
        best = max(cols.values())
        dense = [x for x, n in cols.items() if n >= 0.8 * best]
    return foot, (min(dense) + max(dense)) / 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--debug', help='기준점·칸 경계를 그린 미리보기 PNG 경로')
    args = ap.parse_args()

    anims = []      # (이름, fps, 단계, [(장, 발 y, 가운데 x)])
    for name, files, fps, steps in ANIMS:
        frames = []
        for f in files:
            frames += frames_of(os.path.join(SRC, f))
        assert len(frames) == len(steps), (name, len(frames), len(steps))
        anims.append((name, fps, steps, [(fr,) + body_center(fr) for fr in frames]))
        print(f'{name}: {len(frames)}장 ' + ' '.join(f'({cx:.1f},{foot})' for _, foot, cx in anims[-1][3]))

    # 칸 크기: 가장 넓은 장(빗자루 포함)이 기준점 좌우로 들어가게, 좌우 대칭 (뒤집어도 기준점이 가운데)
    half = up = 0
    for _, _, _, frames in anims:
        for fr, foot, cx in frames:
            for x, y in fr:
                half = max(half, abs(x + 0.5 - cx) * K)
                up = max(up, (foot - y + 1) * K)
    cw = int(half + MARGIN) * 2
    ch = int(up + MARGIN)
    ax, ay = cw // 2, 0
    cols = max(len(f) for _, _, _, f in anims)
    W, H = cw * cols, ch * len(anims)
    out = [bytearray(W * 4) for _ in range(H)]
    info_anims = {}
    for row, (name, fps, steps, frames) in enumerate(anims):
        for k, (fr, foot, cx) in enumerate(frames):
            for (x, y), p in fr.items():
                sx = round(ax + (x - cx) * K)      # 원본 (x - cx) -> 화면
                sy = (row + 1) * ch - K - ay - (foot - y) * K     # 발 줄 = 칸 맨 아래 K줄
                for dy in range(K):
                    for dx in range(K):
                        px, py = k * cw + sx + dx, sy + dy
                        assert 0 <= px - k * cw < cw and row * ch <= py < (row + 1) * ch, (name, k)
                        out[py][px * 4:px * 4 + 4] = bytes(p)
        a = {'row': row, 'frames': len(frames), 'fps': fps}
        if any(s in STEP_NAME for s in steps):
            a['steps'] = [STEP_NAME[s] for s in steps]
        info_anims[name] = a
    write_png(OUT_PNG, W, H, out)
    # 흰 실루엣: 그림이 있는 픽셀만 흰색 (게임이 색을 입혀 테두리 빛으로 씀)
    white, clear = bytes((255, 255, 255, 255)), bytes(4)
    write_png(OUT_GLOW, W, H, [b''.join(white if r[k * 4 + 3] else clear for k in range(W)) for r in out])
    info = {
        'cell': [cw, ch], 'anchor': [ax, ay], 'face': 'left', 'grid_px': K,
        'note': '한 줄 = 한 동작 (위에서부터), 왼쪽을 봄, anchor = 칸 왼쪽 아래에서 잰 발 가운데 (빗자루 빼고 몸 가운데). '
                'tools/pixelart/make_boss_px.py가 planning/pixellab/results/janitor/final/에서 만듦',
        'anims': info_anims,
    }
    with open(OUT_JSON, 'w', encoding='utf-8') as fp:
        json.dump(info, fp, ensure_ascii=False, indent=1)
    print(f'-> {OUT_PNG} ({W}x{H}, 칸 {cw}x{ch}, 기준점 {ax},{ay})')

    if args.debug:
        # 기준점 세로선(빨강)·발 줄(파랑)·칸 경계(회색)
        dbg = [bytearray(r) for r in out]
        for row in range(len(anims)):
            for k in range(cols):
                x0, y1 = k * cw, (row + 1) * ch - 1
                for y in range(row * ch, (row + 1) * ch):
                    dbg[y][(x0 + ax) * 4:(x0 + ax) * 4 + 4] = bytes((255, 0, 0, 255))
                    dbg[y][x0 * 4:x0 * 4 + 4] = bytes((128, 128, 128, 255))
                for x in range(x0, x0 + cw):
                    dbg[y1 - ay][x * 4:x * 4 + 4] = bytes((0, 0, 255, 255))
        write_png(args.debug, W, H, dbg)


if __name__ == '__main__':
    main()
