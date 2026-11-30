# 경비원: 도로를 따라 박스를 쫓아옴 (resource/parts/guard.png 시트: run 4장, tired 4장, 오른쪽을 봄)
import json

from pico2d import load_image

import camera
import config
import day
import game_framework

# 시트 정보 (칸 크기·기준점·동작별 줄), 게임 크기 그대로 그림 (tools/pixelart/make_guard_px.py)
with open('resource/parts/guard.json', encoding='utf-8') as f:
    INFO = json.load(f)
SHEET = INFO['guard']
CELL_W, CELL_H = SHEET['cell']
ANCHOR_X, ANCHOR_Y = SHEET['anchor']
RUN_FRAMES = SHEET['anims']['run']['frames']
HAT_W, HAT_H = INFO['guard_hat']['size']


class Guard:
    image = None

    def __init__(self):
        if Guard.image is None:
            Guard.image = load_image('resource/parts/guard.png')
        self.enabled = True     # 디버그로 끌 수 있음
        self.reset()

    def reset(self):
        self.x = config.BOX_START_X - config.GUARD_START_GAP   # 발 가운데, 화면 왼쪽 밖에서 시작
        self.wait_time = config.GUARD_START_DELAY
        self.frame = 0.0
        self.tired_time = None  # 낮 끝에 멈춰 지친 뒤 지난 시간 (그 전엔 None)

    @property
    def speed(self):
        # 날짜에 따라 빨라짐 (day.day_count = 이긴 날 수, 1일째 0)
        return config.GUARD_SPEEDS[min(day.day_count, len(config.GUARD_SPEEDS) - 1)]

    def update(self):
        # 추격 중(낮 끝 연출에서 지치기 전까지 포함)에만 움직임, 기다리는 시간이 끝난 프레임은 남은 만큼만 감
        # 멈춰 있으면 (끄기·잡힘·출발 전) 1장
        dt = game_framework.frame_time
        if self.tired_time is not None:
            self.tired_time += dt
            return
        if not self.enabled or day.phase not in ('intro', 'chase', 'day_end'):
            self.frame = 0.0
            return
        self.wait_time -= dt
        if self.wait_time < 0:
            run_dt = min(-self.wait_time, dt)
            self.x += self.speed * run_dt
            self.frame = (self.frame + run_dt / config.GUARD_RUN_FRAME_TIME) % RUN_FRAMES

    def draw(self):
        if day.at_boss or not camera.visible(self.x):
            return
        # 낮 끝에 멈춘 뒤: 지친 모습 (GUARD_TIRED_SEQ 순서로 한 번, 마지막 장 유지)
        if self.tired_time is not None:
            seq = config.GUARD_TIRED_SEQ
            anim, frame = 'tired', seq[min(int(self.tired_time / config.GUARD_TIRED_FRAME_TIME), len(seq) - 1)]
        else:
            anim, frame = 'run', int(self.frame)
        left = frame * CELL_W
        bottom = Guard.image.h - (SHEET['anims'][anim]['row'] + 1) * CELL_H
        # 기준점(발 가운데) = (x, 도로), 박스·보스처럼 그림만 조금 내려 그림
        cx = camera.to_screen(self.x) + CELL_W / 2 - ANCHOR_X
        cy = config.ROAD_Y + config.GUARD_DRAW_DY + CELL_H / 2 - ANCHOR_Y
        self.image.clip_draw(left, bottom, CELL_W, CELL_H, cx, cy)

    def start_tired(self):
        self.tired_time = 0.0

    def tired_done(self):
        # 지친 모습을 다 보여 주고 잠깐 머문 뒤
        total = len(config.GUARD_TIRED_SEQ) * config.GUARD_TIRED_FRAME_TIME + config.GUARD_TIRED_HOLD
        return self.tired_time is not None and self.tired_time >= total

    def get_bb(self):
        pass

    def handle_collision(self, group, other):
        pass
