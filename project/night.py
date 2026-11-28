# 밤 방해물: 취객(도로), 고양이(창틀), 택배 드론(지붕) — 걸리면 바로 게임 오버
# 지금은 그림 없이 단색 사각형 하나 (크기·색은 config.py)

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
