# 밤 방해물: 취객(도로), 고양이(창틀), 택배 드론(지붕) — 걸리면 바로 게임 오버
# 그림: resource/parts/night_drunk·night_cat·night_drone (.png + .json, tools/pixelart/make_night_px.py)
# 그림 파일이 없으면 단색 사각형 하나로 대신 그림 (크기·색은 config.py)
import json
import random

from pico2d import draw_line, draw_rectangle

import camera
import config
import day
import game_framework
import game_world
import hazard
import parts
import sound
from box import floor_of
from tiles import Platform

FLOORS = {'drunk': 0, 'cat': 1, 'drone': 2}     # 방해물이 맡은 층 (box.floor_of 번호)
FLOOR_NAMES = ('도로', '창틀', '지붕')


def check_layout(level):
    # 배치 규칙: 한 건물에 2개 이하, 같은 층에 2개 없음, 방해물이 없는 층이 하나 이상
    name = level.layout['name']
    for i, spots in level.layout['hazards'].items():
        kinds = [kind for kind, _ in spots]
        assert 0 < i < len(level.tiles), f'밤 맵 {name} 타일 {i}: 맵 밖'
        assert all(kind in FLOORS for kind in kinds), f'밤 맵 {name} 타일 {i}: 모르는 방해물 {kinds}'
        floors = [FLOORS[kind] for kind in kinds]
        assert len(kinds) <= 2, f'밤 맵 {name} 타일 {i}: 방해물 {len(kinds)}개 (2개까지)'
        assert len(set(floors)) == len(floors), f'밤 맵 {name} 타일 {i}: 같은 층에 방해물 2개 {kinds}'
        assert len(floors) < len(FLOOR_NAMES), f'밤 맵 {name} 타일 {i}: 지나갈 층이 없음'


def spawn(level, box):
    # 밤 맵 배치대로 방해물을 만들어 LAYER_ITEM에 넣음
    for i, spots in level.layout['hazards'].items():
        tile, left = level.tiles[i]
        for kind, value in spots:
            if kind == 'drunk':
                obj = Drunk(left, value, box)
            elif kind == 'cat':
                obj = Cat(left, tile, value, box)
            else:
                obj = Drone(left, tile, value['x'], box)
            game_world.add_object(obj, game_world.LAYER_ITEM)
            game_world.add_collision_pair('box:night', None, obj)


def moving():
    # 방해물이 움직이는지: 방해 요소가 켜져 있고(H) 밤 진행·밤 끝 중 (패배하면 그 자리에 멈춤)
    return hazard.enabled and day.phase in ('night', 'night_end')


def judging():
    # 걸리는지 판정: 방해 요소가 켜져 있고 밤 진행 중일 때만
    return hazard.enabled and day.phase == 'night'


def lose(obj):
    # 방해물에 걸림: 결과 화면으로 (play_mode.lose: 장 넘김 -> 그 방해물의 결과 그림)
    import play_mode    # play_mode가 이 모듈을 불러오므로 쓸 때 불러옴
    play_mode.lose(obj.cause)


class Sheet:
    # 한 줄 = 한 동작, 오른쪽을 봄, anchor = 칸 왼쪽 아래에서 잰 기준점 (취객·고양이 발 가운데, 드론 몸 가운데)
    infos = {}

    @classmethod
    def info(cls, name):
        # 그림이 없으면 None (단색 사각형으로 대신)
        if name not in cls.infos:
            cls.infos[name] = None
            if parts.exists(name):
                with open(parts.PARTS_DIR + name + '.json', encoding='utf-8') as f:
                    cls.infos[name] = json.load(f)
        return cls.infos[name]

    @classmethod
    def frame_at(cls, name, anim, time):
        # 반복 동작: 흐른 시간 -> 장 번호
        a = cls.info(name)['anims'][anim]
        return int(time * a['fps']) % a['frames']

    @classmethod
    def draw(cls, name, anim, frame, x, y, flip):
        # (x, y) = 기준점 (월드 x, 화면 y), flip이면 왼쪽을 봄
        info = cls.info(name)
        w, h = info['cell']
        ax, ay = info['anchor']
        sx = camera.to_screen(x)
        if sx + w < -config.DRAW_MARGIN or sx - w > config.SCREEN_W + config.DRAW_MARGIN:
            return
        image = parts.image(name)
        a = info['anims'][anim]
        left = int(frame) % a['frames'] * w
        bottom = image.h - (a['row'] + 1) * h
        cx, cy = sx + (w / 2 - ax) * (-1 if flip else 1), y + h / 2 - ay
        image.clip_composite_draw(left, bottom, w, h, 0, 'h' if flip else '', cx, cy, w, h)


def draw_world_rect(left, bottom, right, top, color):
    # 월드 좌표 사각형을 화면에, 화면 밖이면 건너뜀
    if camera.to_screen(right) < -config.DRAW_MARGIN or camera.to_screen(left) > config.SCREEN_W + config.DRAW_MARGIN:
        return
    parts.fill_rect(camera.to_screen(left), bottom, camera.to_screen(right), top, color)


class Drunk:
    # 취객 (1층 도로): 정해진 구간을 배회, 몸이 닿으면 밟힘
    cause = 'drunk'     # 결과 화면 (result_drunk.png, 사유 문장)

    def __init__(self, left, data, box):
        self.x = left + data['x_start']     # 발 가운데 월드 x
        self.x_min, self.x_max = left + data['x_min'], left + data['x_max']
        self.dir = data['dir']
        self.pause = 0.0        # 끝에 닿은 뒤 남은 멈춤 시간
        self.time = 0.0         # 지금 동작(walk / sway) 그림 시간
        self.box = box
        self.hiccup = random.uniform(*config.DRUNK_HICCUP_EVERY)     # 다음 딸꾹까지 남은 시간

    def update(self):
        # 구간 끝에 닿으면 DRUNK_TURN_PAUSE 멈췄다가 돌아섬
        if not moving():
            return
        dt = game_framework.frame_time
        self.update_sound(dt)
        self.time += dt
        if self.pause > 0:
            self.pause -= dt
            if self.pause <= 0:
                self.time = 0.0     # sway -> walk 첫 장부터
            return
        self.x += self.dir * config.DRUNK_SPEED * dt
        if (self.dir > 0 and self.x >= self.x_max) or (self.dir < 0 and self.x <= self.x_min):
            self.x = min(max(self.x, self.x_min), self.x_max)
            self.dir = -self.dir
            self.pause = config.DRUNK_TURN_PAUSE
            self.time = 0.0         # walk -> sway 첫 장부터

    def update_sound(self, dt):
        # 흥얼거림 루프 + 가끔 딸꾹 (박스와의 거리, 박스가 도로가 아니면 줄임)
        v = sound.distance_volume(self.x - self.box.x, floor_of(self.box.y) == FLOORS['drunk'])
        sound.loop(self, 'drunk_hum', v)
        self.hiccup -= dt
        if self.hiccup <= 0:
            self.hiccup = random.uniform(*config.DRUNK_HICCUP_EVERY)
            if v > config.DRUNK_HICCUP_MIN:
                sound.sfx('drunk_hiccup', v)

    def draw(self):
        if Sheet.info('night_drunk') is None:
            draw_world_rect(*self.get_bb(), config.DRUNK_COLOR)
            return
        # 걷는 동안 walk, 끝에서 멈춘 동안 sway. 보는 쪽 = 이동 방향 (멈춘 동안은 걸어온 방향: dir은 이미 돌아섬)
        anim = 'sway' if self.pause > 0 else 'walk'
        face = -self.dir if self.pause > 0 else self.dir
        Sheet.draw('night_drunk', anim, Sheet.frame_at('night_drunk', anim, self.time), self.x, config.ROAD_Y, face < 0)

    def get_bb(self):
        half = config.DRUNK_BB_W / 2
        return self.x - half, config.ROAD_Y, self.x + half, config.ROAD_Y + config.DRUNK_BB_H

    def handle_collision(self, group, other):
        # 몸끼리 겹치면 (층 검사 없음: 위에서 떨어지거나 300 받침 위에 있어도)
        if judging():
            lose(self)


class Cat:
    # 고양이 (2층 창틀): 자다가 2층 높이에서 옆 창틀 안(깨기 범위)으로 오면 깨고, 멀어지면 다시 잠
    # 패배 = 몸 판정(CAT_BB_W × CAT_BB_H)에 닿을 때만 (자는 중·깨는 중·깬 뒤 상관없이)
    cause = 'cat'

    def __init__(self, left, tile, data, box):
        windows = tile['windows']
        wx, wy = windows[min(data['window'], len(windows) - 1)]
        self.x = left + wx + config.WINDOW_W / 2    # 창틀 가운데 월드 x
        self.y = wy                                 # 앉은 창틀 윗면
        self.home_face = data.get('dir', -1)        # 자는 동안 보는 쪽 (맵 데이터, 없으면 왼쪽)
        self.face = self.home_face
        self.wake = 0.0         # 깨기 그림 시간 (0 = 잠, CAT_WAKE_TIME = 다 깸), 범위 밖이면 거꾸로 줄어듦
        self.sleep_time = 0.0   # 숨쉬기 그림 시간
        self.box = box

    def in_range(self):
        # 깨기 범위: 박스 충돌 박스 가까운 쪽 끝이 가운데에서 CAT_RANGE(옆 창틀 먼 쪽 끝까지) 안 + 발이 2층 높이
        # (창틀·빨랫줄·390·480 받침, 창틀에서 점프 중 포함)
        left, _, right, _ = self.box.get_bb()
        if right < self.x - config.CAT_RANGE or left > self.x + config.CAT_RANGE:
            return False
        return floor_of(self.box.y) == 1

    def update(self):
        # 범위 안이면 깨기 정방향 (마지막 장에서 멈춤), 밖이면 역방향 -> 첫 장이 되면 숨쉬기
        # 재생 중 방향이 바뀌면 지금 장에서 방향만 바꿔 이어감
        if not moving():
            return      # 패배 중(·H)에는 그때 장에서 멈춤
        dt = game_framework.frame_time
        if self.in_range():
            self.face = 1 if self.box.x >= self.x else -1   # 박스 쪽을 봄
            if self.wake == 0:
                sound.sfx('cat_wake')      # 깨는 그림 정방향 시작
            self.wake = min(self.wake + dt, config.CAT_WAKE_TIME)
        elif self.wake > 0:
            self.wake = max(self.wake - dt, 0.0)
            if self.wake == 0:
                sound.sfx('cat_sleep')     # 역재생이 끝나 다시 잠
                self.face = self.home_face
                self.sleep_time = 0.0
        else:
            self.sleep_time += dt

    def draw(self):
        if Sheet.info('night_cat') is None:
            half = config.CAT_W / 2
            draw_world_rect(self.x - half, self.y, self.x + half, self.y + config.CAT_H, config.CAT_COLOR)
            return
        if self.wake > 0:
            n = Sheet.info('night_cat')['anims']['wake']['frames']
            anim, frame = 'wake', min(int(self.wake / config.CAT_WAKE_TIME * n), n - 1)
        else:
            anim, frame = 'sleep', Sheet.frame_at('night_cat', 'sleep', self.sleep_time)
        Sheet.draw('night_cat', anim, frame, self.x, self.y, self.face < 0)

    def draw_debug(self):
        # F1: 깨기 범위 띠 (2층 높이 안의 가로 범위), 몸 판정은 다른 충돌 박스처럼 빨강으로 따로 그려짐
        draw_rectangle(camera.to_screen(self.x - config.CAT_RANGE), config.LEDGE_FLOOR_Y,
                       camera.to_screen(self.x + config.CAT_RANGE), config.ROOF_Y - 1, *config.CAT_RANGE_DEBUG_COLOR)

    def get_bb(self):
        # 몸 판정: 창틀 윗면부터 CAT_BB_H (보이는 고양이보다 높게: 창틀에서 점프해도 머리 위로 못 넘음)
        half = config.CAT_BB_W / 2
        return self.x - half, self.y, self.x + half, self.y + config.CAT_BB_H

    def handle_collision(self, group, other):
        # 몸끼리 겹치면 바로 (층 검사 없음)
        if judging():
            lose(self)


class Drone:
    # 택배 드론 (3층 지붕): 정해진 자리에 떠서 아래로 고정 불빛, 지붕 층에서 불빛에 들어오면 집어 감
    cause = 'drone'

    def __init__(self, left, tile, x, box):
        roof = Platform(*tile['roof'])      # 타일 안 좌표
        half = config.DRONE_LIGHT_W / 2
        self.x = left + x                   # 가운데 월드 x
        self.y = roof.surface_y(x) + config.DRONE_HEIGHT    # 드론 아랫변
        # 불빛 아랫변 = 불빛 가로 범위에서 가장 낮은 지붕 (가속 지붕은 경사, 지붕 밖은 가까운 끝 높이)
        self.light_bottom = min(roof.surface_y(x - half), roof.surface_y(x + half))
        self.time = 0.0         # hover 그림 시간
        self.box = box

    def update(self):
        if moving():
            self.time += game_framework.frame_time
            # 떠 있는 동안 반복 (박스와의 거리, 박스가 지붕 층이 아니면 줄임)
            sound.loop(self, 'drone_buzz',
                       sound.distance_volume(self.x - self.box.x, floor_of(self.box.y) == FLOORS['drone']))

    def draw(self):
        self.draw_light()
        info = Sheet.info('night_drone')
        if info is None:
            half = config.DRONE_W / 2
            draw_world_rect(self.x - half, self.y, self.x + half, self.y + config.DRONE_H, config.DRONE_COLOR)
            return
        # 렌즈(몸 아래 가운데 크림색) 아래 끝 = 불빛 윗변 가운데 (불빛·판정은 그대로)
        lx, ly = info['lens']
        Sheet.draw('night_drone', 'hover', Sheet.frame_at('night_drone', 'hover', self.time),
                   self.x - lx, self.y - ly, False)

    def draw_light(self):
        # 크레용 사다리꼴 불빛 (night_drone_light.png, tools/crayon/make_drone_light.py): 윗변 = 렌즈, 아랫변 = 지붕에 맞춰 세로로 늘림
        # 그림이 없으면 예전 반투명 사각형
        left, bottom, right, top = self.get_bb()
        if camera.to_screen(right) < -config.DRAW_MARGIN or camera.to_screen(left) > config.SCREEN_W + config.DRAW_MARGIN:
            return
        if not parts.exists('night_drone_light'):
            draw_world_rect(left, bottom, right, top, config.DRONE_LIGHT_COLOR)
            return
        image = parts.image('night_drone_light')
        image.draw(camera.to_screen(self.x), (bottom + top) / 2, image.w, top - bottom)

    def light_half(self, y):
        # 높이 y에서 불빛 폭의 절반 (윗변 DRONE_LIGHT_TOP_W -> 아랫변 DRONE_LIGHT_W)
        t = (self.y - y) / (self.y - self.light_bottom)
        return (config.DRONE_LIGHT_TOP_W + (config.DRONE_LIGHT_W - config.DRONE_LIGHT_TOP_W) * min(max(t, 0), 1)) / 2

    def in_light(self, bb):
        # 사각형 bb가 사다리꼴 불빛과 겹치는지: 아래로 갈수록 넓어지므로 bb 아랫변 높이(불빛 안으로 자름)의 폭과 비교
        left, bottom, right, top = bb
        if top < self.light_bottom or bottom > self.y:
            return False
        half = self.light_half(max(bottom, self.light_bottom))
        return right >= self.x - half and left <= self.x + half

    def draw_debug(self):
        # F1: 사다리꼴 판정 테두리 (충돌 박스 사각형은 넓은 1차 판정)
        lb, top = self.light_bottom, self.y
        bh, th = self.light_half(lb), self.light_half(top)
        pts = [(self.x - th, top), (self.x + th, top), (self.x + bh, lb), (self.x - bh, lb)]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            draw_line(camera.to_screen(x1), y1, camera.to_screen(x2), y2, 255, 200, 0)

    def get_bb(self):
        # 1차 판정 = 불빛을 감싼 사각형 (아랫변 폭), 실제는 사다리꼴 (in_light)
        half = config.DRONE_LIGHT_W / 2
        return self.x - half, self.light_bottom, self.x + half, self.y

    def handle_collision(self, group, other):
        # 사다리꼴 불빛과 겹치고 발이 지붕 층 (공중이어도: 점프로 넘을 수 없음)
        if judging() and floor_of(other.y) == 2 and self.in_light(other.get_bb()):
            lose(self)
