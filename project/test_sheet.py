# 확인용: python project/test_sheet.py  (저장소 루트에서 실행) - 박스 동작을 모두 반복 재생
from pico2d import *
from sprite_data import *
names = list(BOX_ANIM)
open_canvas(140 * 5, 160 * ((len(names) + 4) // 5))
box = load_image(BOX_IMAGE); t = 0.0
running = True
while running:
    for e in get_events():
        if e.type in (SDL_QUIT,) or (e.type == SDL_KEYDOWN and e.key == SDLK_ESCAPE): running = False
    clear_canvas()
    for i, a in enumerate(names):
        r, c = divmod(i, 5)
        draw_box(box, a, t * 8, 70 + c * 140, get_canvas_height() - 140 - r * 160)
    update_canvas(); delay(0.016); t += 0.016
close_canvas()
