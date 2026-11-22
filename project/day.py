# 낮 진행 상태: 구간, 최고 도달 타일(점수), 해 위치
import math

import config
import game_framework

phase = 'chase'     # 'chase' 추격, 'caught' 잡힘, 'day_end' 경비원 지침, 'boss' 보스 구간, 'boss_win' 보스 쓰러짐
at_boss = False     # 보스 무대에 있는지 (보스 구간에서 잡히거나 이겨도 공원 배경 유지)
best_tile = 0       # 지금까지 들어간 가장 먼 타일 번호
best_x = 0.0        # 지금까지 간 가장 먼 박스 x (데모 맵의 해 진행)
sun_p = 0.0         # 그리는 해의 진행률 (0 ~ 1)
timer = 0.0         # 잡힘·낮 끝·보스 승리가 이어진 시간
total_minutes = 0   # 지난 날들 점수 합 (보스를 이기면 쌓임)
day_count = 0       # 보스를 이긴 날 수 (헤더 N일)


def reset(keep=False):
    # keep: 보스를 이기고 다음 날로 갈 때 (지난 날 점수·날짜 유지)
    global phase, best_tile, best_x, sun_p, timer, total_minutes, day_count, at_boss
    at_boss = False
    if not keep:
        total_minutes = 0
        day_count = 0
    phase = 'chase'
    best_tile = 0
    best_x = 0.0
    sun_p = 0.0
    timer = 0.0


def update(box_x, level):
    # 해는 목표 진행률을 향해 초당 SUN_SPEED씩 따라감
    global sun_p
    record(box_x, level)
    diff = progress(level) - sun_p
    move = config.SUN_SPEED * game_framework.frame_time
    sun_p += diff if abs(diff) <= move else math.copysign(move, diff)


def snap(box_x, level):
    # 디버그로 크게 건너뛰었을 때: 점수를 바로 반영하고 해도 바로 맞춤
    global sun_p
    record(box_x, level)
    sun_p = progress(level)


def record(box_x, level):
    # 추격 중에만 점수가 오름, 뒤로 가거나 떨어져도 줄지 않음
    # 마지막 칸에 들어가면 (데모 맵은 마지막 칸 오른쪽 끝에 오면) 낮 끝 (해가 오른쪽에 닿음)
    global best_tile, best_x, phase, timer
    if phase == 'chase':
        best_tile = max(best_tile, level.tile_index(box_x))
        best_x = max(best_x, box_x)
        if progress(level) >= 1:
            phase = 'day_end'
            timer = 0.0


def progress(level):
    # 진행률 (0 ~ 1)
    # 보통: 최고 도달 타일 / 마지막 칸 번호
    # 데모 맵: 시작 위치 -> 마지막 칸 오른쪽 끝(박스가 갈 수 있는 끝)까지 간 비율
    if level.layout is not None:
        start = config.BOX_START_X
        end = level.right - config.BOX_BB_W / 2 - config.DEMO_END_MARGIN
        return min(max((best_x - start) / (end - start), 0), 1)
    return min(best_tile / (len(level.tiles) - 1), 1)


def next_day():
    # 보스를 이김: 오늘 점수 + 4시간을 쌓고 날짜 +1 (best_tile은 다음 날 reset에서 0)
    global total_minutes, day_count
    total_minutes += best_tile * config.MINUTES_PER_TILE + config.WIN_BONUS_MINUTES
    day_count += 1


def minutes():
    # 점수 = 지난 날들 합 + 오늘 최고 도달 타일 × 10분
    return total_minutes + best_tile * config.MINUTES_PER_TILE
