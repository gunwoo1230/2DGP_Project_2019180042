# 시간대별 하늘 5장 + 점수 칸 "+20분" (2px 도트)
# -> resource/parts/bg_sky_{dawn,morning,day,afternoon,evening}.png (1560 x 702, 그림 칸 전체)
#    resource/ui_plus_minutes.png (PLUS_TEXT = 건물 1칸 점수, 게임 크기 그대로)
# 저장소 루트에서: python tools/pixelart/make_sky.py
# 하늘: 위 -> 아래 5색 띠, 띠 사이는 2px 칸 체크 무늬로 섞음 (낮 = 예전 bg_sky.png와 같은 색·높이)
#   새벽 하늘에만 별 (새벽 -> 아침으로 넘어가며 같이 흐려짐)
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'pixelfx'))
from fx import write_png  # noqa: E402

W, H = 1560, 702
K = 2                               # 도트 1칸 = 화면 2px
BAND_TOP = (0, 172, 346, 524, 698)  # 띠 윗변 (마지막 띠는 지평선 바로 위 얇은 띠, 산·동네에 가려짐)
MIX = 8                             # 띠 경계 섞는 높이 (px, 4도트)

SKIES = {
    'dawn':      [(30, 34, 74), (46, 48, 100), (74, 64, 122), (126, 88, 142), (200, 132, 146)],
    'morning':   [(98, 146, 204), (132, 174, 222), (174, 204, 234), (216, 224, 234), (248, 228, 204)],
    'day':       [(90, 159, 220), (116, 179, 230), (145, 198, 238), (178, 217, 244), (211, 235, 248)],
    'afternoon': [(92, 150, 208), (126, 172, 222), (172, 196, 226), (222, 212, 200), (248, 214, 160)],
    'evening':   [(214, 92, 62), (236, 120, 66), (248, 150, 74), (252, 182, 92), (255, 214, 128)],   # 노을: 위 붉은 주황 -> 아래 금빛 (파랑·보라 없음)
}
STARS = (255, 246, 214)
STAR_N, STAR_BIG = 70, 8            # 새벽 별 수 (1도트), 그중 십자 모양 큰 별 수


def sky(colors, stars):
    rows = []
    # 4 x 4 바이어 무늬 (도트 단위): 섞는 구간에서 아래 색이 차지하는 비율이 점점 늘어남
    bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    for y in range(H):
        band = max(i for i, t in enumerate(BAND_TOP) if y >= t)
        row = bytearray(W * 4)
        nxt = BAND_TOP[band + 1] if band + 1 < len(BAND_TOP) else None
        for x in range(W):
            c = colors[band]
            if nxt is not None and y >= nxt - MIX:
                ratio = (y - (nxt - MIX) + 1) / (MIX + 1)
                if bayer[(y // K) % 4][(x // K) % 4] < ratio * 16:
                    c = colors[band + 1]
            row[x * 4:x * 4 + 4] = bytes(c + (255,))
        rows.append(row)
    if stars:
        rnd = random.Random(7)

        def dot(dx, dy):
            for yy in range(dy, dy + K):
                for xx in range(dx, dx + K):
                    if 0 <= xx < W and 0 <= yy < H:
                        rows[yy][xx * 4:xx * 4 + 4] = bytes(STARS + (255,))
        for i in range(STAR_N):
            x = rnd.randrange(0, W // K) * K
            y = rnd.randrange(0, BAND_TOP[3] // K) * K
            dot(x, y)
            if i < STAR_BIG:
                for ox, oy in ((K, 0), (-K, 0), (0, K), (0, -K)):
                    dot(x + ox, y + oy)
    return rows


# 점수 글자 (1 = 칠함), 한 칸 = 2도트 = 화면 4px, config.MINUTES_PER_TILE과 맞출 것
PLUS_TEXT = ['+', '2', '0', '분']
GLYPHS = {
    '+': [".......",
          ".......",
          "...#...",
          "...#...",
          ".#####.",
          "...#...",
          "...#...",
          ".......",
          "......."],
    '1': [".#.",
          "##.",
          ".#.",
          ".#.",
          ".#.",
          ".#.",
          ".#.",
          ".#.",
          "###"],
    '2': [".###.",
          "#...#",
          "....#",
          "....#",
          "...#.",
          "..#..",
          ".#...",
          "#....",
          "#####"],
    '0': [".###.",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          ".###."],
    '분': ["#.....#",
          "#######",
          "#.....#",
          "#######",
          ".......",
          "#######",
          "...#...",
          "#......",
          "#######"],
}
TEXT = [(240, 160, 48), (255, 216, 74), (255, 243, 176)]   # 아래 -> 위 (ui_plus4h와 같은 금색)
INK = (58, 40, 40)
CELL = 2 * K                       # 글자 한 칸 = 화면 4px


def plus_minutes():
    text = PLUS_TEXT
    gap = 1                        # 글자 사이 칸
    cols = sum(len(GLYPHS[c][0]) for c in text) + gap * (len(text) - 1)
    pad = K                        # 테두리 자리 (1도트)
    w, h = cols * CELL + pad * 2, 9 * CELL + pad * 2
    grid = [[None] * w for _ in range(h)]
    x0 = pad
    for ch in text:
        g = GLYPHS[ch]
        for gy, line in enumerate(g):
            for gx, v in enumerate(line):
                if v != '#':
                    continue
                for dy in range(CELL):
                    for dx in range(CELL):
                        yy = pad + gy * CELL + dy
                        rel = gy * CELL + dy
                        grid[yy][x0 + gx * CELL + dx] = TEXT[2] if rel < 8 else TEXT[1] if rel < 22 else TEXT[0]
        x0 += (len(g[0]) + gap) * CELL
    # 1도트(2px) 테두리
    out = [bytearray(w * 4) for _ in range(h)]
    for y in range(0, h, K):
        for x in range(0, w, K):
            c = grid[y][x]
            if c is None:
                near = any(0 <= y + oy < h and 0 <= x + ox < w and grid[y + oy][x + ox] is not None
                           for ox in (-K, 0, K) for oy in (-K, 0, K))
                c = INK if near else None
            if c is not None:
                for yy in range(y, y + K):
                    for xx in range(x, x + K):
                        out[yy][xx * 4:xx * 4 + 4] = bytes(c + (255,))
    return w, h, out


def main():
    for name, colors in SKIES.items():
        path = os.path.join(ROOT, 'resource', 'parts', f'bg_sky_{name}.png')
        write_png(path, W, H, sky(colors, name == 'dawn'))
        print(os.path.relpath(path, ROOT))
    w, h, rows = plus_minutes()
    path = os.path.join(ROOT, 'resource', 'ui_plus_minutes.png')
    write_png(path, w, h, rows)
    print(os.path.relpath(path, ROOT), (w, h))


if __name__ == '__main__':
    main()
