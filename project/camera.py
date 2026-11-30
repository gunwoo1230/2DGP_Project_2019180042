# 카메라: 박스가 화면 x 400 ~ 640 밖으로 나가면 양쪽으로 따라감, 월드 좌표 -> 화면 좌표
import math

import config

x = 0.0
min_x = 0.0     # 맵 왼쪽 끝이 플레이 칸 왼쪽에 오는 위치 (낮 맵은 분리수거장 자리만큼 음수)
max_x = 0.0     # 맵 오른쪽 끝이 플레이 칸 오른쪽에 오는 위치
shake_time, shake_px, shake_t = 0.0, 0.0, 0.0  # 흔들림 남은 시간, 폭, 지난 시간


def init(map_right, map_left=config.MAP_LEFT):
    global x, min_x, max_x, shake_time
    x = 0.0
    shake_time = 0.0
    min_x = map_left - config.PLAY_LEFT
    max_x = map_right - config.PLAY_RIGHT


def reset():
    global x
    x = 0.0


def follow(box_x):
    # 박스가 따라가기 구간 안에 있으면 그대로
    global x
    screen_x = box_x - x
    if screen_x > config.CAMERA_FOLLOW_X:
        x = box_x - config.CAMERA_FOLLOW_X
    elif screen_x < config.CAMERA_BACK_X:
        x = box_x - config.CAMERA_BACK_X
    x = min(max(x, min_x), max_x)


def shake(time, px):
    # 화면 흔들림 (월드 그림만 좌우로, 배경 겹은 그대로), 더 센 흔들림이 이김
    global shake_time, shake_px, shake_t
    if time >= shake_time or px >= shake_px:
        shake_time, shake_px, shake_t = time, px, 0.0


def update_shake(dt):
    global shake_time, shake_t
    shake_time = max(shake_time - dt, 0.0)
    shake_t += dt


def offset():
    return shake_px * math.sin(shake_t * 90) if shake_time > 0 else 0.0


def to_screen(world_x):
    return world_x - x + offset()


def visible(world_x):
    # 화면 밖 물체는 그리지 않음
    return -config.DRAW_MARGIN <= to_screen(world_x) <= config.SCREEN_W + config.DRAW_MARGIN
