# 앉은 그림의 엉덩이를 바닥에 붙임 (도트 원본 planning/pixel_src/parts/에서 고친 뒤 크레용 변환)
# 저장소 루트에서: python tools/pixelart/seat_fix.py && python tools/crayon/build.py --only guard boss
#   (make_guard_px.py / make_boss_px.py로 시트를 새로 만들어 pixel_src로 옮긴 뒤에도 다시 돌림)
# 원본 그림은 발·손·빗자루만 바닥에 닿고 엉덩이가 떠 있음
#   -> 머리·몸통(upper 상자)은 통째로 dy만큼 (모양 그대로), 다리 쪽은 발에서 엉덩이로 갈수록 더 내림 (2px 도트 단위)
#   -> 바닥에 놓인 물건(keep: 빗자루·쓰레받기)은 제자리
# 이미 고친 장이면 건너뜀: 고친 장의 해시를 planning/pixel_src/parts/seat_fix.json에 적어 둠
import hashlib
import json
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'planning', 'pixel_src', 'parts')
DONE = os.path.join(SRC, 'seat_fix.json')     # 고친 장: {'시트/동작/장': 고친 뒤 칸 해시}

SEATS = [
    # 경비원 주저앉음 (tired 마지막 장, 오른쪽을 봄): 다리는 오른쪽으로 뻗어 바닥, 엉덩이·손(왼쪽)이 약 9px 뜸
    #   upper: x < 150, y < 165 (머리·몸통·허리) 통째로, 그 아래 다리는 x 96(엉덩이) -> 150(무릎 너머) 사이에서 줄어듦
    dict(sheet='guard', json_key='guard', anim='tired', frame=3,
         full_x=96, zero_x=150, dy=8, upper=(0, 150, 165), keep=None),
    # 환경미화원 누움 (down 마지막 장, 왼쪽을 봄): 발(왼쪽)·빗자루·쓰레받기는 바닥, 엉덩이(오른쪽)가 약 29px 뜸
    #   머리·몸통은 x 158부터라 full_x 156 오른쪽은 모두 통째로, 무릎(x 120 ~ 156)만 기울게
    #   upper: 모자 챙 왼쪽 끝(x 140 ~, y < 175)도 통째로
    #   keep: 빗자루 솔(x < 92), 장화(x < 150, y >= 204), 몸 밑에 깔린 자루(y >= 226), 쓰레받기(x >= 218, y >= 219)
    dict(sheet='boss', json_key=None, anim='down', frame=2,
         full_x=156, zero_x=120, dy=24, upper=(140, 356, 175),
         keep=lambda y, x: (x < 92) | ((x < 150) & (y >= 204)) | (y >= 226) | ((x >= 218) & (y >= 219))),
]


def cell_box(info, s):
    w, h = info['cell']
    row = info['anims'][s['anim']]['row']
    return s['frame'] * w, row * h, w, h


def digest(sheet, info, s):
    x0, y0, w, h = cell_box(info, s)
    return hashlib.sha1(sheet[y0:y0 + h, x0:x0 + w].tobytes()).hexdigest()


def seat(sheet, info, s):
    x0, y0, w, h = cell_box(info, s)
    cell = sheet[y0:y0 + h, x0:x0 + w].copy()
    alpha = cell[..., 3] > 0
    yy, xx = np.mgrid[0:h, 0:w]
    keep = s['keep'](yy, xx) if s['keep'] else np.zeros((h, w), bool)
    # 칸마다 내릴 양: full_x 쪽 dy -> zero_x 쪽 0 (2px 단위), upper 상자 안은 dy
    t = np.clip((xx - s['zero_x']) / (s['full_x'] - s['zero_x']), 0, 1)
    if s['upper']:
        ux0, ux1, uy = s['upper']
        t[(xx >= ux0) & (xx < ux1) & (yy < uy)] = 1
    shift = (np.round(t * s['dy'] / 2) * 2).astype(int)
    moving = alpha & ~keep
    out = cell.copy()
    out[moving] = 0
    fixed = out.copy()
    layer = np.zeros_like(cell)
    ys, xs = np.where(moving)
    ys2 = np.clip(ys + shift[ys, xs], 0, h - 1)
    order = np.argsort(shift[ys, xs], kind='stable')     # 많이 내려간 칸(몸통)을 나중에 써서 겹치면 몸통이 위
    layer[ys2[order], xs[order]] = cell[ys[order], xs[order]]
    # 움직인 몸을 바닥 물건 위에 (몸이 빗자루 자루를 덮음)
    a = layer[..., 3:4] > 0
    out = np.where(a, layer, fixed)
    sheet[y0:y0 + h, x0:x0 + w] = out


def main():
    try:
        with open(DONE, encoding='utf-8') as f:
            done = json.load(f)
    except OSError:
        done = {}
    for s in SEATS:
        path = os.path.join(SRC, f"{s['sheet']}.png")
        with open(os.path.join(ROOT, 'resource', 'parts', f"{s['sheet']}.json"), encoding='utf-8') as f:
            info = json.load(f)
        if s['json_key']:
            info = info[s['json_key']]
        sheet = np.array(Image.open(path).convert('RGBA'))
        key = f"{s['sheet']}/{s['anim']}/{s['frame']}"
        if done.get(key) == digest(sheet, info, s):
            print('skip', key, '(이미 고침)')
            continue
        seat(sheet, info, s)
        Image.fromarray(sheet).save(path)
        done[key] = digest(sheet, info, s)
        print('ok', key, f"엉덩이 쪽 {s['dy']}px 내림")
    with open(DONE, 'w', encoding='utf-8') as f:
        json.dump(done, f, indent=1)


if __name__ == '__main__':
    main()
