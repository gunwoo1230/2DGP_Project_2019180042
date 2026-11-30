# Kenney OGG 한 개를 게임 효과음 WAV로: 모노 16bit 44.1kHz, 앞뒤 무음 자름, 최고 -3 dB (resource/sound/sfx 정리 규칙)
# 저장소 루트에서: python tools/sound/kenney_to_wav.py <원본.ogg> <결과.wav>
#   예) python tools/sound/kenney_to_wav.py sound/kenney/interface/minimize_008.ogg resource/sound/sfx/box_drop.wav
# OGG 풀기는 게임과 같은 SDL_mixer로 (ffmpeg 없이), numpy 필요
import ctypes
import sys
import wave

import numpy as np
import sdl2
import sdl2.sdlmixer as mx

RATE = 44100
PEAK_DB = -3.0          # 최고 크기
SILENCE_DB = -50.0      # 이보다 작으면 무음으로 보고 앞뒤를 자름
FADE_MS = 5             # 자른 끝이 딸깍거리지 않게 끝을 줄임


def decode(path):
    # SDL_mixer가 연 형식(44.1kHz, 16bit, 스테레오)으로 풀어 모노 float (-1 ~ 1)
    sdl2.SDL_Init(sdl2.SDL_INIT_AUDIO)
    if mx.Mix_OpenAudio(RATE, sdl2.AUDIO_S16SYS, 2, 1024) != 0:
        sys.exit('소리 장치를 열지 못함')
    chunk = mx.Mix_LoadWAV(path.encode('utf-8'))
    if not chunk:
        sys.exit(f'읽지 못함: {path}')
    c = chunk.contents
    data = np.frombuffer(ctypes.string_at(c.abuf, c.alen), dtype=np.int16).reshape(-1, 2)
    mx.Mix_FreeChunk(chunk)
    return data.mean(axis=1) / 32768.0


def process(a):
    limit = np.abs(a).max() * 10 ** (SILENCE_DB / 20)
    loud = np.nonzero(np.abs(a) > limit)[0]
    a = a[loud[0]:loud[-1] + 1]
    n = min(len(a), RATE * FADE_MS // 1000)
    a[-n:] *= np.linspace(1, 0, n)
    return a * (10 ** (PEAK_DB / 20) / np.abs(a).max())


def save(path, a):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(np.round(a * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    out = process(decode(src))
    save(dst, out)
    print(f'{dst}: {len(out) / RATE:.2f}초, 최고 {20 * np.log10(np.abs(out).max()):.1f} dB')
