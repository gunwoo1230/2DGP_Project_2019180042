# 낮 시작 연출 (w4_5): 낮이 시작될 때마다 (1일째, 밤 끝 -> 다음 날), 장 넘기기가 끝난 뒤
#   ① 걸어감   INTRO_WALK_TIME       박스가 분리수거장 자리에서 저절로 걷고 카메라가 따라감 (박스는 화면 INTRO_BOX_SCREEN_X,
#                                    경비원은 아직 화면 왼쪽 밖)
#   ② 왼쪽으로 INTRO_PAN_LEFT_TIME   카메라가 뒤에서 달려오는 경비원 쪽으로 (경비원이 화면 INTRO_GUARD_SCREEN_X에 오게)
#   ③ 보여 주기 INTRO_HOLD_TIME      카메라 멈춤 (경비원과 박스가 한 화면에)
#   ④ 오른쪽으로 INTRO_PAN_RIGHT_TIME 카메라가 박스를 따라가는 자리로 -> 박스가 첫 건물(INTRO_END_X)에 닿으며 추격 시작
#   (박스는 멈추지 않고 그대로 자동 달리기, box.auto_run)
# 박스·경비원 출발 x는 끝 상태(박스 INTRO_END_X, 경비원 GUARD_START_GAP 뒤)에서 속도 × 전체 시간만큼 거꾸로
# 연출 중 day.phase = 'intro': 키는 무시 (아무 키 = 건너뛰기), 점수·해·잡힘·방해 요소는 멈춤 (모두 'chase'에서만)
# 장 넘기는 동안은 play_mode.update가 멈춰 있으므로 연출은 넘긴 뒤부터 흐름
import math

import camera
import config
import day
import game_framework

time = 0.0
box = guard = None


def total_time():
    return config.INTRO_WALK_TIME + config.INTRO_PAN_LEFT_TIME + config.INTRO_HOLD_TIME + config.INTRO_PAN_RIGHT_TIME


def box_speed():
    return config.FLOOR_SPEEDS[0]       # 도로 속도


def guard_start_x():
    return config.INTRO_END_X - config.GUARD_START_GAP - guard.speed * total_time()


def start(the_box, the_guard):
    # 박스·경비원을 출발 자리에, 카메라는 박스를 따라가는 자리에 (play_mode.init·restart에서 day.reset 뒤)
    global time, box, guard
    box, guard = the_box, the_guard
    time = 0.0
    box.reset(config.INTRO_END_X - box_speed() * total_time())
    box.auto_walk(True, exit=False)
    guard.x = guard_start_x()
    guard.wait_time = 0.0       # 처음부터 달림
    day.phase = 'intro'
    camera.x = camera_x(0.0)


def ease(k):
    # 부드럽게 출발·도착
    k = min(max(k, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * k)


def clamp(x):
    return min(max(x, camera.min_x), camera.max_x)


def camera_x(t):
    # 연출 시작 뒤 t초의 카메라 x (박스·경비원은 일정한 속도라 시간으로 정함)
    t1 = config.INTRO_WALK_TIME
    t2 = t1 + config.INTRO_PAN_LEFT_TIME
    t3 = t2 + config.INTRO_HOLD_TIME
    box_x0 = config.INTRO_END_X - box_speed() * total_time()
    follow = clamp(box_x0 + box_speed() * t1 - config.INTRO_BOX_SCREEN_X)  # ① 끝
    look = clamp(guard_start_x() + guard.speed * t2 - config.INTRO_GUARD_SCREEN_X)     # ② 끝 경비원이 화면 그 x에
    end = clamp(config.INTRO_END_X - config.CAMERA_FOLLOW_X)
    if t < t1:
        return clamp(box_x0 + box_speed() * t - config.INTRO_BOX_SCREEN_X)
    if t < t2:
        return follow + (look - follow) * ease((t - t1) / config.INTRO_PAN_LEFT_TIME)
    if t < t3:
        return look
    return look + (end - look) * ease((t - t3) / config.INTRO_PAN_RIGHT_TIME)


def update():
    # play_mode.update에서 (게임 월드 갱신 뒤), 끝나면 추격
    global time
    time += game_framework.frame_time
    camera.x = camera_x(time)
    if time >= total_time():
        finish()


def skip():
    # 아무 키: 끝 상태로 바로
    box.x = config.INTRO_END_X
    guard.x = config.INTRO_END_X - config.GUARD_START_GAP
    finish()


def finish():
    camera.x = camera_x(total_time())
    box.auto_run()      # 걷던 그대로 자동 달리기
    day.phase = 'chase'
