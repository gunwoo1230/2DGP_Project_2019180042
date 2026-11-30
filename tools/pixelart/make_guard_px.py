# PixelLab 경비원 결과(planning/pixellab/results/guard/)를 게임 시트로 합침
# -> resource/parts/guard.png + guard.json의 'guard' (원본 1칸 = 1px -> NEAREST 2배, 게임 도트 1칸 = 화면 2px)
# 저장소 루트에서: python tools/pixelart/make_guard_px.py
#   만든 뒤 planning/pixel_src/parts/로 옮기고 python tools/pixelart/seat_fix.py (주저앉은 장 엉덩이를 바닥에)
# make_boss_px.py와 같은 방식 (그림 덩어리로 자르고 몸 가운데 x를 맞춤), 다른 점:
#   - 발 높이는 장마다 맞추지 않고 한 시트의 땅(가장 낮은 발) 하나에 맞춤 -> 달리기 중 뜬 장은 뜬 채로
#   - 오른쪽을 보는 그림 그대로 (face = right)
#   - guard.json의 guard_hat(화면 밖 표시 모자) 정보는 그대로 둠
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_boss_px import ROOT, body_center, frames_of  # noqa: E402
from fx import write_png  # noqa: E402

SRC = os.path.join(ROOT, 'planning', 'pixellab', 'results', 'guard')
OUT_PNG = os.path.join(ROOT, 'resource', 'parts', 'guard.png')
OUT_JSON = os.path.join(ROOT, 'resource', 'parts', 'guard.json')
K = 2
MARGIN = 4
# (게임 이름, 원본 파일, 장 수)
ANIMS = [
    ('run', 'guard_run.png', 4),
    ('tired', 'guard_tired.png', 4),     # 낮 끝: 지쳐 걷다 -> 허리 숙임 -> 주저앉음 (한 번, 마지막 장 유지)
]


def main():
    anims = []
    for name, f, n in ANIMS:
        frames = frames_of(os.path.join(SRC, f))
        assert len(frames) == n, (name, len(frames))
        ground = max(y for fr in frames for _, y in fr)
        anims.append((name, [(fr, ground, body_center(fr)[1]) for fr in frames]))
        print(name, ' '.join(f'({cx:.1f},{max(y for _, y in fr)})' for fr, _, cx in anims[-1][1]), 'ground', ground)
    half = up = 0
    for _, frames in anims:
        for fr, ground, cx in frames:
            for x, y in fr:
                half = max(half, abs(x + 0.5 - cx) * K)
                up = max(up, (ground - y + 1) * K)
    cw, ch = int(half + MARGIN) * 2, int(up + MARGIN)
    ax = cw // 2
    cols = max(len(f) for _, f in anims)
    W, H = cw * cols, ch * len(anims)
    out = [bytearray(W * 4) for _ in range(H)]
    info_anims = {}
    for row, (name, frames) in enumerate(anims):
        for k, (fr, ground, cx) in enumerate(frames):
            for (x, y), p in fr.items():
                sx = round(ax + (x - cx) * K)
                sy = (row + 1) * ch - K - (ground - y) * K
                for dy in range(K):
                    for dx in range(K):
                        out[sy + dy][(k * cw + sx + dx) * 4:(k * cw + sx + dx) * 4 + 4] = bytes(p)
        info_anims[name] = {'row': row, 'frames': len(frames)}
    write_png(OUT_PNG, W, H, out)
    with open(OUT_JSON, encoding='utf-8') as fp:
        info = json.load(fp)
    info.pop('guard_run', None)
    info['guard'] = {
        'cell': [cw, ch], 'anchor': [ax, 0], 'face': 'right', 'grid_px': K, 'anims': info_anims,
        'note': '한 줄 = 한 동작 (위에서부터), 오른쪽을 봄, anchor = 칸 왼쪽 아래에서 잰 발 가운데(몸 가운데). '
                'tools/pixelart/make_guard_px.py가 planning/pixellab/results/guard/에서 만듦',
    }
    with open(OUT_JSON, 'w', encoding='utf-8') as fp:
        json.dump(info, fp, ensure_ascii=False, indent=1)
    print(f'-> {OUT_PNG} ({W}x{H}, 칸 {cw}x{ch})')


if __name__ == '__main__':
    main()
