# 타이틀 설명 보기 글자 그림 resource/title/help_text.png (w4_4 §6)
# 저장소 루트에서: python tools/handwriting/make_help_text.py
# - 문장·색·기울기·크기는 project/config.py (TITLE_HELP_*), 제목 그림(title_text.png)과 같은 방식:
#   Gaegu Bold 한 가지 색, 일기장 기울기만큼 시계 방향으로 기울임, 게임은 가운데를 TITLE_TEXT_POS에 그림
# - 줄은 왼쪽 맞춤, 덩어리 전체가 가운데
# - Gaegu에 없는 ← → ↓ · 는 같은 굵기의 둥근 선으로 직접 그림
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'project'))
import config  # noqa: E402

FONT = os.path.join(ROOT, 'resource', 'font', 'Gaegu-Bold.ttf')
OUT = os.path.join(ROOT, 'resource', 'title', 'help_text.png')
UP = 4                      # 크게 그려 기울인 뒤 줄임 (가장자리 매끈하게)
DRAWN = '←→↓·'              # 직접 그리는 글자


def glyph_w(font, size, ch):
    if ch in '←→':
        return size * 0.95
    if ch == '↓':
        return size * 0.6
    if ch == '·':
        return size * 0.35
    return font.getlength(ch)


def line_w(font, size, text):
    return sum(glyph_w(font, size, ch) for ch in text)


def draw_mark(d, ch, x, base, size, stroke):
    # 직접 그리는 글자: (x, base) = 글자 칸 왼쪽, 글자 가운데 높이
    def seg(p, q):
        d.line([p, q], fill=255, width=stroke)
        for cx, cy in (p, q):
            r = stroke / 2
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    w = glyph_w(None, size, ch)
    cx, cy = x + w / 2, base
    if ch in '←→':
        half, head = w * 0.38, size * 0.2
        sgn = 1 if ch == '→' else -1
        tip = (cx + sgn * half, cy)
        seg((cx - sgn * half, cy), tip)
        seg(tip, (tip[0] - sgn * head, cy - head))
        seg(tip, (tip[0] - sgn * head, cy + head))
    elif ch == '↓':
        half, head = size * 0.36, size * 0.2
        tip = (cx, cy + half)
        seg((cx, cy - half), tip)
        seg(tip, (cx - head, tip[1] - head))
        seg(tip, (cx + head, tip[1] - head))
    elif ch == '·':
        r = stroke * 0.6
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)


def main():
    lines = config.TITLE_HELP_LINES
    size = config.TITLE_HELP_MAX_SIZE
    while size > 20 and max(line_w(ImageFont.truetype(FONT, size), size, t) for t in lines) > config.TITLE_HELP_MAX_W:
        size -= 1
    S = size * UP
    font = ImageFont.truetype(FONT, S)
    gap = S * config.TITLE_HELP_LINE_GAP
    widths = [line_w(font, S, t) for t in lines]
    W = int(max(widths) + 2 * S)
    H = int(gap * (len(lines) - 1) + 3 * S)
    mask = Image.new('L', (W, H))
    d = ImageDraw.Draw(mask)
    stroke = max(1, round(S * 0.12))
    left = (W - max(widths)) / 2
    for i, text in enumerate(lines):
        mid = S * 1.5 + gap * i      # 줄 가운데 높이
        x = left
        for ch in text:
            if ch in DRAWN:
                draw_mark(d, ch, x, mid, S, stroke)
            elif ch != ' ':
                d.text((x, mid), ch, font=font, fill=255, anchor='lm')
            x += glyph_w(font, S, ch)
    mask = mask.rotate(-config.TITLE_HELP_ANGLE, resample=Image.BICUBIC, expand=True)
    mask = mask.resize((math.ceil(mask.width / UP), math.ceil(mask.height / UP)), Image.LANCZOS)
    a = np.asarray(mask)
    out = np.zeros(a.shape + (4,), np.uint8)
    out[..., :3] = config.TITLE_HELP_COLOR
    out[..., 3] = a
    img = Image.fromarray(out, 'RGBA')
    # 가장자리 빈 곳 자르기 (가운데가 덩어리 가운데에서 벗어나지 않게 양쪽 같은 폭으로)
    bx0, by0, bx1, by1 = img.getbbox()
    mx = min(bx0, img.width - bx1)
    my = min(by0, img.height - by1)
    img = img.crop((mx, my, img.width - mx, img.height - my))
    img.save(OUT)
    print('ok', OUT, img.size, '글자 크기', size)


if __name__ == '__main__':
    main()
