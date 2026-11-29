# 진짜 그림 (resource/parts): parts.json의 크기·기준점과 이미지
# 그림은 게임 화면 크기(1배) 그대로 그림, 기준점의 "~_row"는 그림 위에서 잰 픽셀 줄, "~_x"·"plank_~"는 왼쪽에서 잰 픽셀
import json
import os

import pico2d
from pico2d import draw_rectangle, load_image
from sdl2 import SDL_BLENDMODE_BLEND, SDL_SetRenderDrawBlendMode, SDL_SetTextureColorMod

import config

PARTS_DIR = 'resource/parts/'

# 크기·기준점은 그림을 불러오기 전(타일 정의)에도 쓰므로 바로 읽음
with open(PARTS_DIR + 'parts.json', encoding='utf-8') as f:
    INFO = json.load(f)

images = {}
_exists = {}    # 이름: 그림 파일이 있는지 (타일마다 매 프레임 묻으므로 디스크는 한 번만 봄)


def size(name):
    # (가로, 세로)
    return tuple(INFO[name]['size'])


def exists(name):
    # 그림 파일이 있는지 (새 그림이 아직 없으면 원래 그림으로 대신 그릴 때)
    if name not in _exists:
        _exists[name] = os.path.exists(PARTS_DIR + name + '.png')
    return _exists[name]


def preload():
    # 그림을 모두 미리 불러옴: 처음 화면에 나올 때 PNG를 읽느라 한 프레임이 13 ~ 75ms 튀던 것을 막음
    for name in os.listdir(PARTS_DIR):
        if name.endswith('.png'):
            image(name[:-4])


def image(name):
    # 처음 쓸 때 한 번만 불러옴
    if name not in images:
        images[name] = load_image(PARTS_DIR + name + '.png')
    return images[name]


def draw_top_left(name, left, top, flip=False, w=None):
    # 그림 왼쪽 위 모서리를 (left, top)에 (화면 좌표), flip이면 좌우 뒤집음, w가 있으면 가로만 그 폭으로 늘려 그림
    w0, h = size(name)
    w = w0 if w is None else w
    if flip:
        image(name).composite_draw(0, 'h', left + w / 2, top - h / 2, w, h)
    else:
        image(name).draw(left + w / 2, top - h / 2, w, h)


def draw_center(name, cx, cy):
    image(name).draw(cx, cy)


def draw_bottom_center(name, cx, bottom):
    image(name).draw(cx, bottom + size(name)[1] / 2)


def draw_window(name, x, y, dx=0):
    # 창틀 발판 (x ~ x + 판자 폭, 높이 y) 위의 창문, 가운데 = 발판 가운데 (화면 좌표)
    # 아랫변은 창틀 윗면에서 WINDOW_DROP만큼 내려 창틀 뒤로 들어가게 (그림만)
    plank = INFO['sill']['plank_right'] - INFO['sill']['plank_left']
    draw_bottom_center(name, x + plank / 2 + dx, y - config.WINDOW_DROP)


def draw_sill(x, y, tint=None):
    # 판자 왼쪽 끝이 x, 판자 윗면이 y에 오게 (창문보다 나중에 그림), tint가 있으면 그 색을 곱해 그림
    info = INFO['sill']
    if tint is not None:
        SDL_SetTextureColorMod(image('sill').texture, *tint)
    draw_top_left('sill', x - info['plank_left'], y + info['plank_top_row'])
    if tint is not None:
        SDL_SetTextureColorMod(image('sill').texture, 255, 255, 255)


def fill_rect(left, bottom, right, top, color):
    # 단색 사각형 (화면 좌표), color = (r, g, b, 알파 0 ~ 1): 밤 방해물·불빛·어두운 판·달 (그림 파일 없음)
    r, g, b, a = color
    SDL_SetRenderDrawBlendMode(pico2d.pico2d.renderer, SDL_BLENDMODE_BLEND)
    draw_rectangle(left, bottom, right, top, r, g, b, round(a * 255), filled=True)
