# 레벨: 타일 목록으로 발판과 그릴 것을 만듦
import random

from pico2d import draw_line

import camera
import config
import parts
from map_data import BOSS_ARENA, difficulty
from tiles import Platform, build_tile, climb_x, draw_rope, draw_tile, load_images, make_platforms


class Level:
    def __init__(self, tile_names, chunks, rng, layout=None):
        load_images()
        self.load(tile_names, chunks, rng, layout)

    def load(self, tile_names, chunks, rng, layout=None):
        # 레벨 교체 (박스가 이 객체를 들고 있으므로 내용만 바꿈), 난수로 타일마다 양식·창문을 정함
        # layout: 손으로 짠 고정 배치 (없으면 None)
        self.names = tile_names
        self.layout = layout
        self.chunks = chunks    # 조각 범위 (첫 타일 번호, 마지막 타일 번호)
        # (만든 타일, 왼쪽 끝 월드 x)
        self.tiles = [(build_tile(name, rng, close=layout is None), config.MAP_LEFT + config.TILE_W * i)
                      for i, name in enumerate(tile_names)]
        self.right = config.MAP_LEFT + config.TILE_W * len(tile_names)
        # 맵 왼쪽 끝: 낮 맵(밤 맵·보스 무대 말고)은 첫 칸 왼쪽에 분리수거장 자리를 늘림 (음수 x, 타일 번호는 그대로)
        self.has_yard = layout is None and tile_names != BOSS_ARENA
        self.left = config.MAP_LEFT - (config.INTRO_YARD_W if self.has_yard else 0)
        if tile_names == BOSS_ARENA:
            self.right = config.BOSS_STAGE_RIGHT    # 보스 무대는 한 화면 (카메라 고정)
        # 빨랫줄 발판 (두 타일에 걸침), 모든 타일을 만든 뒤 같은 난수로 정함
        self.lines = self.make_lines(rng)
        self.laundry = [self.hang_laundry(line) for line in self.lines]
        # 타일의 발판을 왼쪽 끝만큼 옮겨 월드 좌표로
        self.platforms = [Platform(kind, x0 + left, y0, x1 + left, y1)
                          for tile, left in self.tiles
                          for kind, x0, y0, x1, y1 in tile['platforms']] + self.lines
        if self.has_yard:
            # 분리수거장 자리도 도로 (없으면 박스가 그 위에서 서 있지 못하고 떨어지는 상태로 미끄러짐)
            self.platforms.append(Platform('road', self.left, config.ROAD_Y, config.MAP_LEFT, config.ROAD_Y))
        # 빨랫줄 다음, 같은 난수로 방해 요소 -> 테이프 자리 (같은 시드면 같은 자리)
        self.hazards = self.place_hazards(rng)
        self.tapes = self.place_tapes(rng)

    def make_lines(self, rng):
        # 이웃한 두 건물의 창틀을 잇는 빨랫줄: gap 앞은 항상, 그 밖은 가끔
        # 앞 건물 마지막 창틀 오른쪽 끝 -> 다음 건물 첫 창틀 왼쪽 끝
        lines = []
        for (prev, prev_left), (tile, left) in zip(self.tiles, self.tiles[1:]):
            hang = tile['name'] == 'gap' or (prev['name'] in config.LINE_FROM and tile['name'] in config.LINE_TO
                                             and rng.random() < config.CLOTHESLINE_CHANCE)
            if hang:
                px, py = prev['windows'][-1]
                nx, ny = tile['windows'][0]
                lines.append(Platform('line', prev_left + px + config.WINDOW_W, py, left + nx, ny))
                self.remove_line_pegs(tile)
        return lines

    @staticmethod
    def hang_laundry(line):
        # 빨랫줄마다 빨래 [(줄 위 비율, 빨래 번호)]: 맵 난수와 따로 (줄 자리로 정함 -> 같은 시드면 같은 맵·같은 빨래)
        r = random.Random(round(line.x0) * 7919 + round(line.y0))
        length = line.x1 - line.x0
        n = max(1, int((length - 2 * config.LAUNDRY_MARGIN) // config.LAUNDRY_GAP) + 1)
        out = []
        last = None
        for k in range(n):
            x = config.LAUNDRY_MARGIN + (length - 2 * config.LAUNDRY_MARGIN) * (k + 0.5) / n
            x += r.uniform(-config.LAUNDRY_JITTER, config.LAUNDRY_JITTER)
            i = r.choice([j for j in range(4) if j != last])
            last = i
            out.append((x / length, i))
        return out

    def place_hazards(self, rng):
        # 타일마다 방해 요소 목록 [('window', 창문 번호) / ('puddle', 타일 안 x)], 조각이 없는 맵(보스 무대)은 없음
        # 첫 건물 몇 채는 없고, 바로 앞 타일과 같은 종류로 시작하지 않음
        # 어려움 구간은 HAZARD_DOUBLE_CHANCE로 다른 종류가 하나 더 (창문 + 물웅덩이, 11/30)
        hazards = [[] for _ in self.tiles]
        if rng is None or self.layout is not None:     # 보스 무대·밤 맵에는 없음
            return hazards
        prev_kind = None
        for i, (tile, left) in enumerate(self.tiles):
            kind = None
            # 앞 조건이 거짓이면 난수를 쓰지 않음 (참고 구현과 같은 난수 순서)
            if i > config.HAZARD_FREE and tile['name'] != 'start'                     and rng.random() < config.HAZARD_CHANCE[difficulty(i - 1)]:
                kind = rng.choice([k for k in ('window', 'puddle') if k != prev_kind])
                kinds = [kind]
                if difficulty(i - 1) == 2 and rng.random() < config.HAZARD_DOUBLE_CHANCE:
                    kinds.append('puddle' if kind == 'window' else 'window')
                # 창문은 점프로 건너뛸 수 있는 자리에만 (11/30), 그런 창문이 없으면 물웅덩이로 (이미 있으면 하나만)
                spots = self.live_window_spots(i)
                if 'window' in kinds and not spots:
                    kinds = ['puddle']
                for k in kinds:
                    if k == 'window':
                        hazards[i].append(('window', rng.choice(spots)))
                    else:
                        hazards[i].append(('puddle', self.puddle_x(tile['name'], rng)))
            prev_kind = kind
        return hazards

    def live_window_spots(self, i):
        # 살아 있는 창문이 될 수 있는 창문 번호: 앞 창틀에서 점프로 건너뛸 수 있는 창문만 (11/30)
        # 가운데 창문 (한 건물 안 창틀 간격 WINDOW_GAP_MAX 이하), 빨랫줄이 닿는 첫 창문, 빨랫줄이 떠나는 마지막 창문
        # 건물 사이는 120px 넘게 비어 빨랫줄 없이는 첫째·마지막 창문을 건너뛸 수 없음
        tile, left = self.tiles[i]
        windows = tile['windows']
        spots = list(range(1, len(windows) - 1))
        if not windows:
            return spots
        ends = {round(line.x1) for line in self.lines} | {round(line.x0) for line in self.lines}
        if round(left + windows[0][0]) in ends:
            spots.insert(0, 0)
        if len(windows) > 1 and round(left + windows[-1][0] + config.WINDOW_W) in ends:
            spots.append(len(windows) - 1)
        return spots

    @staticmethod
    def puddle_x(name, rng):
        # 물웅덩이 왼쪽 끝 x (타일 안): 오르는 곳에서 PUDDLE_CLIMB_GAP 이상 떨어진 자리 중 하나
        lo = config.PUDDLE_EDGE
        hi = config.TILE_W - config.PUDDLE_EDGE - config.PUDDLE_W
        climb = climb_x(name)
        if climb is None:
            return rng.choice(range(lo, hi + 1))
        a, b = climb[0] - config.PUDDLE_CLIMB_GAP, climb[1] + config.PUDDLE_CLIMB_GAP
        return rng.choice([x for x in range(lo, hi + 1) if x + config.PUDDLE_W <= a or x >= b])

    def place_tapes(self, rng):
        # 조각마다 테이프 1개 (월드 x, 발 높이 y): 층을 가중치로 고른 뒤 그 층 자리 중 하나
        # 지붕 = 지붕·가속 지붕 발판 위 아무 x, 창틀 층 = 살아 있지 않은 창틀 가운데·빨랫줄 가운데
        tapes = []
        if rng is None or self.layout is not None:     # 보스 무대·밤 맵에는 없음
            return tapes
        for first, last in self.chunks:
            spots = {'roof': [], 'ledge': []}
            for i in range(first, last + 1):
                tile, left = self.tiles[i]
                for kind, x0, y0, x1, y1 in tile['platforms']:
                    if kind in ('roof', 'accel'):
                        spots['roof'].append(Platform(kind, left + x0, y0, left + x1, y1))
                for j, (x, y) in enumerate(tile['windows']):
                    if ('window', j) not in self.hazards[i]:
                        spots['ledge'].append((left + x + config.WINDOW_W / 2, y))
            # 빨랫줄은 왼쪽 끝이 있는 타일의 조각에 속함
            for line in self.lines:
                if first <= self.tile_index(line.x0) <= last:
                    spots['ledge'].append(((line.x0 + line.x1) / 2, (line.y0 + line.y1) / 2))
            # 후보 층이 하나여도 choices를 씀 (참고 구현과 같은 난수 순서)
            floors = [floor for floor in ('roof', 'ledge') if spots[floor]]
            floor = rng.choices(floors, weights=[config.TAPE_FLOOR_WEIGHT[f] for f in floors])[0]
            spot = rng.choice(spots[floor])
            if floor == 'roof':
                x = rng.uniform(spot.x0 + config.TAPE_ROOF_INSET, spot.x1 - config.TAPE_ROOF_INSET)
                tapes.append((x, spot.surface_y(x)))     # 가속 지붕은 경사 높이
            else:
                tapes.append(spot)
        return tapes

    @staticmethod
    def remove_line_pegs(tile):
        # 빨랫줄이 배수관 앞 틈을 지나면 줄 높이(창틀 높이 범위)의 받침을 뺌 (줄이 대신함)
        low, high = min(config.WINDOW_YS), max(config.WINDOW_YS)
        if tile['name'] == 'pipe':
            tile['pegs'] = [peg for peg in tile['pegs'] if not low <= peg[1] <= high]
            make_platforms(tile)

    def update(self):
        pass

    def draw(self):
        if self.has_yard:
            self.draw_yard()
        for tile, left in self.tiles:
            # 타일 양쪽 끝이 모두 화면 밖이면 건너뜀
            if camera.to_screen(left + config.TILE_W) >= -config.DRAW_MARGIN \
                    and camera.to_screen(left) <= config.SCREEN_W + config.DRAW_MARGIN:
                draw_tile(tile, left)
        self.draw_lines()
        if self.layout is not None:
            self.draw_night()

    def draw_night(self):
        # 밤 맵: 어두운 판 -> 모든 창문에 불 (창틀은 어둡게 다시 그림), 방해물·박스는 그 위 레이어
        parts.fill_rect(config.PLAY_LEFT, config.PLAY_BOTTOM, config.PLAY_RIGHT, config.PLAY_TOP, config.NIGHT_TINT)
        for tile, left in self.tiles:
            for x, y in tile['windows']:
                if camera.visible(left + x) or camera.visible(left + x + config.WINDOW_W):
                    sx = camera.to_screen(left + x)
                    parts.draw_window('window_lit', sx, y)
                    parts.draw_sill(sx, y, config.NIGHT_SILL_TINT)

    def draw_yard(self):
        # 첫 칸 왼쪽 땅: 도로만, 분리수거장 그림(bg_yard.png)이 있으면 그 위에 (왼쪽 끝 = 맵 왼쪽 끝, 아랫변 = 도로)
        road = parts.image('road')
        for left in range(self.left, config.MAP_LEFT, road.w):
            sx = camera.to_screen(left)
            if sx + road.w >= -config.DRAW_MARGIN and sx <= config.SCREEN_W + config.DRAW_MARGIN:
                road.draw(sx + road.w / 2, config.ROAD_Y - road.h / 2)
        if parts.exists('bg_yard'):
            parts.draw_top_left('bg_yard', camera.to_screen(self.left), config.ROAD_Y + parts.image('bg_yard').h)

    def draw_lines(self):
        # 빨랫줄은 두 타일에 걸치므로 타일을 다 그린 뒤 따로, 두 끝이 모두 화면 한쪽 밖이면 건너뜀
        for line, laundry in zip(self.lines, self.laundry):
            x0, x1 = camera.to_screen(line.x0), camera.to_screen(line.x1)
            if x1 < -config.DRAW_MARGIN or x0 > config.SCREEN_W + config.DRAW_MARGIN:
                continue
            draw_rope(x0, line.y0, x1, line.y1, laundry)

    def draw_debug(self):
        # F1: 발판 윗면 선 (빨강, 가속 지붕·빨랫줄은 주황)
        for p in self.platforms:
            color = (255, 140, 0) if p.kind in config.ACCEL_RATES else (255, 0, 0)
            draw_line(camera.to_screen(p.x0), p.y0, camera.to_screen(p.x1), p.y1, *color)
        if self.layout is not None:
            # 밤 맵: 층 경계선 (창틀 층·지붕 층 최소 높이)
            for y in config.FLOOR_YS[1:]:
                draw_line(config.PLAY_LEFT, y, config.PLAY_RIGHT, y, 80, 200, 255)

    def tile_index(self, x):
        # x가 속한 타일 번호 (시작 칸 = 0)
        i = int((x - config.MAP_LEFT) // config.TILE_W)
        return min(max(i, 0), len(self.tiles) - 1)

    def end_x(self):
        # 밤 끝 x: 마지막 건물 벽 오른쪽 끝 (벽이 없으면 맵 오른쪽 끝)
        tile, left = self.tiles[-1]
        return left + tile['walls'][0][1] if tile['walls'] else self.right

    def next_tile_left(self, x):
        # x가 속한 타일의 다음 타일 왼쪽 끝, 마지막 타일이면 None
        i = int((x - config.MAP_LEFT) // config.TILE_W) + 1
        return self.tiles[i][1] if i < len(self.tiles) else None

    def find_landing(self, prev_x, prev_y, x, y, kinds=None, ignore=None):
        # 위에서 윗면을 지나 내려온 발판 중 가장 높은 것 (경사가 있어 각 위치의 윗면과 비교)
        # kinds가 있으면 그 종류 발판에만 착지 (피격 추락은 도로만), ignore = 아래 점프로 뚫고 있는 발판
        hits = [p for p in self.platforms
                if (kinds is None or p.kind in kinds) and p is not ignore
                and p.covers(x) and prev_y >= p.surface_y(prev_x) and p.surface_y(x) > y]
        return max(hits, key=lambda p: p.surface_y(x), default=None)

    def find_ground(self, x, y, ignore=None):
        # 발밑에 붙을 수 있는 발판 중 가장 높은 것 (ignore = 아래 점프로 뚫고 있는 발판)
        hits = [p for p in self.platforms
                if p is not ignore and p.covers(x) and abs(p.surface_y(x) - y) <= config.SNAP]
        return max(hits, key=lambda p: p.surface_y(x), default=None)

    def get_bb(self):
        pass

    def handle_collision(self, group, other):
        pass
