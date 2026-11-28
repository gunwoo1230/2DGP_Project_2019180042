# 보스 환경미화원: 등장 -> 숨 고르기 -> (걷기) -> 패턴(예고 -> 공격 -> 빈틈) 반복, 체력 8, 4 이하에서 화남 -> 2페이즈
# 패턴: 쓸기(뒤로 물러나 피함, 11/27), 쓰레받기(끌어당김, 반대쪽으로 걸어 버팀), 내려찍기(충격파를 점프로 넘음)
# 공격 판정은 AttackZone·Dustpan·Shockwave ('box:attack' 그룹), 몸은 'box:boss' (몸통박치기만 받음)
import json
import math
import os
import random

from pico2d import SDL_BLENDMODE_ADD, SDL_BLENDMODE_BLEND, SDL_SetTextureBlendMode, load_font, load_image
from sdl2 import SDL_SetTextureColorMod

import camera
import config
import game_framework
import game_world
import parts
from fx_sheet import FxPlayer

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
    # 보스 그림을 BOSS_DRAW_DY만큼 내려 그리므로 보스 효과도 같이 내림 (판정은 그대로)
    if config.EFFECTS and os.path.exists(f'resource/fx/{name}.json'):
        fx = FxPlayer(name, x, y + config.BOSS_DRAW_DY, config.FX_SCALE if scale is None else scale, flip=flip)
        game_world.add_object(fx, layer)
        return fx
    return None


class Sheet:
    # parts/boss.png + boss.json (tools/pixelart/make_boss_px.py가 PixelLab 그림으로 만듦)
    # 한 줄 = 한 동작, 왼쪽을 봄, 장마다 패턴 단계(steps: telegraph / active / recover)
    # 그림이 아직 없는 동작(angry)은 Boss.pose가 다른 동작으로 대신
    image = None
    glow_image = None
    info = None
    STEP_KEY = {'tele': 'telegraph', 'active': 'active', 'recover': 'recover'}

    @classmethod
    def load(cls):
        if cls.image is None:
            cls.image = load_image('resource/parts/boss.png')
            cls.glow_image = load_image('resource/parts/boss_glow.png')     # 같은 배치의 흰 실루엣 (예고 테두리 빛)
            with open('resource/parts/boss.json', encoding='utf-8') as f:
                cls.info = json.load(f)

    @classmethod
    def has(cls, anim):
        return anim in cls.info['anims']

    @classmethod
    def frames(cls, anim):
        return cls.info['anims'][anim]['frames']

    @classmethod
    def fps(cls, anim):
        return cls.info['anims'][anim]['fps']

    @classmethod
    def step_frames(cls, anim, step):
        # 그 단계에 쓰는 장 번호 목록
        steps = cls.info['anims'][anim]['steps']
        return [i for i, s in enumerate(steps) if s == cls.STEP_KEY[step]]

    @classmethod
    def draw(cls, anim, frame, x, y, flip, white=0.0, glow=0.0):
        # (x, y) = 발 가운데 (화면 좌표), flip이면 오른쪽을 봄, white = 하얗게 덧그리는 세기 (0 ~ 1)
        # glow = 테두리 빛 세기 (0 ~ 1): 흰 실루엣(boss_glow.png)을 빛 색으로 둘레에 그린 뒤 그 위에 원래 그림
        a = cls.info['anims'][anim]
        w, h = cls.info['cell']
        ax, ay = cls.info['anchor']
        left = (int(frame) % a['frames']) * w
        bottom = cls.image.h - (a['row'] + 1) * h
        cx, cy = x + (w / 2 - ax) * (-1 if flip else 1), y + h / 2 - ay
        args = (left, bottom, w, h, 0, 'h' if flip else '', cx, cy, w, h)
        if glow > 0:
            # 흰 실루엣에 빛 색을 입혀 8방향으로 BOSS_TELE_GLOW_PX 밀어 그림 -> 원래 그림 둘레에 빛 테두리
            g, d = cls.glow_image, config.BOSS_TELE_GLOW_PX
            SDL_SetTextureColorMod(g.texture, *config.BOSS_TELE_GLOW_COLOR)
            g.opacify(min(glow, 1))
            for ox, oy in ((d, 0), (-d, 0), (0, d), (0, -d), (d, d), (-d, d), (d, -d), (-d, -d)):
                g.clip_composite_draw(left, bottom, w, h, 0, args[5], cx + ox, cy + oy, w, h)
            g.opacify(1)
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
            active += config.SLAM_BOSS_REPEAT_GAP      # 2페이즈: 한 번 더 찍음 (찍는 순간이 공격 끝보다 앞이라 판정 시간도 들어감)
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
            # 머리의 화남 표시·김·스트레스 선 (반복이라 화남이 끝나면 지움)
            self.angry_fx = spawn_fx('boss-angry', self.x, config.ROAD_Y + config.BOSS_ANGRY_FX_DY, flip=self.face < 0)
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
        # 쓰레받기 입구 앞에서 먼지가 입구 쪽으로 빨려 들어감 (그림에는 빨아들이는 느낌이 없음)
        mouth = self.pan.x + self.pan.face * (config.DUSTPAN_W / 2 + config.PULL_FX_DX)
        self.pan.pull_fx = spawn_fx('pull-dust', mouth, config.ROAD_Y, flip=self.pan.face > 0,
                                    layer=game_world.LAYER_ITEM)

    def dustpan_active_do(self):
        # 박스가 쓰레받기 쪽으로 끌림 (박스 update가 씀), 담기면 바로 빈틈으로
        if self.pan.caught:
            self.end_step()
            return
        self.box.pull_vx = math.copysign(self.p('PULL_SPEED'), self.pan.x - self.box.x)

    def dustpan_active_end(self):
        self.pan.armed = False
        self.pan.stop_fx()
        self.box.pull_vx = 0.0

    def dustpan_recover_end(self):
        self.drop_pan()

    # 내려찍기: 찍는 순간(공격 마지막 장) 그 자리 판정 + 양옆 충격파, 2페이즈는 REPEAT_GAP 뒤 한 번 더
    def slam_strike_time(self):
        # 공격 단계 안에서 처음 찍는 순간 = 공격 장 중 마지막 장이 시작될 때
        fr = Sheet.step_frames('slam', 'active')
        return self.p('SLAM_BOSS_TIMES')[1] * (len(fr) - 1) / len(fr)

    def slam_active_do(self):
        t1 = self.slam_strike_time()
        if self.slam_count == 0 and self.step_time >= t1:
            self.strike()
        elif self.phase == 2 and self.slam_count == 1 and self.step_time >= t1 + config.SLAM_BOSS_REPEAT_GAP:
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
    def step_frame(self):
        # 패턴 단계의 장: 단계 시간을 그 단계의 장 수로 나눠 차례로
        fr = Sheet.step_frames(self.state, self.step)
        if self.state == 'dustpan' and self.step == 'active':
            # 끌어당기는 동안 공격 장 반복
            return fr[int(self.step_time * Sheet.fps('dustpan')) % len(fr)]
        if self.state == 'slam' and self.step == 'active':
            return self.slam_frame(fr)
        k = self.step_time / max(self.times()[self.step], 1e-6)
        return fr[min(int(k * len(fr)), len(fr) - 1)]

    def slam_frame(self, fr):
        # 공격 장은 1페이즈 공격 시간 동안 차례로, 마지막 장(찍음)이 찍는 순간
        # 2페이즈 두 번째 찍기: 다시 들어 올린 뒤(예고 장) 같은 장들을 한 번 더, 찍는 순간이 REPEAT_GAP 뒤
        base = self.p('SLAM_BOSS_TIMES')[1]
        t = self.step_time
        if self.phase == 2:
            again = config.SLAM_BOSS_REPEAT_GAP     # 두 번째 공격 장들이 시작하는 시각
            if t >= again:
                t -= again
            elif t >= self.slam_strike_time() + config.SLAM_HIT_TIME:
                return Sheet.step_frames('slam', 'tele')[-1]
        return fr[min(int(t / base * len(fr)), len(fr) - 1)]

    def pose(self):
        # (동작, 장, 좌우 떨림 px)
        t = self.time
        if self.state == 'down':
            a, b = config.BOSS_DOWN_STEPS
            return 'down', 0 if t < a else 1 if t < b else 2, 0
        if self.stagger > 0:
            # 맞음: 휘청 시간 동안 한 번 재생
            n = Sheet.frames('hit')
            k = (config.BOSS_STAGGER_TIME - self.stagger) / config.BOSS_STAGGER_TIME
            return 'hit', min(int(k * n), n - 1), 0
        if self.state in ('intro', 'walk'):
            return 'walk', t * Sheet.fps('walk'), 0
        if self.state == 'angry':
            if Sheet.has('angry'):
                return 'angry', t * Sheet.fps('angry'), 0
            # 화남 그림이 아직 없음: 숨 고르기를 빠르게 + 부르르 떨림 (boss-angry 김 효과는 do_idle에서)
            return 'idle', t * config.BOSS_ANGRY_FPS, config.BOSS_ANGRY_SHAKE * (1 if int(t * 30) % 2 else -1)
        if self.state in ('idle', 'wait'):
            return 'idle', t * Sheet.fps('idle'), 0
        shake = 0
        if self.step == 'tele':
            # 힘을 모음: 공격이 가까울수록 크게 부르르
            lo, hi = config.BOSS_TELE_SHAKE
            amp = lo if self.tele_ratio() < 0.5 else hi
            shake = amp * (1 if int(self.step_time * 30) % 2 else -1)
        elif self.state == 'dustpan' and self.step == 'active':
            shake = config.DUSTPAN_SHAKE * (1 if int(self.step_time * 30) % 2 else -1)    # 쓸어 담느라 들썩임
        return self.state, self.step_frame(), shake

    def tele_ratio(self):
        # 예고가 얼마나 지났는지 (0 ~ 1)
        return min(self.step_time / max(self.times()['tele'], 1e-6), 1)

    def tele_glow(self):
        # 예고 중 테두리 빛: 점점 밝아지며 반짝반짝 (0이면 안 그림)
        if self.step != 'tele':
            return 0.0
        lo, hi = config.BOSS_TELE_GLOW
        base = lo + (hi - lo) * self.tele_ratio()
        twinkle = 0.5 + 0.5 * math.sin(self.step_time * config.BOSS_TELE_TWINKLE)
        return base * (0.6 + 0.4 * twinkle)

    def draw(self):
        anim, frame, shake = self.pose()
        white = 0.0
        if self.invincible > 0 and self.state != 'angry' and int(self.invincible / config.BOSS_FLASH_STEP) % 2 == 0:
            white = 0.8
        x = camera.to_screen(self.x)
        ground = config.ROAD_Y + config.BOSS_DRAW_DY     # 그림만 내림 (발판·판정은 ROAD_Y)
        Sheet.draw(anim, frame, x + shake, ground, self.face > 0, white, self.tele_glow())
        if self.step == 'tele':
            parts.draw_bottom_center('alert', x, ground + config.BOSS_HEAD_H + config.ALERT_GAP)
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
    # 쓰레받기 판정 (입구가 박스 쪽), 공격 단계(armed)에만 판정, 박스가 닿으면 담김
    # 그림은 따로 없음: 보스 그림이 발 앞에 쓰레받기를 놓음 (DUSTPAN_OFFSET = 그 자리)
    def __init__(self, x, face, boss):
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
        pass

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
        self.frame = load_image('resource/parts/boss_hp_frame.png')
        self.cell = load_image('resource/parts/boss_hp_cell.png')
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
        self.image = load_image('resource/ui_plus4h.png')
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
