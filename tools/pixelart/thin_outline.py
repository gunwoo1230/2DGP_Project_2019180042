# 2px 도트 그림의 굵은 외곽선(3~4도트)을 1도트(2px)로 깎음, 크기·실루엣·2x2 정렬 그대로
# 저장소 루트에서: python tools/pixelart/thin_outline.py 원본.png 결과.png [색 수, 0 = 색 그대로]
#   PixelLab 건물·파이프·전봇대·받침·못 (planning/pixellab/results/objects -> resource/parts)
#   1) 2x2 칸을 1도트로 줄임  2) (선택) 색 줄이기
#   3) 어두운 잉크 중 바깥 맨 줄 + 안쪽 선의 가운데 1줄(뼈대) + 작은 점(손잡이 등)만 남기고 나머지는 이웃 색으로 채움
#   4) 다시 2배, 홀수 폭 남는 줄도 이웃 칸 색
# 자동이라 굵은 가로선 자리 등은 얼룩이 남을 수 있음 -> 손으로 다듬음
import sys
from collections import Counter, deque

import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pixelfx'))
from fx import read_png, write_png

INK_L = 75          # 이 밝기(평균) 이하 = 외곽선 잉크
EDGE_D = 3          # 바깥에서 이 거리(도트) 안의 잉크 띠는 맨 바깥 1줄만 남김

src, dst = sys.argv[1], sys.argv[2]
NCOL = int(sys.argv[3]) if len(sys.argv) > 3 else 0
SMALL = 16          # 이 도트 수 이하로 떨어진 잉크 덩어리(문 손잡이 등)는 통째로 남김
W2, H2, R = read_png(src)
# 2x2 블록 정렬 찾기 (홀수 폭이면 한쪽 1px 남음)
def blockpx(ox, oy):
    return [[bytes(R[oy + 2 * y][(ox + 2 * x) * 4:(ox + 2 * x) * 4 + 4]) for x in range((W2 - ox) // 2)] for y in range((H2 - oy) // 2)]
best = None
for ox in (0, 1):
    for oy in (0, 1):
        g = 0
        for y in range(oy, H2 - 1, 2):
            for x in range(ox, W2 - 1, 2):
                a = R[y][x * 4:x * 4 + 4]
                g += a == R[y][(x + 1) * 4:(x + 2) * 4] == R[y + 1][x * 4:x * 4 + 4]
        if best is None or g > best[0]:
            best = (g, ox, oy)
_, OX, OY = best
img = blockpx(OX, OY)
H, W = len(img), len(img[0])
op = lambda c: c[3] >= 128

# 1) 색 줄이기: 중간값 자르기 (불투명 색만)
cols = Counter(c[:3] for row in img for c in row if op(c))
boxes = [list(cols.items())] if NCOL else [[(c, n)] for c, n in cols.items()]
while NCOL and len(boxes) < NCOL:
    boxes.sort(key=lambda b: -max(max(c[0][k] for c in b) - min(c[0][k] for c in b) for k in range(3)) * (len(b) > 1))
    b = boxes.pop(0)
    if len(b) < 2:
        boxes.append(b); break
    k = max(range(3), key=lambda k: max(c[0][k] for c in b) - min(c[0][k] for c in b))
    b.sort(key=lambda c: c[0][k])
    tot = sum(n for _, n in b); acc = 0
    for i, (_, n) in enumerate(b):
        acc += n
        if acc >= tot / 2:
            break
    i = max(1, min(i, len(b) - 1))
    boxes += [b[:i], b[i:]]
pal = {}
for b in boxes:
    tot = sum(n for _, n in b)
    avg = tuple(round(sum(c[k] * n for c, n in b) / tot) for k in range(3))
    for c, _ in b:
        pal[c] = avg
q = [[(pal[c[:3]] + (255,)) if op(c) else None for c in row] for row in img]

# 2) 외곽선: 잉크 = 어두운 색
ink = [[c is not None and sum(c[:3]) / 3 <= INK_L for c in row] for row in q]
inkc = Counter(c for y in range(H) for x in range(W) for c in [q[y][x]] if ink[y][x]).most_common(1)[0][0]
# 바깥(투명)에서 거리 (4이웃 BFS)
INF = 10 ** 9
dist = [[INF] * W for _ in range(H)]
dq = deque()
for y in range(H):
    for x in range(W):
        if q[y][x] is None:
            dist[y][x] = 0; dq.append((x, y))
for y in range(H):
    for x in range(W):
        if (x in (0, W - 1) or y in (0, H - 1)) and q[y][x] is not None and dist[y][x] > 1:
            dist[y][x] = 1; dq.append((x, y))   # 그림 끝에 닿은 쪽(도로·지붕 끝)도 바깥으로 봄
while dq:
    x, y = dq.popleft()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < W and 0 <= ny < H and dist[ny][nx] > dist[y][x] + 1:
            dist[ny][nx] = dist[y][x] + 1; dq.append((nx, ny))

# 안쪽 잉크 선은 가늘게 (Zhang-Suen 뼈대)
def skeleton(m):
    m = [row[:] for row in m]
    changed = True
    while changed:
        changed = False
        for step in (0, 1):
            rm = []
            for y in range(1, H - 1):
                for x in range(1, W - 1):
                    if not m[y][x]:
                        continue
                    p = [m[y-1][x], m[y-1][x+1], m[y][x+1], m[y+1][x+1], m[y+1][x], m[y+1][x-1], m[y][x-1], m[y-1][x-1]]
                    b = sum(p)
                    a = sum(1 for i in range(8) if not p[i] and p[(i + 1) % 8])
                    if 2 <= b <= 6 and a == 1:
                        if step == 0 and not (p[0] and p[2] and p[4]) and not (p[2] and p[4] and p[6]):
                            rm.append((x, y))
                        if step == 1 and not (p[0] and p[2] and p[6]) and not (p[0] and p[4] and p[6]):
                            rm.append((x, y))
            for x, y in rm:
                m[y][x] = False
            changed |= bool(rm)
    return m
sk = skeleton(ink)
keep = [[False] * W for _ in range(H)]
for y in range(H):
    for x in range(W):
        if not ink[y][x]:
            continue
        if dist[y][x] == 1:
            keep[y][x] = True                      # 맨 바깥 줄
        elif sk[y][x] and dist[y][x] > EDGE_D:
            keep[y][x] = True                      # 안쪽 선의 가운데 1줄
# 작은 잉크 덩어리는 통째로
seen = [[False] * W for _ in range(H)]
for y in range(H):
    for x in range(W):
        if ink[y][x] and not seen[y][x]:
            comp, st = [], [(x, y)]
            seen[y][x] = True
            while st:
                cx, cy = st.pop(); comp.append((cx, cy))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < W and 0 <= ny < H and ink[ny][nx] and not seen[ny][nx]:
                            seen[ny][nx] = True; st.append((nx, ny))
            if len(comp) <= SMALL:
                for cx, cy in comp:
                    keep[cy][cx] = True
# 안쪽 선 끝과 바깥 줄 사이 틈 메우기: 뼈대가 EDGE_D 안으로 들어오면 바깥 줄까지 잇기
for y in range(H):
    for x in range(W):
        if sk[y][x] and 1 < dist[y][x] <= EDGE_D and ink[y][x]:
            # 이웃에 바깥 쪽이 아닌 뼈대가 이어지는 경우만 (안쪽 선이 닿는 곳)
            if any(0 <= y + dy < H and 0 <= x + dx < W and sk[y+dy][x+dx] and dist[y+dy][x+dx] > EDGE_D
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                cx, cy = x, y
                while dist[cy][cx] > 1:
                    keep[cy][cx] = True
                    cx, cy = min(((cx + dx, cy + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                                  if 0 <= cx + dx < W and 0 <= cy + dy < H), key=lambda p: dist[p[1]][p[0]])
                keep[cy][cx] = True
# 지운 잉크 자리는 가장 가까운 잉크 아닌 색으로 채움 (여러 번 번짐)
out = [row[:] for row in q]
todo = {(x, y) for y in range(H) for x in range(W) if ink[y][x] and not keep[y][x]}
for x, y in todo:
    out[y][x] = None
for _ in range(20):
    if not todo:
        break
    nxt = {}
    for x, y in todo:
        votes = Counter()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in todo and out[ny][nx] is not None and not (ink[ny][nx] and keep[ny][nx]):
                votes[out[ny][nx]] += 1
        if votes:
            nxt[(x, y)] = votes.most_common(1)[0][0]
    for p, c in nxt.items():
        out[p[1]][p[0]] = c
    todo -= set(nxt)
for x, y in todo:
    out[y][x] = inkc
for y in range(H):
    for x in range(W):
        if keep[y][x]:
            out[y][x] = inkc

# 3) 다시 2배, 원래 크기·정렬 그대로
rows = [bytearray(W2 * 4) for _ in range(H2)]
for y in range(H2):
    for x in range(W2):
        bx, by = (x - OX) // 2, (y - OY) // 2
        if 0 <= bx < W and 0 <= by < H and x >= OX and y >= OY:
            c = out[by][bx]
        else:
            c = None
            src_c = bytes(R[y][x * 4:x * 4 + 4])   # 블록 밖 1줄(홀수 폭)은 이웃 블록 색
            bx, by = min(max((x - OX) // 2, 0), W - 1), min(max((y - OY) // 2, 0), H - 1)
            c = out[by][bx] if op(src_c) else None
        if c is not None:
            rows[y][x * 4:x * 4 + 4] = bytes(c)
write_png(dst, W2, H2, rows)
print(dst, f'{W}x{H} dots, colors {len(set(pal.values()))}, ink {inkc}')
