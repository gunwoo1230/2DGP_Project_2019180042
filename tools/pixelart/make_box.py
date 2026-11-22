# 픽셀 아트 상자 시트: resource/box_sheet.png와 같은 배치(6행, 칸 235x204, 기준점 (111, 29))
# 아트 1px = 시트 5px -> 게임 배율 0.6에서 화면 3px
# 저장소 루트에서: python tools/pixelart/make_box.py  -> resource/pixel/box_sheet.png
import os
import struct
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'resource', 'pixel', 'box_sheet.png')
K = 5                       # 아트 1px -> 시트 5px
CW, CH = 47, 41             # 칸 크기 (아트 px), 235x205 -> 위 1줄 잘라 204
BASE = 35                   # 상자 바닥 아래 첫 줄 (위에서 잰 아트 y) -> 기준점 y≈29
ANCHOR_X = 22


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


INK = hexc('2a1d14')
FRONT = [hexc('7d5230'), hexc('9a6a3e'), hexc('b07c4b'), hexc('c08c58')]   # 어둠 -> 밝음
TOP = [hexc('b98a55'), hexc('d2a46c'), hexc('e2bb84')]
SIDE = [hexc('5f3d22'), hexc('744c2b'), hexc('86593a')]
TAPE = [hexc('b8601a'), hexc('e0841f'), hexc('f5a94a')]
EYE_W = hexc('ffffff')
EYE_SH = hexc('cfd3d8')
PUPIL = hexc('121012')

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def dith(x, y, k):
    # k(0..1) 확률만큼 켜지는 4x4 바이어 패턴
    return BAYER[y % 4][x % 4] < k * 16


class Cell:
    def __init__(self):
        self.px = [[None] * CW for _ in range(CH)]
        self.body = [[False] * CW for _ in range(CH)]

    def put(self, x, y, c, body=True):
        if 0 <= x < CW and 0 <= y < CH:
            self.px[y][x] = c
            if body:
                self.body[y][x] = True

    def outline(self):
        # 몸 둘레에 어두운 외곽선 1px (스티커 흰 테두리 없음)
        add = []
        for y in range(CH):
            for x in range(CW):
                if self.px[y][x] is not None:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < CW and 0 <= ny < CH and self.px[ny][nx] is not None:
                        add.append((x, y))
                        break
        for x, y in add:
            self.px[y][x] = INK


def box_3q(cell, w=28, h=22, d=7, lift=0, lean=0, eyes='open', look=(0, 0), flap=0):
    """3/4 시점 상자. w·h 앞면, d 깊이, lift 바닥에서 뜬 높이, lean 위쪽이 기우는 px,
    eyes: open/wide/shut/spiral, look: 눈동자 방향, flap: 테이프 끝 (0 아래, 1 옆, 2 위)"""
    left = ANCHOR_X - (w + d) // 2
    bottom = BASE - 1 - lift
    top = bottom - h + 1

    def sh(y):
        # lean = 몸 전체를 옆으로 옮기는 px (흔들림)
        return lean

    # 앞면: 위가 밝고 아래가 어두운 램프 + 크레용 결 대신 디더
    for y in range(top, bottom + 1):
        k = (y - top) / max(h - 1, 1)
        for x in range(left, left + w):
            X = x + sh(y)
            if k > 0.78 and dith(X, y, (k - 0.78) * 4):
                c = FRONT[0]
            elif k > 0.45:
                c = FRONT[1] if dith(X, y, (k - 0.45) * 2.5) else FRONT[2]
            else:
                c = FRONT[3] if (y == top or dith(X, y, 0.25 - k * 0.5)) else FRONT[2]
            cell.put(X, y, c)
    # 윗면: 평행사변형 (오른쪽 위로 d칸), 앞 모서리가 가장 밝음
    for i in range(1, d + 1):
        y = top - i
        for x in range(left + i, left + w + i):
            X = x + sh(top)
            c = TOP[2] if i == 1 else (TOP[0] if i == d else TOP[1])
            cell.put(X, y, c)
    # 옆면: 오른쪽 좁은 면, 아래로 갈수록 어두움
    for j in range(d):
        x = left + w + j
        for y in range(top - j - 1, bottom - j):
            k = (y - top) / max(h - 1, 1)
            X = x + sh(y)
            c = SIDE[0] if k > 0.7 and dith(X, y, 0.6) else (SIDE[2] if j == 0 else SIDE[1])
            cell.put(X, y, c)
    # 앞면·옆면 경계 모서리 (어두운 세로선)
    for y in range(top, bottom + 1):
        cell.put(left + w - 1 + sh(y), y, SIDE[0])

    # 테이프: 윗면 가운데를 앞뒤로 가로지름
    tx = left + w // 2 + 3
    for i in range(1, d + 1):
        for t in range(3):
            cell.put(tx + i + t + sh(top), top - i, TAPE[2] if t == 0 else TAPE[1])
    # 앞면으로 내려오는 테이프 끝 (흔들림)
    fx0 = tx + sh(top)
    if flap == 0:       # 아래로 늘어짐
        for y in range(top, top + 7):
            for t in range(3):
                cell.put(fx0 + t + (y - top) // 4, y, TAPE[0] if t == 2 else TAPE[1])
    elif flap == 1:     # 옆으로 날림
        for i in range(6):
            for t in range(3):
                cell.put(fx0 + i + 1, top + t - i // 3, TAPE[0] if t == 2 else TAPE[1])
    else:               # 위로 솟음
        for i in range(6):
            for t in range(3):
                cell.put(fx0 + t + i // 3, top - d - i + 2, TAPE[2] if t == 0 else TAPE[1])

    # 눈: 오른쪽 위 모서리에 둘 (앞쪽 하나, 뒤쪽 하나)
    ex1, ey1 = left + w - 6 + sh(top), top - 1          # 앞 눈
    ex2, ey2 = left + w + d - 3 + sh(top), top - d - 1  # 뒤 눈 (조금 작게)
    eye(cell, ex2, ey2, 6, 5, eyes, look)
    eye(cell, ex1, ey1, 7, 6, eyes, look)
    return cell


def eye(cell, cx, cy, w, h, kind, look):
    x0, y0 = cx - w // 2, cy - h // 2
    if kind == 'shut':      # 질끈 감음: > 모양
        for i in range(w):
            cell.put(x0 + i, cy - 1 + abs(i - w // 2) // 2 * (1 if i < w // 2 else 1), PUPIL)
            cell.put(x0 + i, cy - 1 + (w // 2 - abs(i - w // 2)) // 2, PUPIL)
        return
    for y in range(h):
        for x in range(w):
            corner = (x in (0, w - 1)) and (y in (0, h - 1))
            if not corner:
                cell.put(x0 + x, y0 + y, EYE_SH if y == h - 1 or x == 0 else EYE_W)
    if kind == 'spiral':    # 소용돌이: 가운데 점 + 반쯤 둘러싼 고리
        mx, my = x0 + w // 2, y0 + h // 2
        for px, py in ((0, 0), (-1, -2), (0, -2), (1, -2), (2, -1), (2, 0), (1, 1), (0, 1), (-1, 1), (-2, 0)):
            if 0 < mx + px - x0 < w - 1 and 0 <= my + py - y0 < h:
                cell.put(mx + px, my + py, PUPIL)
        return
    pw, ph = (2, 2) if kind == 'open' else (1, 2)
    px = x0 + (w - pw) // 2 + look[0]
    py = y0 + (h - ph) // 2 + look[1]
    for y in range(ph):
        for x in range(pw):
            cell.put(min(max(px + x, x0 + 1), x0 + w - 2), min(max(py + y, y0 + 1), y0 + h - 2), PUPIL)
    cell.put(min(max(px, x0 + 1), x0 + w - 2), min(max(py, y0 + 1), y0 + h - 2), PUPIL)


def box_front(cell, w=30, h=27, eyes_look=(0, 0), bob=0):
    # 정면 (테이프 줍기): 네모 얼굴, 위 두 모서리에 큰 눈, 가운데 테이프
    left = ANCHOR_X - w // 2
    bottom = BASE - 1
    top = bottom - h + 1 + bob
    for y in range(top, bottom + 1):
        k = (y - top) / max(h - 1, 1)
        for x in range(left, left + w):
            if k > 0.8 and dith(x, y, (k - 0.8) * 4):
                c = FRONT[0]
            elif k > 0.5:
                c = FRONT[1] if dith(x, y, (k - 0.5) * 2.5) else FRONT[2]
            else:
                c = FRONT[3] if (y <= top + 1 or dith(x, y, 0.2)) else FRONT[2]
            cell.put(x, y, c)
    mid = left + w // 2
    for y in range(top, top + 9):
        for t in range(-2, 2):
            cell.put(mid + t + (1 if y > top + 5 else 0), y, TAPE[2] if t == -2 else (TAPE[0] if t == 1 else TAPE[1]))
    eye(cell, left + 3, top - 1, 8, 7, 'open', eyes_look)
    eye(cell, left + w - 4, top - 1, 8, 7, 'open', eyes_look)


ROWS = [
    # idle 3: 숨쉬기 (살짝 납작 -> 보통), 두리번
    [dict(look=(0, 0)), dict(h=21, w=29, look=(1, 0)), dict(look=(1, 0))],
    # hit 1: 질끈, 뒤로 기움
    [dict(eyes='shut', lean=-2, h=21, w=29)],
    # jump 4: 쪼그림 -> 늘어남 -> 정점 -> 정점 (뜨는 건 게임이 옮김, 그림 안에서 띄우면 칸 위가 잘림)
    [dict(h=19, w=30, look=(1, 0)), dict(h=23, w=26, flap=1, look=(1, -1)),
     dict(h=22, w=27, flap=2, look=(1, -1)), dict(h=22, flap=1, look=(1, 0))],
    # fall 4: 눈 크게, 테이프 위로
    [dict(eyes='wide', flap=2, look=(0, 1)), dict(eyes='wide', flap=2, h=23, w=27, look=(0, 1)),
     dict(eyes='wide', flap=2, look=(0, -1)), dict(eyes='wide', flap=1, look=(0, 1))],
    # recover 3: 빙글 눈, 흔들
    [dict(eyes='spiral', lean=-1), dict(eyes='spiral', lean=1), dict(eyes='spiral', lean=0, h=21)],
]


def check_headroom(cell, name):
    # 칸 맨 윗줄(시트에서 위 1px이 잘리는 줄)에 그림이 닿으면 잘려 보이므로 바로 알림
    if any(cell.px[0]):
        sys.exit(f'{name}: 그림이 칸 위쪽 경계에 닿음 (잘림) - 높이·테이프·눈 위치를 줄일 것')


def build():
    rows = []
    for spec in ROWS:
        cells = []
        for kw in spec:
            c = Cell()
            box_3q(c, **kw)
            c.outline()
            check_headroom(c, f'{len(rows)}행 {len(cells)}번째')
            cells.append(c)
        rows.append(cells)
    front = []
    for look, bob in (((-1, 0), 0), ((0, -1), -1), ((1, 0), 0)):
        c = Cell()
        box_front(c, eyes_look=look, bob=bob)
        c.outline()
        check_headroom(c, f'정면 {len(front)}번째')
        front.append(c)
    rows.append(front)
    return rows


def write_png(path, w, h, rgba_rows):
    raw = b''.join(b'\x00' + bytes(r) for r in rgba_rows)

    def chunk(t, data):
        return struct.pack('>I', len(data)) + t + data + struct.pack('>I', zlib.crc32(t + data) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    open(path, 'wb').write(png)


def main():
    rows = build()
    W, H = 940, 1224
    img = [bytearray(W * 4) for _ in range(H)]
    for r, cells in enumerate(rows):
        for ci, cell in enumerate(cells):
            for y in range(CH):
                for x in range(CW):
                    c = cell.px[y][x]
                    if c is None:
                        continue
                    for yy in range(K):
                        sy = r * 204 + y * K + yy - 1      # 위 1줄 잘라 칸 높이 204
                        if not (r * 204 <= sy < (r + 1) * 204):
                            continue
                        row = img[sy]
                        for xx in range(K):
                            sx = ci * 235 + x * K + xx
                            row[sx * 4:sx * 4 + 4] = bytes(c)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    write_png(OUT, W, H, img)
    print(OUT)


main()
