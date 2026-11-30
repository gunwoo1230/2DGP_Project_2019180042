# 화면에 잠깐 뜨는 글자 그림을 손글씨(Gaegu Bold)로 만듦: 색연필 글자 + 흰 스티커 테두리 + 가는 가위선
# 저장소 루트에서: python tools/handwriting/make_ui_text.py
#   resource/ui_plus_minutes.png  "+10분"   낮 점수 (건물 1채 = 10분)
#   resource/ui_plus_hour.png     "+1시간"  밤 점수 (건물 1채 = 60분)
#   resource/ui_plus4h.png        "+4시간"  보스 승리
#   resource/ui_full.png          "가득 참!" 생명 칸이 꽉 찼을 때
#   resource/ui_new_record.png    "신기록!"  결과 화면 도장 옆 (최고 기록을 넘었을 때)
# 모두 화면 크기 그대로(1배) 그림, 신기록! 빼고는 박스 머리 위에 나옴
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'crayon'))
import crayon  # noqa: E402

FONT = os.path.join(ROOT, 'resource', 'font', 'Gaegu-Bold.ttf')
RED = (222, 66, 52)         # 빨간 색연필 (점수)
PENCIL = (58, 52, 64)       # 연필색 (헤더 글씨와 같은 느낌)
WHITE = (253, 251, 245)     # 스티커 종이색 (일기장 종이 #FDFBF5)
LINE = (70, 56, 50)         # 가위선

TEXTS = [
    ('ui_plus_minutes.png', '+10분', 46, RED),
    ('ui_plus_hour.png', '+1시간', 46, RED),
    ('ui_plus4h.png', '+4시간', 60, RED),
    ('ui_full.png', '가득 참!', 46, PENCIL),
    ('ui_new_record.png', '신기록!', 64, RED),
]
UP = 4             # 크게 그려 다듬은 뒤 줄임 (테두리 가장자리가 매끈하게)
STICKER = 5        # 흰 테두리 두께 (화면 px)
CUT = 1.5          # 가위선 두께 (화면 px)


def disk(mask, r):
    # 마스크를 반지름 r(px)만큼 둥글게 넓힘
    im = Image.fromarray((mask * 255).astype(np.uint8))
    im = im.filter(ImageFilter.GaussianBlur(r * 0.55))
    return np.asarray(im) > 40


def make(text, size, color):
    font = ImageFont.truetype(FONT, size * UP)
    pad = (STICKER + CUT + 4) * UP
    l, t, r, b = font.getbbox(text)
    w, h = int(r - l + 2 * pad), int(b - t + 2 * pad)
    glyph = Image.new('L', (w, h))
    ImageDraw.Draw(glyph).text((pad - l, pad - t), text, font=font, fill=255)
    g = np.asarray(glyph) > 127
    # 글자를 살짝 굵게 (색연필로 꾹꾹 덧칠한 느낌)
    g = disk(g, 0.8 * UP)
    sticker = disk(g, STICKER * UP)
    cut = disk(sticker, CUT * UP)
    out = np.zeros((h, w, 4), np.uint8)
    out[cut] = (*LINE, 255)
    out[sticker] = (*WHITE, 255)
    out[g] = (*color, 255)
    big = Image.fromarray(out, 'RGBA')
    small = big.resize((w // UP, h // UP), Image.LANCZOS)
    # 글자에만 크레용 결 (테두리는 매끈한 스티커 그대로)
    cray = crayon.crayonize(small, grain_size=1.5, gap=0.35, wobble=0.3, dot=1, angle=30)
    a = np.asarray(small).copy()
    c = np.asarray(cray)
    ink = (np.abs(a[..., :3].astype(int) - np.array(color)).sum(-1) < 90) & (c[..., 3] > 0)
    a[ink, :3] = c[ink, :3]
    return Image.fromarray(a).crop(Image.fromarray(a).getbbox())


def main():
    for name, text, size, color in TEXTS:
        im = make(text, size, color)
        im.save(os.path.join(ROOT, 'resource', name))
        print('ok', name, im.size)


if __name__ == '__main__':
    main()
