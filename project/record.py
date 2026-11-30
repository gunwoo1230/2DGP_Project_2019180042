# 최고 기록 (DAY-9): 도망친 시간(분)을 파일에 저장·불러오기
# 파일: save/best.json (저장소 루트에서 실행하므로 루트 기준, git에 안 올라감)
# 읽기·쓰기가 실패해도 게임은 그대로 (기록 없음 0으로)
import json
import os

PATH = os.path.join('save', 'best.json')

best = None     # 최고 기록 (분), 처음 쓸 때 파일에서 읽음


def get():
    global best
    if best is None:
        try:
            with open(PATH, encoding='utf-8') as f:
                best = max(0, int(json.load(f)['best_minutes']))
        except (OSError, ValueError, KeyError, TypeError):
            best = 0
    return best


def submit(minutes):
    # 이번 판 기록을 넣음: 최고 기록보다 길면 저장하고 True (0분은 신기록 아님)
    global best
    if minutes <= get():
        return False
    best = minutes
    try:
        os.makedirs(os.path.dirname(PATH), exist_ok=True)
        with open(PATH, 'w', encoding='utf-8') as f:
            json.dump({'best_minutes': minutes}, f)
    except OSError:
        pass        # 저장을 못 해도 이번 실행 동안은 기억함
    return True
