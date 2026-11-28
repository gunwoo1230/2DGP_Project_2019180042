# 테이프: 맵 테이프(지붕·창틀·빨랫줄 위)와 줍기 연출
import math

from pico2d import load_image

import camera
import config
import game_framework
import game_world
from fx_sheet import FxPlayer

# resource/tape.png (78 x 66, 2px 도트), 화면 크기 그대로 그림
TAPE_W, TAPE_H = 78, 66


class TapeItem:
    image = None

    def __init__(self, x, y):
        # (x, y) = 놓인 발판 윗면
        if TapeItem.image is None:
            TapeItem.image = load_image('resource/tape.png')
        self.x = x
        self.y = y + TAPE_H / 2   # 그림의 가운데
        self.bob_time = 0.0

    def update(self):
        self.bob_time += game_framework.frame_time

    def bob_offset(self):
        # 둥실은 그림만 움직임 (충돌 박스는 그대로)
        return config.TAPE_BOB_H * math.sin(2 * math.pi * self.bob_time / config.TAPE_BOB_TIME)

    def draw(self):
        if camera.visible(self.x):
            TapeItem.image.draw(camera.to_screen(self.x), self.y + self.bob_offset())

    def get_bb(self):
        half_w = TAPE_W * config.TAPE_BB_RATE / 2
        half_h = TAPE_H * config.TAPE_BB_RATE / 2
        return self.x - half_w, self.y - half_h, self.x + half_w, self.y + half_h

    def handle_collision(self, group, other):
        pass


class TapePickupFx:
    image = None

    def __init__(self, start_x, start_y, box, hud):
        if TapePickupFx.image is None:
            TapePickupFx.image = load_image('resource/tape.png')
        # 도착하는 생명 칸이 화면 좌표라서 연출 전체를 화면 좌표로 계산
        self.start_x, self.start_y = camera.to_screen(start_x), start_y
        self.x, self.y = self.start_x, self.start_y
        # 머리 위 도착 위치
        self.head_x = camera.to_screen(box.x)
        self.head_y = box.y + config.BOX_BODY_H + config.FX_RISE_H
        # 날아갈 생명 칸은 생성할 때 정해 둠
        self.hud = hud
        slot = hud.reserve_slot()
        self.slot_x = config.UI_LIFE_X + config.UI_LIFE_GAP * slot
        self.slot_y = config.UI_LIFE_Y
        self.scale = 1.0
        self.time = 0.0
        self.sparkled = False   # 머리 위 반짝임 효과를 띄웠는지

    def update(self):
        self.time += game_framework.frame_time
        fly_time = self.time - config.FX_RISE_TIME - config.FX_SPARKLE_TIME
        if fly_time < 0:
            # 머리 위로 떠오름 (다 떠오르면 그 자리에서 반짝임)
            p = min(self.time / config.FX_RISE_TIME, 1)
            self.x = self.start_x + (self.head_x - self.start_x) * p
            self.y = self.start_y + (self.head_y - self.start_y) * p
            if p >= 1 and not self.sparkled and config.EFFECTS:
                # 다 떠오르면 테이프 둘레에 반짝임 (pixelfx, 화면 좌표)
                self.sparkled = True
                game_world.add_object(FxPlayer('tape-sparkle', self.x, self.y - config.TAPE_SPARKLE_DY, config.FX_SCALE,
                                               world=False), game_world.LAYER_FX)
            return

        # 작아지며 생명 칸으로 날아감
        p = min(fly_time / config.FX_FLY_TIME, 1)
        self.x = self.head_x + (self.slot_x - self.head_x) * p
        self.y = self.head_y + (self.slot_y - self.head_y) * p
        self.scale = 1 + (config.FX_END_SCALE - 1) * p
        if p >= 1:
            self.hud.add_life()
            game_world.remove_object(self)

    def draw(self):
        TapePickupFx.image.draw(self.x, self.y, TAPE_W * self.scale, TAPE_H * self.scale)

    def get_bb(self):
        pass

    def handle_collision(self, group, other):
        pass
