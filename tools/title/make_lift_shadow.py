# 타이틀 크레파스를 들었을 때 쓰는 그림자 (원본 crayon_*_shadow.png는 그대로 두고 새 그림을 만듦)
# 저장소 루트에서: python tools/title/make_lift_shadow.py
#   resource/title/crayon_<색>_shadow_clean.png  들림 0: 원본 그림자에서
#       - 위쪽 이웃 크레파스의 그림자를 지움 (주황·초록 그림자 그림 위쪽에 빨강·주황 그림자가 같이 잘려 들어 있음
#         -> 들면 이웃 그림자가 밀려 두 겹으로 보였음)
#       - 크레파스 밑(그림자 그림에서 비어 있는 크레파스 모양)을 바로 밑 접촉선의 진하기로 채움 (틈 없이 접촉선까지)
#         (들면 빈 테두리 밑의 진한 접촉선이 딱딱한 띠로 드러났음)
#   resource/title/crayon_<색>_shadow_soft.png   들림 1: clean을 흐리게 퍼뜨림 (들린 물체의 그림자는 흐리고 넓음)
# 크기·자리는 원본 그림자와 같음 (crayon_pos.json의 *_shadow), 게임은 들림에 따라 clean -> soft로 엇갈려 그림
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'project'))
import config  # noqa: E402

DIR = os.path.join(ROOT, 'resource', 'title')


def make(color, pos):
    sh = Image.open(os.path.join(DIR, f'crayon_{color}_shadow.png')).convert('RGBA')
    lab = Image.open(os.path.join(DIR, f'crayon_{color}_label.png')).convert('RGBA')
    a = np.asarray(sh)[..., 3].astype(np.float32)
    h, w = a.shape
    # 크레파스 모양을 그림자 그림 좌표로
    sx, sy = pos[f'{color}_shadow'][:2]
    lx, ly = pos[color][:2]
    crayon = np.zeros((h, w), bool)
    m = np.asarray(lab)[..., 3] > 128
    ys, xs = np.where(m)
    ys, xs = ys + (ly - sy), xs + (lx - sx)
    ok = (ys >= 0) & (ys < h) & (xs >= 0) & (xs < w)
    crayon[ys[ok], xs[ok]] = True
    # 1. 이웃 그림자 지우기: 크레파스가 있는 열에서 크레파스 윗변보다 위는 지움
    margin = config.TITLE_LIFT_SHADOW_TOP_MARGIN
    for x in range(w):
        col = np.where(crayon[:, x])[0]
        if len(col):
            a[:max(col.min() - margin, 0), x] = 0
    # 2. 크레파스 밑 채우기: 열마다 크레파스 아랫변 밑 FILL_LOOK px 안에서 가장 진한 줄(접촉선)까지 그 진하기로
    #    (크레파스 모양이 그림자 시작보다 1~3px 위에서 끝나서, 아랫변 바로 밑만 보면 옅은 틈이 남아 들면 잘린 줄로 보였음)
    look = config.TITLE_LIFT_SHADOW_FILL_LOOK
    for x in range(w):
        col = np.where(crayon[:, x])[0]
        if len(col):
            below = a[col.max() + 1:col.max() + 1 + look, x]
            if len(below):
                k = int(below.argmax())
                a[col.min():col.max() + 1 + k, x] = below[k]
    clean = a
    # 3. 흐리게 (가우스, 반지름 TITLE_LIFT_SHADOW_BLUR px)
    soft = np.asarray(Image.fromarray(np.clip(clean, 0, 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(config.TITLE_LIFT_SHADOW_BLUR))).astype(np.float32)
    for name, alpha in (('clean', clean), ('soft', soft)):
        out = np.zeros((h, w, 4), np.uint8)
        out[..., 3] = np.clip(alpha, 0, 255).astype(np.uint8)
        Image.fromarray(out, 'RGBA').save(os.path.join(DIR, f'crayon_{color}_shadow_{name}.png'))
    print('ok', color)


def main():
    with open(os.path.join(DIR, 'crayon_pos.json'), encoding='utf-8') as f:
        pos = json.load(f)
    for color in ('red', 'orange', 'green'):
        make(color, pos)


if __name__ == '__main__':
    main()
