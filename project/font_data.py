# 박스야, 도망쳐! — 손글씨 폰트 시트 정보 (pico2d)
# font_sheet.png : Gaegu Bold 손글씨를 미리 그려 둔 이미지 (글자색 연필색, 배경 투명)
# 좌표는 모두 pico2d 기준 (left, bottom, w, h) — 이미지 왼쪽 아래가 (0, 0)
# 글자는 화면 크기 그대로(1배) 그려져 있음 → 배율 없이 그리면 됨
import ctypes
import math

from pico2d import load_font
from sdl2.sdlttf import TTF_SizeUTF8

import config

TITLE_RECT = (6, 252, 686, 96)          # '박스야, 도망쳐!' (타이틀 화면용 큰 글씨)

WORD_RECT = {                       # 위쪽 '지금' 칸 낱말 (크기 38, 모두 높이 50·기준선 같음)
    '낮': (6, 196, 40, 50),
    '밤': (52, 196, 40, 50),
    '저녁': (98, 196, 70, 50),
    '주택가': (174, 196, 101, 50),
    '공원': (281, 196, 70, 50),
    'comma': (357, 196, 21, 50),
}

DIGIT_W, DIGIT_H = 28, 44           # 숫자 이미지 칸 크기 (모두 같은 폭 → 자릿수가 바뀌어도 흔들리지 않음)
DIGIT_ADV = 21                      # 숫자 사이 간격
DIGIT_RECT = {
    '0': (6, 146, 28, 44),
    '1': (40, 146, 28, 44),
    '2': (74, 146, 28, 44),
    '3': (108, 146, 28, 44),
    '4': (142, 146, 28, 44),
    '5': (176, 146, 28, 44),
    '6': (210, 146, 28, 44),
    '7': (244, 146, 28, 44),
    '8': (278, 146, 28, 44),
    '9': (312, 146, 28, 44),
}

CELL_W, CELL_H = 64, 64             # 원고지 한 칸 글자 (크기 44, 화살표는 손글씨 느낌으로 직접 그림)
CELL_RECT = {
    '←': (6, 76, 64, 64),
    '→': (76, 76, 64, 64),
    '방': (146, 76, 64, 64),
    '향': (216, 76, 64, 64),
    '키': (286, 76, 64, 64),
    '로': (356, 76, 64, 64),
    '움': (426, 76, 64, 64),
    '직': (496, 76, 64, 64),
    '여': (566, 76, 64, 64),
    '요': (636, 76, 64, 64),
    '스': (706, 76, 64, 64),
    '페': (776, 76, 64, 64),
    '이': (846, 76, 64, 64),
    '뛰': (916, 76, 64, 64),
    '어': (6, 6, 64, 64),
    '쉬': (76, 6, 64, 64),
    '프': (146, 6, 64, 64),
    '트': (216, 6, 64, 64),
    '주': (286, 6, 64, 64),
    '워': (356, 6, 64, 64),
    '공': (426, 6, 64, 64),
    '격': (496, 6, 64, 64),
    '해': (566, 6, 64, 64),
}

# 팁 문장 (원고지 한 칸에 한 글자, 띄어쓰기는 빈 칸)
TIPS = {
    'move': '← → 방향키로 움직여요',
    'run': '박스는 저절로 달려요',         # w4_5 낮 추격 자동 달리기
    'jump': '스페이스로 뛰어요',
    'pick': '쉬프트로 주워요',
    'attack': '쉬프트로 공격해요',
    'drop': '↓ + 스페이스로 아래층에 내려갈 수 있어요',
    'drunk': '취객은 넘을 수 없어요. 멀어질 때를 노려요',
    'cat': '고양이가 깨도 닿지만 않으면 괜찮아요',      # 11/29 규칙 변경, 원고지 24칸에 맞춤 (PREPRD 문장은 32칸)
    'drone': '드론 불빛에 들어가면 택배로 실려 가요',
    'slow': '천천히 가도 돼요. 실수 한 번이 끝이에요',     # 11/28 원고지 24칸에 맞춤 (PREPRD 문장은 26칸)
}
# 결과 화면 원고지: 왜 졌는지 (play_mode.lose의 cause, 원고지 24칸 안)
LOSE_TEXT = {
    'guard': '경비원 아저씨에게 붙잡혀 돌아갔다.',
    'janitor': '할아버지가 박스를 곱게 접어 버렸다.',
    'cat': '고양이 집이 되어 버렸다.',
    'drunk': '술 취한 아저씨에게 밟혀 납작해졌다.',
    'drone': '택배로 착각한 드론에 실려 갔다.',
}
TIP_LIST = {
    'day':  ['run', 'jump', 'pick', 'drop'],       # 낮 점프맵 (자동 달리기)
    'boss': ['move', 'jump', 'attack'],            # 보스전
    'night': ['drop', 'drunk', 'cat', 'drone', 'slow'],   # 밤
}
# 시트에 없는 글자: '↓'는 시트의 손글씨 '→'를 시계 방향으로 90도 돌려 그림, 나머지는 같은 글꼴(Gaegu Bold) TTF
ROTATED_CELL = {'↓': ('→', -math.pi / 2)}
_tip_font = None


def draw_text_center(font, text, x, y, color, shadow=None, shadow_dy=0):
    """TTF 글꼴(load_font)로 text 를 (x, y) 가운데에, shadow 색이 있으면 shadow_dy 아래에 그림자 먼저"""
    w, h = ctypes.c_int(), ctypes.c_int()
    TTF_SizeUTF8(font.font, text.encode('utf-8'), ctypes.byref(w), ctypes.byref(h))
    left = x - w.value / 2
    if shadow is not None:
        font.draw(left, y - shadow_dy, text, shadow)
    font.draw(left, y, text, color)


def _draw(sheet, rect, x, y):
    l, b, w, h = rect
    sheet.clip_draw(l, b, w, h, x, y)


def draw_title(sheet, x, y):
    """(x, y) = 제목 가운데"""
    _draw(sheet, TITLE_RECT, x, y)


def draw_now(sheet, time_word, place_word, x, y, gap=10):
    """'지금' 칸: 예) draw_now(font, '낮', '주택가', 868, 856) → '낮, 주택가' 를 (x, y) 가운데에"""
    # 낱말 이미지는 모두 높이 50, 글자 기준선이 같은 높이 → y만 같게 그리면 줄이 맞음
    parts = [WORD_RECT[time_word], WORD_RECT['comma'], WORD_RECT[place_word]]
    total = sum(r[2] for r in parts) + gap - 8
    cx = x - total / 2
    for i, r in enumerate(parts):
        if i == 1:
            cx -= 8          # 쉼표는 앞 낱말에 붙여 씀
        if i == 2:
            cx += gap
        _draw(sheet, r, cx + r[2] / 2, y)
        cx += r[2]


def draw_number(sheet, n, x, y):
    """숫자 n 을 (x, y) 가운데에 (예: 도망친 지 칸의 일·시간·분)"""
    s = str(int(n))
    cx = x - DIGIT_ADV * (len(s) - 1) / 2
    for ch in s:
        _draw(sheet, DIGIT_RECT[ch], cx, y)
        cx += DIGIT_ADV


def draw_tip(sheet, text, first_x, y, cell_w=65, count=None):
    """원고지 한 줄: text 를 한 칸에 한 글자씩. count = 지금까지 써진 글자 수(써지는 효과), None 이면 전부"""
    global _tip_font
    for i, ch in enumerate(text):
        if count is not None and i >= count:
            break
        x = first_x + i * cell_w
        if ch == ' ':
            continue
        if ch in CELL_RECT:
            _draw(sheet, CELL_RECT[ch], x, y)
        elif ch in ROTATED_CELL:
            src, rad = ROTATED_CELL[ch]
            l, b, w, h = CELL_RECT[src]
            sheet.clip_composite_draw(l, b, w, h, rad, '', x, y, w, h)
        else:
            if _tip_font is None:
                _tip_font = load_font(config.FONT_PATH, config.TIP_FONT_SIZE)
            draw_text_center(_tip_font, ch, x, y, config.TIP_FONT_COLOR)
