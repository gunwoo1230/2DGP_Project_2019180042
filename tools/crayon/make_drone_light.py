# 택배 드론 불빛 (resource/parts/night_drone_light.png): 렌즈에서 지붕으로 퍼지는 사다리꼴을 노란 크레용으로 칠한 그림
# 저장소 루트에서: python tools/crayon/make_drone_light.py
# 크기: 아랫변 폭 BOTTOM_W(= config DRONE_LIGHT_W) + 여백, 높이 HEIGHT(= config DRONE_HEIGHT), 윗변 폭 TOP_W(= DRONE_LIGHT_TOP_W)
#   게임은 그림 아랫변을 불빛 아랫변(지붕)에, 윗변을 렌즈에 맞춰 세로로 늘려 그림 (경사 지붕이면 조금 늘어남)
# 칠: 노란 바탕에 비스듬한 밝은 크레용 결(끊기고 굵기가 다름) + 종이 알갱이, 렌즈 쪽이 진하고 지붕 쪽으로 옅어짐, 가장자리는 들쭉날쭉
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'crayon'))
from crayon import value_noise  # noqa: E402

TOP_W, BOTTOM_W, HEIGHT = 40, 200, 176
MARGIN = 6                          # 그림 좌우 여백 (가장자리 흔들림이 잘리지 않게)
UP = 3
COLOR = np.array([255, 226, 96], np.float32)     # 크레용 노랑 바탕
STREAK = np.array([255, 250, 214], np.float32)   # 밝은 결 (크림색)
ALPHA_TOP, ALPHA_BOTTOM = 0.9, 0.62             # 렌즈 쪽 / 지붕 쪽 진하기 (박스는 불빛 위에 그려지므로 진해도 가려지지 않음)
STROKE_ANGLE, STROKE_PERIOD = 32, 9.0           # 크레용 결 기울기 (도), 줄 간격 (px)
EDGE_WOBBLE = 2.5                               # 옆 가장자리 들쭉날쭉 (px)
SEED = 11


def make():
    rng = np.random.default_rng(SEED)
    w, h = (BOTTOM_W + 2 * MARGIN) * UP, HEIGHT * UP
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    t = ys / (h - 1)                                    # 0 = 윗변(렌즈), 1 = 아랫변(지붕)
    cx = w / 2
    half = (TOP_W + (BOTTOM_W - TOP_W) * t) * UP / 2
    # 옆 가장자리: 줄마다 흔들림 (느린 굴곡 + 잔떨림)
    wob = (value_noise(h, 1, 30 * UP, rng)[:, :1] - 0.5) * 2 * EDGE_WOBBLE * UP \
        + (value_noise(h, 1, 4 * UP, rng)[:, :1] - 0.5) * 1.2 * UP
    inside = np.clip((half + wob - np.abs(xs - cx)) / (1.2 * UP), 0, 1)
    # 크레용 결: 비스듬한 줄무늬, 줄 위치를 노이즈로 흔들어 손으로 그은 듯
    a = np.radians(STROKE_ANGLE)
    u = xs * np.cos(a) + ys * np.sin(a)
    jitter = (value_noise(h, w, 12 * UP, rng) - 0.5) * 2.2 * UP
    stripe = 0.5 + 0.5 * np.cos(2 * np.pi * (u + jitter) / (STROKE_PERIOD * UP))
    # 결은 가늘고 군데군데 끊김 (결 방향을 따라 노이즈로 켜고 끔)
    breaks = value_noise(h, w, 18 * UP, rng) * 0.6 + value_noise(h, w, 5 * UP, rng) * 0.4
    streak = np.clip((stripe - 0.72) * 4.5, 0, 1) * np.clip((breaks - 0.35) * 3, 0, 1)
    grain = value_noise(h, w, 1.5 * UP, rng)
    paper = (grain > 0.2).astype(np.float32)            # 종이 알갱이에 칠이 안 묻은 점
    fade = ALPHA_TOP + (ALPHA_BOTTOM - ALPHA_TOP) * t ** 0.8
    alpha = inside * fade * (0.6 + 0.4 * paper) * (1 - 0.25 * streak)
    # 지붕에 닿는 아랫변은 살짝 진하게 (빛이 떨어진 자리)
    alpha *= 1 + 0.35 * np.clip((t - 0.9) / 0.1, 0, 1)
    rgba = np.zeros((h, w, 4), np.float32)
    rgba[..., :3] = (COLOR + (STREAK - COLOR) * streak[..., None]) * (0.95 + 0.05 * grain[..., None])
    rgba[..., 3] = np.clip(alpha, 0, 1) * 255
    big = Image.fromarray(rgba.astype(np.uint8), 'RGBA')
    pm = np.asarray(big, np.float32)
    pm[..., :3] *= pm[..., 3:] / 255
    small = np.asarray(Image.fromarray(pm.astype(np.uint8), 'RGBA').resize((w // UP, h // UP), Image.BOX), np.float32)
    small[..., :3] = np.where(small[..., 3:] > 0, small[..., :3] * 255 / np.maximum(small[..., 3:], 1), 0)
    return Image.fromarray(np.clip(small, 0, 255).astype(np.uint8), 'RGBA')


if __name__ == '__main__':
    path = os.path.join(ROOT, 'resource', 'parts', 'night_drone_light.png')
    make().save(path)
    print('saved', path)
