# 건물 타일: 타일 정의, 발판, 타일 그리기
import math

from pico2d import load_image

import camera
import config
import parts
from config import ROAD_Y, ROOF_Y, TILE_W

ROPE_PATH = 'resource/parts/rope.png'       # 크레용 빨랫줄 (tools/pixelart/make_props_px.py -> tools/crayon/build.py)
LAUNDRY_PATHS = [f'resource/parts/laundry_{i}.png' for i in (1, 2, 3, 4)]    # 티셔츠·양말·수건·반바지

# 건물 양식 후보 (그림만 바뀜, 발판은 같음)
WIDE_STYLES = ('wide_a', 'wide_b')
NARROW_STYLES = ('narrow_a', 'narrow_b')
ACCEL_STYLES = ('accel_a', 'accel_b')
STYLES = WIDE_STYLES + NARROW_STYLES + ACCEL_STYLES

# 양식 -> 건물 그림 (b 양식 그림이 오면 여기만 고침)
STYLE_PARTS = {'wide_a': 'building_wide_a', 'wide_b': 'building_wide_a',
               'narrow_a': 'building_narrow_a', 'narrow_b': 'building_narrow_a',
               'accel_a': 'building_accel_a', 'accel_b': 'building_accel_a'}


def roof_top_row(part):
    # 그림에서 지붕 높이(570) 줄: 평평한 지붕은 roof_top_row, 가속 지붕은 오른쪽 끝(낮은 쪽)
    info = parts.INFO[part]
    return info['roof_top_row'] if 'roof_top_row' in info else info['roof_right_top_row']


# 가속 지붕 왼쪽 높이: 그림의 왼쪽·오른쪽 지붕 줄 차이만큼 570보다 높음 (618)
_accel = parts.INFO[STYLE_PARTS['accel_a']]
ACCEL_LEFT_Y = ROOF_Y + _accel['roof_right_top_row'] - _accel['roof_left_top_row']

TILES = {
    # 'walls': 벽(건물 몸통) x 범위, 'styles': 양식 후보, 'roof': 지붕 발판 선분,
    # 'zone': 창문 구역 x 범위, 'windows': 창문 수,
    # 'pipe': 왼쪽 벽 배수관, 'pole': 왼쪽 빈터 전봇대 (타일 안 좌표)
    # 'building': 양식 대신 이 칸만 쓰는 건물 그림 (벽 폭과 같은 폭으로 그려 늘리지 않음)
    'start': {'walls': [], 'styles': (), 'roof': None, 'zone': None, 'windows': 0},
    # 보스 무대 공원 공터: 도로 발판만, 바닥 그림은 도로 대신 공원 흙길
    'park':  {'walls': [], 'styles': (), 'roof': None, 'zone': None, 'windows': 0, 'ground': 'park_ground'},
    'basic': {'walls': [(40, 560)], 'styles': WIDE_STYLES, 'roof': ('roof', 40, ROOF_Y, 560, ROOF_Y),
              'zone': (60, 540), 'windows': 3},
    'pipe':  {'walls': [(40, 560)], 'styles': WIDE_STYLES, 'roof': ('roof', 40, ROOF_Y, 560, ROOF_Y),
              'zone': (60, 540), 'windows': 3, 'pipe': True},
    'accel': {'walls': [(40, 560)], 'styles': ACCEL_STYLES, 'roof': ('accel', 40, ACCEL_LEFT_Y, 560, ROOF_Y),
              'zone': (60, 540), 'windows': 3},
    'gap':   {'walls': [(240, 560)], 'styles': NARROW_STYLES, 'roof': ('roof', 240, ROOF_Y, 560, ROOF_Y),
              'zone': (260, 540), 'windows': 2},
    'pole':  {'walls': [(200, 560)], 'styles': NARROW_STYLES, 'roof': ('roof', 200, ROOF_Y, 560, ROOF_Y),
              'zone': (220, 540), 'windows': 2, 'pole': True, 'building': 'building_narrow_pole'},
}

images = {}


class Platform:
    # 윗면이 밟히는 선분 (월드 좌표)
    def __init__(self, kind, x0, y0, x1, y1):
        self.kind = kind
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1

    def surface_y(self, x):
        # x에서의 윗면 높이, 발판 밖 x는 가까운 끝의 높이
        x = max(self.x0, min(x, self.x1))
        return self.y0 + (self.y1 - self.y0) * (x - self.x0) / (self.x1 - self.x0)

    def covers(self, x):
        # 박스 발 폭이 발판 x 범위와 겹치는지
        return x + config.FOOT_HALF >= self.x0 and x - config.FOOT_HALF <= self.x1


def load_images():
    # 리셋·재시작해도 한 번만 불러옴 (건물·창문 등 진짜 그림은 parts가 처음 그릴 때 불러옴)
    # 빨랫줄: 긴 줄 그림 한 장을 줄 길이만큼 잘라 그림, 빨래 4종
    if not images:
        images['line'] = load_image(ROPE_PATH)
        images['laundry'] = [load_image(p) for p in LAUNDRY_PATHS]


def draw_rope(x0, y0, x1, y1, laundry=()):
    # 빨랫줄 (화면 좌표, 윗면이 선분): 빨래를 먼저 매달고 줄을 그 위에 (집게가 줄에 꽂힌 듯)
    # laundry: [(줄 위 비율 0 ~ 1, 빨래 번호)], 빨래는 기울이지 않고 맨 윗줄(집게)이 줄 가운데에 오게
    image = images['line']
    for t, i in laundry:
        cloth = images['laundry'][i]
        top = y0 + (y1 - y0) * t - image.h / 2 + config.LAUNDRY_PIN_DY
        cloth.draw(x0 + (x1 - x0) * t, top - cloth.h / 2)
    # 줄: 긴 줄 그림을 선분 길이만큼 잘라 기울여 한 번에 (늘이지 않아 무늬·결이 그대로)
    length = math.hypot(x1 - x0, y1 - y0)
    rad = math.atan2(y1 - y0, x1 - x0)
    # 윗면이 선분에 오도록 가운데를 선분에서 수직 아래로 반 두께만큼
    half = image.h / 2
    cx = (x0 + x1) / 2 + math.sin(rad) * half
    cy = (y0 + y1) / 2 - math.cos(rad) * half
    w = min(length, image.w)
    image.clip_composite_draw(0, 0, round(w), image.h, rad, '', cx, cy, length, image.h)


def build_tile(name, rng, close=True):
    # 타일 하나를 만듦: 그릴 것과 발판 (타일 안 좌표), 난수는 양식·창문에 씀
    # close: 창문을 모아 배치 (낮 맵, make_windows), False면 예전 흩어 배치 (손으로 맞춘 밤 맵, spread_windows)
    tile_def = TILES[name]
    tile = {'name': name, 'style': None, 'roof': tile_def['roof'],
            'ground': tile_def.get('ground', 'road'),     # 바닥 그림 (도로 높이 그대로)
            'walls': list(tile_def['walls']),
            'windows': [],      # 창문 (왼쪽 끝 x, 창틀 y)
            'pegs': [],         # 받침·못 (x0, y, x1, 그림, 좌우 뒤집기)
            'deco': []}         # 밟지 않는 배수관·전봇대 (그림, 왼쪽 x, 윗변 y)
    if tile_def['walls']:
        tile['style'] = rng.choice(tile_def['styles'])
        tile['windows'] = (make_windows if close else spread_windows)(tile_def, rng)
    if tile_def.get('pipe'):
        add_parts(tile, *pipe_parts(tile_def['walls'][0][0]))
    if tile_def.get('pole'):
        add_parts(tile, *pole_parts())
    make_platforms(tile)
    return tile


def make_windows(tile_def, rng):
    # 낮 맵 창문 (11/30): 창틀 사이 간격은 WINDOW_GAP_MIN ~ WINDOW_GAP_MAX에서 고르고, 남는 폭으로 창문 무리 전체를 옮김
    # 자동 달리기(창틀 330px/s)로 앞 창틀에서 점프해 가운데 창문을 건너뛰고 다음 창틀에 닿을 수 있게
    # (점프 가로 약 200px: 앞 창틀 끝 -> 다음 창틀 시작이 간격 두 개 + 창문 하나 = 최대 230)
    z0, z1 = tile_def['zone']
    n = tile_def['windows']
    gaps = [rng.randint(config.WINDOW_GAP_MIN, config.WINDOW_GAP_MAX) for _ in range(n - 1)]
    x = z0 + rng.random() * ((z1 - z0) - n * config.WINDOW_W - sum(gaps))
    windows = []
    for i in range(n):
        windows.append((round(x), rng.choice(config.WINDOW_YS)))
        if i < n - 1:
            x += config.WINDOW_W + gaps[i]
    return windows


def spread_windows(tile_def, rng):
    # 예전 배치 (밤 맵은 이 배치에 맞춰 방해물·루트를 짰으므로 그대로): 남는 폭을 창문 앞·사이·뒤 빈칸에 랜덤하게 나눠 줌
    z0, z1 = tile_def['zone']
    n = tile_def['windows']
    free = (z1 - z0) - n * config.WINDOW_W - (n - 1) * config.WINDOW_GAP_MIN
    cuts = sorted(rng.random() * free for _ in range(n))
    windows = []
    x, prev = z0, 0
    for cut in cuts:
        x += cut - prev
        prev = cut
        windows.append((round(x), rng.choice(config.WINDOW_YS)))
        x += config.WINDOW_W + config.WINDOW_GAP_MIN
    return windows


def make_platforms(tile):
    # 발판 목록 (도로 → 지붕 → 창틀 → 받침·못), 받침을 빼면 다시 만듦
    platforms = [('road', 0, ROAD_Y, TILE_W, ROAD_Y)]
    if tile['roof']:
        platforms.append(tile['roof'])
    platforms += [('ledge', x, y, x + config.WINDOW_W, y) for x, y in tile['windows']]
    platforms += [('peg', peg[0], peg[1], peg[2], peg[1]) for peg in tile['pegs']]
    tile['platforms'] = platforms


def add_parts(tile, deco, pegs):
    tile['deco'] += deco
    tile['pegs'] += pegs


def pipe_parts(w0):
    # 왼쪽 벽(x = w0) 바깥에 붙은 배수관: 아랫변 = 도로, 오른쪽 끝 = 벽 왼쪽 + PIPE_OVERLAP
    # 받침은 배수관 가운데에 가로 가운데를 맞추고, 발판 x 범위 = 받침 그림 x 범위
    pipe_w, pipe_h = parts.size('pipe')
    left = w0 + config.PIPE_OVERLAP - pipe_w
    center = left + pipe_w / 2
    half = parts.size('pipe_bracket')[0] / 2
    deco = [('pipe', left, ROAD_Y + pipe_h)]
    pegs = [(center - half, y, center + half, 'pipe_bracket', False) for y in config.PIPE_PEGS_Y]
    return deco, pegs


def pole_parts():
    # 왼쪽 빈터 전봇대 (기둥 가운데 = POLE_X 가운데, 땅 = 도로), 못은 높이마다 오른쪽·왼쪽
    # 오른쪽 못은 왼쪽 끝을, 왼쪽 못(좌우 뒤집음)은 오른쪽 끝을 기둥 가운데 너머 POLE_PEG_IN에 맞춤
    info = parts.INFO['pole']
    cx = sum(config.POLE_X) / 2
    deco = [('pole', cx - info['center_x'], ROAD_Y + info['base_row'])]
    peg_w = parts.size('pole_peg')[0]
    pegs = []
    for y, side in zip(config.POLE_PEGS_Y, config.POLE_PEG_SIDES):
        if side == 'R':
            x0 = cx - config.POLE_PEG_IN
            pegs.append((x0, y, x0 + peg_w, 'pole_peg', False))
        else:
            x1 = cx + config.POLE_PEG_IN
            pegs.append((x1 - peg_w, y, x1, 'pole_peg', True))
    return deco, pegs


def climb_x(name):
    # 오르는 곳(배수관 받침·전봇대 못)의 x 범위 (타일 안), 없으면 None
    tile_def = TILES[name]
    if tile_def.get('pipe'):
        pegs = pipe_parts(tile_def['walls'][0][0])[1]
    elif tile_def.get('pole'):
        pegs = pole_parts()[1]
    else:
        return None
    return min(peg[0] for peg in pegs), max(peg[2] for peg in pegs)


def draw_tile(tile, left):
    # 순서: 도로 → 건물 → 배수관·전봇대 → 받침·못 → 창문 → 창틀 (빨랫줄은 Level이 타일 다음에)
    screen_left = camera.to_screen(left)
    # 도로(공원은 흙길) 그림 한 장 (600 × 100, 게임 크기 그대로): 왼쪽 끝 = 타일 왼쪽, 윗변 = 도로
    road = parts.image(tile['ground'] if parts.exists(tile['ground']) else 'road')
    road.draw(screen_left + road.w / 2, ROAD_Y - road.h / 2)
    if tile['walls']:
        # 건물 그림 한 장: 가로는 벽 x 범위에 맞춤 (그림 폭과 다르면 가로만 늘림, 지금은 모두 같은 폭)
        # 세로는 그대로, 지붕 줄 = 570 (아랫변 줄이 도로에 옴)
        part = TILES[tile['name']].get('building') or STYLE_PARTS[tile['style']]
        x0, x1 = tile['walls'][0]
        parts.draw_top_left(part, screen_left + x0, ROOF_Y + roof_top_row(part), w=x1 - x0)
    for part, x, top in tile['deco']:
        parts.draw_top_left(part, screen_left + x, top)
    for x0, y, x1, part, flip in tile['pegs']:
        # 판 윗면 줄 = 발판 높이
        parts.draw_top_left(part, screen_left + x0, y + parts.INFO[part]['plate_top_row'], flip)
    for x, y in tile['windows']:
        parts.draw_window('window', screen_left + x, y)
    for x, y in tile['windows']:
        parts.draw_sill(screen_left + x, y)
