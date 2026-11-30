from pico2d import open_canvas, close_canvas

import image_cache
image_cache.install()   # 같은 그림은 한 번만 읽음: 게임 모듈을 import하기 전에 (그 안의 load_image가 캐시 함수가 되도록)

import config  # noqa: E402
import game_framework  # noqa: E402
import title_mode  # noqa: E402

open_canvas(config.SCREEN_W, config.SCREEN_H, sync=config.VSYNC)
game_framework.run(title_mode)
close_canvas()
