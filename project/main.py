import os
import sys

# 패키징된 exe(tools/package/build.py)로 실행하면 exe가 있는 폴더를 기준으로 resource/, save/를 찾음
if getattr(sys, 'frozen', False):
    os.chdir(os.path.dirname(sys.executable))

from pico2d import open_canvas, close_canvas  # noqa: E402

import image_cache
image_cache.install()   # 같은 그림은 한 번만 읽음: 게임 모듈을 import하기 전에 (그 안의 load_image가 캐시 함수가 되도록)

import config  # noqa: E402
import game_framework  # noqa: E402
import screen  # noqa: E402
import sound  # noqa: E402
import title_mode  # noqa: E402

open_canvas(config.SCREEN_W, config.SCREEN_H, sync=config.VSYNC)
screen.init()    # 전체화면 (config.FULLSCREEN), 게임 좌표는 그대로 1600 x 900
sound.init()     # 소리를 모두 한 번 불러 둠 (open_canvas가 소리 장치를 연 뒤)
game_framework.run(title_mode)
close_canvas()
