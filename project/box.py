# 플레이어 박스
import math
import os

from pico2d import load_image, SDL_KEYDOWN, SDL_KEYUP, SDLK_DOWN, SDLK_LEFT, SDLK_RIGHT, SDLK_SPACE, SDLK_LSHIFT, SDLK_RSHIFT

import camera
import config
import game_framework
import game_world
import hazard
import sound
from fx_sheet import FxPlayer
from hud import draw_above_head
from sprite_data import BOX_IMAGE, box_frames, draw_box
from state_machine import StateMachine
from tape import TapePickupFx


def floor_of(y):
    # 발 높이가 속한 층 번호 (0 도로, 1 창틀, 2 지붕), 높이 계산 오차를 막기 위해 +1
    return max(i for i, floor_y in enumerate(config.FLOOR_YS) if floor_y <= y + 1)


# 전환 조건
def is_moving(box, event):
    return event[0] == 'KEY' and box.dir != 0


def is_stopped(box, event):
    return event[0] == 'KEY' and box.dir == 0


def done_moving(box, event):
    return event[0] == 'DONE' and box.dir != 0


def done_stopped(box, event):
    return event[0] == 'DONE' and box.dir == 0


def is_air(box, event):
    return event[0] == 'AIR'


def is_fall(box, event):
    return event[0] == 'FALL'


def is_drop(box, event):
    # ↓ + Space: 밟고 있는 발판을 뚫고 내려감 (Box가 보낼 때 조건을 이미 확인함)
    return event[0] == 'DROP'


def stunned(box, event):
    # 지붕 층에서 출발해 도로 층에 착지할 때만 기절 (아래 점프·실수 추락 공통, 한 층은 기절 없음)
    return event[0] == 'DONE' and box.floor == 2 and floor_of(box.y) == 0


def landed(box, event):
    # 피격 추락이 도로에 닿음 (떨어진 높이만큼 항상 기절)
    return event[0] == 'DONE'


def space_down(box, event):
    # 물웅덩이 안에서는 점프 못 함 (11/30)
    return event[0] == 'KEY' and event[1].type == SDL_KEYDOWN and event[1].key == SDLK_SPACE and not box.in_puddle


def space_ready(box, event):
    # 미리 누른 Space가 아직 기억 시간 안에 남아 있음 (물웅덩이 안이면 기다렸다가 나온 뒤 기억 시간 안이면 점프)
    return event[0] == 'BUFFER' and box.space_buffer > 0 and not box.in_puddle


def shift_down(box, event):
    return event[0] == 'KEY' and event[1].type == SDL_KEYDOWN and event[1].key in (SDLK_LSHIFT, SDLK_RSHIFT)


def shift_ready(box, event):
    # 지금 누른 Shift 또는 미리 누른 Shift가 남아 있음
    return shift_down(box, event) or (event[0] == 'BUFFER' and box.shift_buffer > 0)


def can_pick_tape(box, event):
    return shift_ready(box, event) and box.zone == 'chase' and box.near_tape is not None and not box.hud.is_full()


def can_slam(box, event):
    return shift_ready(box, event) and box.zone == 'boss' and box.slam_cooldown <= 0


class Idle:
    @staticmethod
    def enter(box, event):
        box.frame = 0
        box.vx = 0.0

    @staticmethod
    def exit(box, event):
        pass

    @staticmethod
    def do(box):
        n = box_frames('idle')
        box.frame = (box.frame + config.ANIM_FPS_IDLE * game_framework.frame_time) % n

    @staticmethod
    def draw(box):
        if box.draw_land_pose() or box.draw_slowed():
            return
        draw_box(box.sheet, 'idle', box.frame, camera.to_screen(box.x), box.y, flip=box.face_dir < 0)


class Walk:
    FRAMES = box_frames('walk')     # 깡충 뛰는 높이는 그림에 들어 있음

    @staticmethod
    def enter(box, event):
        box.frame = 0

    @staticmethod
    def exit(box, event):
        pass

    @staticmethod
    def do(box):
        dt = game_framework.frame_time
        box.vx = box.dir * box.walk_speed()
        box.x += box.vx * dt
        box.clamp_x()
        box.frame = (box.frame + config.ANIM_FPS_MOVE * dt) % Walk.FRAMES

    @staticmethod
    def draw(box):
        if box.draw_land_pose() or box.draw_slowed():
            return
        draw_box(box.sheet, 'walk', box.frame, camera.to_screen(box.x), box.y, flip=box.face_dir < 0)


class Jump:
    @staticmethod
    def enter(box, event):
        if event and event[0] in ('KEY', 'BUFFER'):
            # Space: 높이 고정 점프, 시작 가로 속도 = 그때의 걷기 속도 (가속 지붕·빨랫줄이면 가속 속도)
            box.space_buffer = 0.0      # 누른 Space를 처리함
            # 발판에서 차고 오름: 먼지 (웅덩이 안에서는 점프 못 함)
            box.spawn_fx('jump-puff', box.x, box.y)
            sound.sfx('box_jump')
            box.vy = math.sqrt(2 * config.GRAVITY * config.JUMP_H)
            box.vx = box.dir * box.walk_speed()
        else:
            # 발판에서 벗어남·아래 점프: 위로 뛰지 않고 가로 속도 유지 (먼지 없음)
            box.vy = 0
            if event and event[0] == 'DROP':
                sound.sfx('box_drop')
                box.space_buffer = 0.0
                box.drop_ignore = box.ground    # 뚫고 내려가는 발판은 DROP_CLEAR 아래로 내려갈 때까지 무시
        box.jump_vy = box.vy    # 점프 시작 속도 (0이면 차고 오르지 않음: 준비 그림 없음)
        box.jump_time = 0.0
        box.ground = None
        box.on_accel_ground = False
        # 출발 높이가 속한 층이 시작 층
        box.takeoff_y = box.y
        box.floor = floor_of(box.takeoff_y)
        box.floor_y = config.FLOOR_YS[box.floor]
        box.air_speed = config.FLOOR_SPEEDS[box.floor]     # 공중 좌우 조작의 목표 속도 = 출발 층 속도

    @staticmethod
    def exit(box, event):
        pass

    @staticmethod
    def do(box):
        box.jump_time += game_framework.frame_time
        # 착지를 먼저 봄: 시작 층 높이에 내려앉는 순간이 추락이 되지 않게
        if box.move_in_air():
            box.land_pose = config.JUMP_LAND_TIME      # 서 있기·걷기가 잠깐 '땅바닥' 그림
            box.state_machine.handle_event(('DONE', None))
        elif box.y < box.floor_y:
            box.state_machine.handle_event(('FALL', None))

    @staticmethod
    def sheet_frame(box):
        # jump 1 준비 (차고 오른 직후 JUMP_PREP_TIME) -> 2 점프 중 (올라가는 동안) -> 3 최고점부터 땅에 닿을 때까지
        # jump 4 땅바닥은 착지 뒤 서 있기·걷기가 그림 (land_pose)
        if box.jump_vy > 0 and box.jump_time < config.JUMP_PREP_TIME:
            return 0
        return 1 if box.vy > 0 else 2

    @staticmethod
    def draw(box):
        draw_box(box.sheet, 'jump', Jump.sheet_frame(box), camera.to_screen(box.x), box.y, flip=box.face_dir < 0)


class Fall:
    FRAMES = box_frames('fall')

    @staticmethod
    def next_frame(frame, dt):
        # 떨어지는 동안 반복
        return (frame + config.ANIM_FPS_FALL * dt) % Fall.FRAMES

    @staticmethod
    def enter(box, event):
        box.frame = 0

    @staticmethod
    def exit(box, event):
        pass

    @staticmethod
    def do(box):
        box.frame = Fall.next_frame(box.frame, game_framework.frame_time)
        if box.move_in_air():
            box.state_machine.handle_event(('DONE', None))

    @staticmethod
    def draw(box):
        draw_box(box.sheet, 'fall', box.frame, camera.to_screen(box.x), box.y, flip=box.face_dir < 0)


class DizzyFx(FxPlayer):
    # 회복 중 머리 위 도는 별 (pixelfx dizzy-stars, 반복), 박스를 따라다님
    def __init__(self, box):
        super().__init__('dizzy-stars', box.x, box.y + config.BOX_DRAW_DY + config.DIZZY_FX_DY, config.FX_SCALE)
        self.box = box

    def update(self):
        # 디버그 키는 exit 없이 상태를 바꾸므로 직접 확인해서 지움
        if self.box.state_machine.cur is not Recover:
            game_world.remove_object(self)
            return
        super().update()
        self.x, self.y = self.box.x, self.box.y + config.BOX_DRAW_DY + config.DIZZY_FX_DY

    def get_bb(self):
        pass

    def handle_collision(self, group, other):
        pass


class FullFx:
    # 생명 칸이 꽉 찼을 때 머리 위 "가득 참!" (박스를 따라다님, 끝에 흐려짐)
    image = None

    def __init__(self, box):
        if FullFx.image is None:
            FullFx.image = load_image('resource/ui_full.png')
        self.box = box
        self.time = 0.0

    def update(self):
        self.time += game_framework.frame_time
        if self.time >= config.FULL_SHOW_TIME:
            game_world.remove_object(self)

    def draw(self):
        left = config.FULL_SHOW_TIME - self.time
        alpha = min(left / config.FULL_FADE_TIME, 1)
        FullFx.image.opacify(max(alpha, 0))
        draw_above_head(FullFx.image, self.box)
        FullFx.image.opacify(1)

    def get_bb(self):
        pass

    def handle_collision(self, group, other):
        pass


class Recover:
    # 착지(land) 그림을 먼저 한 번 재생하고 recover 반복
    LAND_TIME = box_frames('land') / config.ANIM_FPS_FALL

    @staticmethod
    def enter(box, event):
        box.frame = 0
        box.vx = 0.0
        box.recover_time = 0.0
        box.stun_time = (box.takeoff_y - box.y) / config.STUN_PX_PER_SEC    # 떨어진 높이만큼 멈춤
        if box.from_hit:
            box.stun_time *= box.hit_stun_scale     # 피격 종류별 배율 (비둘기는 짧게)
        if box.fixed_stun is not None:
            box.stun_time = box.fixed_stun          # 보스 공격: 떨어진 높이와 상관없이 짧게
        if config.EFFECTS:
            game_world.add_object(DizzyFx(box), game_world.LAYER_FX)
        if not box.from_hit:
            sound.sfx('box_dizzy')     # 두 층 떨어져 기절 (피격 기절은 맞는 소리가 이미 남)

    @staticmethod
    def exit(box, event):
        # 피격으로 기절했으면 끝난 뒤 잠깐 무적
        if box.from_hit:
            box.from_hit = False
            box.invincible = max(box.invincible, config.HIT_INVINCIBLE)
        box.fixed_stun = None

    @staticmethod
    def do(box):
        dt = game_framework.frame_time
        box.recover_time += dt
        if box.recover_time >= Recover.LAND_TIME:    # 착지 그림이 끝난 뒤부터 어지러움 반복
            box.frame = (box.frame + config.ANIM_FPS_RECOVER * dt) % box_frames('recover')
        if box.recover_time >= box.stun_time:
            box.state_machine.handle_event(('DONE', None))

    @staticmethod
    def draw(box):
        if box.recover_time < Recover.LAND_TIME:
            draw_box(box.sheet, 'land', int(box.recover_time * config.ANIM_FPS_FALL), camera.to_screen(box.x), box.y,
                     flip=box.face_dir < 0)
        else:
            draw_box(box.sheet, 'recover', box.frame, camera.to_screen(box.x), box.y, flip=box.face_dir < 0)


class Get:
    FRAMES = box_frames('get')

    @staticmethod
    def enter(box, event):
        box.get_time = 0.0
        box.vx = 0.0
        box.shift_buffer = 0.0
        tape = box.near_tape
        game_world.remove_object(tape)
        box.near_tape = None
        game_world.add_object(TapePickupFx(tape.x, tape.y, box, box.hud), game_world.LAYER_FX)
        sound.sfx('box_pickup')

    @staticmethod
    def exit(box, event):
        pass

    @staticmethod
    def do(box):
        box.get_time += game_framework.frame_time
        if box.get_time >= config.TAPE_PICKUP_TIME:
            box.state_machine.handle_event(('DONE', None))

    @staticmethod
    def draw(box):
        # 시간 동안 한 번 재생하고 마지막 장에서 멈춤 (정면이라 반전 없음)
        frame = min(int(box.get_time / config.TAPE_PICKUP_TIME * Get.FRAMES), Get.FRAMES - 1)
        draw_box(box.sheet, 'get', frame, camera.to_screen(box.x), box.y)


class Slam:
    @staticmethod
    def enter(box, event):
        box.slam_time = 0.0
        box.vx = 0.0
        box.shift_buffer = 0.0
        box.slam_start_x = box.x
        box.slam_dir = box.face_dir
        sound.sfx('box_slam')
        box.slam_returning = False  # 돌아오는 중에는 맞지 않아서 돌진 한 번에 1회만 맞음

    @staticmethod
    def exit(box, event):
        box.slam_cooldown = config.SLAM_COOLDOWN    # 돌아온 뒤부터 쿨타임

    @staticmethod
    def start_return(box):
        # 지금 위치에서 시작 위치로 튕겨 돌아옴
        box.slam_returning = True
        box.slam_time = 0.0
        box.slam_return_x = box.x

    @staticmethod
    def return_ratio(box):
        return min(box.slam_time / config.SLAM_RETURN_TIME, 1)

    @staticmethod
    def do(box):
        # 돌진 끝 위치의 충돌까지 확인한 다음 프레임에 돌아오기 시작
        if not box.slam_returning and box.slam_time >= config.SLAM_TIME:
            Slam.start_return(box)
        box.slam_time += game_framework.frame_time
        if box.slam_returning:
            t = Slam.return_ratio(box)
            eased = 1 - (1 - t) ** 2    # 처음엔 빠르게 튕기고 갈수록 느려짐
            box.x = box.slam_return_x + (box.slam_start_x - box.slam_return_x) * eased
            if t >= 1:
                box.state_machine.handle_event(('DONE', None))
        else:
            p = min(box.slam_time / config.SLAM_TIME, 1)
            box.x = box.slam_start_x + box.slam_dir * config.SLAM_DIST * p
            box.clamp_x()

    @staticmethod
    def art_frame(box):
        # 몸통박치기 그림: 준비 -> 돌진 -> 부딪힘, 돌아올 때 마지막 장
        if box.slam_returning:
            return 3
        p = box.slam_time / config.SLAM_TIME
        return 0 if p < config.SLAM_WINDUP else 1 if p < config.SLAM_IMPACT else 2

    @staticmethod
    def draw(box):
        # 돌아올 때 튕김 높이만 그림 위치에 더함 (실제 y는 그대로)
        hop = config.SLAM_BOUNCE_H * math.sin(math.pi * Slam.return_ratio(box)) if box.slam_returning else 0
        draw_box(box.sheet, 'slam', Slam.art_frame(box), camera.to_screen(box.x), box.y + hop, flip=box.slam_dir < 0)


class Hit:
    # 방해 요소에 맞음: 뒤로 밀리며 모든 발판을 통과해 도로까지 떨어짐, 좌우 조작 없음
    FRAMES = box_frames('hit')
    POSE_TIME = FRAMES / config.ANIM_FPS_HIT    # 피격 그림을 한 번 재생하는 시간, 그 뒤 fall 그림

    @staticmethod
    def enter(box, event):
        box.frame = 0
        box.hit_time = 0.0
        box.takeoff_y = box.y       # 맞은 높이에서 떨어진 만큼 기절
        box.from_hit = True         # 기절이 끝나면 무적
        if box.knock is not None:       # 보스 공격: 보스 반대쪽으로 튕김
            box.vx, box.vy = box.knock
            box.knock = None
        else:
            box.vx = -box.face_dir * config.HIT_KNOCK_VX
            box.vy = config.HIT_KNOCK_VY
        box.ground = None
        box.on_accel_ground = False
        box.clear_input()

    @staticmethod
    def exit(box, event):
        pass

    @staticmethod
    def do(box):
        dt = game_framework.frame_time
        box.hit_time += dt
        if box.hit_time >= Hit.POSE_TIME:
            box.frame = Fall.next_frame(box.frame, dt)
        if box.move_in_air(control=False, kinds=('road',)):
            box.state_machine.handle_event(('DONE', None))

    @staticmethod
    def draw(box):
        if box.hit_time < Hit.POSE_TIME:
            frame = min(int(box.hit_time * config.ANIM_FPS_HIT), Hit.FRAMES - 1)
            draw_box(box.sheet, 'hit', frame, camera.to_screen(box.x), box.y, flip=box.face_dir < 0)
        else:
            draw_box(box.sheet, 'fall', box.frame, camera.to_screen(box.x), box.y, flip=box.face_dir < 0)


GROUND_STATES = (Idle, Walk, Get)   # 발밑 검사를 하는 상태 (Slam은 돌아온 뒤 검사)


class AutoKey:
    # 코드가 만든 키 이벤트 (auto_walk)
    def __init__(self, type, key):
        self.type, self.key = type, key


class Box:
    def __init__(self, hud, level):
        self.sheet = load_image(BOX_IMAGE)
        self.hud = hud
        self.level = level
        self._zone = 'chase'
        self.x, self.y = config.BOX_START_X, config.ROAD_Y    # 발 위치
        self.left_down, self.right_down = False, False
        self.last_dir = 0       # 마지막에 누른 방향
        self.dir = 0            # 지금 이동할 방향 (-1, 0, 1)
        self.face_dir = 1       # 바라보는 방향
        self.frame = 0
        self.vx, self.vy = 0.0, 0.0
        self.ground = None      # 서 있는 발판
        self.near_tape = None   # 지금 겹쳐 있는 테이프
        self.full_fx = None     # 떠 있는 "가득 참!"
        self.slam_cooldown = 0.0
        self.on_accel_ground = False    # 가속 지붕·빨랫줄 위 여부
        self.invincible = 0.0   # 남은 무적 시간 (피격 기절 뒤)
        self.from_hit = False   # 지금 기절이 피격에서 온 것인지
        self.hit_stun_scale = 1.0   # 피격 기절 시간 배율
        self.ripples = None     # 웅덩이 안에서 발밑 물결 이펙트 (반복)
        self.knock = None       # 보스 공격에 맞아 튕길 속도 (vx, vy), Hit.enter가 씀
        self.fixed_stun = None  # 보스 공격에 맞은 뒤 멈춤 시간 (None이면 떨어진 높이로)
        self.pull_vx = 0.0      # 쓰레받기 끌어당김 (보스가 매 프레임 정함, update에서 쓰고 지움)
        self.auto_walking = False   # 낮 끝 연출로 저절로 걷는 중 (맵 오른쪽 끝을 지나갈 수 있음)
        self.land_pose = 0.0    # 점프 착지 뒤 '땅바닥' 그림 남은 시간
        self.jump_time = 0.0    # 지금 점프가 이어진 시간 (준비 그림)
        self.jump_vy = 0.0      # 점프 시작 속도
        self.exiting = False    # 낮 끝 연출로 화면 밖으로 나가는 중 (다시 시작·보스 구간에서 풀림)
        self.down_held = False  # ↓ 눌림
        self.drop_ignore = None     # 아래 점프로 뚫고 내려가는 중인 발판 (착지·발밑 검사에서 뺌)
        self.clear_puddle()
        self.clear_input()
        self.state_machine = StateMachine(self, Idle, {
            Idle: [(is_air, Jump), (is_drop, Jump), (space_down, Jump), (space_ready, Jump), (can_pick_tape, Get), (can_slam, Slam),
                   (is_moving, Walk)],
            Walk: [(is_air, Jump), (is_drop, Jump), (space_down, Jump), (space_ready, Jump), (can_pick_tape, Get), (can_slam, Slam),
                   (is_stopped, Idle)],
            Slam: [(done_moving, Walk), (done_stopped, Idle)],
            # 한 프레임에 시작 층 아래로 내려가며 바로 착지해도 기절은 착지 높이로 판단
            Jump: [(is_fall, Fall), (stunned, Recover), (done_moving, Walk), (done_stopped, Idle)],
            Fall: [(stunned, Recover), (done_moving, Walk), (done_stopped, Idle)],
            Recover: [(done_moving, Walk), (done_stopped, Idle)],
            Get: [(done_moving, Walk), (done_stopped, Idle)],
            Hit: [(landed, Recover)],
        })

    def reset(self, x=config.BOX_START_X):
        # 위치·상태를 처음으로 (키 눌림 상태와 구간은 유지), x = 시작 x (보스 무대는 BOSS_BOX_X)
        self.x, self.y = x, config.ROAD_Y
        self.vx, self.vy = 0.0, 0.0
        self.auto_walking = self.exiting = False     # 낮 끝 연출 끝
        self.land_pose = 0.0    # 점프 착지 뒤 '땅바닥' 그림 남은 시간
        self.jump_time = 0.0    # 지금 점프가 이어진 시간 (준비 그림)
        self.jump_vy = 0.0
        self.ground = None
        self.on_accel_ground = False
        self.face_dir = self.dir if self.dir != 0 else 1
        self.near_tape = None
        self.slam_cooldown = 0.0
        self.drop_ignore = None
        self.clear_hit()
        self.clear_puddle()
        self.clear_input()
        self.state_machine.reset(Walk if self.dir != 0 else Idle)

    def clear_hit(self):
        self.invincible = 0.0
        self.from_hit = False
        self.hit_stun_scale = 1.0
        self.knock = None
        self.fixed_stun = None
        self.pull_vx = 0.0

    def clear_puddle(self):
        self.puddle_touch = False   # 충돌 처리에서 발이 웅덩이에 닿았는지 (다음 update에서 씀)
        self.in_puddle = False      # 지금 웅덩이 안
        self.puddle_after = 0.0     # 남은 느림 시간 (웅덩이 안에서는 계속 PUDDLE_AFTER)
        self.update_ripples()       # 물결도 지움

    def update_puddle(self):
        # 직전 충돌 결과로 웅덩이 안인지 정함, 나온 뒤에도 잠깐 느림
        dt = game_framework.frame_time
        was_in = self.in_puddle
        self.in_puddle = self.puddle_touch and hazard.enabled
        if self.in_puddle and not was_in:
            sound.sfx('puddle_splash')     # 웅덩이에 들어간 순간
        self.puddle_touch = False
        if self.in_puddle:
            self.puddle_after = config.PUDDLE_AFTER
        elif hazard.enabled:
            self.puddle_after = max(self.puddle_after - dt, 0)
        else:
            self.puddle_after = 0.0

    def draw_land_pose(self):
        # 점프 착지 직후: jump 4 (땅바닥)
        if self.land_pose <= 0:
            return False
        draw_box(self.sheet, 'jump', 3, camera.to_screen(self.x), self.y, flip=self.face_dir < 0)
        return True

    def draw_slowed(self):
        # 물웅덩이로 느려진 동안(웅덩이 안 + 나온 뒤 PUDDLE_AFTER)은 땅 위에서 계속 피격 그림 (멈추지는 않음)
        if self.puddle_after <= 0:
            return False
        draw_box(self.sheet, 'hit', 0, camera.to_screen(self.x), self.y, flip=self.face_dir < 0)
        return True

    def auto_walk(self, walking, exit=True):
        # 낮 끝·낮 시작 연출: 오른쪽 키를 누른 것처럼 걷기 / 멈춤 (연출 동안 play_mode가 진짜 키는 넘기지 않음)
        # 걷는 동안은 맵 오른쪽 끝 벽을 지나 화면 밖으로 나갈 수 있음, exit=False면 화면 밖으로 나가는 중이 아님 (시작 연출)
        self.auto_walking = walking
        self.exiting = self.exiting or (walking and exit)
        self.left_down = False
        self.handle_event(AutoKey(SDL_KEYDOWN if walking else SDL_KEYUP, SDLK_RIGHT))

    def auto_run(self):
        # 낮 추격 자동 달리기 시작 (시작 연출 끝): 오른쪽 키를 누른 채로, 화면 밖으로 나가는 걷기는 아님
        # 추격 동안 진짜 ← → 는 handle_event가 버림, 추격이 끝나면(zone이 바뀜) 뗌
        self.auto_walking = False
        self.left_down = False
        self.handle_event(AutoKey(SDL_KEYDOWN, SDLK_RIGHT))

    @property
    def zone(self):
        # 'chase' 낮 추격 (자동 달리기) / 'boss' / 'boss_win' / 'night'
        return self._zone

    @zone.setter
    def zone(self, value):
        leaving_chase = self._zone == 'chase' and value != 'chase'
        self._zone = value
        if leaving_chase and self.right_down:
            self.handle_event(AutoKey(SDL_KEYUP, SDLK_RIGHT))   # 자동 달리기 뗌 (보스·밤은 ← → 로)

    def clear_input(self):
        # 미리 누른 키 기억 (누른 뒤 남은 기억 시간, 처리하면 0)
        self.space_buffer = 0.0
        self.shift_buffer = 0.0
        self.space_drop = False     # 기억한 Space를 누를 때 ↓가 눌려 있었는지 (아래 점프)

    def warp(self, x):
        # 디버그: 그 x의 도로 위로 옮김
        self.x, self.y = x, config.ROAD_Y
        self.vx, self.vy = 0.0, 0.0
        self.on_accel_ground = False
        self.drop_ignore = None
        self.clear_hit()
        self.clear_puddle()
        self.state_machine.reset(Walk if self.dir != 0 else Idle)

    def hit(self, stun_scale=1.0):
        # 방해 요소에 맞음 (방해 요소가 켜진 추격 구간에서, 이미 맞았거나 기절·무적 중이 아니고, 도로에 서 있지 않을 때)
        # 정말 맞았으면 True (이펙트를 띄울지 정함)
        if not hazard.enabled or self.zone != 'chase' or self.invincible > 0                 or self.state_machine.cur in (Hit, Recover):
            return False
        if self.state_machine.cur in GROUND_STATES and self.ground and self.ground.kind == 'road':
            return False
        self.hit_stun_scale = stun_scale
        self.state_machine.reset(Hit)
        sound.sfx('box_hit')
        return True

    def boss_hit(self, from_x, knock_vx):
        # 보스 공격에 맞음 (보스 구간, 무적·피격·기절 중이 아닐 때): 테이프 -1, from_x 반대쪽으로 튕김, 맞은 순간부터 무적
        # 마지막 테이프였으면 튕기지 않음 (play_mode가 생명 0을 보고 결과 화면으로), 정말 맞았으면 True
        if self.zone != 'boss' or self.invincible > 0 or self.state_machine.cur in (Hit, Recover):
            return False
        self.hud.lose_life()
        sound.sfx('box_tape_lose')     # 보스에게 맞음은 box_hit 대신
        if self.hud.lives <= 0:
            return True     # 결과 화면으로 (게임 월드가 그 자리에서 멈추므로 튕기지 않음)
        direction = 1 if self.x >= from_x else -1
        self.knock = (direction * knock_vx, config.BOSS_KNOCK_VY)
        self.fixed_stun = config.BOSS_HIT_STUN
        self.from_hit = True
        self.invincible = config.BOSS_HIT_INVINCIBLE_BOX
        self.state_machine.reset(Hit)
        self.spawn_fx('window-hit', self.x, self.y)
        return True

    def drop_to(self, y):
        # 디버그: 그 높이 + 1px에서 공중으로 시작
        self.y = y + 1
        self.vx = 0.0
        self.state_machine.reset(Jump)

    def update(self):
        self.slam_cooldown = max(self.slam_cooldown - game_framework.frame_time, 0)
        self.land_pose = max(self.land_pose - game_framework.frame_time, 0)
        self.invincible = max(self.invincible - game_framework.frame_time, 0)
        self.update_puddle()
        self.state_machine.update()
        self.update_drop()
        self.apply_pull()
        if self.state_machine.cur in GROUND_STATES:
            self.check_ground()
        self.update_ripples()
        self.check_full()
        self.use_buffer()
        self.space_buffer = max(self.space_buffer - game_framework.frame_time, 0)
        self.shift_buffer = max(self.shift_buffer - game_framework.frame_time, 0)
        # 미리 누른 Shift를 처리할 때까지 직전 충돌 결과를 씀, 다음 충돌 처리에서 다시 기록됨
        self.near_tape = None

    def can_drop(self):
        # 아래 점프: 서 있기·걷기 중이고 밟은 발판이 도로가 아님 (도로에서는 보통 점프)
        return self.state_machine.cur in (Idle, Walk) and self.ground is not None and self.ground.kind != 'road'

    def update_drop(self):
        # 뚫은 발판 윗면보다 DROP_CLEAR 아래로 내려가거나 공중이 아니게 되면 다시 밟힘
        p = self.drop_ignore
        if p is not None and (self.state_machine.cur not in (Jump, Fall)
                              or self.y < p.surface_y(self.x) - config.DROP_CLEAR):
            self.drop_ignore = None

    def apply_pull(self):
        # 쓰레받기 끌어당김: 땅·공중 모두, 맞음·기절 중에는 안 끌림 (보스가 매 프레임 다시 정함)
        if self.pull_vx and self.state_machine.cur not in (Hit, Recover):
            self.x += self.pull_vx * game_framework.frame_time
            self.clamp_x()
        self.pull_vx = 0.0

    def check_full(self):
        # 생명 칸이 꽉 찬 채 테이프 위에서 Shift: 줍지 못하고 "가득 참!" (박스는 멈추지 않음, 테이프는 남음)
        if self.shift_buffer > 0 and self.near_tape is not None and self.zone == 'chase'                 and self.hud.is_full() and self.state_machine.cur in (Idle, Walk):
            self.shift_buffer = 0.0
            self.hud.flash_full()
            sound.sfx('box_full')
            # 이미 떠 있으면 시간만 처음부터
            if self.full_fx in game_world.objects[game_world.LAYER_FX]:
                self.full_fx.time = 0.0
            else:
                self.full_fx = FullFx(self)
                game_world.add_object(self.full_fx, game_world.LAYER_FX)

    def use_buffer(self):
        # 땅 위에서 움직일 수 있게 되면 미리 누른 키를 처리
        if self.state_machine.cur not in (Idle, Walk):
            return
        # 착지 직전에 누른 Space는 착지하는 순간 바로 점프 (↓와 같이 눌렀으면 아래 점프)
        if self.space_buffer > 0 and self.space_drop and self.can_drop():
            self.state_machine.handle_event(('DROP', None))
        elif self.space_buffer > 0 or self.shift_buffer > 0:
            self.state_machine.handle_event(('BUFFER', None))

    def move_in_air(self, control=True, kinds=None):
        # Jump·Fall·Hit 공통 공중 이동, 착지했으면 True
        # control: 좌우 조작을 받는지, kinds: 착지할 수 있는 발판 종류 (None이면 모두)
        dt = game_framework.frame_time
        prev_x, prev_y = self.x, self.y
        # 공중 좌우 조작: 입력이 있으면 목표 속도로 천천히 변함, 없으면 유지
        # 같은 방향으로 출발 층 속도보다 빠르면 줄이지 않음 (가속 지붕에서 얻은 속도 유지)
        if control and self.dir != 0 and not (self.vx * self.dir > 0 and abs(self.vx) > self.air_speed):
            diff = self.dir * self.air_speed - self.vx
            change = config.AIR_ACCEL * dt
            self.vx += diff if abs(diff) <= change else math.copysign(change, diff)
        self.x += self.vx * dt
        self.clamp_x()
        # 프레임 속도와 상관없이 같은 높이가 되도록 등가속도 공식으로 계산
        self.y += self.vy * dt - 0.5 * config.GRAVITY * dt * dt
        self.vy -= config.GRAVITY * dt
        # 내려오는 중에만 밟힘 (아래에서 위로는 통과)
        platform = self.level.find_landing(prev_x, prev_y, self.x, self.y, kinds, self.drop_ignore)             if self.vy <= 0 else None
        if platform:
            self.y = platform.surface_y(self.x)
            self.landing_fx(platform, -self.vy)
            # 떨어진 높이 (꼭대기 -> 착지 = vy² / 2g)가 LAND_SOUND_MIN 이상일 때만 (작은 턱은 조용)
            if self.vy * self.vy / (2 * config.GRAVITY) >= config.LAND_SOUND_MIN:
                sound.sfx('box_land')
            self.vy = 0
            self.ground = platform
        return platform is not None

    def spawn_fx(self, name, x, y, scale=None, layer=game_world.LAYER_FX):
        # pixelfx 이펙트 한 번 (월드 좌표, (x, y) = 이펙트 원점), config.EFFECTS로 모두 끔
        # layer: 기본은 박스 위, LAYER_ITEM이면 박스 밑 (물웅덩이보다는 위)
        if config.EFFECTS and os.path.exists(f'resource/fx/{name}.json'):
            # 박스 그림을 BOX_DRAW_DY만큼 내려 그리므로 발밑 효과도 같이 내림
            fx = FxPlayer(name, x, y + config.BOX_DRAW_DY, config.FX_SCALE if scale is None else scale, flip=self.face_dir < 0)
            game_world.add_object(fx, layer)
            return fx
        return None

    def puddle_under(self):
        # 발밑 도로의 물웅덩이 (충돌 처리 전 착지 순간에도 알 수 있게 직접 찾음)
        for obj in game_world.objects[game_world.LAYER_ITEM]:
            if isinstance(obj, hazard.Puddle):
                left, _, right, _ = obj.get_bb()
                if self.x + config.FOOT_HALF >= left and self.x - config.FOOT_HALF <= right:
                    return obj
        return None

    def landing_fx(self, platform, fall_vy):
        # 착지: 도로 웅덩이 위면 물보라, 높이 떨어지면 큰 먼지, 보통이면 작은 먼지, 아주 낮으면 없음
        if fall_vy < config.LAND_FX_MIN_VY:
            return
        if platform.kind == 'road' and hazard.enabled and self.puddle_under():
            self.spawn_fx('puddle-splash', self.x, self.y)
        elif config.LANDING_FX and fall_vy >= config.LANDING_FX_VY:
            self.spawn_fx('heavy-landing', self.x, self.y, config.LANDING_FX_SCALE)
        else:
            self.spawn_fx('land-puff', self.x, self.y)

    def update_ripples(self):
        # 웅덩이 안에 있는 동안 발밑 물결 (반복, 박스 밑에 그림), 나오면 지움
        layer = game_world.objects[game_world.LAYER_ITEM]
        if self.in_puddle and config.EFFECTS:
            if self.ripples is None or self.ripples not in layer:
                self.ripples = self.spawn_fx('puddle-ripples', self.x, self.y, layer=game_world.LAYER_ITEM)
            self.ripples.x, self.ripples.y = self.x, self.y
        elif self.ripples is not None:
            if self.ripples in layer:
                game_world.remove_object(self.ripples)
            self.ripples = None

    def check_ground(self):
        # 발밑에 발판이 있으면 붙고 (경사면을 걸으면 y가 따라감), 없으면 공중에 뜸
        platform = self.level.find_ground(self.x, self.y, self.drop_ignore)
        if platform:
            self.y = platform.surface_y(self.x)
            self.ground = platform
            self.on_accel_ground = platform.kind in config.ACCEL_RATES
        else:
            self.state_machine.handle_event(('AIR', None))

    def draw(self):
        # 무적 중에는 HIT_BLINK마다 숨김
        if self.invincible > 0 and int(self.invincible / config.HIT_BLINK) % 2 == 1:
            return
        # 낮 끝 연출로 맵 끝을 지나 바닥 없이 떨어지기 시작하면 안 그림 (도로 위에선 플레이 칸 오른쪽 테두리에 가려짐)
        if self.exiting and self.y < config.ROAD_Y - 1:
            return
        self.state_machine.draw()

    def standing_kind(self):
        # 서 있는 발판 종류 (공중·피격·기절 중이면 None)
        if self.state_machine.cur in GROUND_STATES and self.ground is not None:
            return self.ground.kind
        return None

    def stands_on(self, kind, x0):
        # 그 종류의 발판(왼쪽 끝 x0) 위에 서 있는지
        return self.standing_kind() == kind and abs(self.ground.x0 - x0) < 1e-6

    def get_bb(self):
        half = config.BOX_BB_W / 2
        return self.x - half, self.y, self.x + half, self.y + config.BOX_BB_H

    def handle_event(self, event):
        if event.type not in (SDL_KEYDOWN, SDL_KEYUP):
            return
        if self.zone == 'chase' and event.key in (SDLK_LEFT, SDLK_RIGHT) and not isinstance(event, AutoKey):
            return      # 낮 추격은 자동 달리기: 진짜 ← → 는 받지 않음 (시작·끝 연출의 AutoKey만)
        if event.key in (SDLK_LEFT, SDLK_RIGHT):
            self.update_dir(event)
        elif event.key == SDLK_DOWN:
            self.down_held = event.type == SDL_KEYDOWN
        self.remember_input(event)
        if event.type == SDL_KEYDOWN and event.key == SDLK_SPACE and self.down_held and self.can_drop():
            self.state_machine.handle_event(('DROP', None))     # ↓ + Space: 보통 점프 대신 아래 점프
            return
        self.state_machine.handle_event(('KEY', event))

    def remember_input(self, event):
        # 상태 머신이 받기 전에 누른 키만 기록 (바로 처리되면 Jump·Get·Slam 진입에서 지움), 떼는 것은 무시
        if event.type != SDL_KEYDOWN:
            return
        if event.key == SDLK_SPACE:
            self.space_buffer = config.INPUT_BUFFER_TIME
            self.space_drop = self.down_held
        elif event.key in (SDLK_LSHIFT, SDLK_RSHIFT):
            self.shift_buffer = config.INPUT_BUFFER_TIME

    def floor_speed(self):
        # 서 있는 층의 기본 속도 (위층일수록 빠름), 물웅덩이 안·나온 뒤 잠깐은 느림
        speed = config.FLOOR_SPEEDS[floor_of(self.y)]
        if self.puddle_after > 0:
            speed *= config.PUDDLE_SLOW
        return speed

    def walk_speed(self):
        # 가속 지붕·빨랫줄 위에서 오른쪽으로 갈 때만 더 빠름
        if self.on_accel_ground and self.dir > 0:
            return self.floor_speed() * config.ACCEL_RATES[self.ground.kind]
        return self.floor_speed()

    def clamp_x(self):
        # 맵 양쪽 끝에 보이지 않는 벽
        half = config.BOX_BB_W / 2
        right = self.level.right + (config.SCREEN_W if self.auto_walking else 0) - half    # 낮 끝 연출 중엔 화면 밖까지
        self.x = max(self.level.left + half, min(self.x, right))

    def update_dir(self, event):
        # 왼쪽·오른쪽 눌림 기록
        pressed = event.type == SDL_KEYDOWN
        key_dir = -1 if event.key == SDLK_LEFT else 1
        if key_dir < 0:
            self.left_down = pressed
        else:
            self.right_down = pressed
        if pressed:
            self.last_dir = key_dir

        # 둘 다 눌리면 마지막에 누른 방향
        if self.left_down and self.right_down:
            self.dir = self.last_dir
        elif self.left_down:
            self.dir = -1
        elif self.right_down:
            self.dir = 1
        else:
            self.dir = 0

        if self.dir != 0:
            self.face_dir = self.dir

    def handle_collision(self, group, other):
        if group == 'box:tape':
            self.near_tape = other
        elif group == 'box:puddle':
            # 도로에 서서 발이 웅덩이와 겹칠 때만 (점프로 넘으면 영향 없음)
            left, _, right, _ = other.get_bb()
            if self.state_machine.cur in GROUND_STATES and self.ground and self.ground.kind == 'road'                     and self.x + config.FOOT_HALF >= left and self.x - config.FOOT_HALF <= right:
                self.puddle_touch = True
        elif group == 'box:window':
            if other.state == 'open' and self.hit():    # 열린 창문: 몸통에서 "퍽"
                self.spawn_fx('window-hit', self.x, self.y)
        elif group == 'box:pigeon':
            if other.state == 'dash' and self.hit(config.PIGEON_STUN_SCALE):   # 돌진하는 비둘기: 기절을 짧게, 깃털
                self.spawn_fx('feather-burst', (self.x + other.x) / 2, other.y)
        elif group == 'box:dummy':
            if self.state_machine.cur is Slam and not self.slam_returning:
                other.on_hit()
                Slam.start_return(self)
        elif group == 'box:boss':
            # 돌진 중에 보스 몸에 닿으면 체력 -1 (무적이면 튕겨 나오기만), 몸에 그냥 닿는 것은 피해 없음
            if self.state_machine.cur is Slam and not self.slam_returning:
                if other.take_hit():
                    self.spawn_fx('boss-hit', (self.x + other.x) / 2, self.y + config.BOX_BB_H / 2)
                Slam.start_return(self)
        elif group == 'box:attack':
            if other.armed and self.boss_hit(other.from_x, other.knock_vx):
                other.on_hit_box()
