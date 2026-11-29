# 결과 화면 (w4_3): 지는 순간 장 넘김(page_turn) 아래의 새 장 = 결과 장
# 일기장 틀 + 헤더(진 순간의 점수) + 그림 칸 결과 그림 + 원고지 (장 넘김 뒤 사유 문장을 한 글자씩)
# 결과 그림: resource/result/result_<cause>.png (1560 x 700 = 그림 칸 전체), 없으면 종이색 사각형 + "준비 중" 글자
import os

from pico2d import load_font, load_image

import camera
import config
import font_data
import game_framework
import page_turn
import parts

CAUSES = ('guard', 'janitor', 'cat', 'drunk', 'drone')   # 디버그 Y 순서
_images = {}        # cause: 그림 (없으면 None), 처음 쓸 때 한 번만 읽음
_missing_font = None


def image(cause):
    if cause not in _images:
        path = f'resource/result/result_{cause}.png'
        _images[cause] = load_image(path) if os.path.exists(path) else None
    return _images[cause]


class ResultScreen:
    def __init__(self, cause):
        self.cause = cause
        self.text = font_data.LOSE_TEXT[cause]     # 원고지 사유 문장
        self.time = 0.0         # 장 넘김이 끝난 뒤 흐른 시간
        self.write_end = len(self.text) * config.TIP_CHAR_TIME     # 다 써지는 시각 (팁 쓰기와 같은 속도)

    def update(self):
        # 장 넘김 동안은 play_mode가 이 update를 부르지 않음 (넘김이 끝난 뒤부터 시간이 흐름)
        self.time += game_framework.frame_time

    def ready(self):
        # 아무 키를 받는지
        return not page_turn.active()

    def draw_picture(self):
        # 그림 칸 결과 그림 (흔들림은 월드처럼 가로로만)
        x, y = config.RESULT_IMG_X + camera.offset(), config.RESULT_IMG_Y
        w, h = config.RESULT_IMG_W, config.RESULT_IMG_H
        img = image(self.cause)
        if img is not None:
            img.draw(x, y, w, h)
            return
        global _missing_font
        parts.fill_rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, config.RESULT_MISSING_COLOR)
        if _missing_font is None:
            _missing_font = load_font(config.FONT_PATH, config.RESULT_MISSING_TEXT_SIZE)
        font_data.draw_text_center(_missing_font, f'result_{self.cause}.png 준비 중', x, y, config.RESULT_MISSING_TEXT_COLOR)

    def draw_page(self, hud, paper):
        # 결과 장 전체: 일기장 틀 -> 결과 그림 -> 종이 결 -> 헤더·원고지
        hud.frame.draw(config.SCREEN_W / 2, config.SCREEN_H / 2)
        self.draw_picture()
        if paper:
            paper.draw((config.PLAY_LEFT + config.PLAY_RIGHT) / 2, (config.PLAY_BOTTOM + config.PLAY_TOP) / 2)
        hud.draw_result(self.text, int(self.time / config.TIP_CHAR_TIME))
