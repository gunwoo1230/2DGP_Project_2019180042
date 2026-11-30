# 게임 루프와 모드 관리
import time

import sound

frame_time = 0.0    # 지난 프레임에 걸린 시간(초)
running = False
mode_changed = False    # 이번 프레임에 모드가 바뀜 -> 다음 프레임 시간을 0으로 (새 모드 init 시간이 첫 프레임에 들어가지 않게)
stack = []          # 모드 스택, 맨 위 모드가 실행됨


def run(start_mode):
    global running, frame_time, mode_changed
    running = True
    stack.append(start_mode)
    start_mode.init()

    # 시간 측정은 init(리소스 로드) 다음부터
    current_time = time.perf_counter()
    while running:
        stack[-1].handle_events()
        stack[-1].update()
        sound.update(frame_time)    # BGM 바꾸기, 이번 프레임에 안 불린 루프 멈춤 (모드 update 뒤)
        stack[-1].draw()
        now = time.perf_counter()
        frame_time = 0.0 if mode_changed else now - current_time
        mode_changed = False
        current_time = now

    while stack:
        stack.pop().finish()


def quit():
    global running
    running = False


def change_mode(mode):
    global mode_changed
    mode_changed = True
    if stack:
        stack.pop().finish()
    stack.append(mode)
    mode.init()


def push_mode(mode):
    global mode_changed
    mode_changed = True
    stack.append(mode)
    mode.init()


def pop_mode():
    # 마지막 모드를 꺼내면 실행할 모드가 없으므로 종료 (정리는 run이 함)
    global mode_changed
    mode_changed = True
    if len(stack) > 1:
        stack.pop().finish()
    else:
        quit()
