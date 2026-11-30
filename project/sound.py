# 소리 (w4_5 SND): BGM 5곡 · 효과음 · 반복 소리(루프) · 음소거
# 시작할 때 init()으로 모두 한 번 불러 둠 (open_canvas 뒤). 파일이 없거나 못 읽으면 경고만 내고 그 소리는 조용히 넘어감
# 불러오기는 pico2d load_music / load_wav, 페이드·채널 볼륨·루프 멈춤은 sdl2.sdlmixer 직접 (page_turn.py처럼)
#   pico2d Music.music = Mix_Music 포인터, Wav.wav = Mix_Chunk 포인터
# 볼륨 0 ~ 1 -> SDL 0 ~ 128
#   효과음 = 부른 볼륨 × SFX_GAIN[이름] × SFX_VOLUME, BGM = BGM_GAIN[이름] × BGM_VOLUME (음소거면 0)
# BGM: 지금 곡을 줄이고(Mix_FadeOutMusic) 다 줄면(Mix_PlayingMusic() == 0) 새 곡을 키우며 무한 반복 (update에서)
#   기다리는 동안 다른 bgm()이 불리면 마지막 것만
# 루프: key(예: 드론 객체)마다 채널 하나, 매 프레임 loop()를 부르면 볼륨만 바뀜
#   이번 프레임에 loop()가 안 불린 루프는 update()가 멈춤 (장 넘김·결과 화면처럼 게임이 멈추면 저절로 조용)
# 채널은 비어 있는 것을 먼저 골라 볼륨을 정한 뒤 재생 (재생 뒤 볼륨을 바꾸면 앞부분이 이전 볼륨으로 날 수 있음)
import ctypes
import os
import time

import pico2d.pico2d as p2
from pico2d import load_font, load_music, load_wav
import parts
from sdl2.sdlttf import TTF_SizeUTF8
from sdl2.sdlmixer import (MIX_FADING_OUT, Mix_AllocateChannels, Mix_FadeInMusic, Mix_FadeOutChannel,
                           Mix_FadeOutMusic, Mix_FadingMusic, Mix_GroupAvailable, Mix_HaltChannel, Mix_HaltMusic,
                           Mix_PlayChannel, Mix_Playing, Mix_PlayingMusic, Mix_PlayMusic, Mix_Volume, Mix_VolumeMusic)

import camera
import config

BGM_DIR = 'resource/sound/bgm/'
SFX_DIR = 'resource/sound/sfx/'
BGM_NAMES = ('bgm_title', 'bgm_day', 'bgm_boss', 'bgm_night', 'bgm_result')
SFX_NAMES = ('box_jump', 'box_drop', 'box_land', 'box_pickup', 'box_full', 'box_hit', 'box_dizzy', 'box_slam',
             'box_tape_lose', 'guard_catch', 'pigeon_alert', 'window_rattle', 'window_open', 'puddle_splash',
             'boss_sweep', 'boss_dustpan', 'boss_slam', 'boss_wave', 'boss_hurt', 'boss_angry', 'boss_down',
             'plus_time', 'drunk_hiccup', 'drunk_hum', 'cat_wake', 'cat_sleep', 'drone_buzz', 'night_end',
             'page_turn', 'result_jingle', 'stamp', 'ui_hover', 'ui_click')

enabled = False     # 소리 장치가 열렸는지 (pico2d open_canvas가 정함), 아니면 모든 함수가 아무것도 안 함
muted = False
musics = {}         # 이름: pico2d Music (못 읽으면 None)
chunks = {}         # 이름: pico2d Wav (못 읽으면 None)
playing = None      # 지금 나오는 곡 이름 (줄이는 중이어도)
pending = None      # (곡 이름 또는 None, 키우는 시간): 지금 곡이 다 줄면 틀 곡
last_play = {}      # 효과음 이름: 마지막으로 낸 시각 (SFX_COOLDOWN)
loops = {}          # key: [이름, 채널(-1 = 안 남), 부른 볼륨]
touched = set()     # 이번 프레임에 loop()가 불린 key
_font = None        # 음소거 표시·디버그 글자


def init():
    global enabled
    enabled = bool(getattr(p2, 'audio_on', False))
    if not enabled:
        print('WARNING: 소리 장치가 없어 소리를 끔')
        return
    Mix_AllocateChannels(config.SOUND_CHANNELS)
    for name in BGM_NAMES:
        musics[name] = load(load_music, BGM_DIR + name + '.ogg')
    for name in SFX_NAMES:
        chunks[name] = load(load_wav, SFX_DIR + name + '.wav')


def load(loader, path):
    if not os.path.exists(path):
        print(f'WARNING: 소리 파일 없음 {path}')
        return None
    try:
        return loader(path)
    except (IOError, OSError):
        print(f'WARNING: 소리 파일을 읽지 못함 {path}')
        return None


def to_sdl(v):
    return max(0, min(128, round(v * 128)))


def ms(seconds):
    return max(0, int(seconds * 1000))


def bgm_volume(name):
    if muted or name is None:
        return 0.0
    return config.BGM_GAIN.get(name, 1.0) * config.BGM_VOLUME


def sfx_volume(name, volume):
    if muted:
        return 0.0
    return volume * config.SFX_GAIN.get(name, config.SFX_GAIN_DEFAULT) * config.SFX_VOLUME


# ---------- BGM ----------
def bgm(name, fade=None):
    # name 곡으로 (fade초 동안 줄이고 키움), 같은 곡이 이미 나오거나 틀 차례면 아무것도 안 함, None이면 끄기만
    global pending
    fade = config.BGM_FADE if fade is None else fade
    target = pending[0] if pending is not None else playing
    if name == target:
        return
    if enabled and pending is None and Mix_PlayingMusic() and Mix_FadingMusic() != MIX_FADING_OUT:
        if fade > 0:
            Mix_FadeOutMusic(ms(fade))
        else:
            Mix_HaltMusic()
    pending = (name, fade)


def update_bgm():
    # 지금 곡이 다 줄었으면 기다리던 곡을 키우며 시작
    global pending, playing
    if pending is None or (enabled and Mix_PlayingMusic()):
        return
    name, fade = pending
    pending = None
    playing = name
    music = musics.get(name) if name is not None else None
    if not enabled or music is None:
        return
    Mix_VolumeMusic(to_sdl(bgm_volume(name)))
    if fade > 0:
        Mix_FadeInMusic(music.music, -1, ms(fade))
    else:
        Mix_PlayMusic(music.music, -1)


# ---------- 효과음 ----------
def play_chunk(name, volume, repeat):
    # 비어 있는 채널에 볼륨을 먼저 정하고 재생, 받은 채널 (못 내면 -1)
    chunk = chunks.get(name)
    if not enabled or chunk is None:
        return -1
    channel = Mix_GroupAvailable(-1)
    if channel == -1:
        return -1       # 채널이 모두 쓰이는 중
    Mix_Volume(channel, to_sdl(volume))
    return Mix_PlayChannel(channel, chunk.wav, repeat)


def sfx(name, volume=1.0):
    # 한 번 재생, 같은 소리는 SFX_COOLDOWN 안에 다시 내지 않음
    if muted or volume <= 0:
        return
    now = time.perf_counter()
    if now - last_play.get(name, -1.0) < config.SFX_COOLDOWN:
        return
    last_play[name] = now
    play_chunk(name, sfx_volume(name, volume), 0)


def loop(key, name, volume=1.0):
    # key마다 하나씩 반복 재생, 이미 나오면 볼륨만 바꿈 (매 프레임 불러도 됨), 볼륨이 0이면 멈춤
    if volume <= 0:
        stop_loop(key)
        return
    touched.add(key)
    entry = loops.get(key)
    if entry is not None and entry[0] == name and entry[1] != -1 and Mix_Playing(entry[1]):
        entry[2] = volume
        Mix_Volume(entry[1], to_sdl(sfx_volume(name, volume)))
        return
    if entry is not None:
        stop_loop(key, 0)
        touched.add(key)
    loops[key] = [name, play_chunk(name, sfx_volume(name, volume), -1), volume]


def stop_loop(key, fade=None):
    fade = config.LOOP_FADE if fade is None else fade
    entry = loops.pop(key, None)
    touched.discard(key)
    if entry is None or entry[1] == -1 or not enabled:
        return
    if fade > 0:
        Mix_FadeOutChannel(entry[1], ms(fade))
    else:
        Mix_HaltChannel(entry[1])


def stop_all_loops(fade=None):
    # 장면이 바뀔 때, 다시 시작할 때
    for key in list(loops):
        stop_loop(key, fade)


def update(dt):
    # 매 프레임 (game_framework.run, 모드 update 뒤): BGM 바꾸기, 이번 프레임에 안 불린 루프 멈춤
    update_bgm()
    for key in list(loops):
        if key not in touched:
            stop_loop(key)
    touched.clear()


# ---------- 음소거 ----------
def toggle_mute():
    # 음소거: BGM·모든 채널 볼륨 0 (루프는 다음 loop()에서 다시 맞춰짐), 끄는 동안의 효과음은 내지 않음
    global muted
    muted = not muted
    if not enabled:
        return
    Mix_VolumeMusic(to_sdl(bgm_volume(playing)))
    if muted:
        Mix_Volume(-1, 0)
    else:
        for name, channel, volume in loops.values():
            if channel != -1:
                Mix_Volume(channel, to_sdl(sfx_volume(name, volume)))


# ---------- 거리 볼륨·화면 밖 ----------
def distance_volume(dx, same_floor=True):
    # 가로 거리 |dx| -> 1 (NEAR 안) ~ 0 (FAR 밖), 사이는 (1 - t)², 층이 다르면 SOUND_FLOOR_MUL
    d = abs(dx)
    if d <= config.SOUND_NEAR:
        v = 1.0
    elif d >= config.SOUND_FAR:
        v = 0.0
    else:
        t = (d - config.SOUND_NEAR) / (config.SOUND_FAR - config.SOUND_NEAR)
        v = (1 - t) ** 2
    return v if same_floor else v * config.SOUND_FLOOR_MUL


def on_screen(world_x):
    # 화면에서 SFX_OFFSCREEN 넘게 벗어나지 않았는지 (방해물 소리)
    sx = camera.to_screen(world_x)
    return -config.SFX_OFFSCREEN <= sx <= config.SCREEN_W + config.SFX_OFFSCREEN


# ---------- 화면 표시 ----------
def font():
    global _font
    if _font is None:
        _font = load_font(config.FONT_PATH, config.SOUND_UI_SIZE)
    return _font


def text_width(text):
    w, h = ctypes.c_int(), ctypes.c_int()
    TTF_SizeUTF8(font().font, text.encode('utf-8'), ctypes.byref(w), ctypes.byref(h))
    return w.value


def debug_lines():
    # 지금 BGM (바뀌는 중이면 -> 다음 곡), 나오는 루프마다 이름·부른 볼륨·최종 볼륨
    head = f'BGM {playing or "-"}'
    if pending is not None:
        head += f' -> {pending[0] or "끔"}'
    lines = [head + (' (음소거)' if muted else '')]
    for name, channel, volume in loops.values():
        state = f'ch{channel}' if channel != -1 else '안 남'
        lines.append(f'  {name} {volume:.2f} -> {sfx_volume(name, volume):.2f} {state}')
    return lines


def draw_overlay(debug=False):
    # 모든 모드의 draw 끝에서: 음소거면 오른쪽 위 '소리 끔', debug(F1)면 왼쪽 아래 BGM·루프 목록
    if muted:
        x, y = config.SOUND_MUTE_POS
        text = '소리 끔'
        draw_lines([text], x - text_width(text), y, config.SOUND_MUTE_COLOR)
    if debug:
        draw_lines(debug_lines(), *config.SOUND_DEBUG_POS, config.SOUND_DEBUG_COLOR)


def draw_lines(lines, x, y, color):
    # 글자 줄들 (x = 왼쪽 끝, y = 마지막 줄 가운데, 위로 쌓음) + 밑에 종이색 판
    step = config.SOUND_UI_SIZE * 1.2
    pad, half = config.SOUND_UI_PAD, config.SOUND_UI_SIZE * 0.6
    width = max(text_width(line) for line in lines)
    parts.fill_rect(x - pad, y - half - pad, x + width + pad, y + step * (len(lines) - 1) + half + pad, config.SOUND_UI_BG)
    for i, line in enumerate(reversed(lines)):     # 첫 줄 = 맨 위
        font().draw(x, y + i * step, line, color)
