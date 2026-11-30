# 그림일기 한 장 넘기기: 다음 날로 넘어갈 때 지금 화면(일기장 한 장 전체)을 찍어 두고,
# 새 장 위에서 그 장이 왼쪽 끝을 축으로 오른쪽 끝부터 들려 왼쪽으로 넘어가는 모양을 그림 (보통 책)
# - 찍기: 화면과 같은 크기의 텍스처에 한 번 그려 둠 (SDL_SetRenderTarget)
# - 넘기기: 장을 세로 띠 PAGE_TURN_STRIPS개로 나눈 메시 (SDL_RenderGeometry)
#   축에서 바깥쪽으로 갈수록 각도를 조금씩 더해 종이가 말리고, 원근으로 들린 끝이 커지며, 기울수록 어두워짐
#   뒷면이 보이는 띠는 종이색, 넘어가는 끝 오른쪽(새 장 위)에 그림자
# - 넘기는 동안 게임은 멈춤 (play_mode.update가 넘기기만 진행)
import math

import pico2d.pico2d as p2
from sdl2 import (SDL_BLENDMODE_BLEND, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_TARGET, SDL_Color,
                  SDL_CreateTexture, SDL_FPoint, SDL_RenderClear, SDL_RenderGeometry, SDL_SetRenderDrawBlendMode,
                  SDL_SetRenderDrawColor,
                  SDL_SetRenderTarget, SDL_SetTextureBlendMode, SDL_Vertex)

import config
import game_framework
import sound

texture = None      # 찍어 둔 옛 장 (한 번 만들어 계속 씀)
time = None         # 넘기기 시작 뒤 흐른 시간, None이면 넘기는 중이 아님
redraw = None       # 넘기는 동안 매 프레임 옛 장을 다시 찍는 함수 (None = 시작할 때 한 번만, start(live=True))


def active():
    return time is not None


def start(draw_page, live=False):
    # draw_page(): 지금 장을 그리는 함수 (play_mode의 화면 그리기, update_canvas 없이)
    # live: 넘기는 동안에도 옛 장이 움직임 (타이틀 확대 끝과 겹쳐 넘김) -> 매 update마다 다시 찍음
    global time, redraw
    time = 0.0
    redraw = draw_page if live else None
    capture(draw_page)
    sound.sfx('page_turn')     # 패배·밤 끝·타이틀 -> 게임


def capture(draw_page):
    global texture
    w, h = config.SCREEN_W, config.SCREEN_H
    if texture is None:
        texture = SDL_CreateTexture(p2.renderer, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_TARGET, w, h)
        SDL_SetTextureBlendMode(texture, SDL_BLENDMODE_BLEND)
    SDL_SetRenderTarget(p2.renderer, texture)
    SDL_SetRenderDrawColor(p2.renderer, 255, 255, 255, 255)
    SDL_RenderClear(p2.renderer)
    draw_page()
    SDL_SetRenderTarget(p2.renderer, None)


def update():
    global time, redraw
    time += game_framework.frame_time
    if time >= config.PAGE_TURN_TIME:
        time, redraw = None, None
    elif redraw is not None:
        capture(redraw)     # 그리기 전(update)에 찍어 둠 (화면을 그리는 도중에 대상을 바꾸지 않게)


def progress():
    # 0 ~ 1, 천천히 들리다가 빨라지고 끝에서 다시 느려짐
    t = min(time / config.PAGE_TURN_TIME, 1.0)
    return t * t * (3 - 2 * t)


def vertex(x, y, color, u=0.0, v=0.0):
    # x, y = SDL 화면 좌표 (위가 0), color = (r, g, b, a) 0 ~ 255
    return SDL_Vertex(SDL_FPoint(x, y), SDL_Color(*[max(0, min(255, round(c))) for c in color]), SDL_FPoint(u, v))


def draw_quads(quads, tex):
    # quads: [(왼쪽 위, 오른쪽 위, 오른쪽 아래, 왼쪽 아래) 꼭짓점] -> 삼각형 2개씩
    if not quads:
        return
    verts = []
    for a, b, c, d in quads:
        verts += [a, b, c, a, c, d]
    arr = (SDL_Vertex * len(verts))(*verts)
    SDL_RenderGeometry(p2.renderer, tex, arr, len(verts), None, 0)


def draw():
    if time is None:
        return
    w, h = config.SCREEN_W, config.SCREEN_H
    cx, cy = w / 2, h / 2
    p = progress()
    SDL_SetRenderDrawBlendMode(p2.renderer, SDL_BLENDMODE_BLEND)     # 텍스처 없는 그림자·뒷면도 반투명
    theta = p * (math.pi / 2 + config.PAGE_TURN_END_ANGLE)
    curl = config.PAGE_TURN_CURL * math.sin(math.pi * p)    # 넘기는 중간에 가장 많이 말림
    focal = config.PAGE_TURN_FOCAL * w
    n = config.PAGE_TURN_STRIPS
    seg = w / n

    # 축(왼쪽 끝, u = 0)에서 바깥(오른쪽 끝, u = 1)으로 띠마다 각도를 더하며 펼침 -> (u, 화면 x, 크기 배율, 각도)
    cols = [(0.0, 0.0, 1.0, theta)]
    x, z = 0.0, 0.0
    for j in range(1, n + 1):
        u = j / n
        phi = theta + curl * (u - 0.5 / n)
        x += seg * math.cos(phi)
        z += seg * math.sin(phi)
        s = focal / (focal - z)
        cols.append((u, cx + (x - cx) * s, s, phi))

    front, back = [], []
    right_edge = 0.0
    for (u0, x0, s0, _), (u1, x1, s1, phi) in zip(cols, cols[1:]):
        # x0 = 축 쪽, x1 = 바깥쪽. 바깥쪽이 오른쪽에 있으면 앞면, 아니면 뒷면이 보임
        top0, bot0 = cy - cy * s0, cy + cy * s0
        top1, bot1 = cy - cy * s1, cy + cy * s1
        right_edge = max(right_edge, x0, x1)
        if x1 > x0:
            b = 255 * (1 - config.PAGE_TURN_DARK * math.sin(min(phi, math.pi / 2)))
            c = (b, b, b, 255)
            front.append((vertex(x0, top0, c, u0, 0), vertex(x1, top1, c, u1, 0),
                          vertex(x1, bot1, c, u1, 1), vertex(x0, bot0, c, u0, 1)))
        else:
            k = 0.78 + 0.22 * max(0.0, -math.cos(phi))      # 뒷면이 이쪽을 볼수록 밝음
            c = [ch * k for ch in config.PAGE_TURN_BACK] + [255]
            back.append((vertex(x1, top1, c), vertex(x0, top0, c), vertex(x0, bot0, c), vertex(x1, bot1, c)))

    # 넘어가는 끝 오른쪽, 새 장 위에 그림자 (끝에서 진하고 오른쪽으로 옅어짐)
    shade = config.PAGE_TURN_SHADOW * math.sin(min(theta, math.pi / 2)) * (1 - p)
    if right_edge > 0 and shade > 0:
        sw = config.PAGE_TURN_SHADOW_W * (0.4 + math.sin(min(theta, math.pi / 2)))
        dark, clear = (0, 0, 0, 255 * shade), (0, 0, 0, 0)
        draw_quads([(vertex(right_edge, 0, dark), vertex(right_edge + sw, 0, clear),
                     vertex(right_edge + sw, h, clear), vertex(right_edge, h, dark))], None)

    draw_quads(back, None)
    draw_quads(front, texture)
