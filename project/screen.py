# 전체화면: 바탕화면 해상도 그대로 창을 화면 가득 채우고, 게임 화면(SCREEN_W x SCREEN_H)을 비율 맞춰 늘림
# - 모니터 해상도를 바꾸지 않음 (pico2d의 full=True는 1600 x 900 모드로 바꾸려 해서 모니터에 따라 실패)
# - SDL_RenderSetLogicalSize: 그리기·마우스 좌표는 그대로 1600 x 900, 비율이 다르면 위아래(또는 좌우)에 빈 띠
import pico2d.pico2d as p2
from sdl2 import SDL_WINDOW_FULLSCREEN_DESKTOP, SDL_RenderSetLogicalSize, SDL_SetWindowFullscreen

import config

fullscreen = False


def init():
    SDL_RenderSetLogicalSize(p2.renderer, config.SCREEN_W, config.SCREEN_H)
    set_fullscreen(config.FULLSCREEN)


def set_fullscreen(on):
    global fullscreen
    if SDL_SetWindowFullscreen(p2.window, SDL_WINDOW_FULLSCREEN_DESKTOP if on else 0) == 0:
        fullscreen = on


def toggle():
    set_fullscreen(not fullscreen)
