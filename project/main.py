from pico2d import open_canvas, close_canvas

import config
import game_framework
import title_mode

open_canvas(config.SCREEN_W, config.SCREEN_H, sync=config.VSYNC)
game_framework.run(title_mode)
close_canvas()
