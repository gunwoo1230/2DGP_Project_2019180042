# 픽셀 아트 배수관·받침·전봇대·못 (resource/parts/와 같은 크기·기준점, parts.json 그대로)
# 그림 1칸 = 화면 3px, 기준 줄(받침·못 윗면 13, 전봇대 땅 448, 배수관 아랫변)이 격자 경계에 오도록 맞춤
# 저장소 루트에서: python tools/pixelart/make_climb.py
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_city import INFO, INK, OUT, Canvas, dith, hexc  # noqa: E402

METAL = [hexc('56606c'), hexc('76828f'), hexc('9aa6b2'), hexc('c4ced6')]    # 어둠 -> 밝음
CONC = [hexc('7f7973'), hexc('a49e97'), hexc('c3bdb5'), hexc('ddd8d0')]
HAZ = [hexc('f2c230'), hexc('2b2626')]
RUST = hexc('9a6a4a')


def shade_cols(c, x0, x1, y0, y1, ramp, light_from_left=True):
    # 원통: 왼쪽 밝음 -> 가운데 -> 오른쪽 어두움
    n = x1 - x0 + 1
    for x in range(x0, x1 + 1):
        k = (x - x0) / max(n - 1, 1)
        if not light_from_left:
            k = 1 - k
        col = ramp[3] if k < 0.2 else ramp[2] if k < 0.5 else ramp[1] if k < 0.8 else ramp[0]
        for y in range(y0, y1 + 1):
            c.put(x, y, col)


def pipe():
    w, h = INFO['pipe']['size']                 # 28 x 370
    c = Canvas(w, h, 1, h % 3)                  # 아랫변 = 격자 경계
    AH = h // 3
    x0, x1 = 1, 6                               # 관 몸통 6칸
    shade_cols(c, x0, x1, 4, AH - 1, METAL)
    # 위 끝: 오른쪽(건물 쪽)으로 꺾인 팔꿈치
    shade_cols(c, x0, 8, 1, 3, METAL)
    for x in range(x0, 9):
        c.put(x, 1, METAL[3])
        c.put(x, 3, METAL[1])
    # 이음매 띠 (일정 간격)
    for y in range(18, AH - 2, 24):
        for x in range(x0 - 1, x1 + 2):
            c.put(x, y, METAL[1])
            c.put(x, y + 1, METAL[0])
        c.put(x0 - 1, y, METAL[2])
    # 아래 끝 배수구 (왼쪽으로 살짝 벌어짐)
    shade_cols(c, x0 - 1, x1, AH - 3, AH - 1, METAL)
    # 녹 얼룩 조금
    for y in range(40, AH - 10, 31):
        c.put(x1 - 1, y, RUST)
        c.put(x1 - 1, y + 1, RUST)
    c.outline()
    c.save('pipe')


def plate(name, peg):
    info = INFO[name]
    w, h = info['size']
    oy = info['plate_top_row'] % 3
    c = Canvas(w, h, 0, oy)
    top = (info['plate_top_row'] - oy) // 3     # 윗면 = 발판 선
    AW = w // 3
    if peg:
        # 전봇대 못: 왼쪽 고정판 + 오른쪽으로 뻗은 둥근 쇠막대
        c.rect(1, top - 1, 4, top + 5, METAL[1])
        c.rect(1, top - 1, 4, top - 1, METAL[2])
        c.put(2, top + 2, METAL[0])
        c.rect(5, top, AW - 3, top, METAL[3])
        c.rect(5, top + 1, AW - 3, top + 2, METAL[2])
        c.rect(5, top + 3, AW - 3, top + 3, METAL[1])
        c.rect(AW - 2, top + 1, AW - 2, top + 3, METAL[1])     # 둥근 끝
        c.put(AW - 2, top, METAL[2])
    else:
        # 배수관 받침: 관을 감싼 띠 + 양옆으로 넓은 발판
        c.rect(1, top, AW - 2, top, METAL[3])
        c.rect(1, top + 1, AW - 2, top + 2, METAL[2])
        c.rect(1, top + 3, AW - 2, top + 3, METAL[0])
        for bx in (3, AW - 4):                  # 볼트
            c.put(bx, top + 1, METAL[0])
        c.rect(AW // 2 - 3, top + 4, AW // 2 + 2, top + 6, METAL[1])   # 아래 죔쇠
        c.rect(AW // 2 - 3, top + 4, AW // 2 + 2, top + 4, METAL[2])
    c.outline()
    c.save(name)


def pole():
    info = INFO['pole']
    w, h = info['size']                         # 89 x 450
    ox, oy = 1, info['base_row'] % 3
    c = Canvas(w, h, ox, oy)
    base = (info['base_row'] - oy) // 3         # 땅 줄 (이 줄부터 도로 뒤)
    cx = (info['center_x'] - ox) // 3           # 기둥 가운데 칸
    half = 5                                    # 기둥 11칸 = 33px (POLE_X 폭 34)
    x0, x1 = cx - half, cx + half
    # 기둥 (위로 갈수록 살짝 가늘어짐)
    for y in range(2, base + 1):
        taper = 1 if y < base * 0.35 else 0
        shade_cols(c, x0 + taper, x1 - taper, y, y, CONC)
    # 콘크리트 결
    for y in range(8, base, 9):
        if dith(cx, y, 0.5):
            c.put(cx + 2, y, CONC[1])
    # 꼭대기 둥근 머리
    c.rect(x0 + 2, 1, x1 - 2, 1, CONC[3])
    # 가로대 + 애자
    arm_y = 13
    c.rect(1, arm_y, (w - ox) // 3 - 2, arm_y + 2, METAL[1])
    c.rect(1, arm_y, (w - ox) // 3 - 2, arm_y, METAL[2])
    c.rect(1, arm_y + 2, (w - ox) // 3 - 2, arm_y + 2, METAL[0])
    for ix in (3, (w - ox) // 3 - 5):
        c.rect(ix, arm_y - 3, ix + 1, arm_y - 1, hexc('e8e4dc'))
        c.rect(ix, arm_y - 3, ix + 1, arm_y - 3, hexc('ffffff'))
    # 버팀대
    for i in range(6):
        c.put(x0 - 1 - i // 2 + 0, arm_y + 3 + i, METAL[0])
        c.put(x1 + 1 + i // 2, arm_y + 3 + i, METAL[0])
    # 노랑·검정 경고 띠 (땅에서 조금 위)
    hz0, hz1 = base - 33, base - 21
    for y in range(hz0, hz1 + 1):
        for x in range(x0, x1 + 1):
            c.put(x, y, HAZ[0] if ((x + y) // 3) % 2 == 0 else HAZ[1])
    c.rect(x0, hz0 - 1, x1, hz0 - 1, CONC[0])
    # 번호판
    c.rect(cx - 2, base - 48, cx + 2, base - 44, hexc('e8e4dc'))
    c.rect(cx - 1, base - 46, cx + 1, base - 46, CONC[0])
    c.outline()
    c.save('pole')


def rope():
    # 빨랫줄 한 칸 (3 x 9px: 외곽선 / 밝은 끈 / 외곽선), tiles.draw_rope가 3px 계단으로 이어 그림
    # 윗면(외곽선 위) = 발판 선, 다른 그림과 같은 어두운 외곽선으로 벽돌 위에서도 잘 보이게
    out = os.path.join(os.path.dirname(OUT), 'placeholder')
    os.makedirs(out, exist_ok=True)
    c = Canvas(3, 9, 0, 0)
    c.put(0, 0, INK)
    c.put(0, 1, hexc('ecdcb8'))
    c.put(0, 2, INK)
    c.save('ph_rope', out)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    rope()
    pipe()
    plate('pipe_bracket', peg=False)
    plate('pole_peg', peg=True)
    pole()
