# 타이틀 화면 (w4_4): 책상 위에 펼친 그림일기, 그림 칸에 손글씨 제목, 오른쪽 크레파스 3자루가 버튼
# 실행하면 여기서 시작 (main.py), 결과 화면 뒤 아무 키도 여기로 (play_mode)
# 그림: resource/title/ (1600 x 900 화면 기준, 좌표는 위가 0인 화면 좌표 -> 그릴 때만 pico2d 좌표로 바꿈)
# 크레파스: 빨강 = 게임 시작, 주황 = 설명 보기, 초록 = 그만하기 (마우스로 누름)
#   가만히 = *_rest 조각 (크레파스 + 그림자 + 주변 책상, 원래 사진 그대로)
#   마우스를 올림 = 그림자 + *_label 로 바꿔 위로 들림, 그림자는 멀어지며 흐려짐
#     그림자는 원본 *_shadow 대신 *_shadow_clean(들림 0) -> *_shadow_soft(들림 1)를 엇갈려 그림
#     (tools/title/make_lift_shadow.py: 이웃 크레파스 그림자를 지우고 크레파스 밑을 채운 것, 그것을 흐린 것)
# 설명 보기: 그림 칸의 제목 대신 조작법 (help_text.png, tools/handwriting/make_help_text.py), 0.2초 엇갈려 흐림
#   아무 곳 클릭 / ESC / 주황 다시 -> 제목, 빨강·초록은 그대로 동작
# 배경 (§7): 그림자 없는 책상(title_bg_flat) 위에 빛 무늬 층 shadow_mul(곱하기)·shadow_add(더하기)를
#   각각 두 번, 서로 다른 오프셋 A·B로 어긋나게 그려 나뭇잎 그림자가 살랑임, 가끔 바람에 진폭 2배
#   -> 그 위에 상자(box_patch) -> 제목 -> 크레파스 (상자·크레파스 조각에는 이미 빛이 들어 있음)
#   세 파일 중 하나라도 없으면 정지 배경 title_bg.png
# 게임 시작 (빨강 / Enter): 카메라가 일기장으로 다가가며 기울기만큼 돌아 종이가 화면에 꽉 참 (TITLE_ZOOM_*, 입력 안 받음)
#   -> play_mode로 바꾸고, 그 장을 page_turn으로 넘겨 1일째 장이 나옴 (날이 바뀔 때와 같은 넘기기)
#   확대가 느려지는 끝과 넘기기가 느린 시작이 이어지면 멈춘 듯 보여, 확대 끝 TITLE_ZOOM_FLIP_OVERLAP초와 겹쳐 넘김
#   (겹치는 동안 넘어가는 장은 계속 확대되는 모습 = page_turn.start(live=True))
#   확대 중에도 장면은 매 프레임 텍스처에 그려 확대해 보임 (나뭇잎 그림자가 계속 살랑임)
#   게임 그림은 타이틀에서 노는 동안 조금씩 미리 읽음 (image_cache.warm), 못 다 읽었으면 누른 순간 마저 읽고 확대
# 키보드: Enter = 게임 시작 (1일째 낮), ESC = 종료 (설명 보기 중이면 설명 닫기), F1 = 클릭 판정 다각형
import json
import math
import os
import random

from pico2d import (SDL_KEYDOWN, SDL_MOUSEBUTTONDOWN, SDL_MOUSEMOTION, SDL_QUIT, SDLK_ESCAPE, SDLK_F1, SDLK_KP_ENTER,
                    SDLK_RETURN, clear_canvas, draw_line, get_events, load_image, update_canvas)
import pico2d.pico2d as p2
from sdl2 import (SDL_BLENDMODE_ADD, SDL_BLENDMODE_BLEND, SDL_BLENDMODE_MOD, SDL_PIXELFORMAT_ARGB8888,
                  SDL_TEXTUREACCESS_TARGET, SDL_CreateTexture, SDL_RenderClear, SDL_ScaleModeLinear,
                  SDL_SetRenderDrawColor, SDL_SetRenderTarget, SDL_SetTextureBlendMode, SDL_SetTextureScaleMode)

import config
import game_framework
import screen
import image_cache
import page_turn
import play_mode
import sound

DIR = 'resource/title/'
COLORS = ('red', 'orange', 'green')
images = {}         # 이름: 그림 (처음 쓸 때 한 번만 읽음)
pos = None          # crayon_pos.json
crayons = []
time = 0.0          # 타이틀에 들어온 뒤 흐른 시간
show_poly = False   # F1
help_on = False     # 설명 보기
help_k = 0.0        # 설명이 보이는 정도 0(제목) ~ 1(설명), TITLE_HELP_FADE 동안 따라감
next_gust = 0.0     # 다음 바람이 시작되는 time
gust_start = None   # 지금 부는 바람이 시작된 time (None = 바람 없음)
SWAY_FILES = ('title_bg_flat', 'shadow_mul', 'shadow_add')
zoom = None         # 게임 시작 확대가 시작된 뒤 흐른 시간 (None = 확대 중 아님)
quit_at = None      # 그만하기: 이 time에 종료 (누름 소리가 들리도록 TITLE_QUIT_DELAY 뒤)
scene_tex = None    # 확대할 때 장면을 그려 두는 화면 크기 텍스처 (한 번 만들어 계속 씀)


def image(name):
    if name not in images:
        images[name] = load_image(DIR + name + '.png')
    return images[name]


def draw_top_left(img, x0, y0, alpha=1.0):
    # 위가 0인 화면 좌표 (x0, y0) = 그림 왼쪽 위
    if alpha <= 0:
        return
    img.opacify(alpha)
    img.draw(x0 + img.w / 2, config.SCREEN_H - (y0 + img.h / 2))
    img.opacify(1)


def draw_center(img, cx, cy, alpha=1.0):
    # 위가 0인 화면 좌표 (cx, cy) = 그림 가운데
    if alpha <= 0:
        return
    img.opacify(alpha)
    img.draw(cx, config.SCREEN_H - cy)
    img.opacify(1)


def point_in_poly(x, y, poly):
    # 점이 다각형 안인지 (반직선 교차 수, 꼭짓점 목록은 닫지 않아도 됨)
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


class Crayon:
    # 크레파스 버튼 하나: lift 0(가만히) ~ 1(다 들림), 마우스가 올라가 있으면 1로, 아니면 0으로 HOVER_TIME 동안
    def __init__(self, color, action):
        self.color = color
        self.action = action
        self.poly = pos[f'{color}_poly']
        self.hover = False
        self.lift = 0.0
        self.press = None       # 누른 뒤 흐른 시간 (None = 안 누름)

    def contains(self, x, y):
        return point_in_poly(x, y, self.poly)

    def click(self):
        if self.press is None:
            self.press = 0.0
            sound.sfx('ui_click')

    def update(self, dt):
        step = dt / config.TITLE_HOVER_TIME
        self.lift = min(self.lift + step, 1.0) if self.hover else max(self.lift - step, 0.0)
        if self.press is not None:
            self.press += dt
            if self.press >= config.TITLE_PRESS_TIME:
                self.press = None
                self.action()       # 눌렸다가 동작 (모드가 바뀔 수 있으므로 맨 끝에)

    def blend(self):
        # (가만히 조각 알파, 들린 그림 알파): 들림이 0 근처인 마지막 REST_FADE 동안만 엇갈림
        k = min(self.lift * config.TITLE_HOVER_TIME / config.TITLE_REST_FADE, 1.0)
        return 1.0 - k, k

    def draw_rest(self):
        rest_alpha, _ = self.blend()
        x0, y0 = pos[f'{self.color}_rest'][:2]
        draw_top_left(image(f'crayon_{self.color}_rest'), x0, y0, rest_alpha)

    def draw_lifted(self):
        _, alpha = self.blend()
        if alpha <= 0:
            return
        sx, sy = config.TITLE_SHADOW_SHIFT
        x0, y0 = pos[f'{self.color}_shadow'][:2]
        shadow_alpha = alpha * (1 - (1 - config.TITLE_SHADOW_HOVER_ALPHA) * self.lift)
        x, y = x0 + sx * self.lift, y0 + sy * self.lift
        # 들릴수록 흐린 그림자로 (선명 1 - lift, 흐림 lift)
        draw_top_left(image(f'crayon_{self.color}_shadow_clean'), x, y, shadow_alpha * (1 - self.lift))
        draw_top_left(image(f'crayon_{self.color}_shadow_soft'), x, y, shadow_alpha * self.lift)
        down = config.TITLE_PRESS_DOWN if self.press is not None else 0
        x0, y0 = pos[self.color][:2]
        draw_top_left(image(f'crayon_{self.color}_label'), x0 - config.TITLE_SLIDE * self.lift,
                      y0 - config.TITLE_LIFT * self.lift + down, alpha)

    def draw_poly(self):
        H = config.SCREEN_H
        for (x1, y1), (x2, y2) in zip(self.poly, self.poly[1:] + self.poly[:1]):
            draw_line(x1, H - y1, x2, H - y2, *config.TITLE_POLY_COLOR)


def init():
    global time, pos, crayons, help_on, help_k, next_gust, gust_start, zoom, quit_at
    time = 0.0
    zoom = None
    quit_at = None
    help_on, help_k = False, 0.0
    next_gust, gust_start = random.uniform(*config.TITLE_GUST_EVERY), None
    if pos is None:
        with open(DIR + 'crayon_pos.json', encoding='utf-8') as f:
            pos = json.load(f)
    crayons = [Crayon('red', start_game), Crayon('orange', toggle_help), Crayon('green', quit_later)]
    sound.stop_all_loops()
    sound.bgm('bgm_title')


def finish():
    pass


def start_game():
    # 확대 시작 -> 다 되면 enter_game (update)
    global zoom
    if zoom is None:
        image_cache.warm(None)      # 아직 다 못 읽은 게임 그림을 여기서 마저 (확대 -> 넘기기 사이에 멈추지 않게)
        zoom = 0.0


def enter_game():
    # 1일째 낮부터 (play_mode.init), 확대 중인 타이틀 장을 새 장 위에서 넘김 (넘기는 동안 게임은 멈춤)
    # 넘기기 시작 뒤 흐른 시간만큼 확대를 마저 진행 (play_mode로 바뀌어 title update는 더 불리지 않음)
    t0 = zoom
    game_framework.change_mode(play_mode)
    page_turn.start(lambda: draw_zoomed(zoom_k(t0 + page_turn.time)), live=True)


def quit_later():
    global quit_at
    if quit_at is None:
        quit_at = time + config.TITLE_QUIT_DELAY


def close_help():
    # 설명 보기 중 빈 곳 클릭·ESC: 닫는 소리 + 닫기 (주황 크레파스는 click이 소리를 냄)
    sound.sfx('ui_click')
    toggle_help()


def toggle_help():
    global help_on
    help_on = not help_on


def crayon_at(x, y):
    # 위가 0인 화면 좌표의 크레파스 (겹치면 위쪽(먼저) 크레파스)
    for c in crayons:
        if c.contains(x, y):
            return c
    return None


def handle_events():
    global show_poly
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN and event.key == config.MUTE_KEY:
            sound.toggle_mute()
        elif event.type == SDL_KEYDOWN and event.key == config.FULLSCREEN_KEY:
            screen.toggle()
        elif zoom is not None:
            continue                    # 게임 시작 확대 중에는 입력을 받지 않음
        elif event.type == SDL_MOUSEMOTION:
            hit = crayon_at(event.x, event.y)
            for c in crayons:
                if c is hit and not c.hover:
                    sound.sfx('ui_hover')      # 들어온 순간만
                c.hover = c is hit
        elif event.type == SDL_MOUSEBUTTONDOWN:
            hit = crayon_at(event.x, event.y)
            if hit is not None:
                hit.click()             # 설명 보기 중 주황 = 닫기 (toggle_help)
            elif help_on:
                close_help()            # 설명 보기 중 빈 곳 클릭 = 닫기
        elif event.type != SDL_KEYDOWN:
            continue
        elif event.key == SDLK_ESCAPE:
            if help_on:
                close_help()
            else:
                game_framework.quit()
        elif event.key == SDLK_F1:
            show_poly = not show_poly
        elif event.key in (SDLK_RETURN, SDLK_KP_ENTER) and time >= config.TITLE_KEY_DELAY:
            if zoom is None:
                sound.sfx('ui_click')
            start_game()
            return


def update():
    global time, help_k
    dt = game_framework.frame_time
    time += dt
    step = dt / config.TITLE_HELP_FADE
    help_k = min(help_k + step, 1.0) if help_on else max(help_k - step, 0.0)
    update_gust()
    if zoom is None:
        image_cache.warm(config.TITLE_PRELOAD_BUDGET)     # 노는 동안 게임 그림을 조금씩 미리 읽음
    for c in crayons:
        c.update(dt)    # 누른 크레파스는 여기서 동작 (빨강 = start_game -> 확대 시작)
    if quit_at is not None and time >= quit_at:
        game_framework.quit()
    update_zoom(dt)


def update_zoom(dt):
    global zoom
    if zoom is None:
        return
    zoom += dt
    if zoom >= config.TITLE_ZOOM_TIME - config.TITLE_ZOOM_FLIP_OVERLAP:
        enter_game()    # 모드가 바뀌므로 맨 끝에


def zoom_k(t=None):
    # 0 ~ 1, 천천히 다가가다 빨라지고 끝에서 다시 느려짐 (t = 확대 시작 뒤 시간, 없으면 지금)
    t = min((zoom if t is None else t) / config.TITLE_ZOOM_TIME, 1.0)
    return t * t * (3 - 2 * t)


def zoom_uv(k, x, y):
    # 확대 k(0 ~ 1)일 때 화면 (x, y)(위가 0)가 보는 타이틀 화면 자리 -> 텍스처 좌표 (u, v)
    # 카메라: 가운데 (800, 450) -> TITLE_ZOOM_CENTER, 폭 화면 폭 -> TITLE_ZOOM_W, 각도 0 -> 일기장 기울기
    w, h = config.SCREEN_W, config.SCREEN_H
    zx, zy = config.TITLE_ZOOM_CENTER
    cx, cy = w / 2 + (zx - w / 2) * k, h / 2 + (zy - h / 2) * k
    kw = 1 - (1 - k) ** config.TITLE_ZOOM_W_EASE
    scale = (w + (config.TITLE_ZOOM_W - w) * kw) / w
    a = math.radians(config.TITLE_HELP_ANGLE) * k
    dx, dy = (x - w / 2) * scale, (y - h / 2) * scale
    return (cx + dx * math.cos(a) - dy * math.sin(a)) / w, (cy + dx * math.sin(a) + dy * math.cos(a)) / h


def render_scene():
    # 장면을 scene_tex에 그림 (화면과 같은 크기)
    global scene_tex
    w, h = config.SCREEN_W, config.SCREEN_H
    if scene_tex is None:
        scene_tex = SDL_CreateTexture(p2.renderer, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_TARGET, w, h)
        SDL_SetTextureBlendMode(scene_tex, SDL_BLENDMODE_BLEND)
        SDL_SetTextureScaleMode(scene_tex, SDL_ScaleModeLinear)    # 확대할 때 부드럽게
    SDL_SetRenderTarget(p2.renderer, scene_tex)
    SDL_SetRenderDrawColor(p2.renderer, 0, 0, 0, 255)
    SDL_RenderClear(p2.renderer)
    draw_scene()
    SDL_SetRenderTarget(p2.renderer, None)


def draw_zoomed(k):
    # scene_tex를 확대 k로 화면 전체에 (사각형 하나 = 삼각형 2개, 회전·확대는 선형이라 그대로 맞음)
    w, h = config.SCREEN_W, config.SCREEN_H
    white = (255, 255, 255, 255)
    corners = [page_turn.vertex(x, y, white, *zoom_uv(k, x, y)) for x, y in ((0, 0), (w, 0), (w, h), (0, h))]
    page_turn.draw_quads([corners], scene_tex)


def update_gust():
    # 바람: TITLE_GUST_EVERY 무작위 초마다 TITLE_GUST_TIME 동안
    global next_gust, gust_start
    if gust_start is None and time >= next_gust:
        gust_start = time
    elif gust_start is not None and time - gust_start >= config.TITLE_GUST_TIME:
        gust_start = None
        next_gust = time + random.uniform(*config.TITLE_GUST_EVERY)


def gust_mul():
    # 진폭 배율: 바람 동안 sin 모양으로 1 -> TITLE_GUST_MUL -> 1
    if gust_start is None:
        return 1.0
    u = (time - gust_start) / config.TITLE_GUST_TIME
    return 1 + (config.TITLE_GUST_MUL - 1) * math.sin(math.pi * min(u, 1.0))


def sway(spec, t, mul):
    # (dx, dy) 위가 0인 화면 기준 (dy > 0 = 아래)
    return tuple(amp * mul * math.sin(w * t + ph) for amp, w, ph in spec)


def sway_ready():
    return all(os.path.exists(DIR + name + '.png') for name in SWAY_FILES)


def draw_layer(img, mode, offset):
    SDL_SetTextureBlendMode(img.texture, mode)
    draw_top_left(img, *offset)
    SDL_SetTextureBlendMode(img.texture, SDL_BLENDMODE_BLEND)


def draw_background(offsets=None):
    # offsets: (A, B) 오프셋을 직접 줌 (확인용, 없으면 지금 시간·바람으로)
    if not sway_ready():
        draw_top_left(image('title_bg'), 0, 0)      # 정지 배경
        return
    if offsets is None:
        mul = gust_mul()
        offsets = (sway(config.TITLE_SWAY_A, time, mul), sway(config.TITLE_SWAY_B, time, mul))
    draw_top_left(image('title_bg_flat'), 0, 0)
    for off in offsets:
        draw_layer(image('shadow_mul'), SDL_BLENDMODE_MOD, off)
    for off in offsets:
        draw_layer(image('shadow_add'), SDL_BLENDMODE_ADD, off)
    draw_top_left(image('box_patch'), *config.TITLE_BOX_PATCH_POS)


def draw_title():
    # 제목 <-> 설명 엇갈려 흐림
    draw_center(image('title_text'), *config.TITLE_TEXT_POS, 1 - help_k)
    draw_center(image('help_text'), *config.TITLE_TEXT_POS, help_k)


def draw_crayons():
    # 가만히 조각 먼저 (서로 겹쳐도 순서와 상관없이 같음), 들린 크레파스는 그 위에
    for c in crayons:
        c.draw_rest()
    for c in crayons:
        c.draw_lifted()
    if show_poly:
        for c in crayons:
            c.draw_poly()


def draw_scene():
    draw_background()
    draw_title()
    draw_crayons()


def draw():
    clear_canvas()
    if zoom is None:
        draw_scene()
    else:
        render_scene()
        draw_zoomed(zoom_k())
    sound.draw_overlay(show_poly)     # 음소거 표시, F1이면 BGM·루프 목록
    update_canvas()
