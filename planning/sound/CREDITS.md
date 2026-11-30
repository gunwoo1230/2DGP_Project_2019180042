# 사운드 출처 (CREDITS)

> 정리본: `resource/sound/bgm/` (OGG q5, 스테레오, -16 LUFS, 끝 ↔ 처음 1.5초 겹쳐 루프) · `resource/sound/sfx/` (WAV 16bit 44.1kHz 모노, 최고 -3 dB, 앞뒤 무음 자름)
> 원본: 프로젝트 폴더 `sound/` (받은 그대로)
> ⚠ 표시는 출처를 아직 채우지 않은 칸 (곡/소리 이름, 만든 사람, 주소)

## BGM
| 파일 | 원본 | 곡 이름 · 만든 사람 | 주소 | 라이선스 |
|---|---|---|---|---|
| `bgm_title.ogg` | `bgm_title.mp3` | ⚠ | ⚠ | ⚠ |
| `bgm_day.ogg` | `bgm_day.mp3` | ⚠ | ⚠ | ⚠ |
| `bgm_boss.ogg` | `bgm_boss.mp3` | ⚠ | ⚠ | ⚠ |
| `bgm_night.ogg` | `bgm_night.mp3` | ⚠ | ⚠ | ⚠ |
| `bgm_result.ogg` | `bgm_result.mp3` | ⚠ | ⚠ | ⚠ |

## 효과음 — 받은 소리
| 파일 | 원본 (고른 번호) | 소리 이름 · 만든 사람 | 주소 | 라이선스 |
|---|---|---|---|---|
| `box_hit.wav` | `box_hit.wav` (10) | ⚠ | ⚠ | ⚠ |
| `box_land.wav` | `box_land.wav` | ⚠ | ⚠ | ⚠ |
| `box_tape_lose.wav` | `box_tape_lose.flac` (1) | ⚠ | ⚠ | ⚠ |
| `guard_catch.wav` | `guard_catch.wav` | ⚠ | ⚠ | ⚠ |
| `pigeon_alert.wav` | `pigeon_alert.wav` (1) | ⚠ | ⚠ | ⚠ |
| `window_rattle.wav` | `window_rattle.flac` | ⚠ | ⚠ | ⚠ |
| `window_open.wav` | `window_open.wav` (3) | ⚠ | ⚠ | ⚠ |
| `puddle_splash.wav` | `puddle_splash.wav` (2) | ⚠ | ⚠ | ⚠ |
| `boss_sweep.wav` | `boss_sweep.wav` (1) | ⚠ | ⚠ | ⚠ |
| `boss_dustpan.wav` | `boss_dustpan.wav` (4초 루프) | ⚠ | ⚠ | ⚠ |
| `boss_down.wav` | `boss_down.wav` (2) | ⚠ | ⚠ | ⚠ |
| `drunk_hiccup.wav` | `drunk_hiccup.wav` (1) | ⚠ | ⚠ | ⚠ |
| `drunk_hum.wav` | `drunk_hum.wav` (전체 루프) | ⚠ | ⚠ | ⚠ |
| `cat_wake.wav` | `cat_wake.wav` (2) | ⚠ | ⚠ | ⚠ |
| `cat_sleep.wav` | `cat_sleep.wav` | ⚠ | ⚠ | ⚠ |
| `drone_buzz.wav` | `drone_buzz.wav` (4초 루프) | ⚠ | ⚠ | ⚠ |
| `night_end.wav` | `night_end.wav` (4초, 페이드) | ⚠ | ⚠ | ⚠ |
| `page_turn.wav` | `page_turn.mp3` | ⚠ | ⚠ | ⚠ |
| `stamp.wav` | `stamp.wav` | ⚠ | ⚠ | ⚠ |

## 효과음 — Kenney (CC0, 출처 표시 의무 없음)
| 파일 | Kenney 팩 / 원본 |
|---|---|
| `ui_hover.wav` | Interface Sounds / `scratch_003.ogg` |
| `ui_click.wav` | Interface Sounds / `click_002.ogg` |
| `box_pickup.wav` | Interface Sounds / `confirmation_001.ogg` |
| `box_full.wav` | Interface Sounds / `error_004.ogg` |
| `box_jump.wav` | Interface Sounds / `drop_002.ogg` |
| `box_drop.wav` | Interface Sounds / `minimize_008.ogg` (11/30 바꿈: 점프와 구분, 433 → 266Hz로 내려가는 소리, `tools/sound/kenney_to_wav.py`) |
| `box_slam.wav` | Impact Sounds / `impactSoft_heavy_000.ogg` |
| `boss_slam.wav` | Impact Sounds / `impactPunch_heavy_002.ogg` |
| `boss_hurt.wav` | Impact Sounds / `impactPunch_medium_002.ogg` |
| `boss_angry.wav` | Music Jingles / Hit / `jingles_HIT00.ogg` |
| `plus_time.wav` | Music Jingles / Steel / `jingles_STEEL09.ogg` |
| `result_jingle.wav` | Music Jingles / Pizzicato / `jingles_PIZZI05.ogg` |
- 주소: https://kenney.nl/assets (Interface Sounds, Impact Sounds, Music Jingles) · 라이선스: CC0 1.0

## 효과음 — 직접 만든 소리 (코드)
| 파일 | 내용 |
|---|---|
| `box_dizzy.wav` | 장난감 휘슬처럼 흔들리며 내려가는 소리 1초 (사인파 + 떨림) |
| `boss_wave.wav` | 낮게 떨어지는 "우웅" 0.9초 (낮은 사인파 + 잡음) |
