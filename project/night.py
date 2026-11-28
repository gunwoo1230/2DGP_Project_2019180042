# 밤 방해물: 취객(도로), 고양이(창틀), 택배 드론(지붕) — 걸리면 바로 게임 오버
# 지금은 그림 없이 단색 사각형 하나 (크기·색·기준점은 config.py, 진짜 그림이 오면 draw만 바꿈)
import camera
import config
import day
import game_framework
import game_world
import hazard
import parts
from box import floor_of
from tiles import Platform

FLOORS = {'drunk': 0, 'cat': 1, 'drone': 2}     # 방해물이 맡은 층 (box.floor_of 번호)
FLOOR_NAMES = ('도로', '창틀', '지붕')


def check_layout(level):
    # 배치 규칙: 한 건물에 2개 이하, 같은 층에 2개 없음, 방해물이 없는 층이 하나 이상
    name = level.layout['name']
    for i, spots in level.layout['hazards'].items():
        kinds = [kind for kind, _ in spots]
        assert 0 < i < len(level.tiles), f'밤 맵 {name} 타일 {i}: 맵 밖'
        assert all(kind in FLOORS for kind in kinds), f'밤 맵 {name} 타일 {i}: 모르는 방해물 {kinds}'
        floors = [FLOORS[kind] for kind in kinds]
        assert len(kinds) <= 2, f'밤 맵 {name} 타일 {i}: 방해물 {len(kinds)}개 (2개까지)'
        assert len(set(floors)) == len(floors), f'밤 맵 {name} 타일 {i}: 같은 층에 방해물 2개 {kinds}'
        assert len(floors) < len(FLOOR_NAMES), f'밤 맵 {name} 타일 {i}: 지나갈 층이 없음'


def spawn(level, box):
    # 밤 맵 배치대로 방해물을 만들어 LAYER_ITEM에 넣음
    for i, spots in level.layout['hazards'].items():
        tile, left = level.tiles[i]
        for kind, value in spots:
            if kind == 'drunk':
                obj = Drunk(left, value, box)
            elif kind == 'cat':
                obj = Cat(left, tile, value['window'], box)
            else:
                obj = Drone(left, tile, value['x'], box)
            game_world.add_object(obj, game_world.LAYER_ITEM)
            game_world.add_collision_pair('box:night', None, obj)


def moving():
    # 방해물이 움직이는지: 방해 요소가 켜져 있고(H) 밤 진행·밤 끝 중 (패배하면 그 자리에 멈춤)
    return hazard.enabled and day.phase in ('night', 'night_end')


def judging():
    # 걸리는지 판정: 방해 요소가 켜져 있고 밤 진행 중일 때만
    return hazard.enabled and day.phase == 'night'


def lose(obj, box):
    # 방해물에 걸림: 박스·방해물이 그 자리에서 멈추고 패배 문구 (play_mode가 NIGHT_LOSE_TIME 뒤 처음부터)
    day.phase = 'night_lose'
    day.timer = 0.0
    day.lose_text = obj.lose_text
    box.freeze()


def draw_world_rect(left, bottom, right, top, color):
    # 월드 좌표 사각형을 화면에, 화면 밖이면 건너뜀
    if camera.to_screen(right) < -config.DRAW_MARGIN or camera.to_screen(left) > config.SCREEN_W + config.DRAW_MARGIN:
        return
    parts.fill_rect(camera.to_screen(left), bottom, camera.to_screen(right), top, color)


class Drunk:
    # 취객 (1층 도로): 정해진 구간을 배회, 몸이 닿으면 밟힘
    lose_text = '취객에게 밟혔다!'

    def __init__(self, left, data, box):
        self.x = left + data['x_start']     # 발 가운데 월드 x
        self.x_min, self.x_max = left + data['x_min'], left + data['x_max']
        self.dir = data['dir']
        self.pause = 0.0        # 끝에 닿은 뒤 남은 멈춤 시간
        self.box = box

    def update(self):
        # 구간 끝에 닿으면 DRUNK_TURN_PAUSE 멈췄다가 돌아섬
        if not moving():
            return
        dt = game_framework.frame_time
        if self.pause > 0:
            self.pause -= dt
            return
        self.x += self.dir * config.DRUNK_SPEED * dt
        if (self.dir > 0 and self.x >= self.x_max) or (self.dir < 0 and self.x <= self.x_min):
            self.x = min(max(self.x, self.x_min), self.x_max)
            self.dir = -self.dir
            self.pause = config.DRUNK_TURN_PAUSE

    def draw(self):
        draw_world_rect(*self.get_bb(), config.DRUNK_COLOR)

    def get_bb(self):
        half = config.DRUNK_BB_W / 2
        return self.x - half, config.ROAD_Y, self.x + half, config.ROAD_Y + config.DRUNK_BB_H

    def handle_collision(self, group, other):
        # 몸끼리 겹치면 (층 검사 없음: 위에서 떨어지거나 300 받침 위에 있어도)
        if judging():
            lose(self, other)


class Cat:
    # 고양이 (2층 창틀): 자고 있다가 2층 높이에서 한 칸 안으로 오면 덮침
    lose_text = '고양이 집이 되었다!'

    def __init__(self, left, tile, window, box):
        wx, wy = tile['windows'][min(window, len(tile['windows']) - 1)]
        self.x = left + wx + config.WINDOW_W / 2    # 창틀 가운데 월드 x
        self.y = wy                                 # 앉은 창틀 윗면
        self.box = box

    def update(self):
        pass

    def draw(self):
        half = config.CAT_W / 2
        draw_world_rect(self.x - half, self.y, self.x + half, self.y + config.CAT_H, config.CAT_COLOR)

    def get_bb(self):
        # 판정 범위: 가운데에서 CAT_RANGE 안, 2층 높이 띠
        return self.x - config.CAT_RANGE, config.LEDGE_FLOOR_Y, self.x + config.CAT_RANGE, config.ROOF_Y - 1

    def handle_collision(self, group, other):
        # 박스 가까운 쪽 끝이 범위 안이고 발이 2층 높이 (창틀·빨랫줄·390·480 받침, 창틀에서 점프 중 포함)
        if judging() and floor_of(other.y) == 1:
            lose(self, other)


class Drone:
    # 택배 드론 (3층 지붕): 정해진 자리에 떠서 아래로 고정 불빛, 지붕 층에서 불빛에 들어오면 집어 감
    lose_text = '택배로 실려 갔다!'

    def __init__(self, left, tile, x, box):
        roof = Platform(*tile['roof'])      # 타일 안 좌표
        half = config.DRONE_LIGHT_W / 2
        self.x = left + x                   # 가운데 월드 x
        self.y = roof.surface_y(x) + config.DRONE_HEIGHT    # 드론 아랫변
        # 불빛 아랫변 = 불빛 가로 범위에서 가장 낮은 지붕 (가속 지붕은 경사, 지붕 밖은 가까운 끝 높이)
        self.light_bottom = min(roof.surface_y(x - half), roof.surface_y(x + half))
        self.box = box

    def update(self):
        pass

    def draw(self):
        draw_world_rect(*self.get_bb(), config.DRONE_LIGHT_COLOR)
        half = config.DRONE_W / 2
        draw_world_rect(self.x - half, self.y, self.x + half, self.y + config.DRONE_H, config.DRONE_COLOR)

    def get_bb(self):
        # 판정 = 불빛 사각형
        half = config.DRONE_LIGHT_W / 2
        return self.x - half, self.light_bottom, self.x + half, self.y

    def handle_collision(self, group, other):
        # 불빛과 겹치고 발이 지붕 층 (공중이어도: 점프로 넘을 수 없음)
        if judging() and floor_of(other.y) == 2:
            lose(self, other)
