# 그림일기 화면: 배경(맨 아래), 해, 지금·도망친 지(+ 점수 오를 때 "+10분"), 원고지 팁, 테이프 생명 칸(맨 위)
import math
import os

from pico2d import load_font, load_image
from sdl2 import SDL_SetTextureColorMod

import camera
import config
import day
import font_data
import game_framework
import game_world
from fx_sheet import FxPlayer
import scenery
from guard import CELL_W, HAT_H, HAT_W

# 구간별 지금 칸 낱말
NOW_WORDS = {'chase': ('낮', '주택가'), 'boss': ('저녁', '공원'), 'night': ('밤', '주택가')}
# 구간별 팁 목록
TIP_LISTS = {'chase': font_data.TIP_LIST['day'], 'boss': font_data.TIP_LIST['boss'], 'night': font_data.TIP_LIST['night']}
NIGHT_END_TEXT = '아침이 밝았다!'


class Background:
    def __init__(self):
        self.image = load_image('resource/diary_frame.png')

    def update(self):
        pass

    def draw(self):
        self.image.draw(config.SCREEN_W / 2, config.SCREEN_H / 2)

    def get_bb(self):
        pass

    def handle_collision(self, group, other):
        pass


class Sun:
    # 하늘의 해: 진행률에 따라 플레이 칸 맨 위를 왼쪽 -> 오른쪽 일직선으로 (화면 좌표)
    def __init__(self):
        self.image = load_image('resource/placeholder/ph_sun.png')

    def update(self):
        pass

    def draw(self):
        if day.at_boss:
            return
        if day.at_night:
            return      # 밤에는 달 (Moon)
        x = config.SUN_LEFT_X + (config.SUN_RIGHT_X - config.SUN_LEFT_X) * day.sun_p
        s = config.SUN_SCALE
        SDL_SetTextureColorMod(self.image.texture, *scenery.tint(config.SUN_TINTS))    # 새벽·저녁엔 붉은 해
        self.image.draw(x, config.SUN_Y, self.image.w * s, self.image.h * s)

    def get_bb(self):
        pass

    def handle_collision(self, group, other):
        pass


class Moon:
    # 밤의 달: 크레용 초승달 (해와 같은 길·배율, 진행률 = 지난 건물 / 10)
    # 어두운 판(Level) 위에 밝게 보이도록 레벨 다음(LAYER_MAP)에 그림
    def __init__(self):
        self.image = load_image('resource/parts/moon.png')

    def update(self):
        pass

    def draw(self):
        if not day.at_night:
            return
        x = config.SUN_LEFT_X + (config.SUN_RIGHT_X - config.SUN_LEFT_X) * day.sun_p
        s = config.SUN_SCALE
        self.image.draw(x, config.SUN_Y, self.image.w * s, self.image.h * s)

    def get_bb(self):
        pass

    def handle_collision(self, group, other):
        pass


class GuardMarker:
    # 화면 왼쪽 밖 경비원 표시 (모자 그림): 가까울수록 크게, 아주 가까우면 깜빡임
    def __init__(self, guard):
        self.image = load_image('resource/parts/guard_hat.png')
        self.arrow = load_image('resource/ui_arrow.png')
        self.guard = guard
        self.blink_time = 0.0   # 깜빡임 거리 안에 들어온 뒤 지난 시간

    def update(self):
        # 깜빡임 거리 밖으로 나가면 처음부터 (들어오는 순간은 보이는 상태)
        if 0 < self.offscreen() <= config.MARKER_BLINK_DIST:
            self.blink_time += game_framework.frame_time
        else:
            self.blink_time = 0.0

    def offscreen(self):
        # 경비원 오른쪽 끝이 플레이 칸 왼쪽 끝보다 얼마나 밖에 있는지 (0 이하면 화면 안)
        return config.PLAY_LEFT - camera.to_screen(self.guard.x + CELL_W / 2)

    def scale(self, off):
        # 막 들어오기 직전 1배, MARKER_FAR 이상 떨어지면 MARKER_MIN_SCALE배
        t = min(off / config.MARKER_FAR, 1)
        return 1 - (1 - config.MARKER_MIN_SCALE) * t

    def draw(self):
        if not self.guard.enabled or day.at_boss or day.at_night or day.phase == 'day_end':
            return
        off = self.offscreen()
        if off <= 0:
            return
        # 아주 가까우면 MARKER_BLINK_TIME마다 숨김 (모자와 화살표 함께)
        if off <= config.MARKER_BLINK_DIST and int(self.blink_time / config.MARKER_BLINK_TIME) % 2 == 1:
            return
        s = self.scale(off)
        w = HAT_W * s
        # ← 는 자리 고정 (크기 그대로), 모자는 그 오른쪽에 붙어 커질수록 오른쪽으로 넓어짐
        self.arrow.draw(config.MARKER_ARROW_X, config.MARKER_Y)
        hat_left = config.MARKER_ARROW_X + self.arrow.w / 2 + config.MARKER_ARROW_GAP
        self.image.draw(hat_left + w / 2, config.MARKER_Y, w, HAT_H * s)

    def get_bb(self):
        pass

    def handle_collision(self, group, other):
        pass


class Hud:
    def __init__(self):
        self.frame = load_image('resource/diary_frame.png')
        # 그림 칸 테두리 덮개 (크레용으로 그은 불규칙한 테두리, tools/frame/make_play_edge.py), 없으면 반듯한 띠
        self.edge = load_image(config.PLAY_EDGE_PATH) if os.path.exists(config.PLAY_EDGE_PATH) else None
        self.font = load_image('resource/font_sheet.png')
        self.icon = load_image('resource/tape_icon.png')    # 생명 칸 테이프 (화면 크기 그대로)
        self.lives = config.TAPE_START
        self.reserved = 0       # 날아오는 중인 테이프 수
        self.zone = 'chase'
        self.tip_index = 0
        self.tip_time = 0.0
        self.full_time = 0.0    # 생명 칸 깜빡임 남은 시간 (꽉 찼을 때 Shift)
        self.plus = load_image('resource/ui_plus_minutes.png')   # 점수가 오를 때 낮 "+10분" (MINUTES_PER_TILE)
        self.plus_night = load_image('resource/ui_plus_hour.png')    # 밤 "+1시간" (NIGHT_MINUTES_PER_TILE)
        self.box = None         # 점수 글자를 띄울 박스 (play_mode가 박스를 만든 뒤 넣음)
        self.last_tile = day.best_tile      # 점수(최고 도달 타일)가 오른 걸 알아채려고 기억
        self.pop_time = config.SCORE_POP_TIME     # "+10분" 나타난 뒤 지난 시간 (다 지나면 안 그림)
        self.text_font = None   # 밤 끝 문구 글꼴 (처음 쓸 때 불러옴)

    def update(self):
        self.full_time = max(self.full_time - game_framework.frame_time, 0)
        self.pop_time += game_framework.frame_time
        # 점수가 오름: "+10분"을 처음부터 다시 띄움 (줄어드는 건 새 날·다시 시작이라 기억만 맞춤)
        if day.best_tile > self.last_tile:
            self.pop_time = 0.0
        self.last_tile = day.best_tile
        self.tip_time += game_framework.frame_time
        if self.tip_time >= config.TIP_INTERVAL:
            self.tip_time -= config.TIP_INTERVAL
            self.tip_index = (self.tip_index + 1) % len(TIP_LISTS[self.zone])

    def draw(self):
        self.draw_frame_edge()
        self.draw_now()
        self.draw_time()
        self.draw_score_pop()
        self.draw_tip()
        self.draw_lives()
        self.draw_night_text()

    def get_bb(self):
        pass

    def handle_collision(self, group, other):
        pass

    def set_zone(self, zone):
        # 구간이 바뀌면 팁을 첫 문장부터 다시 씀
        self.zone = zone
        self.tip_index = 0
        self.tip_time = 0.0

    def reset_lives(self):
        self.lives = config.TAPE_START
        self.reserved = 0
        self.full_time = 0.0

    def flash_full(self):
        # 꽉 찼는데 주우려 함: 생명 칸을 잠깐 깜빡임
        self.full_time = config.FULL_SHOW_TIME

    def reserve_slot(self):
        # 날아오는 중인 테이프의 칸을 미리 잡아 둠, 그 칸 번호를 돌려줌
        slot = self.lives + self.reserved
        self.reserved += 1
        return slot

    def lose_life(self):
        # 보스 공격에 맞음: 마지막 칸 테이프가 튀어 올라 돌며 떨어짐
        if self.lives <= 0:
            return
        self.lives -= 1
        x = config.UI_LIFE_X + config.UI_LIFE_GAP * self.lives
        game_world.add_object(TapeLoseFx(self.icon, x), game_world.LAYER_UI)
        if config.EFFECTS:      # 빠진 칸 자리에 작은 충격 (화면 좌표)
            game_world.add_object(FxPlayer('window-hit', x, config.UI_LIFE_Y - 20, 2, world=False), game_world.LAYER_UI)

    def add_life(self):
        self.lives = min(self.lives + 1, config.TAPE_MAX)
        self.reserved = max(self.reserved - 1, 0)

    def is_full(self):
        return self.lives + self.reserved >= config.TAPE_MAX

    def draw_frame_edge(self):
        # 그림 칸 테두리: 그림 칸 그림 위에 덮개 (게임 화면·결과 화면), 덮개가 없으면 예전 반듯한 띠
        if self.edge is not None:
            self.edge.draw(config.SCREEN_W / 2, config.SCREEN_H / 2)
        else:
            self.draw_frame_strips()

    def draw_frame_strips(self):
        # 플레이 칸 밖으로 삐져나온 맵·배경을 일기장 틀의 좌우 띠로 다시 덮음
        w, h = config.FRAME_STRIP_W, config.FRAME_STRIP_TOP - config.FRAME_STRIP_BOTTOM
        y = (config.FRAME_STRIP_BOTTOM + config.FRAME_STRIP_TOP) / 2
        for left in (0, config.SCREEN_W - w):
            self.frame.clip_draw(left, config.FRAME_STRIP_BOTTOM, w, h, left + w / 2, y)
        # 하늘이 덮은 플레이 칸 위 테두리 선 (그림 칸 맨 위 ~ 선 아래 끝)
        h = config.PLAY_TOP - config.FRAME_TOP_LINE
        self.frame.clip_draw(0, config.FRAME_TOP_LINE, config.SCREEN_W, h, config.SCREEN_W / 2, config.FRAME_TOP_LINE + h / 2)

    def draw_now(self):
        time_word, place_word = NOW_WORDS[self.zone]
        font_data.draw_now(self.font, time_word, place_word, config.UI_NOW_X, config.UI_HEADER_Y)

    def draw_result(self, text, count):
        # 결과 장: 헤더(지금 칸은 진 구간 그대로, 도망친 지 = 진 순간의 점수) + 원고지에 사유 문장 count 글자
        self.draw_now()
        self.draw_time(bump=False)
        font_data.draw_tip(self.font, text, config.UI_TIP_X, config.UI_TIP_Y, count=count)

    def draw_time(self, bump=True):
        # 도망친 지 N일 N시간 N분
        # 점수가 오른 순간 숫자들이 통 튀어 오름
        m = day.minutes()
        y = config.UI_HEADER_Y
        if bump and self.pop_time < config.SCORE_BUMP_TIME:
            y += config.SCORE_BUMP_H * math.sin(math.pi * self.pop_time / config.SCORE_BUMP_TIME)
        days, hours, mins = day.dhm(m)
        for n, x in ((days, config.UI_DAY_X), (hours, config.UI_HOUR_X), (mins, config.UI_MIN_X)):
            font_data.draw_number(self.font, n, x, y)

    def draw_score_pop(self):
        # 점수가 오름: 박스 머리 위에서 "+10분"(밤 "+1시간")이 떠오르며 뒤 절반에 흐려짐 (박스를 따라감)
        p = self.pop_time / config.SCORE_POP_TIME
        if p >= 1 or self.box is None:
            return
        image = self.plus_night if day.at_night else self.plus
        rise = config.SCORE_POP_RISE * (1 - (1 - p) ** 2)
        image.opacify(min(1, 2 * (1 - p)))
        draw_above_head(image, self.box, rise)
        image.opacify(1)

    def draw_tip(self):
        tip_key = TIP_LISTS[self.zone][self.tip_index]
        count = int(self.tip_time / config.TIP_CHAR_TIME)      # 지금까지 써진 글자 수
        font_data.draw_tip(self.font, font_data.TIPS[tip_key], config.UI_TIP_X, config.UI_TIP_Y, count=count)

    def draw_night_text(self):
        # 밤 끝 문구 '아침이 밝았다!' (그림 칸 가운데, 글자만)
        if day.phase != 'night_end':
            return
        if self.text_font is None:
            self.text_font = load_font(config.FONT_PATH, config.NIGHT_TEXT_SIZE)
        font_data.draw_text_center(self.text_font, NIGHT_END_TEXT, config.SCREEN_W / 2, config.NIGHT_TEXT_Y,
                                   config.NIGHT_TEXT_COLOR, config.NIGHT_TEXT_SHADOW, config.NIGHT_TEXT_SHADOW_DY)

    def draw_lives(self):
        # 밤에는 숨김 (생명 수는 이어짐), 가득 참 깜빡임 중에는 FULL_BLINK마다 5칸을 함께 숨김
        if day.at_night:
            return
        if self.full_time > 0 and int(self.full_time / config.FULL_BLINK) % 2 == 1:
            return
        for i in range(config.TAPE_MAX):
            alpha = 1 if i < self.lives else config.UI_LIFE_EMPTY_ALPHA
            self.icon.opacify(alpha)
            self.icon.draw(config.UI_LIFE_X + config.UI_LIFE_GAP * i, config.UI_LIFE_Y)
        self.icon.opacify(1)


def draw_above_head(image, box, rise=0.0):
    # 박스 머리 위 HEAD_POP_GAP에 아랫변을 맞춰 그림 (점수·+4시간·가득 참 글자 공통)
    bottom = box.y + config.BOX_BODY_H + config.HEAD_POP_GAP + rise
    image.draw(camera.to_screen(box.x), bottom + image.h / 2)


class TapeLoseFx:
    # 생명 칸에서 떨어져 나가는 테이프: 위로 튀었다가 돌며 떨어지고 흐려짐 (화면 좌표)
    def __init__(self, icon, x):
        self.icon = icon
        self.x, self.y = x, config.UI_LIFE_Y
        self.vx, self.vy = config.TAPE_LOSE_VX, config.TAPE_LOSE_VY
        self.time = 0.0

    def update(self):
        dt = game_framework.frame_time
        self.time += dt
        self.x += self.vx * dt
        self.y += self.vy * dt - 0.5 * config.GRAVITY * dt * dt
        self.vy -= config.GRAVITY * dt
        if self.time >= config.TAPE_LOSE_TIME:
            game_world.remove_object(self)

    def draw(self):
        alpha = max(1 - self.time / config.TAPE_LOSE_TIME, 0)
        self.icon.opacify(alpha)
        self.icon.composite_draw(-self.time * config.TAPE_LOSE_SPIN, '', self.x, self.y)
        self.icon.opacify(1)

    def get_bb(self):
        pass

    def handle_collision(self, group, other):
        pass
