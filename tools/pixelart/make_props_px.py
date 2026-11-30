# 달·빨랫줄·빨래 도트 원본 -> planning/pixel_src/parts/ (크레용 변환은 tools/crayon/build.py)
# 저장소 루트에서: python tools/pixelart/make_props_px.py && python tools/crayon/build.py --only moon rope laundry
#   moon.png        90 x 90   초승달 (해 ph_sun과 같은 6px 도트, 게임에서 SUN_SCALE배)
#   rope.png        640 x 9   빨랫줄 (꼬인 줄 무늬, 게임에서 줄 길이만큼 잘라 기울여 그림)
#   laundry_1~4.png 4px 도트  티셔츠·양말·수건·반바지, 맨 윗줄 = 빨래집게 (줄에 꽂힘)
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'planning', 'pixel_src', 'parts')

INK = (52, 42, 40)          # 바깥선 (크레용 변환이 선으로 봄)
PIN = (206, 156, 92)        # 나무 빨래집게

LAUNDRY = [
    # (이름, 색 {글자: 색}, 그림) '.' = 빈칸, k = 바깥선, p = 집게
    ('laundry_1', {'a': (98, 160, 222), 'b': (70, 122, 190)}, [      # 파란 티셔츠
        '...p.......p...',
        '..kpkkk.kkkpk..',
        '.kaaaakkkaaaak.',
        'kaaaaaaaaaaaaak',
        'kaaaaaaaaaaaaak',
        '.kkkaaaaaaakkk.',
        '...kaaaaaaak...',
        '...kaaaaaaak...',
        '...kaaaaaaak...',
        '...kbbbbbbbk...',
        '...kkkkkkkkk...',
    ]),
    ('laundry_2', {'a': (226, 78, 70), 'w': (250, 246, 236), 'b': (186, 56, 52)}, [    # 빨간 줄무늬 양말
        '.p....',
        'kpkk..',
        'kaak..',
        'kwwk..',
        'kaak..',
        'kwwk..',
        'kaak..',
        'kaaakk',
        'kaaaaak',
        'kbbbbbk',
        '.kkkkk.',
    ]),
    ('laundry_3', {'a': (250, 214, 92), 'w': (250, 246, 236), 'b': (222, 180, 70)}, [  # 노란 수건
        '.p........p.',
        'kpkkkkkkkkpk',
        'kaaaaaaaaaak',
        'kaaaaaaaaaak',
        'kwwwwwwwwwwk',
        'kaaaaaaaaaak',
        'kaaaaaaaaaak',
        'kwwwwwwwwwwk',
        'kaaaaaaaaaak',
        'kbbbbbbbbbbk',
        'kkkkkkkkkkkk',
    ]),
    ('laundry_4', {'a': (118, 180, 104), 'b': (86, 146, 78)}, [      # 초록 반바지
        '.p........p.',
        'kpkkkkkkkkpk',
        'kaaaaaaaaaak',
        'kaaaaaaaaaak',
        'kaaaakkaaaak',
        'kaaak..kaaak',
        'kaaak..kaaak',
        'kbbbk..kbbbk',
        'kkkkk..kkkkk',
    ]),
]
CELL = 4        # 빨래 도트 크기 (px)


def grid_image(rows, colors, cell):
    w = max(len(r) for r in rows)
    a = np.zeros((len(rows), w, 4), np.uint8)
    pal = {'k': INK, 'p': PIN, **colors}
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != '.':
                a[y, x] = (*pal[ch], 255)
    return Image.fromarray(a).resize((w * cell, len(rows) * cell), Image.NEAREST)


def make_moon():
    # 15 x 15 칸 초승달 (큰 원 - 오른쪽 위로 비킨 원), 안쪽 그늘·밝은 가장자리, 6px 도트 -> 90 x 90
    n = 15
    y, x = np.mgrid[0:n, 0:n] + 0.5
    big = (x - 7.5) ** 2 + (y - 7.5) ** 2 <= 6.6 ** 2
    cut = (x - 10.3) ** 2 + (y - 5.6) ** 2 <= 5.4 ** 2
    moon = big & ~cut
    a = np.zeros((n, n, 4), np.uint8)
    a[moon] = (255, 234, 140, 255)
    inner = moon & ((x - 10.3) ** 2 + (y - 5.6) ** 2 <= 6.9 ** 2)      # 파인 쪽 가장자리 그늘
    a[inner] = (240, 196, 92, 255)
    rim = moon & ((x - 7.5) ** 2 + (y - 7.5) ** 2 >= 5.3 ** 2) & (x < 7.5)   # 왼쪽 바깥 밝은 테
    a[rim] = (255, 248, 204, 255)
    for cx, cy in ((4, 9), (6, 12)):                                    # 작은 곰보
        if moon[cy, cx]:
            a[cy, cx] = (236, 204, 110, 255)
    return Image.fromarray(a).resize((90, 90), Image.NEAREST)


def make_rope():
    # 640 x 9: 위아래 바깥선 + 베이지 줄 + 꼬인 무늬 (대각선, 6px마다)
    w, h = 640, 9
    a = np.zeros((h, w, 4), np.uint8)
    a[:, :] = (234, 222, 192, 255)
    for yy in range(1, h - 1):
        for xx in range(w):
            if (xx + 2 * yy) % 8 in (0, 1):
                a[yy, xx] = (186, 168, 136, 255)
    a[0, :] = a[h - 1, :] = (*INK, 255)
    return Image.fromarray(a)


def main():
    os.makedirs(OUT, exist_ok=True)
    make_moon().save(os.path.join(OUT, 'moon.png'))
    make_rope().save(os.path.join(OUT, 'rope.png'))
    for name, colors, rows in LAUNDRY:
        grid_image(rows, colors, CELL).save(os.path.join(OUT, f'{name}.png'))
    print('ok moon, rope, laundry_1~4 ->', OUT)


if __name__ == '__main__':
    main()
