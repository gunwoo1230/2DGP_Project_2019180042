# 그림 칸 테두리 덮개 (resource/play_edge.png, 1600 x 900 RGBA): 반듯한 네모 테두리를 크레용으로 그은 듯 불규칙하게
# 저장소 루트에서: python tools/frame/make_play_edge.py [--seed N]
# 게임 화면(hud.draw_frame_edge)·결과 화면이 그림 칸 그림 위에 덮어 그림
#   - 색칠 가장자리: 그림 칸(PLAY_*) 안쪽으로 들쭉날쭉 들어온 선까지만 그림이 보이고 그 밖은 종이색
#     (가장자리 몇 px은 크레용 결처럼 종이가 군데군데 비침)
#   - 테두리 선: 변마다 한 획씩 손으로 그은 듯 흔들리는 파란 크레용 선, 모서리에서 살짝 삐져나옴
#     색칠 가장자리와 따로 흔들려 선과 그림 사이가 붙었다 떨어졌다 함
#   - 덮개는 테두리 둘레 띠에만 있고 나머지는 투명 (헤더·원고지 칸은 아래 일기장 틀 그대로)
#   - 그림 칸 밖으로 삐져나온 맵(좌우)도 이 덮개가 가림 (전의 좌우 띠·위 선 다시 그리기 대신)
# 크기·흔들림은 아래 수치, 노이즈는 tools/crayon/crayon.py의 value_noise
import argparse
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'crayon'))
from crayon import value_noise  # noqa: E402

W, H = 1600, 900
UP = 2                              # 안에서 키워 그린 뒤 줄임 (가장자리 부드럽게)
LEFT, RIGHT, TOP, BOTTOM = 20, 1580, 90, 790   # 그림 칸 (위가 0인 화면 좌표) = config PLAY_* , 지금 선 바깥 끝
BAND = 6                            # 그림 칸 밖으로 덮는 띠 (헤더 아래 끝 79 · 원고지 위 끝 800과 닿지 않게)
PAPER = np.array([253, 251, 245], np.float32)
INK = np.array([66, 96, 145], np.float32)       # 지금 테두리 선 색
# 색칠 가장자리: 그림 칸 바깥 끝에서 안쪽으로 FILL_IN ± FILL_WOBBLE (느린 흔들림) ± FILL_JITTER (잔떨림)
FILL_IN, FILL_WOBBLE, FILL_JITTER = 9.0, 6.5, 1.0
FILL_GRAIN = 4.0                    # 색칠 가장자리 안쪽 이만큼까지 종이가 군데군데 비침 (px)
CORNER_R = (4, 10)                  # 색칠 모서리 둥글기 (px, 모서리마다 무작위)
# 테두리 선: 가운데가 바깥 끝에서 LINE_IN ± LINE_WOBBLE, 굵기 LINE_W ± LINE_W_VAR, 모서리 밖으로 LINE_OVER px
LINE_IN, LINE_WOBBLE = 3.0, 3.0
LINE_TILT = 2.5                     # 변마다 한쪽 끝이 다른 쪽보다 최대 이만큼 안·밖으로 (손으로 그은 선은 평행하지 않음)
LINE_W, LINE_W_VAR = 3.4, 1.0
LINE_OVER = (2, 9)


def wobble(n, rng, amp, jitter, slow=260.0, mid=45.0, fast=9.0):
    # 길이 n(px, 키운 좌표)의 흔들림: 느린 굴곡 amp + 중간 굴곡 amp × 0.35 + 잔떨림 jitter (가운데 0)
    def norm(p):
        a = value_noise(1, n, p * UP, rng)[0] - 0.5
        return a / (np.abs(a).max() + 1e-6)
    return (norm(slow) + 0.35 * norm(mid)) / 1.35 * amp * UP + norm(fast) * jitter * UP


def make(seed):
    rng = np.random.default_rng(seed)
    w, h = W * UP, H * UP
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    L, R, T, B = LEFT * UP, RIGHT * UP, TOP * UP, BOTTOM * UP

    # ---- 색칠 가장자리: 변마다 안쪽 깊이 (위·아래는 x로, 좌·우는 y로)
    def depth(n):
        return np.maximum(FILL_IN * UP + wobble(n, rng, FILL_WOBBLE, FILL_JITTER), 1.0 * UP)
    dl, dr = depth(h)[ys.astype(int)], depth(h)[ys.astype(int)]
    dt, db = depth(w)[xs.astype(int)], depth(w)[xs.astype(int)]
    il, ir = xs - (L + dl), (R + 1 - dr) - xs        # 각 변에서 안쪽으로 얼마나 들어왔는지 (음수 = 밖)
    it, ib = ys - (T + dt), (B + 1 - db) - ys
    inside = np.minimum(np.minimum(il, ir), np.minimum(it, ib))
    # 모서리 둥글게 (모서리마다 반지름 따로)
    for ax, ay in ((il, it), (ir, it), (il, ib), (ir, ib)):
        r = rng.uniform(*CORNER_R) * UP
        m = (ax < r) & (ay < r)
        inside[m] = np.minimum(inside[m], r - np.hypot(r - ax[m], r - ay[m]))
    # 가장자리 결: 안쪽 FILL_GRAIN px까지 종이가 비치는 정도 (가장자리 1 -> 안쪽 0) × 알갱이
    grain = value_noise(h, w, 3 * UP, rng) * 0.6 + value_noise(h, w, 1.2 * UP, rng) * 0.4
    edge = np.clip(1 - inside / (FILL_GRAIN * UP), 0, 1)
    paper_a = np.where(inside <= 0, 1.0, np.clip((edge ** 1.5) * 1.6 - grain * 0.9, 0, 1))

    # ---- 덮개 범위: 그림 칸 둘레 띠 (밖으로 BAND, 좌우는 화면 끝까지)
    # 세로는 칸 위아래 BAND 안, 가로는 화면 끝까지 (좌우로 삐져나온 맵을 가림), 칸 안쪽 40px보다 깊은 곳은 투명
    near = (xs < L + 40 * UP) | (xs > R - 40 * UP) | (ys < T + 40 * UP) | (ys > B - 40 * UP)
    band = near & (ys >= T - BAND * UP) & (ys <= B + BAND * UP)
    alpha = np.where(band, paper_a, 0.0)

    # ---- 테두리 선: 변마다 한 획 (중심선 흔들림 + 굵기 변화), 모서리 밖으로 조금
    line_a = np.zeros((h, w), np.float32)
    ink_grain = value_noise(h, w, 2 * UP, rng)

    def stroke(along, across, base, length, start, end, sign):
        # along: 획 방향 좌표, across: 가로지르는 좌표, base: 선 바깥 끝, sign: 안쪽 방향 (+1 / -1)
        n = int(length)
        tilt = rng.uniform(-LINE_TILT, LINE_TILT) * UP * (np.arange(n) / n - 0.5) * 2
        center = base + sign * (LINE_IN * UP + wobble(n, rng, LINE_WOBBLE, 0.5, slow=300.0) + tilt)
        half = (LINE_W * UP + wobble(n, rng, LINE_W_VAR, 0.3, slow=120.0)) / 2
        idx = np.clip(along.astype(int), 0, n - 1)
        d = np.abs(across - center[idx]) - half[idx]
        a = np.clip(0.5 - d / UP, 0, 1)                      # 1px 정도로 부드러운 가장자리
        # 획 끝: start ~ end 밖은 없음, 끝 몇 px은 가늘어짐
        t = np.minimum(along - start, end - along)
        a *= np.clip(t / (3 * UP), 0, 1)
        return a

    for kind in ('left', 'right', 'top', 'bottom'):
        o1, o2 = [rng.uniform(*LINE_OVER) * UP for _ in range(2)]
        if kind in ('left', 'right'):
            base = L if kind == 'left' else R + UP
            a = stroke(ys, xs, base, h, T - o1, B + UP + o2, 1 if kind == 'left' else -1)
        else:
            base = T if kind == 'top' else B + UP
            a = stroke(xs, ys, base, w, L - o1, R + UP + o2, 1 if kind == 'top' else -1)
        line_a = np.maximum(line_a, a)
    # 크레용 결: 선 안에서 군데군데 옅게 (꾹 누른 곳은 진하게)
    line_a *= np.clip(1.15 - ink_grain * 0.55, 0.45, 1)

    # ---- 합치기: 종이(alpha) 위에 선
    out_a = line_a + alpha * (1 - line_a)
    rgb = (INK[None, None] * line_a[..., None] + PAPER[None, None] * (alpha * (1 - line_a))[..., None])
    rgb = rgb / np.maximum(out_a[..., None], 1e-6)
    img = np.dstack([np.clip(rgb, 0, 255), np.clip(out_a * 255, 0, 255)]).astype(np.uint8)
    im = Image.fromarray(img, 'RGBA')
    # 줄이기: 미리 곱한 알파로 평균 (가장자리에 검은 테가 생기지 않게)
    pm = np.asarray(im, np.float32)
    pm[..., :3] *= pm[..., 3:] / 255
    small = Image.fromarray(pm.astype(np.uint8), 'RGBA').resize((W, H), Image.BOX)
    s = np.asarray(small, np.float32)
    s[..., :3] = np.where(s[..., 3:] > 0, s[..., :3] * 255 / np.maximum(s[..., 3:], 1), 0)
    return Image.fromarray(np.clip(s, 0, 255).astype(np.uint8), 'RGBA')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, default=7)
    ap.add_argument('--out', default=os.path.join(ROOT, 'resource', 'play_edge.png'))
    args = ap.parse_args()
    make(args.seed).save(args.out)
    print('saved', args.out)
