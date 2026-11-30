# pixelfx 스프라이트 시트 재생 (resource/fx/<이름>.png + .json, tools/pixelfx/fx.py bake 로 만듦)
# JSON은 Aseprite 형식 + meta.pixelfx (fps, loop, frameSize, pivot)
#   game_world.add_object(FxPlayer('heavy-landing', x, y), game_world.LAYER_FX)
import json
import os

from pico2d import load_image

import camera
import game_framework
import game_world

_sheets = {}    # 이름: FxSheet (이미지는 한 번만 읽음)


class FxSheet:
    def __init__(self, name):
        with open(f'resource/fx/{name}.json', encoding='utf-8') as f:
            data = json.load(f)
        self.image = load_image(f'resource/fx/{data["meta"]["image"]}')
        px = data['meta']['pixelfx']
        self.fps = px['fps']
        self.loop = px['loop']
        self.w, self.h = px['frameSize']     # 그리는 크기 기준 (칸 크기 = 이 크기 × res)
        self.res = px.get('res', 1)         # 크레용 시트는 2배 해상도 (tools/crayon/build.py)
        self.pivot = px['pivot']    # 칸 왼쪽 위에서 잰 이펙트 원점 (보통 발밑)
        sheet_h = data['meta']['size']['h']
        # pico2d clip_draw는 왼쪽 아래 기준이라 bottom으로 바꿔 둠
        self.frames = [(f['frame']['x'], sheet_h - f['frame']['y'] - f['frame']['h']) for f in data['frames']]


def get_sheet(name):
    if name not in _sheets:
        _sheets[name] = FxSheet(name)
    return _sheets[name]


def preload():
    # 이펙트 시트를 모두 미리 불러옴 (첫 점프·첫 착지 때 PNG를 읽느라 끊기지 않게)
    for name in os.listdir('resource/fx'):
        if name.endswith('.json'):
            get_sheet(name[:-5])


class FxPlayer:
    def __init__(self, name, x, y, scale=1.0, flip=False, world=True):
        # (x, y) = 이펙트 원점(pivot)이 놓일 곳, world=True면 x는 월드 좌표 (카메라 따라 그림)
        self.name = name
        self.sheet = get_sheet(name)
        self.x, self.y = x, y
        self.scale = scale
        self.flip = flip
        self.world = world
        self.time = 0.0

    def frame_index(self):
        i = int(self.time * self.sheet.fps)
        return i % len(self.sheet.frames) if self.sheet.loop else i

    def update(self):
        self.time += game_framework.frame_time
        if not self.sheet.loop and self.frame_index() >= len(self.sheet.frames):
            game_world.remove_object(self)    # 한 번 재생하는 이펙트는 끝나면 사라짐

    def draw(self):
        s = self.sheet
        i = min(self.frame_index(), len(s.frames) - 1)
        left, bottom = s.frames[i]
        x = camera.to_screen(self.x) if self.world else self.x
        if self.world and not camera.visible(self.x):
            return
        # 그림 가운데를 pivot이 (x, y)에 오도록 옮김
        dx = (s.w / 2 - s.pivot[0]) * self.scale * (-1 if self.flip else 1)
        dy = (s.pivot[1] - s.h / 2) * self.scale
        w, h = s.w * self.scale, s.h * self.scale
        cw, ch = s.w * s.res, s.h * s.res
        if self.flip:
            s.image.clip_composite_draw(left, bottom, cw, ch, 0, 'h', x + dx, self.y + dy, w, h)
        else:
            s.image.clip_draw(left, bottom, cw, ch, x + dx, self.y + dy, w, h)

    def get_bb(self):
        pass

    def handle_collision(self, group, other):
        pass
