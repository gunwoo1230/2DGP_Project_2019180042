# 낮 진행 상태: 구간, 최고 도달 타일(점수), 해 위치
import math

import config
import game_framework
import sound

phase = 'chase'     # 'chase' 추격, 'day_end' 경비원 지침, 'boss' 보스 구간, 'boss_win' 보스 쓰러짐, 'night' 밤, 'night_end' 밤 끝,
                    # 'result' 결과 화면 (진 순간부터, play_mode.lose)
at_boss = False     # 보스 무대에 있는지 (보스 구간에서 잡히거나 이겨도 공원 배경 유지)
at_night = False    # 밤 맵에 있는지 (밤 끝 중에도 밤 화면 유지)
best_tile = 0       # 지금까지 들어간 가장 먼 타일 번호
sun_p = 0.0         # 그리는 해의 진행률 (0 ~ 1)
timer = 0.0         # 낮 끝·보스 승리·밤 끝·결과 화면이 이어진 시간
lose_cause = None   # 결과 화면: 지게 만든 상대 ('guard' · 'janitor' · 'cat' · 'drunk' · 'drone')
result_minutes = 0  # 결과 화면: 진 순간의 점수 (헤더·도장이 이 값에서 멈춤)
total_minutes = 0   # 지난 날들 점수 합 (보스를 이기면 쌓임)
day_count = 0       # 보스를 이긴 날 수 (헤더 N일)


def reset(keep=False):
    # keep: 보스를 이기고 다음 날로 갈 때 (지난 날 점수·날짜 유지)
    global phase, best_tile, sun_p, timer, total_minutes, day_count, at_boss, at_night
    at_boss = False
    at_night = False
    if not keep:
        total_minutes = 0
        day_count = 0
    phase = 'chase'
    best_tile = 0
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
    # 마지막 칸에 들어가면 낮 끝 (해가 오른쪽에 닿음)
    global best_tile, phase, timer
    if phase == 'night':
        # 밤 끝: 박스 앞쪽 끝이 마지막 건물 벽 오른쪽 끝에 닿으면 (어느 층이든, 박스 가운데는 맵 끝 벽에 막혀 557까지)
        best_tile = max(best_tile, level.tile_index(box_x))
        if box_x + config.BOX_BB_W / 2 >= level.end_x():
            phase = 'night_end'
            timer = 0.0
            sound.sfx('night_end')     # 아침 새소리, 밤 곡은 줄여 끔 (다음 날 낮에서 낮 곡)
            sound.bgm(None)
    elif phase == 'chase':
        best_tile = max(best_tile, level.tile_index(box_x))
        if progress(level) >= 1:
            phase = 'day_end'
            timer = 0.0


def progress(level):
    # 진행률 (0 ~ 1) = 최고 도달 타일 / 마지막 칸 번호
    return min(best_tile / (len(level.tiles) - 1), 1)


def to_night():
    # 보스를 이김 -> 밤: 오늘 낮 점수 + 4시간을 쌓음 (best_tile은 보스 구간 동안 낮 마지막 칸 그대로)
    global phase, best_tile, sun_p, timer, at_boss, at_night, total_minutes
    total_minutes += best_tile * config.MINUTES_PER_TILE + config.WIN_BONUS_MINUTES
    phase = 'night'
    at_boss = False
    at_night = True
    best_tile = 0
    sun_p = 0.0
    timer = 0.0


def next_day():
    # 밤 끝: 밤 점수를 쌓고 날짜 +1 (best_tile은 다음 날 reset에서 0)
    global total_minutes, day_count
    total_minutes += best_tile * config.NIGHT_MINUTES_PER_TILE
    day_count += 1


def dhm(m):
    # 점수(분) -> (일, 시간, 분): 헤더 "도망친 지"와 결과 도장이 같이 씀
    # 밤 끝 문구 동안(24시간이 찼지만 날짜는 다음 날에 오름)도 N일 0시간
    return max(day_count, m // (24 * 60)), m // 60 % 24, m % 60


def minutes():
    # 점수 = 쌓인 점수 + 지금 최고 도달 타일 × (밤 60분 / 낮 10분), 결과 화면이면 진 순간의 값
    if phase == 'result':
        return result_minutes
    per_tile = config.NIGHT_MINUTES_PER_TILE if at_night else config.MINUTES_PER_TILE
    return total_minutes + best_tile * per_tile
