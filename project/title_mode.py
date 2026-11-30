# 타이틀 화면 (임시): 게임 첫 장면 위에 종이 카드 + 제목 + 시작 안내 + 조작
# play_mode 위에 push_mode로 올라옴 (게임 시작 때, 결과 화면 뒤), 아무 키나 누르면 pop -> 1일째 낮
# 최고 기록(record.py)을 제목 아래에 (없으면 '아직 기록이 없어요')
import math

from pico2d import SDL_KEYDOWN, SDL_QUIT, SDLK_ESCAPE, clear_canvas, get_events, load_font, load_image, update_canvas

import config
import font_data
import game_framework
import parts
import play_mode
import record

sheet = None        # 손글씨 시트 (제목 큰 글씨)
prompt_font = None
help_font = None
best_font = None
time = 0.0


def init():
    global sheet, prompt_font, help_font, best_font, time
    if sheet is None:
        sheet = load_image('resource/font_sheet.png')
        prompt_font = load_font(config.FONT_PATH, config.TITLE_PROMPT_SIZE)
        help_font = load_font(config.FONT_PATH, config.TITLE_HELP_SIZE)
        best_font = load_font(config.FONT_PATH, config.TITLE_BEST_SIZE)
    time = 0.0


def finish():
    pass


def handle_events():
    for event in get_events():
        if event.type == SDL_QUIT or (event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE):
            game_framework.quit()
        elif event.type == SDL_KEYDOWN and time >= config.TITLE_KEY_DELAY:
            game_framework.pop_mode()       # 아래의 play_mode(1일째 낮 처음)로


def update():
    global time
    time += game_framework.frame_time


def draw():
    clear_canvas()
    play_mode.draw_page(False)      # 뒤에 1일째 낮 첫 장면 (멈춘 채)
    cx = (config.PLAY_LEFT + config.PLAY_RIGHT) / 2
    l, b, r, t = config.TITLE_CARD
    parts.fill_rect(config.PLAY_LEFT, config.PLAY_BOTTOM, config.PLAY_RIGHT, config.PLAY_TOP, config.TITLE_DIM)
    parts.fill_rect(l, b, r, t, config.TITLE_CARD_COLOR)
    # 제목: 살짝 둥실
    font_data.draw_title(sheet, cx, config.TITLE_Y + 6 * math.sin(time * 2))
    # 최고 기록
    best = record.get()
    if best > 0:
        days, hours, mins = best // (24 * 60), best // 60 % 24, best % 60
        text = f'최고 기록  {days}일 {hours}시간 {mins}분'
    else:
        text = '아직 기록이 없어요'
    font_data.draw_text_center(best_font, text, cx, config.TITLE_BEST_Y, config.TITLE_INK)
    # 시작 안내: 천천히 깜빡임
    if time >= config.TITLE_KEY_DELAY and int(time / config.TITLE_BLINK) % 2 == 0:
        font_data.draw_text_center(prompt_font, '아무 키나 누르면 시작해요', cx, config.TITLE_PROMPT_Y, config.TITLE_RED)
    for i, line in enumerate(config.TITLE_HELP):
        font_data.draw_text_center(help_font, line, cx, config.TITLE_HELP_Y - i * config.TITLE_HELP_GAP,
                                   config.TITLE_INK)
    update_canvas()
