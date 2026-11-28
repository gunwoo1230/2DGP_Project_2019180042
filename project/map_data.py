# 맵 = 타일 이름 순서 목록
import config

TEST_MAP = ['start', 'basic', 'pipe', 'basic', 'accel', 'gap', 'pole', 'basic', 'accel', 'gap', 'basic']
BOSS_ARENA = ['park', 'park', 'park']           # 보스 무대 (공원 공터, 오른쪽 끝은 BOSS_STAGE_RIGHT로 잘라 한 화면)

# 밤 맵: 손으로 짠 고정 맵 (시작 + 건물 10채, 건물 1채 = 1시간)
# 건물 양식·창문 위치·빨랫줄은 seed로 고정, 방해물은 hazards만 씀 (낮 방해 요소·테이프 없음)
# hazards: 타일 번호(시작 = 0) -> [(종류, 값)], 가로 위치는 그 타일 왼쪽 끝 기준
#   drunk: 도로 배회 구간 x_min ~ x_max (발 가운데), 시작 x_start, 방향 dir
#   cat: 창문 번호 window (왼쪽부터 0, 창문 수보다 크면 마지막 창문)
#   drone: 지붕 위 가운데 x
NIGHT_MAPS = [
    {
        'name': 'night_1',
        'seed': 4201,
        'tiles': ['start', 'pipe', 'basic', 'basic', 'pole', 'pipe',
                  'accel', 'gap', 'basic', 'pipe', 'basic'],
        'hazards': {
            2: [('drunk', {'x_min': 60, 'x_max': 540, 'x_start': 540, 'dir': -1})],     # 도로 전체: 지붕으로
            3: [('cat', {'window': 1})],                                                # 가운데 창: 지붕으로
            4: [('drone', {'x': 480})],                                                 # 지붕 오른쪽: 왼쪽에 내려서 아래 점프
            5: [('cat', {'window': 2}),                                                 # 오른쪽 끝 창
                ('drunk', {'x_min': 300, 'x_max': 560, 'x_start': 300, 'dir': 1})],     # 도로 가운데 ~ 오른쪽: 배수관으로 지붕
            7: [('drone', {'x': 520})],                                                 # 가속 점프 착지 지점 뒤: 아래 점프
            8: [('drunk', {'x_min': 40, 'x_max': 560, 'x_start': 300, 'dir': 1})],      # 도로 전체: 2층으로
            9: [('cat', {'window': 2})],                                                # 오른쪽 창 (11/28 가운데 -> 오른쪽: 480 받침에서 지붕으로 뛸 때 걸림): 배수관으로 지붕
            10: [('drone', {'x': 300}),                                                 # 지붕 가운데: 아래 점프로 2층
                 ('drunk', {'x_min': 40, 'x_max': 300, 'x_start': 40, 'dir': 1})],      # 도로 왼쪽 절반
        },
    },
]

# 낮 맵 조각: 'climb' = 오르는 곳 (pipe 또는 pole)
# 지킬 것: gap은 accel 바로 다음에만, climb은 accel과 gap 사이에 넣지 않음, 조각마다 climb 1개 이상
EASY = [['basic', 'climb', 'basic'],
        ['basic', 'basic', 'climb', 'basic'],
        ['basic', 'accel', 'basic', 'climb']]
NORMAL = [['basic', 'accel', 'gap', 'climb'],
          ['climb', 'basic', 'accel', 'gap'],
          ['basic', 'climb', 'accel', 'basic', 'basic']]
HARD = [['accel', 'gap', 'accel', 'gap', 'climb'],
        ['basic', 'accel', 'gap', 'basic', 'accel', 'gap', 'climb'],
        ['climb', 'accel', 'gap', 'basic', 'accel', 'basic']]


def difficulty(built):
    # 앞까지의 건물 수로 난이도 구간 (0 쉬움, 1 보통, 2 어려움)
    return 0 if built < config.CHUNK_LEVELS[0] else 1 if built < config.CHUNK_LEVELS[1] else 2


def make_day_map(rng):
    # 시작 칸 + 건물 DAY_BUILDINGS칸: 건물 수에 맞는 난이도의 조각을 랜덤으로 이어 붙임 (바로 앞 조각은 피함)
    # 타일 이름 목록과 조각 범위 목록 [(첫 타일 번호, 마지막 타일 번호)]을 돌려줌
    names = ['start']
    chunks = []
    last = None
    while len(names) - 1 < config.DAY_BUILDINGS:
        pool = (EASY, NORMAL, HARD)[difficulty(len(names) - 1)]
        chunk = rng.choice([c for c in pool if c is not last])
        last = chunk
        first = len(names)
        for name in chunk:
            if len(names) - 1 >= config.DAY_BUILDINGS:
                break       # 60칸이 되면 조각 나머지는 버림
            names.append(rng.choice(config.CLIMB_TILES) if name == 'climb' else name)
        chunks.append((first, len(names) - 1))     # 60칸 끝에서 잘린 조각은 잘린 데까지
    return names, chunks


def test_chunks(names, size=3):
    # 조각이 없는 맵(TEST_MAP)은 1번 타일부터 size칸씩 묶어 조각으로 침
    return [(i, min(i + size - 1, len(names) - 1)) for i in range(1, len(names), size)]
