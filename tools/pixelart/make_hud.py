# 픽셀 아트 해·"가득 참!"·화면 밖 경비원 화살표
#   해: ph_sun.png 자리 (게임은 0.7배로 그림) -> 0.7배로 줄었을 때 정확히 1칸 = 화면 3px이 되도록 미리 맞춘 90x90
#   가득 참!: ui_full.png 자리 (0.6배로 그림) -> 1칸 = 그림 5px (화면 3px)
#   화살표: ui_arrow.png (새 그림, 1배, 1칸 = 3px)
# 저장소 루트에서: python tools/pixelart/make_hud.py  -> resource/pixel/...
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_city import INK, ROOT, Canvas, hexc, write_png  # noqa: E402
from make_items import ellipse  # noqa: E402

PIXEL = os.path.join(ROOT, 'resource', 'pixel')
SUN = [hexc('e8862a'), hexc('f7b733'), hexc('ffd84a'), hexc('fff1a8')]
TEXT = [hexc('f0a030'), hexc('ffd84a'), hexc('fff3b0')]
RED = [hexc('b8302a'), hexc('e0412f'), hexc('ff7a5c')]


def save_scaled(art, path, src_w, src_h, dst_w, dst_h):
    # 게임이 src 크기 그림을 dst 크기로 (최근접) 줄여 그릴 때 화면 px마다 art의 색이 나오도록 원본을 만듦
    rows = []
    for sy in range(src_h):
        j = math.floor((sy + 0.5) * dst_h / src_h)
        row = bytearray(src_w * 4)
        for sx in range(src_w):
            i = math.floor((sx + 0.5) * dst_w / src_w)
            col = art.pixel(i, j)
            if col:
                row[sx * 4:sx * 4 + 4] = bytes(col)
        rows.append(row)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    write_png(path, src_w, src_h, rows)
    print(os.path.relpath(path, ROOT), (src_w, src_h))


def sun():
    c = Canvas(63, 63, 0, 0)        # 화면 크기 (90 x 0.7), 21칸
    cx = cy = 10
    for y in range(21):
        for x in range(21):
            d = math.hypot(x - cx, y - cy)
            if d <= 6.2:
                col = SUN[3] if (x - cx) + (y - cy) < -5 else SUN[2] if (x - cx) + (y - cy) < 3 else SUN[1]
                c.put(x, y, col)
    for i in range(8):              # 햇살 8개 (짧은 막대)
        a = math.radians(i * 45)
        for r in (8, 9):
            c.put(round(cx + r * math.cos(a)), round(cy + r * math.sin(a)), SUN[2] if r == 8 else SUN[1])
    c.outline(SUN[0])
    save_scaled(c, os.path.join(PIXEL, 'placeholder', 'ph_sun.png'), 90, 90, 63, 63)


# 7x7 격자 글꼴, 한 칸을 2x2로 키워 그림 (획 굵기 2칸)
GLYPHS = {
    '가': ["####.#.",
           "...#.#.",
           "...#.##",
           "..#..#.",
           ".#...#.",
           "#....#.",
           ".....#."],
    '득': [".####..",
           ".#.....",
           ".####..",
           ".......",
           "#######",
           ".####..",
           "....#.."],
    '참': [".#...#.",
           "###..##",
           "#.#..#.",
           ".......",
           ".####..",
           ".#..#..",
           ".####.."],
    '!': ["#", "#", "#", "#", "#", ".", "#"],
    '+': [".......",
          "...#...",
          "...#...",
          ".#####.",
          "...#...",
          "...#...",
          "......."],
    '4': ["...##..",
          "..#.#..",
          ".#..#..",
          "#...#..",
          "######.",
          "....#..",
          "....#.."],
    '시': ["..#..#.",
          "..#..#.",
          ".#.#.#.",
          ".#.#.#.",
          "#...##.",
          "#....#.",
          ".....#."],
    '간': ["####.#.",
          "...#.##",
          "...#.#.",
          ".....#.",
          "#......",
          "#......",
          "######."],
}


def full_text():
    c = Canvas(300, 105, 0, 0, k=5)     # 60 x 21칸, 0.6배 -> 화면 180 x 63
    x, top = 3, 3
    for ch in ('가', '득', ' ', '참', '!'):
        if ch == ' ':
            x += 3
            continue
        g = GLYPHS[ch]
        for gy, line in enumerate(g):
            for gx, v in enumerate(line):
                if v != '#':
                    continue
                for dx in range(2):
                    for dy in range(2):
                        yy = top + gy * 2 + dy
                        c.put(x + gx * 2 + dx, yy, TEXT[2] if yy < top + 4 else TEXT[1] if yy < top + 10 else TEXT[0])
        x += len(g[0]) * 2 + 2
    c.outline()
    save_scaled(c, os.path.join(PIXEL, 'ui_full.png'), 300, 105, 300, 105)


def arrow():
    c = Canvas(21, 15, 0, 0)            # 7 x 5칸, 왼쪽을 가리킴
    rows = ["..#....",
            ".######",
            "#######",
            ".######",
            "..#...."]
    for y, line in enumerate(rows):
        for x, v in enumerate(line):
            if v == '#':
                c.put(x, y, RED[2] if y < 2 else RED[1])
    c.outline()
    save_scaled(c, os.path.join(PIXEL, 'ui_arrow.png'), 21, 15, 21, 15)


def plus4h():
    # 보스를 이겼을 때 화면 가운데 "+4시간" (1배로 그림, 글꼴 한 칸 = 3 x 3칸 = 화면 9px)
    text = ('+', '4', '시', '간')
    c = Canvas(300, 72, 0, 0)
    x, top = 2, 2
    for ch in text:
        g = GLYPHS[ch]
        for gy, line in enumerate(g):
            for gx, v in enumerate(line):
                if v != '#':
                    continue
                for dx in range(3):
                    for dy in range(3):
                        yy = top + gy * 3 + dy
                        c.put(x + gx * 3 + dx, yy, TEXT[2] if yy < top + 5 else TEXT[1] if yy < top + 14 else TEXT[0])
        x += len(g[0]) * 3 + 2
    c.outline()
    save_scaled(c, os.path.join(PIXEL, 'ui_plus4h.png'), 300, 72, 300, 72)


HP = [hexc('3a3038'), hexc('524650'), hexc('6b5e68')]
CELL = [hexc('9e2420'), hexc('d93a2c'), hexc('ff6a4c'), hexc('ffb39a')]


def boss_hp_frame():
    # 보스 체력바 틀 420 x 42 (140 x 14칸): 왼쪽 보스 얼굴 아이콘 + 칸 8개 자리 (칸은 x 17 + 15i, 14 x 8칸)
    c = Canvas(420, 42, 0, 0)
    c.rect(15, 1, 138, 12, HP[1])
    c.rect(16, 2, 137, 11, HP[0])
    c.rect(15, 1, 138, 1, HP[2])
    for i in range(8):
        c.rect(17 + 15 * i, 3, 30 + 15 * i, 10, hexc('241e24'))
    # 얼굴 아이콘 (옆모습, 왼쪽을 봄): 올리브 모자 + 얼굴 + 흰 뒷머리
    ellipse(c, 7, 8, 5, 5.2, hexc('d99c78'))
    c.rect(9, 6, 11, 11, hexc('d2d2cf'))
    c.rect(1, 3, 13, 4, hexc('939670'))
    ellipse(c, 7.5, 1.5, 4.5, 2.2, hexc('737655'))
    c.rect(3, 8, 4, 8, INK)
    c.rect(3, 6, 5, 6, hexc('f0f0ec'))
    c.outline()
    save_scaled(c, os.path.join(PIXEL, 'parts', 'boss_hp_frame.png'), 420, 42, 420, 42)


def boss_hp_cell():
    c = Canvas(42, 24, 0, 0)
    c.rect(0, 0, 13, 7, CELL[1])
    c.rect(0, 0, 13, 1, CELL[2])
    c.rect(1, 0, 4, 0, CELL[3])
    c.rect(0, 6, 13, 7, CELL[0])
    save_scaled(c, os.path.join(PIXEL, 'parts', 'boss_hp_cell.png'), 42, 24, 42, 24)


if __name__ == '__main__':
    sun()
    full_text()
    arrow()
    plus4h()
    boss_hp_frame()
    boss_hp_cell()
