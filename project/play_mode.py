# 플레이 모드
import math
import random

from pico2d import *
from sdl2 import SDL_BLENDMODE_MOD, SDL_SetTextureBlendMode

import camera
import config
import day
import day_intro
import fx_sheet
import game_framework
import game_world
import boss as boss_mod
import hazard
import night
import page_turn
import parts
import record
import result
import screen
import sound
import title_mode
from boss import Boss, BossHpBar, WinText
from box import Box, Recover
from dummy import Dummy
from guard import Guard
from hazard import LiveWindow, PigeonSpawner, Puddle
from hud import Background, GuardMarker, Hud, Moon, Sun
from level import Level
from map_data import BOSS_ARENA, NIGHT_MAPS, TEST_MAP, make_day_map, test_chunks
from scenery import Scenery, Sky
from tape import TapeItem

boss = None             # 보스 무대의 환경미화원
boss_ui = []            # 보스 체력바·+4시간 글자 (LAYER_UI, 다시 시작할 때 지움)
result_screen = None    # 결과 화면 (진 순간부터, lose)
result_debug = 0        # 디버그 Y: 다음에 보여 줄 결과 화면 번호 (result.CAUSES)
ending = None           # 낮 끝 연출 단계: None(시작 전) -> 'walk' -> 'pan' -> 'enter' -> 'tired'
end_center = 0.0        # 박스가 걸어가는 마지막 건물 가운데 x

# 졌을 때 상대 소리 (janitor는 마지막 테이프가 떨어질 때 box_tape_lose가 이미 남)
LOSE_SOUNDS = {'guard': 'guard_catch', 'cat': 'box_hit', 'drunk': 'box_hit', 'drone': 'box_hit'}

# 디버그: 지금 x에서 이 높이로 옮겨 떨어뜨림
DROP_KEYS = {SDLK_1: config.ROAD_Y, SDLK_2: config.LEDGE_Y, SDLK_3: config.ROOF_Y}


def apply_zone():
    # 진행 상태에 맞는 구간(추격·보스·밤)을 HUD와 박스에 알림
    zone = 'boss' if day.phase == 'boss' else 'night' if day.at_night else 'chase'
    hud.set_zone(zone)
    box.zone = zone


def toggle_zone():
    # 디버그: 추격 중이면 보스 무대로, 보스 구간이면 낮 맵 처음부터 (낮 끝·보스 쓰러짐 중에는 무시)
    if day.phase == 'chase':
        to_boss()
    elif day.phase == 'boss':
        restart('day')


def spawn_boss():
    # 환경미화원 + 체력바
    global boss
    boss = Boss(box)
    game_world.add_object(boss, game_world.LAYER_ITEM)
    game_world.add_collision_pair('box:boss', None, boss)
    add_boss_ui(BossHpBar(boss))


def add_boss_ui(obj):
    boss_ui.append(obj)
    game_world.add_object(obj, game_world.LAYER_UI)


def clear_boss():
    global boss
    boss = None
    for obj in boss_ui:
        if obj in game_world.objects[game_world.LAYER_UI]:
            game_world.remove_object(obj)
    boss_ui.clear()


def toggle_dummy():
    # 디버그(U): 보스 구간에서 허수아비 소환/제거 (몸통박치기 시험)
    if not day.at_boss:
        return
    dummies = [o for o in game_world.objects[game_world.LAYER_ITEM] if isinstance(o, Dummy)]
    if dummies:
        for dummy in dummies:
            game_world.remove_object(dummy)
    else:
        spawn_dummy()


def spawn_tapes():
    # 레벨이 정한 자리마다 (조각당 1개, 보스 무대에는 없음)
    for x, y in level.tapes:
        tape = TapeItem(x, y)
        game_world.add_object(tape, game_world.LAYER_ITEM)
        game_world.add_collision_pair('box:tape', None, tape)


def spawn_hazards():
    # 레벨이 정한 자리에 물웅덩이·살아 있는 창문, 조각이 있는 맵에 비둘기 부르는 것 하나
    for i, spots in enumerate(level.hazards):
        tile, left = level.tiles[i]
        for kind, value in spots:
            if kind == 'window':
                x, y = tile['windows'][value]
                window = LiveWindow(left + x, y, box)
                game_world.add_object(window, game_world.LAYER_ITEM)
                game_world.add_collision_pair('box:window', None, window)
            else:
                puddle = Puddle(left + value)
                game_world.add_object(puddle, game_world.LAYER_ITEM)
                game_world.add_collision_pair('box:puddle', None, puddle)
    if level.chunks:
        game_world.add_object(PigeonSpawner(box, level), game_world.LAYER_ITEM)


def spawn_dummy():
    dummy = Dummy()
    game_world.add_object(dummy, game_world.LAYER_ITEM)
    game_world.add_collision_pair('box:dummy', None, dummy)


def new_seed():
    # 시험용 고정 시드가 있으면 그 값, 없으면 랜덤
    return config.FIXED_SEED if config.FIXED_SEED is not None else random.randrange(100000)


def new_map(kind, same_seed=False):
    # 맵 종류('day' 낮 맵 / 'test' 시험 맵 / 'night' 밤 맵)에 맞는 타일 목록·조각 범위와,
    # 이어서 양식·창문·빨랫줄을 정할 난수, 고정 배치 (Level 인자 순서)
    # 같은 시드면 같은 맵 (버그 재현용), 밤 맵은 항상 그 맵의 seed
    global map_kind, seed
    map_kind = kind
    if kind == 'night':
        night_map = NIGHT_MAPS[config.NIGHT_MAP_INDEX]
        return night_map['tiles'], [], random.Random(night_map['seed']), night_map
    if not same_seed:
        seed = new_seed()
    print(f'seed = {seed}')
    rng = random.Random(seed)
    if kind == 'day':
        names, chunks = make_day_map(rng)
    else:
        names, chunks = TEST_MAP, test_chunks(TEST_MAP)
    return names, chunks, rng, None


def restart(kind=None, same_seed=False, keep=False):
    # 처음부터 (맵 종류는 그대로, 보스 무대·밤 맵에서는 낮 맵): 박스·경비원·생명·테이프·보스·점수·해, 구간은 추격
    # keep: 다음 날 (생명·지난 날 점수·날짜 유지, 새 시드)
    if kind is None:
        kind = 'day' if level.names == BOSS_ARENA or map_kind == 'night' else map_kind
    global ending
    ending = None
    clear_boss()
    game_world.remove_layer(game_world.LAYER_ITEM)
    game_world.remove_layer(game_world.LAYER_FX)
    level.load(*new_map(kind, same_seed))
    camera.init(level.right, level.left)
    sound.stop_all_loops()
    sound.bgm('bgm_day')     # 다음 날 아침·다시 시작 (이미 낮 곡이면 그대로)
    spawn_tapes()
    spawn_hazards()
    guard.reset()
    game_world.add_object(guard, game_world.LAYER_ITEM)
    if not keep:
        hud.reset_lives()
    box.reset()
    day.reset(keep)
    apply_zone()
    start_intro()


def start_intro():
    # 낮 맵(분리수거장 자리가 있는 맵)이면 낮 시작 연출 (day_intro.py), 끝나면 추격
    if level.has_yard:
        day_intro.start(box, guard)


def to_boss():
    # 낮 끝 -> 보스 구간 (한 화면 공원 무대, 카메라 고정), 생명은 그대로 이어짐
    # 날아가는 중인 테이프 연출은 생명 칸에 들어가야 하므로 FX 레이어는 지우지 않음
    global ending
    ending = None
    box.auto_walk(False)
    day.phase = 'boss'
    day.at_boss = True
    apply_zone()
    level.load(BOSS_ARENA, [], None)     # 공원은 조각·난수를 쓰지 않음
    camera.init(level.right, level.left)
    sound.stop_all_loops()
    sound.bgm('bgm_boss')
    game_world.remove_layer(game_world.LAYER_ITEM)     # 바닥 테이프·경비원·방해 요소
    clear_boss()
    spawn_boss()
    box.reset(config.BOSS_BOX_X)


def to_night():
    # 보스 승리 -> 밤 맵 (시작 칸 도로, 카메라 0): 경비원·테이프·낮 방해 요소 없음, 생명은 그대로 (화면에서만 숨김)
    day.to_night()
    clear_boss()
    game_world.remove_layer(game_world.LAYER_ITEM)
    game_world.remove_layer(game_world.LAYER_FX)
    level.load(*new_map('night'))
    night.check_layout(level)
    camera.init(level.right, level.left)
    sound.stop_all_loops()
    sound.bgm('bgm_night')
    night.spawn(level, box)
    box.reset()
    apply_zone()


def init():
    # 실행 뒤 타이틀에서 들어올 때마다 1일째 낮부터 (타이틀 <-> 게임은 change_mode, 그때마다 finish -> init)
    global hud, box, level, guard, show_collision_boxes, paper, boss, boss_ui, result_screen, ending, end_center
    show_collision_boxes = False
    boss, boss_ui, result_screen, ending, end_center = None, [], None, None, 0.0
    # 그림·이펙트를 처음 나올 때 읽지 않고 미리 (낮 맵에서 새 건물이 나올 때마다 한 프레임씩 끊기던 것)
    parts.preload()
    fx_sheet.preload()
    paper = None
    if config.PAPER:
        # 종이 결: 곱하기로 덮어 밝은 곳에만 알갱이가 보이고 그림 색은 거의 그대로
        paper = load_image('resource/paper.png')
        SDL_SetTextureBlendMode(paper.texture, SDL_BLENDMODE_MOD)
    day.reset()
    hud = Hud()
    game_world.add_object(Background(), game_world.LAYER_BG)
    game_world.add_object(Sky(), game_world.LAYER_BG)          # 일기장 틀 다음: 그림 칸을 덮음
    game_world.add_object(Sun(), game_world.LAYER_SKY)
    game_world.add_object(Scenery(), game_world.LAYER_SKY)     # 해 다음: 구름·산·동네
    game_world.add_object(hud, game_world.LAYER_UI)
    level = Level(*new_map('day'))
    game_world.add_object(level, game_world.LAYER_MAP)
    game_world.add_object(Moon(), game_world.LAYER_MAP)    # 레벨 다음: 밤의 어두운 판 위
    box = Box(hud, level)
    hud.box = box       # 점수 글자를 박스 머리 위에
    game_world.add_object(box, game_world.LAYER_BOX)
    game_world.add_collision_pair('box:tape', box, None)
    game_world.add_collision_pair('box:dummy', box, None)
    game_world.add_collision_pair('box:puddle', box, None)
    game_world.add_collision_pair('box:window', box, None)
    game_world.add_collision_pair('box:pigeon', box, None)
    game_world.add_collision_pair('box:boss', box, None)
    game_world.add_collision_pair('box:attack', box, None)
    game_world.add_collision_pair('box:night', box, None)
    spawn_tapes()
    spawn_hazards()
    # 경비원은 한 번 만들고 리셋 때 처음 위치로
    guard = Guard()
    game_world.add_object(guard, game_world.LAYER_ITEM)
    game_world.add_object(GuardMarker(guard), game_world.LAYER_UI)    # Hud 다음: 테두리 덮개 위에 그림
    camera.init(level.right, level.left)
    sound.stop_all_loops()
    sound.bgm('bgm_day', config.BGM_FADE_TITLE)    # 타이틀 곡을 천천히 줄이고 낮 곡
    start_intro()


def finish():
    sound.stop_all_loops()
    game_world.clear()


def update():
    if page_turn.active():
        page_turn.update()      # 일기장 넘기는 동안 게임은 멈춤 (새 장은 그대로 그려짐)
        return
    if day.phase == 'result':
        result_screen.update()  # 결과 화면: 게임 월드는 진 순간 그대로 멈춤 (판정 없음)
        camera.update_shake(game_framework.frame_time)
        return
    game_world.update()
    game_world.handle_collisions()
    if day.phase == 'intro':
        day_intro.update()      # 카메라는 연출이 정함, 끝나면 추격
    elif day.phase != 'day_end' or ending in (None, 'walk'):
        camera.follow(box.x)    # 낮 끝 연출에서 카메라가 경비원 쪽으로 가면 박스를 따라가지 않음
    camera.update_shake(game_framework.frame_time)
    day.update(box.x, level)
    update_chase()


def lose(cause):
    # 지는 5곳(경비원 잡힘·보스전 테이프 0·밤 취객·고양이·드론)이 모두 여기로: 결과 화면
    # 지금 화면(옛 장)을 찍어 두고 넘기며, 그 아래 새 장 = 결과 장 (result.py), 점수는 이 순간 값으로 고정
    global result_screen
    if day.phase == 'result':
        return
    # 소리 (PREPRD 6장): 상대 소리 -> 루프 모두 멈춤, BGM 줄여 끔 -> 장 넘김(page_turn) -> 징글·결과 곡·도장 (result.py)
    if cause in LOSE_SOUNDS:
        sound.sfx(LOSE_SOUNDS[cause])
    sound.stop_all_loops()
    sound.bgm(None, config.BGM_LOSE_FADE)
    page_turn.start(lambda: draw_page(False))
    day.result_minutes = day.minutes()
    day.phase = 'result'
    day.timer = 0.0
    day.lose_cause = cause
    result_screen = result.ResultScreen(cause, record.submit(day.result_minutes))     # 최고 기록이면 저장


def update_chase():
    # 가로 거리만 보고 잡힘 (지붕 위에서도) -> 결과 화면
    # 낮 끝에는 박스가 떠나고 경비원이 지친 모습을 보여 준 뒤 보스 구간으로 (update_ending)
    if day.phase == 'chase' and guard.enabled and box.x - guard.x <= config.CATCH_DIST:
        lose('guard')
    elif day.phase == 'day_end':
        update_ending()
    elif day.phase == 'boss':
        update_boss()
    elif day.phase == 'night_end':
        # 밤 끝: '아침이 밝았다!' 뒤 다음 날 낮 (새 시드, 생명·점수·날짜 이어짐), 그동안 박스는 움직일 수 있음
        day.timer += game_framework.frame_time
        if day.timer >= config.NIGHT_END_TIME:
            page_turn.start(lambda: draw_page(False))   # 지금 장(밤)을 찍어 두고 새 장 위에서 넘김
            day.next_day()
            restart('day', keep=True)
    elif day.phase == 'boss_win':
        # 쓰러짐 -> +4시간 -> 밤 (생명·점수 이어짐)
        day.timer += game_framework.frame_time
        if day.timer >= config.BOSS_DOWN_TIME and not any(isinstance(o, WinText) for o in boss_ui):
            add_boss_ui(WinText(box))
        if day.timer >= config.BOSS_DOWN_TIME + config.WIN_TEXT_TIME:
            to_night()


def update_ending():
    # 낮 끝 연출
    # walk : 박스가 오른쪽으로 걸어 마지막 건물 가운데까지 (카메라는 박스를 따라감)
    # pan  : 카메라가 END_PAN_TIME 동안 경비원 쪽(왼쪽)으로 (속도 = 거리 / 시간), 박스는 계속 걸어 화면 밖으로
    #        경비원이 그 시간 안에 스스로 화면에 들어올 거리면 카메라를 옮기지 않고 바로 enter
    # enter: 경비원이 달려 들어와 END_GUARD_STOP_X에서 멈춤
    # tired: 지친 모습 -> 공원
    global ending, end_center, end_pan
    if ending is None:
        ending = 'walk'
        tile, left = level.tiles[level.tile_index(box.x)]
        x0, x1 = tile['walls'][0] if tile['walls'] else (0, config.TILE_W)
        end_center = left + (x0 + x1) / 2
        box.auto_walk(True)
    if ending != 'walk' and box.auto_walking and camera.to_screen(box.x) > config.SCREEN_W + config.END_BOX_OUT:
        box.auto_walk(False)        # 화면 밖으로 나감
    if ending == 'walk':
        if box.x >= end_center:
            start_pan()
    elif ending == 'pan':
        x0, x1, t = end_pan
        t += game_framework.frame_time
        end_pan = (x0, x1, t)
        k = min(t / config.END_PAN_TIME, 1)
        camera.x = x0 + (x1 - x0) * (0.5 - 0.5 * math.cos(math.pi * k))    # 부드럽게 출발·도착
        if k >= 1:
            ending = 'enter'
    elif ending == 'enter':
        if not guard.enabled:
            to_boss()
        elif camera.to_screen(guard.x) >= config.END_GUARD_STOP_X:
            ending = 'tired'
            guard.start_tired()
    elif ending == 'tired':
        if guard.tired_done():
            to_boss()


def start_pan():
    # 경비원이 화면 왼쪽 끝(밖 END_GUARD_ENTER_GAP)까지 오는 데 걸릴 시간이 END_PAN_TIME 이내면 카메라는 그대로
    # 아니면 END_PAN_TIME 뒤 경비원이 그 자리에 오도록 카메라를 옮김
    global ending, end_pan
    T = config.END_PAN_TIME
    gap = camera.to_screen(guard.x) + config.END_GUARD_ENTER_GAP    # 음수면 그만큼 더 와야 보이기 시작
    if not guard.enabled or -gap <= guard.speed * T:
        ending = 'enter'
        return
    target = max(guard.x + guard.speed * T + config.END_GUARD_ENTER_GAP, 0.0)
    end_pan = (camera.x, target, 0.0)
    ending = 'pan'


def update_boss():
    # 보스 체력 0 -> 승리 연출 (박스 무적), 테이프 0 -> 결과 화면
    if boss is None:
        return
    if boss.state == 'down':
        day.phase = 'boss_win'
        day.timer = 0.0
        box.zone = 'boss_win'       # 보스 공격·몸통박치기 없음
    elif hud.lives <= 0:
        lose('janitor')


def warp(x):
    # 디버그: 그 x의 도로로 옮기고, 건너뛴 칸도 점수에 넣고 해도 바로 맞춤
    box.warp(x)
    day.snap(box.x, level)


def draw():
    clear_canvas()
    draw_page(show_collision_boxes)
    page_turn.draw()        # 다음 날로 넘어가는 중이면 옛 장이 새 장 위에서 넘어감
    sound.draw_overlay(show_collision_boxes)     # 음소거 표시, F1이면 BGM·루프 목록
    update_canvas()


def draw_page(debug):
    # 일기장 한 장 (헤더·그림 칸·원고지 팁), debug면 F1 판정도. 결과 화면이면 결과 장
    if day.phase == 'result':
        result_screen.draw_page(hud, paper)
        return
    game_world.draw()
    if paper:
        paper.draw((config.PLAY_LEFT + config.PLAY_RIGHT) / 2, (config.PLAY_BOTTOM + config.PLAY_TOP) / 2)
    if debug:
        game_world.draw_collision_boxes()
        level.draw_debug()
        draw_debug_objects()


def draw_debug_objects():
    # F1: 충돌 박스 말고 따로 보여 줄 영역 (고양이 깨기 범위)
    for obj in game_world.objects[game_world.LAYER_ITEM]:
        if hasattr(obj, 'draw_debug'):
            obj.draw_debug()


def handle_events():
    global show_collision_boxes, result_debug
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN and event.key == config.MUTE_KEY:
            sound.toggle_mute()     # 결과 화면·장 넘김 중에도 (결과 화면의 아무 키로 치지 않음)
        elif event.type == SDL_KEYDOWN and event.key == config.FULLSCREEN_KEY:
            screen.toggle()         # 음소거처럼 결과 화면의 아무 키로 치지 않음
        elif day.phase == 'result':
            # 결과 화면: 받을 수 있게 되면 아무 키(디버그 키 포함)로 1일째 낮부터, 그 전에는 모두 무시
            if event.type == SDL_KEYDOWN and result_screen.ready():
                game_framework.change_mode(title_mode)      # 타이틀로 (다시 시작은 타이틀에서)
                return
        elif page_turn.active() and not (event.type in (SDL_KEYDOWN, SDL_KEYUP) and event.key in (SDLK_LEFT, SDLK_RIGHT, SDLK_DOWN)):
            pass    # 일기장 넘기는 동안은 방향키 누름·뗌만 기억 (넘긴 뒤 바로 걸을 수 있게)
        elif page_turn.active():
            if day.phase != 'intro':
                box.handle_event(event)     # 시작 연출 앞의 장 넘기기에서는 기억하지 않음 (박스가 저절로 걸음)
        elif event.type == SDL_KEYDOWN and event.key == SDLK_F1:
            show_collision_boxes = not show_collision_boxes
        elif event.type == SDL_KEYDOWN and event.key == SDLK_r:
            restart()       # 새 시드 (새 맵)
        elif event.type == SDL_KEYDOWN and event.key == SDLK_t:
            restart(same_seed=True)     # 같은 시드 (같은 맵 다시)
        elif event.type == SDL_KEYDOWN and event.key == SDLK_y:
            # 디버그: 결과 화면 바로 보기 (누를 때마다 guard -> janitor -> cat -> drunk -> drone, 지금 점수로)
            lose(result.CAUSES[result_debug])
            result_debug = (result_debug + 1) % len(result.CAUSES)
        elif event.type == SDL_KEYDOWN and event.key == SDLK_b:
            toggle_zone()
        elif event.type == SDL_KEYDOWN and event.key == SDLK_l:
            # 디버그: 바로 밤 맵 (생명 유지), 점수는 지금 날짜의 밤 시작 값 (지난 날 × 24시간 + 낮 끝 + 4시간)
            day.total_minutes = day.day_count * 24 * 60
            day.best_tile = config.DAY_BUILDINGS
            to_night()
        elif event.type == SDL_KEYDOWN and event.key == SDLK_k:
            if boss is not None and day.phase == 'boss' and boss.state not in ('intro', 'down'):
                boss.damage()       # 디버그: 몸통박치기 없이 체력 -1
        elif event.type == SDL_KEYDOWN and event.key == SDLK_p:
            boss_mod.cycle_forced()     # 디버그: 다음 패턴 고정 순환 (자동 -> 쓸기 -> 쓰레받기 -> 내려찍기)
        elif event.type == SDL_KEYDOWN and event.key == SDLK_u:
            toggle_dummy()
        elif event.type == SDL_KEYDOWN and event.key == SDLK_n:
            next_left = level.next_tile_left(box.x)
            if next_left is not None:
                warp(next_left)
        elif event.type == SDL_KEYDOWN and event.key == SDLK_e:
            warp(level.tiles[-2][1])    # 마지막 칸 앞 (낮 끝 시험용)
        elif event.type == SDL_KEYDOWN and event.key == SDLK_g:
            if not day.at_night:    # 밤에는 경비원이 없음
                guard.enabled = not guard.enabled   # 끄면 멈추고 잡힘·게이지 없음 (맵 시험용)
        elif event.type == SDL_KEYDOWN and event.key == SDLK_h:
            hazard.enabled = not hazard.enabled     # 끄면 감속·창문·비둘기·피격 없음 (맵 시험용)
        elif event.type == SDL_KEYDOWN and event.key == SDLK_o:
            restart('test' if map_kind == 'day' else 'day', same_seed=True)   # 시험 맵 (M은 음소거, w4_5)
        elif event.type == SDL_KEYDOWN and event.key in DROP_KEYS:
            box.drop_to(DROP_KEYS[event.key])
        elif day.phase == 'intro':
            if event.type == SDL_KEYDOWN:
                day_intro.skip()        # 시작 연출 중 아무 키 = 건너뛰기 (박스는 키를 받지 않음)
        elif day.phase != 'day_end':
            box.handle_event(event)     # 낮 끝 연출 중에는 박스가 저절로 걸음
