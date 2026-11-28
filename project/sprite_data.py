# 박스 스프라이트 시트 정보 (pico2d)
# 좌표는 모두 pico2d 기준: 이미지 왼쪽 아래가 (0, 0)

import json

import config

# ---------- 박스: box.png + box.json ----------
# PixelLab 그림 (tools/pixelart/make_box_px.py가 만듦): 한 행 = 한 동작, 칸 128 x 128, 그림이 이미 화면 크기(1칸 = 2px)
BOX_IMAGE = 'resource/box.png'
with open('resource/box.json', encoding='utf-8') as _f:
    _info = json.load(_f)
BOX_W, BOX_H = _info['cell']
BOX_ANCHOR = tuple(_info['anchor'])     # 칸 왼쪽 아래에서 잰 '박스 바닥 가운데'
BOX_ANIM = {name: (a['bottom'], a['frames']) for name, a in _info['anim'].items()}     # 이름: (행의 bottom, 장 수)
BOX_LOOP = {name for name, a in _info['anim'].items() if a.get('loop')}
BOX_TEMP_POSE = {           # 그림이 아직 없는 동작은 다른 그림으로 대신 (그림이 오면 여기서 지움)
    'caught': 'hit',
}


def box_frames(anim):
    # 그 동작의 장 수 (그림이 없으면 대신 쓰는 동작의 장 수)
    return BOX_ANIM[anim if anim in BOX_ANIM else BOX_TEMP_POSE[anim]][1]


def draw_box(sheet, anim, frame, x, y, flip=False):
    """(x, y) = 박스 바닥 가운데. 발 위치에 맞춰 그리면 됨. flip=True면 왼쪽을 봄."""
    if anim not in BOX_ANIM:
        anim = BOX_TEMP_POSE[anim]
    bottom, n = BOX_ANIM[anim]
    left = (int(frame) % n) * BOX_W
    ax, ay = BOX_ANCHOR
    cx = x + (BOX_W / 2 - ax) * (-1 if flip else 1)
    cy = y + BOX_H / 2 - ay + config.BOX_DRAW_DY     # 그림만 살짝 내려 발판에 붙어 보이게
    if flip:
        sheet.clip_composite_draw(left, bottom, BOX_W, BOX_H, 0, 'h', cx, cy, BOX_W, BOX_H)
    else:
        sheet.clip_draw(left, bottom, BOX_W, BOX_H, cx, cy)
