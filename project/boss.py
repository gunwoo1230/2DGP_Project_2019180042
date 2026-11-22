# 보스 환경미화원: 등장 -> 숨 고르기 -> (걷기) -> 패턴(예고 -> 공격 -> 빈틈) 반복, 체력 8, 4 이하에서 화남 -> 2페이즈
# 패턴: 쓸기(점프로 넘음), 쓰레받기(끌어당김, 반대쪽으로 걸어 버팀), 내려찍기(충격파를 점프로 넘음)
# 공격 판정은 AttackZone·Dustpan·Shockwave ('box:attack' 그룹), 몸은 'box:boss' (몸통박치기만 받음)
import json
import math
import os
import random

from pico2d import SDL_BLENDMODE_ADD, SDL_BLENDMODE_BLEND, SDL_SetTextureBlendMode, load_font, load_image

import camera
import config
import game_framework
import game_world
import parts
from fx_sheet import FxPlayer
from sprite_data import art

PATTERNS = ('sweep', 'dustpan', 'slam')
PATTERN_TIMES = {'sweep': 'SWEEP_TIMES', 'dustpan': 'DUSTPAN_TIMES', 'slam': 'SLAM_BOSS_TIMES'}
STEPS = ('tele', 'active', 'recover')   # 예고 -> 공격 -> 빈틈
FORCE_ORDER = (None, 'sweep', 'dustpan', 'slam')
forced = None       # 디버그(P): 다음 패턴 고정 (None이면 거리 + 무작위)


def cycle_forced():
    global forced
    forced = FORCE_ORDER[(FORCE_ORDER.index(forced) + 1) % len(FORCE_ORDER)]


def by_phase(value, phase):
    # (1페이즈, 2페이즈) 짝이면 지금 페이즈 값, 아니면 그대로
    return value[phase - 1] if isinstance(value, tuple) and len(value) == 2 else value


def spawn_fx(name, x, y, flip=False, layer=game_world.LAYER_FX, scale=None):
    # pixelfx 효과 한 번 (구운 시트가 있을 때만), 월드 좌표
    if config.EFFECTS and os.path.exists(f'resource/fx/{name}.json'):
        fx = FxPlayer(name, x, y, config.FX_SCALE if scale is None else scale, flip=flip)
        game_world.add_object(fx, layer)
        return fx
    return None


class Sheet:
    # boss.png + boss.json (한 줄 = 한 동작, 왼쪽을 봄), 그림이 아직 없는 동작은 idle로
    image = None
    info = None

    @classmethod
    def load(cls):
        if cls.image is None:
            cls.image = load_image(art('resource/parts/boss.png'))
            with open(art('resource/parts/boss.json'), encoding='utf-8') as f:
                cls.info = json.load(f)

    @classmethod
    def has(cls, anim):
        return anim in cls.info['anims']

    @classmethod
    def draw(cls, anim, frame, x, y, flip, rot=0.0, white=0.0):
        # (x, y) = 발 가운데 (화면 좌표), flip이면 오른쪽을 봄, white = 하얗게 덧그리는 세기 (0 ~ 1)
        if not cls.has(anim):
            anim, frame = 'idle', 0
        a = cls.info['anims'][anim]
        w, h = cls.info['cell']
        left = (int(frame) % a['frames']) * w
        bottom = cls.image.h - (a['row'] + 1) * h
        # 기준점(발)에서 회전하도록 가운데를 돌려 놓음
        cy = h / 2
        cx_, cy_ = -math.sin(rot) * cy, math.cos(rot) * cy
        args = (left, bottom, w, h, rot, 'h' if flip else '', x + cx_, y + cy_, w, h)
        cls.image.clip_composite_draw(*args)
        if white > 0:
            SDL_SetTextureBlendMode(cls.image.texture, SDL_BLENDMODE_ADD)
            cls.image.opacify(white)
            cls.image.clip_composite_draw(*args)
            cls.image.clip_composite_draw(*args)
            cls.image.opacify(1)
            SDL_SetTextureBlendMode(cls.image.texture, SDL_BLENDMODE_BLEND)


class Boss:
    font = None

    def __init__(self, box):
        Sheet.load()
        if Boss.font is None:
            Boss.font = load_font('resource/font/Gaegu-Bold.ttf', 28)
        self.box = box
        self.x = config.PLAY_RIGHT + config.BOSS_BB_W   # 오른쪽 밖에서 걸어 들어옴
        self.intro_from = self.x
        self.face = -1          # -1 왼쪽, 1 오른쪽 (그림은 왼쪽을 봄)
        self.hp = config.BOSS_HP
        self.phase = 1
        self.phase2_ready = False
        self.state = 'intro'
        self.step = None        # 패턴 단계 ('tele', 'active', 'recover')
        self.step_time = 0.0
        self.time = 0.0         # 지금 상태(패턴이면 패턴 전체)가 이어진 시간
        self.invincible = 0.0
        self.stagger = 0.0      # 휘청 남은 시간 (그림만)
        self.history = []       # 최근 패턴 (같은 패턴 3번 연속 막기)
        self.after_walk = None  # 걷기가 끝나면 쓸 패턴
        self.zone = None        # 지금 켜진 AttackZone
        self.pan = None         # 놓은 쓰레받기
        self.slam_count = 0     # 이번 내려찍기에서 찍은 횟수
        self.hit_count = 0      # 맞은 횟수 (체력바 깜빡임)
        self.angry_fx = None    # 화남 효과 (반복)

    # ---------- 수치 ----------
    def p(self, name):
        return by_phase(getattr(config, name), self.phase)

    def times(self):
        tele, active, recover = self.p(PATTERN_TIMES[self.state])
        if self.state == 'slam' and self.phase == 2:
            active += config.SLAM_BOSS_REPEAT_GAP      # 2페이즈: 한 번 더 찍음
        return {'tele': tele, 'active': active, 'recover': recover}

    def front(self, dist):
        # 보는 쪽으로 dist만큼 앞의 x
        return self.x + self.face * dist

    def face_box(self):
        self.face = 1 if self.box.x > self.x else -1

    def dist(self):
        return abs(self.box.x - self.x)

    # ---------- 진행 ----------
    def update(self):
        dt = game_framework.frame_time
        self.time += dt
        self.invincible = max(self.invincible - dt, 0)
        self.stagger = max(self.stagger - dt, 0)
        getattr(self, 'do_' + (self.state if self.state not in PATTERNS else 'pattern'))(dt)

    def set_state(self, state):
        self.state = state
        self.time = 0.0
        self.step = None

    def do_intro(self, dt):
        t = min(self.time / config.BOSS_INTRO_TIME, 1)
        self.x = self.intro_from + (config.BOSS_START_X - self.intro_from) * t
        self.face = -1
        if t >= 1:
            self.set_state('idle')

    def do_idle(self, dt):
        self.face_box()
        if self.phase2_ready:
            self.phase2_ready = False
            self.set_state('angry')
            self.invincible = config.BOSS_ANGRY_TIME
            # 머리 위 화남 표시·김 (효과 원점 = 발, 반복이라 화남이 끝나면 지움)
            self.angry_fx = spawn_fx('boss-angry', self.x, config.ROAD_Y, flip=self.face < 0)
        elif self.time >= self.p('BOSS_IDLE_TIME'):
            self.choose()

    def do_walk(self, dt):
        self.face_box()
        self.x += self.face * self.p('BOSS_WALK_SPEED') * config.BOSS_DAY_SPEEDUP * dt
        self.clamp()
        if self.dist() <= config.BOSS_WALK_STOP or self.time >= config.BOSS_WALK_TIME:
            self.start(self.after_walk)

    def do_angry(self, dt):
        if self.time >= config.BOSS_ANGRY_TIME:
            self.phase = 2
            self.drop_angry_fx()
            self.set_state('idle')

    def drop_angry_fx(self):
        if self.angry_fx is not None and self.angry_fx in game_world.objects[game_world.LAYER_FX]:
            game_world.remove_object(self.angry_fx)
        self.angry_fx = None

    def do_down(self, dt):
        pass

    def do_wait(self, dt):
        pass

    def clamp(self):
        self.x = min(max(self.x, config.BOSS_ARENA_MIN_X), config.BOSS_ARENA_MAX_X)

    # ---------- 패턴 ----------
    def choose(self):
        # 거리 + 무작위, 같은 패턴이 이미 2번 연속이면 뺌, 멀 때 쓸기는 걸어가서
        near = self.dist() <= config.BOSS_NEAR
        if forced is not None:
            name = forced
        else:
            weights = dict(config.PATTERN_WEIGHTS['near' if near else 'far'])
            if len(self.history) >= 2 and self.history[-1] == self.history[-2]:
                weights.pop(self.history[-1], None)
            names = list(weights)
            name = random.choices(names, weights=[weights[n] for n in names])[0]
        self.history = (self.history + [name])[-2:]
        if name == 'sweep' and not near:
            self.after_walk = name
            self.set_state('walk')
        else:
            self.start(name)

    def start(self, name):
        # 예고 시작: 박스 쪽을 보고 그 방향을 공격이 끝날 때까지 고정
        self.set_state(name)
        self.face_box()
        self.slam_count = 0
        self.enter_step('tele')

    def enter_step(self, step):
        self.step = step
        self.step_time = 0.0
        getattr(self, f'{self.state}_{step}', lambda: None)()

    def do_pattern(self, dt):
        self.step_time += dt
        getattr(self, f'{self.state}_{self.step}_do', lambda: None)()
        if self.step is not None and self.step_time >= self.times()[self.step]:
            self.end_step()

    def end_step(self):
        getattr(self, f'{self.state}_{self.step}_end', lambda: None)()
        i = STEPS.index(self.step)
        if i + 1 < len(STEPS):
            self.enter_step(STEPS[i + 1])
        else:
            self.set_state('idle')

    # 쓸기: 공격 동안 몸 앞쪽 바닥 판정
    def sweep_active(self):
        near = self.front(config.BOSS_BB_W / 2)
        far = self.front(config.BOSS_BB_W / 2 + config.SWEEP_RANGE)
        self.zone = AttackZone(min(near, far), config.ROAD_Y, max(near, far), config.ROAD_Y + config.SWEEP_H,
                               self.x, config.BOSS_KNOCK_VX)
        game_world.add_object(self.zone, game_world.LAYER_ITEM)
        game_world.add_collision_pair('box:attack', None, self.zone)
        spawn_fx('sweep-dust', self.front(config.SWEEP_FX_DX), config.ROAD_Y, flip=self.face < 0)

    def sweep_active_end(self):
        self.drop_zone()

    # 쓰레받기: 예고에 놓고, 공격 동안 박스를 끌어당김, 박스가 닿으면 공격 끝
    def dustpan_tele(self):
        x = min(max(self.front(config.DUSTPAN_OFFSET), config.PLAY_LEFT + config.DUSTPAN_W),
                config.BOSS_STAGE_RIGHT - config.DUSTPAN_W)
        self.pan = Dustpan(x, self.face, self)
        game_world.add_object(self.pan, game_world.LAYER_ITEM)
        game_world.add_collision_pair('box:attack', None, self.pan)

    def dustpan_active(self):
        self.pan.armed = True
        self.pan.pull_fx = spawn_fx('pull-dust', self.box.x, self.box.y, layer=game_world.LAYER_ITEM)

    def dustpan_active_do(self):
        # 박스가 쓰레받기 쪽으로 끌림 (박스 update가 씀), 담기면 바로 빈틈으로
        if self.pan.caught:
            self.end_step()
            return
        self.box.pull_vx = math.copysign(self.p('PULL_SPEED'), self.pan.x - self.box.x)
        if self.pan.pull_fx is not None:
            self.pan.pull_fx.x, self.pan.pull_fx.y = self.box.x, self.box.y
            self.pan.pull_fx.flip = self.pan.x < self.box.x

    def dustpan_active_end(self):
        self.pan.armed = False
        self.pan.stop_fx()
        self.box.pull_vx = 0.0

    def dustpan_recover_end(self):
        self.drop_pan()

    # 내려찍기: 찍는 순간 그 자리 판정 + 양옆 충격파, 2페이즈는 한 번 더
    def slam_active(self):
        self.strike()

    def slam_active_do(self):
        if self.phase == 2 and self.slam_count == 1 and self.step_time >= config.SLAM_BOSS_REPEAT_GAP:
            self.strike()

    def strike(self):
        self.slam_count += 1
        x = self.front(config.SLAM_BOSS_OFFSET)
        r = config.SLAM_BOSS_HIT_R
        zone = AttackZone(x - r, config.ROAD_Y, x + r, config.ROAD_Y + config.WAVE_H * 2, self.x,
                          config.BOSS_KNOCK_VX, life=config.SLAM_HIT_TIME)
        game_world.add_object(zone, game_world.LAYER_ITEM)
        game_world.add_collision_pair('box:attack', None, zone)
        for d in (-1, 1):
            wave = Shockwave(x, d)
            game_world.add_object(wave, game_world.LAYER_ITEM)
            game_world.add_collision_pair('box:attack', None, wave)
        camera.shake(*config.SLAM_BOSS_SHAKE)
        spawn_fx('slam-impact', x, config.ROAD_Y)

    # ---------- 맞음·쓰러짐 ----------
    def take_hit(self):
        # 몸통박치기에 맞음: 무적·등장·쓰러짐 중이 아니면 체력 -1, 공격은 끊기지 않음 (빈틈·숨 고르기면 휘청 + 밀림)
        if self.invincible > 0 or self.state in ('intro', 'down', 'wait'):
            return False
        self.damage()
        return True

    def damage(self):
        self.hp -= 1
        self.hit_count += 1
        self.invincible = config.BOSS_HIT_INVINCIBLE
        camera.shake(*config.BOSS_HIT_SHAKE)
        if self.hp <= 0:
            self.die()
            return
        if self.hp <= config.BOSS_PHASE2_HP and self.phase == 1 and self.state != 'angry':
            self.phase2_ready = True
        if self.state == 'idle' or self.step == 'recover':
            self.stagger = config.BOSS_STAGGER_TIME
            self.x -= self.face * config.BOSS_STAGGER_PUSH    # 박스 반대쪽으로
            self.clamp()

    def die(self):
        self.hp = 0
        self.clear_attacks()
        self.set_state('down')
        spawn_fx('boss-down', self.x, config.ROAD_Y)

    def wait(self):
        # 박스가 짐: 그 자리에서 숨 고르기 그림, 공격 없음
        self.clear_attacks()
        self.set_state('wait')

    def drop_zone(self):
        if self.zone is not None and self.zone in game_world.objects[game_world.LAYER_ITEM]:
            game_world.remove_object(self.zone)
        self.zone = None

    def drop_pan(self):
        if self.pan is not None:
            self.pan.stop_fx()
            if self.pan in game_world.objects[game_world.LAYER_ITEM]:
                game_world.remove_object(self.pan)
        self.pan = None

    def clear_attacks(self):
        self.drop_angry_fx()
        self.drop_zone()
        self.drop_pan()
        for obj in game_world.objects[game_world.LAYER_ITEM][:]:
            if isinstance(obj, Shockwave):
                obj.remove()
            elif isinstance(obj, AttackZone):
                game_world.remove_object(obj)
        self.box.pull_vx = 0.0

    # ---------- 그림 ----------
    def pose(self):
        # (동작, 장수, 기울기) — 그림이 없는 동작은 Sheet가 idle로, 기울기로 단계를 구분 (임시)
        t = self.time
        if self.state == 'down':
            a, b = config.BOSS_DOWN_STEPS
            return 'down', 0 if t < a else 1 if t < b else 2, 0.0
        if self.stagger > 0:
            return 'hit', 0, 0.12
        if self.state in ('intro', 'walk'):
            return 'walk', t * 8, 0.0
        if self.state == 'angry':
            return 'angry', t * 8, 0.0
        if self.state in ('idle', 'wait'):
            return 'idle', t * 2, 0.0
        k = min(self.step_time / max(self.times()[self.step], 1e-6), 1)
        lean = {'tele': 0.1, 'active': -0.12, 'recover': -0.05}[self.step]
        if self.state == 'sweep':
            frame = {'tele': 0, 'active': 1 + min(int(k * 2), 1), 'recover': 3}[self.step]
        elif self.state == 'dustpan':
            frame = {'tele': 0, 'active': 1 + int(self.step_time * 6) % 2, 'recover': 3}[self.step]
        else:
            frame = {'tele': 0, 'active': 1, 'recover': 2}[self.step]
        return self.state, frame, lean

    def draw(self):
        anim, frame, lean = self.pose()
        if Sheet.has(anim):
            lean = 0.0      # 진짜 그림이 있으면 기울이지 않음
        rot = lean * self.face      # 그림이 왼쪽을 볼 때 양수 = 뒤로 젖힘
        white = 0.0
        if self.invincible > 0 and self.state != 'angry' and int(self.invincible / config.BOSS_FLASH_STEP) % 2 == 0:
            white = 0.8
        x = camera.to_screen(self.x)
        Sheet.draw(anim, frame, x, config.ROAD_Y, self.face > 0, rot, white)
        if self.step == 'tele':
            parts.draw_bottom_center('alert', x, config.ROAD_Y + config.BOSS_HEAD_H + config.ALERT_GAP)
        if forced is not None:
            Boss.font.draw(config.PLAY_LEFT + 20, config.PLAY_TOP - 30, f'패턴 고정: {forced}', (200, 40, 40))

    def get_bb(self):
        hw = config.BOSS_BB_W / 2
        return self.x - hw, config.ROAD_Y, self.x + hw, config.ROAD_Y + config.BOSS_BB_H

    def handle_collision(self, group, other):
        pass


class AttackZone:
    # 보이지 않는 공격 판정 사각형 (쓸기 범위·찍은 자리), life가 있으면 그 시간 뒤 사라짐
    def __init__(self, left, bottom, right, top, from_x, knock_vx, life=None):
        self.bb = (left, bottom, right, top)
        self.from_x = from_x        # 박스를 이 x 반대쪽으로 튕김
        self.knock_vx = knock_vx
        self.life = life
        self.armed = True

    def update(self):
        if self.life is not None:
            self.life -= game_framework.frame_time
            if self.life <= 0:
                game_world.remove_object(self)

    def draw(self):
        pass

    def get_bb(self):
        return self.bb

    def on_hit_box(self):
        pass

    def handle_collision(self, group, other):
        pass


class Dustpan:
    # 바닥에 놓인 쓰레받기 (입구가 박스 쪽), 공격 단계(armed)에만 판정, 박스가 닿으면 담김
    image = None

    def __init__(self, x, face, boss):
        if Dustpan.image is None:
            Dustpan.image = load_image(art('resource/parts/dustpan.png'))
        self.x = x
        self.face = face        # 입구 방향 (보스가 보는 쪽)
        self.boss = boss
        self.from_x = boss.x
        self.knock_vx = config.PAN_KNOCK_VX
        self.armed = False
        self.caught = False
        self.pull_fx = None

    def update(self):
        pass

    def draw(self):
        # 그림은 입구가 오른쪽 -> 보스가 왼쪽을 보면(입구가 왼쪽) 뒤집음
        img = Dustpan.image
        img.composite_draw(0, 'h' if self.face < 0 else '', camera.to_screen(self.x), config.ROAD_Y + img.h / 2)

    def get_bb(self):
        hw = config.DUSTPAN_W / 2
        return self.x - hw, config.ROAD_Y, self.x + hw, config.ROAD_Y + config.DUSTPAN_H

    def on_hit_box(self):
        self.caught = True

    def stop_fx(self):
        if self.pull_fx is not None and self.pull_fx in game_world.objects[game_world.LAYER_ITEM]:
            game_world.remove_object(self.pull_fx)
        self.pull_fx = None

    def handle_collision(self, group, other):
        pass


class Shockwave:
    # 찍은 자리에서 바닥을 따라 한쪽으로 가는 충격파, 무대 끝에서 사라짐
    def __init__(self, x, direction):
        self.x = x
        self.dir = direction
        self.from_x = x - direction     # 진행 방향으로 튕김
        self.knock_vx = config.BOSS_KNOCK_VX
        self.armed = True
        self.fx = spawn_fx('shockwave', x, config.ROAD_Y, flip=direction < 0, layer=game_world.LAYER_ITEM)

    def update(self):
        self.x += self.dir * config.WAVE_SPEED * game_framework.frame_time
        if self.fx is not None:
            self.fx.x = self.x
        if self.x < config.PLAY_LEFT - config.WAVE_W or self.x > config.BOSS_STAGE_RIGHT + config.WAVE_W:
            self.remove()

    def remove(self):
        if self.fx is not None and self.fx in game_world.objects[game_world.LAYER_ITEM]:
            game_world.remove_object(self.fx)
        if self in game_world.objects[game_world.LAYER_ITEM]:
            game_world.remove_object(self)

    def draw(self):
        if self.fx is None:     # 효과가 아직 없으면 임시 흙덩이
            parts.image('park_tint').opacify(0.8)
            l, b, r, t = self.get_bb()
            parts.image('park_tint').draw(camera.to_screen(self.x), (b + t) / 2, r - l, t - b)
            parts.image('park_tint').opacify(1)

    def get_bb(self):
        hw = config.WAVE_W / 2
        return self.x - hw, config.ROAD_Y, self.x + hw, config.ROAD_Y + config.WAVE_H

    def on_hit_box(self):
        pass

    def handle_collision(self, group, other):
        pass


class BossHpBar:
    # 플레이 칸 오른쪽 위 체력바 (화면 좌표): 등장하는 동안 차오름, 줄어든 칸은 잠깐 하얗게, 2페이즈에 틀 깜빡임
    def __init__(self, boss):
        self.frame = load_image(art('resource/parts/boss_hp_frame.png'))
        self.cell = load_image(art('resource/parts/boss_hp_cell.png'))
        self.boss = boss
        self.shown = boss.hp        # 화면에 남아 있는 칸 (줄어든 칸은 BOSS_HP_FLASH 동안 하얗게)
        self.flash = 0.0
        self.time = 0.0

    def update(self):
        dt = game_framework.frame_time
        self.time += dt
        self.flash = max(self.flash - dt, 0)
        if self.boss.hp < self.shown and self.flash <= 0:
            self.flash = config.BOSS_HP_FLASH
            self.shown -= 1

    def draw(self):
        b = self.boss
        if b.phase == 2 and b.state != 'down' and int(self.time / config.BOSS_HP_BLINK) % 2 == 1:
            self.frame.opacify(0.55)
        self.frame.draw(config.BOSS_HP_X, config.BOSS_HP_Y)
        self.frame.opacify(1)
        n = self.shown
        if b.state == 'intro':
            n = min(n, int(b.time / config.BOSS_INTRO_TIME * config.BOSS_HP))
        for i in range(n):
            x = config.BOSS_HP_X + config.BOSS_HP_CELL_X0 + config.BOSS_HP_CELL_GAP * i
            self.cell.draw(x, config.BOSS_HP_Y)
            if i == n - 1 and self.flash > 0:
                SDL_SetTextureBlendMode(self.cell.texture, SDL_BLENDMODE_ADD)
                self.cell.draw(x, config.BOSS_HP_Y)
                self.cell.draw(x, config.BOSS_HP_Y)
                SDL_SetTextureBlendMode(self.cell.texture, SDL_BLENDMODE_BLEND)

    def get_bb(self):
        pass

    def handle_collision(self, group, other):
        pass


class WinText:
    # 보스를 이겼을 때 화면 가운데 "+4시간", 끝에 흐려짐
    def __init__(self):
        self.image = load_image(art('resource/ui_plus4h.png'))
        self.time = 0.0

    def update(self):
        self.time += game_framework.frame_time

    def draw(self):
        left = config.WIN_TEXT_TIME - self.time
        self.image.opacify(min(max(left / config.WIN_FADE_TIME, 0), 1))
        self.image.draw((config.PLAY_LEFT + config.PLAY_RIGHT) / 2, (config.PLAY_BOTTOM + config.PLAY_TOP) / 2 + 60)
        self.image.opacify(1)

    def get_bb(self):
        pass

    def handle_collision(self, group, other):
        pass
