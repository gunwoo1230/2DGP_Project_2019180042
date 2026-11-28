# 화면 밖 경비원 표시용 모자 (planning/pixellab/results/guard/guard_hat.png, 1칸 = SRC_CELL px로 키운 그림)
# -> resource/parts/guard_hat.png + guard.json의 guard_hat.size
# 저장소 루트에서: python tools/pixelart/make_guard_hat.py
#   1) 칸 가운데 색만 읽어 1칸 = 1px로 줄이고 그림 부분만 자름
#   2) 1칸 = SCALE px로 키움 (표시는 거리에 따라 0.35 ~ 1배로 줄여 그리므로 크기를 예전 모자와 비슷하게)
#   3) 배경 위에서 잘 보이게 흰 스티커 테두리 STICKER px + 투명 여백 PAD px
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'pixelfx'))
from fx import read_png, write_png  # noqa: E402

SRC = os.path.join(ROOT, 'planning', 'pixellab', 'results', 'guard', 'guard_hat.png')
OUT = os.path.join(ROOT, 'resource', 'parts', 'guard_hat.png')
INFO = os.path.join(ROOT, 'resource', 'parts', 'guard.json')
SRC_CELL = 15
SCALE = 3
STICKER, PAD = 6, 4
WHITE = (255, 255, 255, 255)


def main():
    w, h, r = read_png(SRC)
    n = w // SRC_CELL
    cells = [[tuple(r[y * SRC_CELL + SRC_CELL // 2][(x * SRC_CELL + SRC_CELL // 2) * 4:(x * SRC_CELL + SRC_CELL // 2) * 4 + 4])
              for x in range(n)] for y in range(n)]
    on = [(x, y) for y in range(n) for x in range(n) if cells[y][x][3] >= 128]
    x0, x1 = min(p[0] for p in on), max(p[0] for p in on)
    y0, y1 = min(p[1] for p in on), max(p[1] for p in on)
    m = STICKER + PAD
    W, H = (x1 - x0 + 1) * SCALE + 2 * m, (y1 - y0 + 1) * SCALE + 2 * m
    hat = [[None] * W for _ in range(H)]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            c = cells[y][x]
            if c[3] >= 128:
                for dy in range(SCALE):
                    for dx in range(SCALE):
                        hat[m + (y - y0) * SCALE + dy][m + (x - x0) * SCALE + dx] = c[:3] + (255,)
    # 흰 테두리: 그림에서 STICKER px 안 (둥근 모양)
    out = [bytearray(W * 4) for _ in range(H)]
    for y in range(H):
        for x in range(W):
            c = hat[y][x]
            if c is None:
                near = any(0 <= y + dy < H and 0 <= x + dx < W and hat[y + dy][x + dx] is not None
                           for dy in range(-STICKER, STICKER + 1) for dx in range(-STICKER, STICKER + 1)
                           if dx * dx + dy * dy <= STICKER * STICKER)
                c = WHITE if near else None
            if c is not None:
                out[y][x * 4:x * 4 + 4] = bytes(c)
    write_png(OUT, W, H, out)
    with open(INFO, encoding='utf-8') as fp:
        info = json.load(fp)
    info['guard_hat'] = {
        'size': [W, H],
        'note': f'화면 밖 경비원 표시용 모자 (tools/pixelart/make_guard_hat.py): 모자 {x1 - x0 + 1}x{y1 - y0 + 1}칸 x {SCALE}px, '
                f'흰 스티커 테두리 {STICKER}px + 투명 여백 {PAD}px',
    }
    with open(INFO, 'w', encoding='utf-8') as fp:
        json.dump(info, fp, ensure_ascii=False, indent=1)
    print(OUT, (W, H), 'hat cells', (x1 - x0 + 1, y1 - y0 + 1))


if __name__ == '__main__':
    main()
