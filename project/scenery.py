# 그림 칸 배경 여러 겹: 하늘(고정) → (해) → 구름 → 먼 산 → 먼 동네 → 가까운 동네, 멀수록 카메라를 천천히 따라감
# 보스 구간(공원, 카메라 고정): 하늘 → 구름 → 먼 산 → 공원 먼 숲 → 공원 가까운 겹
# 그림은 resource/parts/bg_*.png, 크기·속도는 bg.json, 모두 게임 크기 그대로 그림
# 시간대: 해 진행률로 새벽 -> 아침 -> 낮 -> 오후 -> 저녁 (공원 = 저녁), 하늘은 이웃한 두 장을 겹쳐 그리고
#         구름·산·동네는 색을 곱함 (config.SKY_TIMES, BG_TINTS, CLOUD_TINTS)
import json

from pico2d import load_image
from sdl2 import SDL_SetTextureColorMod

import camera
import config
import day
import game_framework

with open('resource/parts/bg.json', encoding='utf-8') as f:
    INFO = json.load(f)

# 좌우가 이어지는 띠 (먼 것부터), 보스 무대는 산 + 공원 두 겹 (공원 겹은 카메라가 고정이라 속도 0)
STRIPS = ('bg_mountain', 'bg_city', 'bg_town')
BOSS_STRIPS = ('bg_park_far', 'bg_park_near')
# 구름 (이름, 윗변 y)
CLOUDS = (('bg_cloud_1', 790), ('bg_cloud_2', 780), ('bg_cloud_3', 770))


def load(name):
    # 띠 폭이 1599일 수 있음, 반복은 그림 실제 폭으로
    return load_image('resource/parts/' + name + '.png')


def time_of_day():
    # 지금 시간대: (앞 시간대 번호, 다음 시간대로 넘어간 비율 0 ~ 1), 공원은 마지막(저녁)에 고정
    last = len(config.SKY_TIMES) - 1
    if day.at_night:
        return 0, 0.0       # 밤: 가장 어두운 새벽 하늘·색에 고정 (밤 하늘 그림은 다음 작업)
    f = last if day.at_boss else day.sun_p * last
    i = min(int(f), last - 1)
    # 시간대 색은 구간 대부분 그대로, 구간 가운데 SKY_BLEND 폭에서만 다음 시간대로 넘어감
    # (파란 하늘과 주황 노을처럼 반대 색이 오래 섞이면 탁한 회보라가 되므로)
    w = config.SKY_BLEND
    k = min(max((f - i - (1 - w) / 2) / w, 0.0), 1.0)
    return i, k * k * (3 - 2 * k)


def tint(colors):
    # 시간대 색 (이웃한 두 시간대 색을 비율로 섞음)
    i, t = time_of_day()
    a, b = colors[i], colors[i + 1]
    return tuple(round(a[k] + (b[k] - a[k]) * t) for k in range(3))


def set_tint(image, color):
    SDL_SetTextureColorMod(image.texture, *color)


class Sky:
    # 그림 칸 전체를 덮는 하늘 (고정), 일기장 틀 바로 위에 그림
    # 앞 시간대 하늘을 그리고 그 위에 다음 시간대 하늘을 넘어간 비율만큼 겹침
    def __init__(self):
        self.images = [load('bg_sky_' + name) for name in config.SKY_TIMES]

    def update(self):
        pass

    def draw(self):
        i, t = time_of_day()
        x, y = (config.PLAY_LEFT + config.PLAY_RIGHT) / 2, (config.PLAY_BOTTOM + config.PLAY_TOP) / 2
        self.images[i].draw(x, y)
        if t > 0:
            nxt = self.images[i + 1]
            nxt.opacify(t)
            nxt.draw(x, y)
            nxt.opacify(1)

    def get_bb(self):
        pass

    def handle_collision(self, group, other):
        pass


class Cloud:
    def __init__(self, name, top, x):
        self.image = load(name)
        self.top = top
        self.x = x      # 왼쪽 끝 화면 x

    def move(self, dx):
        # 그림 칸 왼쪽 밖으로 다 나가면 오른쪽 밖으로 (반대도), 한 바퀴 = 그림 칸 폭 + 구름 폭
        start = config.PLAY_LEFT - self.image.w
        span = config.PLAY_RIGHT - start
        self.x = start + (self.x + dx - start) % span

    def draw(self):
        self.image.draw(round(self.x) + self.image.w / 2, self.top - self.image.h / 2)


class Scenery:
    # 구름과 먼 산·동네 띠 (해 다음, 건물·도로 전에 그림)
    def __init__(self):
        self.strips = [(load(name), INFO[name]['speed']) for name in STRIPS]
        self.boss_strips = self.strips[:1] + [(load(name), 0) for name in BOSS_STRIPS]
        # 구름 처음 x는 그림 칸 안에 고르게
        play_w = config.PLAY_RIGHT - config.PLAY_LEFT
        self.clouds = [Cloud(name, top, config.PLAY_LEFT + play_w * (i + 0.3) / len(CLOUDS))
                       for i, (name, top) in enumerate(CLOUDS)]
        self.cloud_speed = INFO['bg_cloud_1']['speed']
        self.camera_x = camera.x

    def update(self):
        # 구름: 카메라가 움직인 만큼 × 속도 + 스스로 왼쪽으로 흐름
        dx = -(camera.x - self.camera_x) * self.cloud_speed - config.CLOUD_DRIFT * game_framework.frame_time
        self.camera_x = camera.x
        for cloud in self.clouds:
            cloud.move(dx)

    def draw(self):
        cloud_color = tint(config.CLOUD_TINTS)
        for cloud in self.clouds:
            set_tint(cloud.image, cloud_color)
            cloud.draw()
        bg_color = tint(config.BG_TINTS)
        for image, speed in (self.boss_strips if day.at_boss else self.strips):
            set_tint(image, bg_color)
            self.draw_strip(image, speed)

    @staticmethod
    def draw_strip(image, speed):
        # 그림 칸 왼쪽 - offset부터 그림 폭 간격으로 그림 칸 오른쪽을 넘을 때까지 (아랫변 = 도로)
        # 그림 칸 밖으로 나온 부분은 Hud의 테두리 덮개가 덮음
        offset = round(camera.x * speed) % image.w
        x = config.PLAY_LEFT - offset
        while x < config.PLAY_RIGHT:
            image.draw(x + image.w / 2, config.ROAD_Y + image.h / 2)
            x += image.w

    def get_bb(self):
        pass

    def handle_collision(self, group, other):
        pass
