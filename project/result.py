# 결과 화면 (w4_3): 지는 순간 장 넘김(page_turn) 아래의 새 장 = 결과 장
# 일기장 틀 + 헤더(진 순간의 점수) + 그림 칸 결과 그림 + 원고지 (장 넘김 뒤 사유 문장을 한 글자씩)
# -> 다 쓰면 기록 도장 쾅 (도망친 시간) -> 화살표가 깜빡이면 아무 키 (play_mode가 1일째 낮부터)
# 결과 그림: resource/result/result_<cause>.png (1560 x 700 = 그림 칸 전체), 없으면 종이색 사각형 + "준비 중" 글자
# 신기록이면 도장이 닿은 뒤 도장 위에 "신기록!" 스티커 (resource/ui_new_record.png, 손글씨)
# 그 뒤 선생님 도장을 하나 더 쾅: 신기록이면 '칭찬해요!', 아니면 '아쉬워요ㅜㅜ' (resource/result/teacher_*.png, 없으면 안 찍음)
# 도장: resource/result/stamp.png (320 x 320, 빨간 두 줄 테두리) + 손글씨 글자 3줄을 한 텍스처에 미리 그려
#       테두리·글자를 함께 키우고 줄임. 밑에 종이색 원 (밤 그림에서도 보이게), 없으면 테두리를 코드로 그림
import ctypes
import math
import os

import pico2d.pico2d as p2
from pico2d import Image, load_font, load_image
from sdl2 import (SDL_BLENDFACTOR_ONE, SDL_BLENDFACTOR_ONE_MINUS_SRC_ALPHA, SDL_BLENDMODE_BLEND,
                  SDL_BLENDOPERATION_ADD, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_TARGET, SDL_Color, SDL_Rect,
                  SDL_ComposeCustomBlendMode, SDL_CreateTexture, SDL_FPoint, SDL_RenderClear, SDL_RenderGeometry, SDL_RenderSetClipRect,
                  SDL_SetRenderDrawBlendMode, SDL_SetRenderDrawColor, SDL_SetRenderTarget, SDL_SetTextureAlphaMod,
                  SDL_SetTextureBlendMode, SDL_SetTextureColorMod, SDL_Vertex)
from sdl2.sdlttf import TTF_SizeUTF8

import camera
import config
import day
import font_data
import game_framework
import page_turn
import parts
import sound

CAUSES = ('guard', 'janitor', 'cat', 'drunk', 'drone')   # 디버그 Y 순서
_images = {}        # 이름: 그림 (없으면 None), 처음 쓸 때 한 번만 읽음
_fonts = {}         # 글자 크기: 손글씨 TTF
_stamp = None       # 도장(테두리 + 글자)을 미리 그려 두는 텍스처 (한 번 만들어 계속 씀)
_arrow = None
_new_record = None  # "신기록!" 스티커
# 미리 그린 도장은 색이 알파로 곱해져 있음 -> 그릴 때 그대로 더함 (테두리 가장자리가 어두워지지 않게)
PREMULTIPLIED = SDL_ComposeCustomBlendMode(SDL_BLENDFACTOR_ONE, SDL_BLENDFACTOR_ONE_MINUS_SRC_ALPHA, SDL_BLENDOPERATION_ADD,
                                           SDL_BLENDFACTOR_ONE, SDL_BLENDFACTOR_ONE_MINUS_SRC_ALPHA, SDL_BLENDOPERATION_ADD)


def image(name):
    if name not in _images:
        path = f'resource/result/{name}.png'
        _images[name] = load_image(path) if os.path.exists(path) else None
    return _images[name]


def font(size):
    if size not in _fonts:
        _fonts[size] = load_font(config.FONT_PATH, size)
    return _fonts[size]


def text_width(size, text):
    w, h = ctypes.c_int(), ctypes.c_int()
    TTF_SizeUTF8(font(size).font, text.encode('utf-8'), ctypes.byref(w), ctypes.byref(h))
    return w.value


def vertex(x, y, color):
    # x, y = SDL 좌표 (위가 0), color = (r, g, b, a) 0 ~ 255
    return SDL_Vertex(SDL_FPoint(x, y), SDL_Color(*[max(0, min(255, round(c))) for c in color]), SDL_FPoint(0, 0))


def draw_ring(cx, cy, r_in, r_out, color, seg=72):
    # 채운 고리 (r_in = 0이면 채운 원), SDL 좌표
    verts = []
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        p = [(cx + r * math.cos(a), cy + r * math.sin(a)) for r, a in ((r_in, a0), (r_out, a0), (r_out, a1), (r_in, a1))]
        quad = [vertex(x, y, color) for x, y in p]
        verts += [quad[0], quad[1], quad[2], quad[0], quad[2], quad[3]]
    SDL_SetRenderDrawBlendMode(p2.renderer, SDL_BLENDMODE_BLEND)
    SDL_RenderGeometry(p2.renderer, None, (SDL_Vertex * len(verts))(*verts), len(verts), None, 0)


def make_stamp(minutes):
    # 도장 한 장 (테두리 + 글자 3줄)을 RESULT_STAMP_SIZE 정사각 텍스처에 그림
    global _stamp
    size = config.RESULT_STAMP_SIZE
    if _stamp is None:
        tex = SDL_CreateTexture(p2.renderer, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_TARGET, size, size)
        SDL_SetTextureBlendMode(tex, PREMULTIPLIED)
        _stamp = Image(tex)
    SDL_SetRenderTarget(p2.renderer, _stamp.texture)
    SDL_SetRenderDrawColor(p2.renderer, 0, 0, 0, 0)
    SDL_RenderClear(p2.renderer)
    dy = p2.canvas_height - size     # pico2d 그리기는 화면 높이로 y를 뒤집음 -> 텍스처 안 좌표로 맞춤
    c = size / 2
    ring = image('stamp')
    if ring is not None:
        ring.draw(c, c + dy, size, size)
    else:
        for r_in, r_out in config.RESULT_STAMP_RINGS:
            draw_ring(c, c, r_in, r_out, config.RESULT_INK + (255,))
    days, hours, mins = day.dhm(minutes)
    lines = {'label': '도망친 시간', 'day': f'{days}일', 'time': f'{hours}시간 {mins}분'}
    r = config.RESULT_STAMP_INNER / 2 - config.RESULT_STAMP_TEXT_MARGIN
    for key, fsize, up in config.RESULT_STAMP_TEXT:
        text = lines[key]
        # 그 높이에서 안쪽 원의 폭 안에 들어가게, 넘치면 글자를 줄임
        chord = 2 * math.sqrt(max(r * r - up * up, 0))
        while fsize > 12 and text_width(fsize, text) > chord:
            fsize -= 2
        font_data.draw_text_center(font(fsize), text, c, c + up + dy, config.RESULT_INK)
    SDL_SetRenderTarget(p2.renderer, None)


class ResultScreen:
    def __init__(self, cause, new_record=False):
        self.cause = cause
        self.new_record = new_record    # 이번 판이 최고 기록을 넘었는지 (play_mode.lose가 record.submit으로 정함)
        self.text = font_data.LOSE_TEXT[cause]     # 원고지 사유 문장
        self.time = 0.0         # 장 넘김이 끝난 뒤 흐른 시간
        self.write_end = len(self.text) * config.TIP_CHAR_TIME     # 다 써지는 시각 (팁 쓰기와 같은 속도)
        self.stamp_start = self.write_end + config.RESULT_STAMP_DELAY
        self.stamp_land = self.stamp_start + config.RESULT_STAMP_TIME
        self.teacher_start = self.stamp_land + config.RESULT_TEACHER_DELAY     # 선생님 도장
        self.teacher_land = self.teacher_start + config.RESULT_STAMP_TIME
        self.key_time = self.teacher_land + config.RESULT_KEY_DELAY     # 화살표·아무 키 (선생님 도장까지 찍힌 뒤)
        self.landed = False
        self.teacher_landed = False
        self.jingled = False    # 장 넘김이 끝나 징글을 냄
        self.bgm_started = False
        make_stamp(day.result_minutes)

    def update(self):
        # 장 넘김 동안은 play_mode가 이 update를 부르지 않음 (넘김이 끝난 뒤부터 시간이 흐름)
        self.time += game_framework.frame_time
        if not self.jingled:
            self.jingled = True
            sound.sfx('result_jingle')     # 장이 다 넘어감
        if not self.bgm_started and self.time >= config.RESULT_BGM_DELAY:
            self.bgm_started = True
            sound.bgm('bgm_result', config.RESULT_BGM_FADE)     # 징글 뒤 작게 (BGM_GAIN)
        if not self.landed and self.time >= self.stamp_land:
            self.landed = True
            camera.shake(*config.RESULT_SHAKE)      # 도장이 닿는 순간
            sound.sfx('stamp')
        if not self.teacher_landed and self.time >= self.teacher_land:
            self.teacher_landed = True
            if self.teacher_image() is not None:
                camera.shake(*config.RESULT_TEACHER_SHAKE)
                sound.sfx('stamp', 0.8)

    def ready(self):
        # 아무 키를 받는지: 도장이 찍히고 화살표가 나온 뒤
        return not page_turn.active() and self.time >= self.key_time

    def stamp_pose(self, start=None):
        # 지금 도장 크기 배율·알파, 아직이면 None (start = 내려오기 시작한 시각, 없으면 기록 도장)
        t = self.time - (self.stamp_start if start is None else start)
        if t < 0:
            return None
        if t < config.RESULT_STAMP_TIME:
            k = (t / config.RESULT_STAMP_TIME) ** 2     # 빠르게 가속하며 내려옴
            s0, a0 = config.RESULT_STAMP_START_SCALE, config.RESULT_STAMP_START_ALPHA
            return s0 + (1 - s0) * k, a0 + (1 - a0) * k
        b = (t - config.RESULT_STAMP_TIME) / config.RESULT_STAMP_BLEED_TIME
        if b < 1:
            return 1 + (config.RESULT_STAMP_BLEED - 1) * math.sin(math.pi * b), 1.0     # 잉크 번짐
        return 1.0, 1.0

    def draw_stamp(self):
        pose = self.stamp_pose()
        if pose is None:
            return
        scale, alpha = pose
        ox, oy = config.RESULT_STAMP_OFFSET[self.cause]
        x, y = config.RESULT_STAMP_X + ox + camera.offset(), config.RESULT_STAMP_Y + oy
        size = config.RESULT_STAMP_SIZE * scale
        # 밑에 종이 원 (도장과 같이 커졌다 줄어듦)
        paper = config.RESULT_STAMP_PAPER_COLOR + (255 * config.RESULT_STAMP_PAPER * alpha,)
        draw_ring(x, p2.canvas_height - y, 0, size * config.RESULT_STAMP_PAPER_SIZE / 2, paper)
        a = round(255 * alpha)
        SDL_SetTextureAlphaMod(_stamp.texture, a)
        SDL_SetTextureColorMod(_stamp.texture, a, a, a)     # 색이 알파로 곱해진 텍스처라 색도 같이 줄임
        _stamp.draw(x, y, size, size)
        SDL_SetTextureAlphaMod(_stamp.texture, 255)
        SDL_SetTextureColorMod(_stamp.texture, 255, 255, 255)

    def teacher_image(self):
        return image('teacher_praise' if self.new_record else 'teacher_sorry')

    def draw_teacher(self):
        # 선생님 도장: 기록 도장과 같이 크게 나타나 내려와 닿고 번짐, 밑에 종이 원 (밤 그림에서도 보이게)
        img = self.teacher_image()
        pose = self.stamp_pose(self.teacher_start)
        if img is None or pose is None:
            return
        scale, alpha = pose
        ox, oy = config.RESULT_TEACHER_OFFSET[self.cause]
        x, y = config.RESULT_TEACHER_X + ox + camera.offset(), config.RESULT_TEACHER_Y + oy
        size = img.w * scale
        paper = config.RESULT_STAMP_PAPER_COLOR + (255 * config.RESULT_STAMP_PAPER * alpha,)
        draw_ring(x, p2.canvas_height - y, 0, size * config.RESULT_TEACHER_PAPER_SIZE / 2, paper)
        img.opacify(alpha)
        img.rotate_draw(math.radians(config.RESULT_TEACHER_ANGLE), x, y, size, size)
        img.opacify(1)

    def draw_new_record(self):
        # 도장이 닿고 RESULT_NEW_DELAY 뒤 "신기록!" 스티커가 톡 붙음 (커졌다가 1배, 살짝 기울임)
        global _new_record
        if not self.new_record:
            return
        t = self.time - self.stamp_land - config.RESULT_NEW_DELAY
        if t < 0:
            return
        if _new_record is None:
            _new_record = load_image('resource/ui_new_record.png')
        k = min(t / config.RESULT_NEW_POP_TIME, 1)
        s = config.RESULT_NEW_POP_SCALE + (1 - config.RESULT_NEW_POP_SCALE) * k
        ox, oy = config.RESULT_STAMP_OFFSET[self.cause]
        x = config.RESULT_STAMP_X + ox + config.RESULT_NEW_DX + camera.offset()
        y = config.RESULT_STAMP_Y + oy + config.RESULT_NEW_DY
        _new_record.rotate_draw(math.radians(config.RESULT_NEW_ANGLE), x, y, _new_record.w * s, _new_record.h * s)

    def draw_arrow(self):
        # 원고지 오른쪽 끝 →, 깜빡임
        global _arrow
        if self.time < self.key_time or int((self.time - self.key_time) / config.RESULT_ARROW_BLINK) % 2:
            return
        if _arrow is None:
            _arrow = load_image('resource/ui_arrow.png')
        _arrow.composite_draw(0, 'h', config.RESULT_ARROW_X, config.RESULT_ARROW_Y)

    def draw_picture(self):
        # 그림 칸 결과 그림 (흔들림은 월드처럼 가로로만)
        x, y = config.RESULT_IMG_X + camera.offset(), config.RESULT_IMG_Y
        w, h = config.RESULT_IMG_W, config.RESULT_IMG_H
        img = image(f'result_{self.cause}')
        if img is not None:
            img.draw(x, y, w, h)
            return
        parts.fill_rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, config.RESULT_MISSING_COLOR)
        font_data.draw_text_center(font(config.RESULT_MISSING_TEXT_SIZE), f'result_{self.cause}.png 준비 중', x, y,
                                   config.RESULT_MISSING_TEXT_COLOR)

    def draw_page(self, hud, paper):
        # 결과 장 전체: 일기장 틀 -> 결과 그림 -> 도장 -> 종이 결 -> 헤더·원고지 -> 화살표
        hud.frame.draw(config.SCREEN_W / 2, config.SCREEN_H / 2)
        # 그림·도장은 그림 칸 안에만 (크게 내려오는 도장, 흔들린 그림 가장자리가 틀 밖으로 나오지 않게)
        clip = SDL_Rect(config.PLAY_LEFT, config.SCREEN_H - config.PLAY_TOP,
                        config.PLAY_RIGHT - config.PLAY_LEFT, config.PLAY_TOP - config.PLAY_BOTTOM)
        SDL_RenderSetClipRect(p2.renderer, clip)
        self.draw_picture()
        self.draw_stamp()
        self.draw_teacher()
        self.draw_new_record()
        SDL_RenderSetClipRect(p2.renderer, None)
        hud.draw_frame_edge()      # 불규칙한 그림 칸 테두리 (게임 화면과 같음)
        if paper:
            paper.draw((config.PLAY_LEFT + config.PLAY_RIGHT) / 2, (config.PLAY_BOTTOM + config.PLAY_TOP) / 2)
        hud.draw_result(self.text, int(self.time / config.TIP_CHAR_TIME))
        self.draw_arrow()
