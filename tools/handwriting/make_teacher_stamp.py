# 결과 화면 선생님 도장 2장 (그림일기 확인 도장 느낌): 꽃 모양 테두리 + 얼굴 + 손글씨, 잉크가 군데군데 빠짐
# 저장소 루트에서: python tools/handwriting/make_teacher_stamp.py
#   resource/result/teacher_praise.png  "칭찬해요!"    신기록 (진분홍, 웃는 얼굴)
#   resource/result/teacher_sorry.png   "ㅜㅜ / 아쉬워요" 신기록 아님 (파랑, 크게 쓴 ㅜㅜ가 우는 얼굴)
# 크기 SIZE × SIZE (화면 1배), 게임이 기울여 찍음 (result.py, config RESULT_TEACHER_*)
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'crayon'))
from crayon import value_noise  # noqa: E402

FONT = os.path.join(ROOT, 'resource', 'font', 'Gaegu-Bold.ttf')
SIZE = 240          # 도장 그림 크기 (px)
UP = 4              # 크게 그려 줄임
PETALS = 14         # 꽃잎(테두리 물결) 수
# (파일, 글자 줄 [(글자, 최대 크기, 가운데에서 세로 위치 비율)], 잉크 색, 그린 얼굴 (없으면 None), 난수)
# 아쉬워요는 크게 쓴 'ㅜㅜ'가 우는 얼굴 (작은 그린 얼굴보다 잘 보임)
STAMPS = [
    ('teacher_praise.png', [('칭찬해요!', 64, 0.17)], (226, 48, 92), 'smile', 1),
    ('teacher_sorry.png', [('ㅜㅜ', 96, -0.1), ('아쉬워요', 64, 0.19)], (52, 96, 178), None, 2),
]


def scallop(draw, c, r, amp, width, color):
    # 꽃 모양 테두리 선 (반지름 r ± amp, 꽃잎 PETALS개)
    pts = []
    for i in range(721):
        a = 2 * math.pi * i / 720
        rr = r + amp * abs(math.cos(PETALS * a / 2))
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    draw.line(pts, fill=color, width=width, joint='curve')


def smile(draw, cx, cy, s, color, w):
    # 웃는 얼굴: 눈 ∩ 두 개 + 웃는 입 (s = 얼굴 반폭)
    for ex in (-0.45 * s, 0.45 * s):
        draw.arc((cx + ex - 0.22 * s, cy - 0.35 * s, cx + ex + 0.22 * s, cy + 0.05 * s), 200, 340, fill=color, width=w)
    draw.arc((cx - 0.45 * s, cy - 0.25 * s, cx + 0.45 * s, cy + 0.55 * s), 20, 160, fill=color, width=w)


def make(lines, color, kind, seed):
    n = SIZE * UP
    c = n / 2
    mask = Image.new('L', (n, n))
    d = ImageDraw.Draw(mask)
    scallop(d, c, n * 0.405, n * 0.035, int(7.5 * UP), 255)        # 바깥 꽃 테두리
    r_in = n * 0.355
    d.ellipse((c - r_in, c - r_in, c + r_in, c + r_in), outline=255, width=int(3.5 * UP))   # 안쪽 원
    if kind == 'smile':
        smile(d, c, c - n * 0.1, n * 0.19, 255, int(6.5 * UP))
    # 글자 줄: 안쪽 원 폭에 맞춰 크기 (넘치면 줄임)
    text_mask = Image.new('L', (n, n))
    td = ImageDraw.Draw(text_mask)
    for text, max_size, dy in lines:
        size = max_size * UP
        while True:
            font = ImageFont.truetype(FONT, size)
            l, t, r, b = font.getbbox(text)
            if r - l <= r_in * 1.6 or size < 20 * UP:
                break
            size -= UP
        td.text((c - (l + r) / 2, c + n * dy - (t + b) / 2), text, font=font, fill=255)
    text_mask = text_mask.filter(ImageFilter.MaxFilter(7))     # 글자를 조금 굵게 (도장 글씨, 더 굵으면 받침이 뭉개짐)
    # 도장 잉크: 군데군데 빠짐 (큰 얼룩 + 잔 알갱이), 글자는 읽히도록 덜 빠짐
    rng = np.random.default_rng(seed)
    blot = value_noise(n, n, 40 * UP, rng)
    grain = value_noise(n, n, 2.5 * UP, rng)
    keep = np.clip((blot * 0.55 + grain * 0.45 - 0.22) * 3.2, 0, 1)
    a = np.asarray(mask, np.float32) / 255 * np.clip(0.55 + keep, 0, 1) * (grain > 0.12)
    a_text = np.asarray(text_mask, np.float32) / 255 * np.clip(0.8 + 0.2 * keep, 0, 1)
    a = np.maximum(a, a_text)
    rgba = np.zeros((n, n, 4), np.float32)
    rgba[..., :3] = color
    rgba[..., 3] = a * 255
    big = Image.fromarray(rgba.astype(np.uint8), 'RGBA')
    # 미리 곱한 알파로 줄여 가장자리에 검은 테가 생기지 않게
    pm = np.asarray(big, np.float32)
    pm[..., :3] *= pm[..., 3:] / 255
    small = np.asarray(Image.fromarray(pm.astype(np.uint8), 'RGBA').resize((SIZE, SIZE), Image.BOX), np.float32)
    small[..., :3] = np.where(small[..., 3:] > 0, small[..., :3] * 255 / np.maximum(small[..., 3:], 1), 0)
    return Image.fromarray(np.clip(small, 0, 255).astype(np.uint8), 'RGBA')


def main():
    for name, lines, color, kind, seed in STAMPS:
        path = os.path.join(ROOT, 'resource', 'result', name)
        make(lines, color, kind, seed).save(path)
        print('ok', path)


if __name__ == '__main__':
    main()
