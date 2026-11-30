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

# 낮 맵 (w4_5): 건물 CLIMB_EVERY채마다 마지막 한 채는 오르는 곳(배수관·전봇대), 그 사이 세 채는 아래 묶음 중 하나 (어려움)
# 지킬 것: gap은 accel 바로 다음에만, 묶음 끝은 accel이 아님 (accel -> 오르는 곳 -> gap이 되지 않게)
DAY_GROUPS = [['accel', 'gap', 'basic'],
              ['basic', 'accel', 'gap'],
              ['accel', 'basic', 'basic']]


def difficulty(built):
    # 앞까지의 건물 수로 난이도 구간 (0 쉬움, 1 보통, 2 어려움)
    return 0 if built < config.CHUNK_LEVELS[0] else 1 if built < config.CHUNK_LEVELS[1] else 2


def make_day_map(rng):
    # 시작 칸 + 건물 DAY_BUILDINGS채: (묶음 세 채 + 오르는 곳 한 채)를 이어 붙임 (바로 앞 묶음은 피함), 끝에서 넘치면 버림
    # 타일 이름 목록과 테이프 조각 범위 목록 [(첫 타일 번호, 마지막 타일 번호)]을 돌려줌 (조각마다 테이프 1개, TAPE_CHUNK채씩)
    names = ['start']
    last = None
    while len(names) - 1 < config.DAY_BUILDINGS:
        group = rng.choice([g for g in DAY_GROUPS if g is not last])
        last = group
        names += group[:config.CLIMB_EVERY - 1] + [rng.choice(config.CLIMB_TILES)]
    names = names[:config.DAY_BUILDINGS + 1]
    return names, test_chunks(names, config.TAPE_CHUNK)


def test_chunks(names, size=3):
    # 1번 타일부터 size칸씩 묶어 조각으로 침 (낮 맵·TEST_MAP)
    return [(i, min(i + size - 1, len(names) - 1)) for i in range(1, len(names), size)]
