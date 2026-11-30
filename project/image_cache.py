# 그림 미리 읽기
# - 같은 PNG는 한 번만 읽음: pico2d.load_image를 캐시하는 함수로 바꿔 끼움 (install, main.py에서 다른 모듈을 import하기 전에)
#   게임 그림은 그릴 때마다 알파·색·블렌드를 정하고 되돌리므로 같은 텍스처를 나눠 써도 됨
#   (전에는 게임 시작마다 배경·HUD 그림 32장을 다시 읽어 0.6초, 처음에는 파츠·이펙트까지 2.5초 멈췄음)
# - warm(budget): 타이틀에서 노는 동안 게임 그림을 미리 읽어 둠 (게임 시작 확대 -> 넘기기 사이에 멈추던 것)
#   PNG 풀기(느림, 한 장 20 ~ 130ms)는 뒤 스레드가 하고, 메인은 프레임마다 budget초 안에서 텍스처만 만듦
#   budget=None이면 남은 것을 다 기다려 만듦
import os
import queue
import threading
import time

import pico2d
import pico2d.pico2d as p2
from sdl2 import SDL_CreateTextureFromSurface, SDL_FreeSurface
from sdl2.sdlimage import IMG_Load

_cache = {}
_original = pico2d.load_image
_ready = queue.Queue()  # 뒤 스레드가 푼 (경로, 서피스), 끝나면 None
_thread = None
_done = False


def key(path):
    return os.path.normpath(path)


def load_image(path):
    k = key(path)
    if k not in _cache:
        _cache[k] = _original(path)
    return _cache[k]


def install():
    pico2d.load_image = load_image


def warm_paths():
    # 게임이 읽는 그림 (play_mode.init이 읽는 것부터), 결과 화면 그림은 빼고
    paths = []
    for folder in ('resource', 'resource/placeholder', 'resource/parts'):
        paths += [f'{folder}/{n}' for n in sorted(os.listdir(folder)) if n.endswith('.png')]
    paths += [f'resource/fx/{n}' for n in sorted(os.listdir('resource/fx')) if n.endswith('.png')]
    return paths


def decode(paths):
    for path in paths:
        _ready.put((path, IMG_Load(path.encode('utf-8'))))
    _ready.put(None)


def register():
    # 파츠·이펙트 모듈의 자기 목록도 채움 (그림은 캐시에서 바로)
    import fx_sheet     # 게임 모듈은 install 뒤에 (그 안의 from pico2d import load_image가 캐시 함수를 받도록)
    import parts
    parts.preload()
    fx_sheet.preload()


def warm(budget):
    global _thread, _done
    if _done:
        return
    if _thread is None:
        _thread = threading.Thread(target=decode, args=(warm_paths(),), daemon=True)
        _thread.start()
    start = time.perf_counter()
    while budget is None or time.perf_counter() - start < budget:
        try:
            item = _ready.get(block=budget is None)
        except queue.Empty:
            return
        if item is None:
            register()
            _done = True
            return
        path, surface = item
        if surface:
            if key(path) not in _cache:
                _cache[key(path)] = p2.Image(SDL_CreateTextureFromSurface(p2.renderer, surface))
            SDL_FreeSurface(surface)
