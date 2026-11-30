# 타이틀 화면 (w4_4): 책상 위에 펼친 그림일기, 그림 칸에 손글씨 제목
# 실행하면 여기서 시작 (main.py), 결과 화면 뒤 아무 키도 여기로 (play_mode)
# 그림: resource/title/ (1600 x 900 화면 기준, 좌표는 위가 0인 화면 좌표 -> 그릴 때만 pico2d 좌표로 바꿈)
# 키보드: Enter = 게임 시작 (1일째 낮), ESC = 종료
from pico2d import (SDL_KEYDOWN, SDL_QUIT, SDLK_ESCAPE, SDLK_KP_ENTER, SDLK_RETURN, clear_canvas, get_events,
                    load_image, update_canvas)

import config
import game_framework
import play_mode

DIR = 'resource/title/'
images = {}         # 이름: 그림 (처음 쓸 때 한 번만 읽음)
time = 0.0          # 타이틀에 들어온 뒤 흐른 시간


def image(name):
    if name not in images:
        images[name] = load_image(DIR + name + '.png')
    return images[name]


def draw_top_left(img, x0, y0):
    # 위가 0인 화면 좌표 (x0, y0) = 그림 왼쪽 위
    img.draw(x0 + img.w / 2, config.SCREEN_H - (y0 + img.h / 2))


def draw_center(img, cx, cy):
    # 위가 0인 화면 좌표 (cx, cy) = 그림 가운데
    img.draw(cx, config.SCREEN_H - cy)


def init():
    global time
    time = 0.0


def finish():
    pass


def start_game():
    game_framework.change_mode(play_mode)       # 1일째 낮부터 (play_mode.init)


def handle_events():
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
        elif event.type != SDL_KEYDOWN:
            continue
        elif event.key == SDLK_ESCAPE:
            game_framework.quit()
        elif event.key in (SDLK_RETURN, SDLK_KP_ENTER) and time >= config.TITLE_KEY_DELAY:
            start_game()
            return


def update():
    global time
    time += game_framework.frame_time


def draw_background():
    draw_top_left(image('title_bg'), 0, 0)


def draw_title():
    draw_center(image('title_text'), *config.TITLE_TEXT_POS)


def draw():
    clear_canvas()
    draw_background()
    draw_title()
    update_canvas()
