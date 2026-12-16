# 모든 수치를 한곳에 모음 (초안, 플레이하며 조정)

# 화면
SCREEN_W, SCREEN_H = 1600, 900
PLAY_LEFT, PLAY_RIGHT = 20, 1580        # 플레이 칸 좌우
PLAY_BOTTOM, PLAY_TOP = 110, 810        # 플레이 칸 아래·위
ROAD_Y, LEDGE_Y, ROOF_Y = 210, 390, 570 # 층 높이: 도로, 창틀, 지붕
VSYNC = True                            # 화면 주사율에 맞춰 그림 (수직 동기화). 끄면 60Hz 화면에서 초당 100장 가까이 그려
                                        # 화면 한 번에 한 번 또는 두 번 움직여 이동이 덜컥거리고 화면이 찢어짐 (켜면 가끔 한 장을 놓쳐 30ms)

# 맵·카메라
TILE_W = 600                            # 타일 폭
MAP_LEFT = 20                           # 첫 타일 왼쪽 끝 월드 x
CAMERA_FOLLOW_X = 640                   # 박스가 이 화면 x보다 오른쪽이면 카메라가 오른쪽으로
CAMERA_BACK_X = 400                     # 박스가 이 화면 x보다 왼쪽이면 카메라가 왼쪽으로
DRAW_MARGIN = 100                       # 화면 밖 이만큼까지는 그림
FOOT_HALF = 20                          # 발 폭의 절반 (발판 위에 서 있는지 판정)
SNAP = 8                                # 발밑 발판에 붙는 허용 오차(px)
LEDGE_FLOOR_Y = 375                     # 창틀 층 최소 높이 (창틀이 380 ~ 405, 390은 디버그 키 2에만 씀)
FLOOR_YS = (ROAD_Y, LEDGE_FLOOR_Y, ROOF_Y)  # 층 최소 높이
INTRO_WALK_TIME = 0.8                   # 낮 시작 연출 (day_intro.py) ① 박스가 걸어감 (초)
INTRO_PAN_LEFT_TIME = 0.8               # ② 카메라가 경비원 쪽으로 (초)
INTRO_HOLD_TIME = 0.8                   # ③ 경비원과 박스를 한 화면에 (초)
INTRO_PAN_RIGHT_TIME = 1.0              # ④ 카메라가 박스를 따라가는 자리로 (초), 끝에 추격 시작
INTRO_BOX_SCREEN_X = 400                # ① 동안 박스 화면 x (경비원이 약 500px 뒤라 화면 왼쪽 밖에 있도록)
INTRO_GUARD_SCREEN_X = 400              # ②가 끝날 때 경비원이 오는 화면 x
INTRO_END_X = 620                       # 연출이 끝날 때 박스 x (첫 건물 칸 왼쪽 끝 = MAP_LEFT + TILE_W)
INTRO_YARD_W = 1200                     # 낮 맵 첫 칸 왼쪽에 늘린 땅 (px, 도로 그림 600의 배수): 분리수거장 자리, 시작 연출에서 경비원이 달리는 곳
DAY_BUILDINGS = 60                      # 낮 맵 건물 수 (시작 칸 빼고), 11/28 60 -> 30, 11/30 30 -> 60
CHUNK_LEVELS = (0, 0)                   # 건물 수가 이 값보다 작으면 쉬움 / 보통, 그 밖은 어려움 (방해 요소 확률, w4_5: 낮은 어려움만, 전에는 (10, 20))
CLIMB_TILES = ('pipe', 'pole')          # 오르는 곳 타일 (같은 확률로 고름)
CLIMB_EVERY = 4                         # 낮 맵: 건물 이만큼마다 마지막 한 채는 오르는 곳 (w4_5, 4·8·12…번째)
TAPE_CHUNK = 6                          # 낮 맵: 건물 이만큼마다 테이프 1개 (전에 맵 조각 평균 길이와 비슷하게)
FIXED_SEED = None                       # 숫자를 넣으면 항상 그 시드로 맵을 만듦 (시험용)
MINUTES_PER_TILE = 10                   # 건물 1칸 = 10분 (60채 x 10 = 낮 600분, 11/30 20 -> 10)
NIGHT_MAP_INDEX = 0                     # 밤 맵 번호 (map_data.NIGHT_MAPS, 지금은 1개)
NIGHT_MINUTES_PER_TILE = 60             # 밤 건물 1채 = 60분 (하루: 낮 600 + 보스 240 + 밤 600 = 1440분)
SUN_LEFT_X, SUN_RIGHT_X, SUN_Y = 80, 1520, 770     # 해 일직선 길 (화면 좌표, 플레이 칸 맨 위)
SUN_SCALE = 0.7                         # 해 그리기 배율
CLOUD_DRIFT = 10                        # 구름이 스스로 왼쪽으로 흐르는 속도 (px/s)
SUN_SPEED = 0.05                        # 그리는 해의 진행률이 따라가는 속도 (초당)
# 시간대 (해 진행률 0 -> 1을 고르게 나눔, 공원 보스전 = 마지막 저녁): 하늘 그림 resource/parts/bg_sky_<이름>.png
SKY_TIMES = ('dawn', 'morning', 'day', 'afternoon', 'evening')     # 새벽 -> 아침 -> 낮 -> 오후 -> 저녁(노을)
SKY_BLEND = 0.3                         # 시간대가 넘어가는 폭 (한 구간 중 비율), 작을수록 빨리 넘어감
BG_TINTS = ((120, 118, 170), (222, 222, 240), (255, 255, 255), (255, 236, 212), (255, 170, 118))    # 산·동네·공원 배경 겹 색 곱 (건물·도로·인물은 그대로)
CLOUD_TINTS = ((150, 140, 196), (255, 240, 236), (255, 255, 255), (255, 240, 220), (255, 178, 112))
SUN_TINTS = ((255, 190, 150), (255, 240, 210), (255, 255, 255), (255, 236, 200), (255, 160, 110))
# 낮 끝 연출: 박스가 오른쪽으로 걸어 마지막 건물 가운데 -> 카메라가 경비원 쪽으로 이동(박스는 화면 밖으로)
#   -> 경비원이 달려 들어와 멈춤 -> 지친 모습 -> 공원
END_PAN_TIME = 1.0                      # 카메라가 경비원 쪽으로 가는 시간 (초, 속도 = 거리 / 시간), 경비원이 이 시간 안에 화면에 들어올 거리면 카메라를 옮기지 않음
END_GUARD_ENTER_GAP = 120               # 카메라가 멈추는 곳: 경비원이 화면 왼쪽 끝에서 이만큼 밖 (px)
END_BOX_OUT = 100                       # 박스가 화면 오른쪽 끝에서 이만큼 밖으로 나가면 걷기를 멈춤 (px)
END_GUARD_STOP_X = 700                  # 경비원이 멈춰 지치는 화면 x
WINDOW_W, WINDOW_GAP_MIN = 90, 50       # 창틀 발판 길이(= 창문 폭), 창틀 사이 최소 간격
WINDOW_GAP_MAX = 70                     # 낮 맵: 한 건물 안 창틀 사이 최대 간격 (11/30, 가운데 살아 있는 창문을 점프로 넘을 수 있게)
WINDOW_YS = (380, 385, 390, 395, 400, 405)  # 창틀 높이 후보 (창문마다 따로 고름)
WINDOW_H = 70                           # 살아 있는 창문 충돌 박스 높이 (창틀 위로)
WINDOW_DROP = 10                        # 창문 그림 아랫변을 창틀 윗면보다 이만큼 아래에 (그림만, 발판·판정 그대로)
WINDOW_SHAKE_TIME, WINDOW_OPEN_TIME = 0.3, 1.0  # 살아 있는 창문: 올라선 뒤 덜컹, 열려 있는 시간 (초)
WINDOW_SHAKE_PX, WINDOW_SHAKE_STEP = 3, 0.05    # 덜컹 흔들림 폭(px, 그림만), 좌우가 바뀌는 간격 (초)
WINDOW_DOOR_W = 30                      # 열린 문짝 하나 폭 (창문 양옆 바깥으로)
PIPE_OVERLAP = 2                        # 배수관 오른쪽 끝이 벽 왼쪽보다 이만큼 안쪽 (벽에 살짝 겹침), 굵기·받침 폭은 그림 폭
PIPE_PEGS_Y = (300, 390, 480)           # 배수관 받침 높이 (층 중간 · 창틀 층 · 층 중간), 480에서 지붕으로
POLE_X = (83, 117)                      # 전봇대 기둥 x 범위 (타일 안, 그림 기둥 폭), 가운데 = 그림 center_x
POLE_PEG_IN = 3                         # 못이 기둥 가운데를 넘어 박힌 길이 (오른쪽 못 왼쪽 끝 = 97, 왼쪽 못 오른쪽 끝 = 103), 못 폭은 그림 폭
POLE_PEGS_Y = (300, 390, 480, 570)      # 전봇대 못 높이, 570에서 양옆 지붕으로
POLE_PEG_SIDES = ('R', 'L', 'R', 'L')   # 못 높이마다 기둥 오른쪽·왼쪽 (왼쪽 못은 그림을 좌우 뒤집음)
CLOTHESLINE_CHANCE = 0.6                # 일반 건물 사이 빨랫줄 확률 (accel -> gap 사이는 항상, 11/16 0.3 -> 0.6)
LINE_FROM = ('basic', 'pipe', 'accel', 'gap', 'pole')   # 빨랫줄이 시작될 수 있는 앞 타일
LINE_TO = ('basic', 'pipe', 'accel')    # 빨랫줄이 이어질 수 있는 다음 타일 (gap은 항상)
HAZARD_CHANCE = (0.2, 0.35, 0.9)        # 건물 한 채에 방해 요소가 나올 확률 (쉬움·보통·어려움 구간, 11/30 어려움 0.5 -> 0.9)
HAZARD_DOUBLE_CHANCE = 0.45             # 방해 요소가 나온 건물에 다른 종류가 하나 더 나올 확률 (창문 + 물웅덩이, 11/30)
HAZARD_FREE = 1                         # 첫 건물 몇 채는 방해 요소 없음 (비둘기도, 11/30 2 -> 1)
PUDDLE_W, PUDDLE_H = 140, 18            # 물웅덩이 크기 (도로 윗면에 걸침)
PUDDLE_EDGE = 20                        # 물웅덩이를 타일 양쪽 끝에서 이만큼 안쪽에
PUDDLE_RISE = 6                         # 물웅덩이가 도로 윗면 위로 올라오는 높이 (나머지는 아래로)
PUDDLE_SLOW, PUDDLE_AFTER = 0.7, 0.5    # 물웅덩이 속도 배율, 나온 뒤 느림이 남는 시간 (초)
PUDDLE_CLIMB_GAP = 80                   # 물웅덩이를 배수관 받침·전봇대 못 x 범위에서 이만큼 떨어뜨림
PUDDLE_DRAW_Y = ROAD_Y - 10             # 물웅덩이 그림 세로 가운데 (옆에서 본 웅덩이 22px: 수면 = 그림 윗줄이 도로 윗면 바로 위)
PUDDLE_FRAME = 0.4                      # 물웅덩이 그림 두 장이 바뀌는 간격 (초)
PIGEON_EVERY = (1.5, 3.0)               # 낮 추격 동안 이 범위 무작위 초마다 비둘기를 한 번 굴림 (확률 HAZARD_CHANCE, 11/30: 지붕에 서 있을 때만 -> 항상)
PIGEON_MAX = 2                          # 동시에 있는 비둘기 수 (앉음·"!"·돌진 모두)
PIGEON_SPAWN_MARGIN = 60                # 비둘기를 화면 오른쪽 끝보다 이만큼 더 밖의 지붕에 미리 앉힘
PIGEON_ALERT_DX = 500                   # 박스가 이 가로 거리 안으로 다가오면 "!" (그 뒤 PIGEON_ALERT_TIME에 돌진)
PIGEON_ALERT_TIME = 0.8                 # 앉아서 "!"를 띄우는 시간 (초)
PIGEON_FLY_H, PIGEON_SPEED = 35, 600    # 돌진 높이(가운데 = 지붕 + 35), 왼쪽으로 돌진하는 속도 (px/s)
PIGEON_W, PIGEON_H = 70, 50             # 비둘기 충돌 박스 크기
PIGEON_FLAP = 0.1                       # 돌진 날갯짓 그림이 바뀌는 간격 (초)
PIGEON_STUN_SCALE = 0.5                 # 비둘기에 맞은 기절 시간 배율 (떨어진 높이로 잰 시간 × 이 값, 지붕에서 약 2초 -> 1초)
ALERT_GAP = 10                          # "!" 그림과 앉은 비둘기 그림 윗변 사이

# 박스 이동
BOX_START_X = 200                       # 시작 위치
FLOOR_SPEEDS = (310, 330, 350)          # 도로·창틀·지붕 기본 속도 px/s (FLOOR_YS와 같은 순서)
ACCEL_RATE = 1.5                        # 가속 지붕 오른쪽 이동 배율
LINE_RATE = 1.5                         # 빨랫줄 오른쪽 이동 배율
LAUNDRY_GAP, LAUNDRY_MARGIN, LAUNDRY_JITTER = 95, 30, 12   # 빨래 사이 간격, 줄 양끝 비우는 폭, 자리 흔들림 (px, 그림만)
LAUNDRY_PIN_DY = 6                      # 빨래 윗변(집게 위)을 줄 가운데에서 이만큼 위로
ACCEL_RATES = {'accel': ACCEL_RATE, 'line': LINE_RATE}  # 가속 받는 발판 종류와 배율
JUMP_H = 110                            # 점프 높이 px (고정, 발디딤 간격 90은 넘고 한 층 180은 못 넘음)
JUMP_PREP_TIME = 0.08                   # 점프 그림 1(준비)을 차고 오른 뒤 이 시간 동안 (초, 땅에서 기다리지 않음)
JUMP_LAND_TIME = 0.1                    # 점프 그림 4(땅바닥)를 착지 뒤 서 있기·걷기에서 이 시간 동안 (초)
GRAVITY = 2400                          # px/s²
AIR_ACCEL = 1080                        # px/s²
BOX_BB_W, BOX_BB_H = 86, 66             # 충돌 박스
BOX_DRAW_DY = -8                        # 박스 그림만 내려 그림 (px, 4도트): 인도·풀밭·지붕 윗면 가운데에 서 보이게, 충돌·발 위치는 그대로
BOX_BODY_H = 81                         # 화면에 그려지는 몸통 높이
ANIM_FPS_IDLE, ANIM_FPS_MOVE = 7, 10    # 애니메이션 속도
ANIM_FPS_FALL, ANIM_FPS_RECOVER = 10, 7
ANIM_FPS_HIT = 10                       # 피격·잡힘 그림 (한 번 재생)
STUN_PX_PER_SEC = 180                   # 떨어진 높이 180px당 1초 멈춤
DIZZY_FX_DY = 20                        # 기절 별(dizzy-stars) 원점: 박스 발에서 위로 (별 고리가 머리 위 약 100px)
HIT_KNOCK_VX, HIT_KNOCK_VY = 120, 200   # 피격 때 뒤로 밀리는 가로 속도, 살짝 튀는 세로 속도 (px/s)
HIT_INVINCIBLE, HIT_BLINK = 0.5, 0.1    # 피격 기절이 끝난 뒤 무적 시간, 그동안 깜빡이는 간격 (초)
INPUT_BUFFER_TIME = 0.15                # 미리 누른 키를 기억하는 시간 (초)
DROP_CLEAR = 8                          # 아래 점프: 뚫은 발판 윗면보다 이만큼 내려가면 다시 밟힘 (px)

# 테이프
TAPE_START, TAPE_MAX = 1, 5             # 생명
TAPE_PICKUP_TIME = 0.5                  # 초
TAPE_FLOOR_WEIGHT = {'roof': 5, 'ledge': 3}    # 테이프 층 고르는 가중치 (지붕 : 창틀 층, 도로에는 없음)
TAPE_ROOF_INSET = 40                    # 지붕 테이프는 지붕 끝에서 이만큼 안쪽에
FULL_SHOW_TIME, FULL_FADE_TIME = 0.8, 0.2   # 생명 칸이 꽉 찼을 때 "가득 참!" 보이는 시간, 끝에 흐려지는 시간 (초)
FULL_BLINK = 0.1                        # 생명 칸 깜빡임 간격 (초)
TAPE_BB_RATE = 0.8                      # 충돌 박스 = 그림 크기의 80%
TAPE_BOB_H, TAPE_BOB_TIME = 4, 1        # 둥실 진폭(px), 주기(초)

# 줍기 연출
FX_RISE_TIME, FX_SPARKLE_TIME, FX_FLY_TIME = 0.25, 0.25, 0.35   # 초
FX_RISE_H = 60                          # 머리 위 높이(px)
TAPE_SPARKLE_DY = 38                    # 줍기 반짝임(tape-sparkle) 원점: 테이프 가운데에서 아래로 (반짝임 가운데 = 테이프)
FX_END_SCALE = 0.62                     # 생명 칸에 도착할 때 배율 (tape.png 78 x 0.62 = 생명 칸 아이콘 48)
EFFECTS = True                          # pixelfx 이펙트 전체 (점프·착지 먼지, 물보라·물결, 깃털, 창문 충돌), resource/fx/
FX_SCALE = 2                            # 이펙트 그리기 배율 (픽셀 1칸 = 화면 2px, 박스·보스 그림과 같은 도트)
LAND_FX_MIN_VY = 300                    # 이 속도(px/s) 이상으로 내려앉을 때만 착지 먼지 (턱을 내려서는 정도는 없음)
LANDING_FX = True                       # 높이 떨어져 착지하면 큰 먼지 (resource/fx/heavy-landing), 아니면 작은 먼지
LANDING_FX_VY = 900                     # 이 속도(px/s) 이상으로 떨어질 때만 (보통 점프 착지 약 727, 한 층 약 930)
LANDING_FX_SCALE = 2                    # 그리기 배율 (픽셀 1칸 = 화면 2px)

# 경비원 (그림 크기는 resource/parts/guard.json)
GUARD_RUN_FRAME_TIME = 0.1              # 달리기 한 장 시간 (초), 달리는 속도에 맞춰 조정
GUARD_TIRED_FRAME_TIME = 0.25           # 낮 끝 지침 한 장 시간 (초)
GUARD_TIRED_SEQ = (0, 1, 2, 1, 2, 1, 2, 3)  # 지침 장 순서: 지쳐 걷기 -> 허리 숙여 헉헉 x3 -> 주저앉음
GUARD_TIRED_HOLD = 1.0                  # 주저앉은 뒤 공원으로 넘어가기 전 (초)
GUARD_START_GAP = 600                   # 시작할 때 박스와의 거리
GUARD_START_DELAY = 1                   # 출발 전 기다리는 시간 (초)
GUARD_SPEEDS = (310, 320, 330)          # px/s, 1·2·3일째 (그 뒤는 마지막 값): 1일째 = 도로 박스, 3일째 = 창틀 박스 (FLOOR_SPEEDS)
CATCH_DIST = 90                         # 박스와의 가로 거리가 이 이하면 잡힘

# 몸통박치기
SLAM_DIST, SLAM_TIME, SLAM_COOLDOWN = 130, 0.22, 0.5    # px, 초, 초
SLAM_RETURN_TIME, SLAM_BOUNCE_H = 0.25, 16              # 돌아오는 시간(초), 튕김 높이(px, 그림만)
SLAM_WINDUP, SLAM_IMPACT = 0.25, 0.8                    # 돌진 시간 중 준비 장·부딪힘 장으로 넘어가는 비율

# 보스 무대 (한 화면 공원, 카메라 고정)
BOSS_STAGE_RIGHT = 1580                 # 보스 무대 오른쪽 끝 (= 플레이 칸 오른쪽, 카메라 max_x = 0)
BOSS_BOX_X = 300                        # 보스 무대에서 박스 시작 x

# 보스 환경미화원 (그림 크기는 resource/parts/boss.json, (1페이즈, 2페이즈) 짝은 phase로 골라 씀)
BOSS_HP, BOSS_PHASE2_HP = 8, 4          # 체력, 이 이하가 되면 지금 패턴이 끝난 뒤 화남 -> 2페이즈
BOSS_START_X = 1250                     # 등장해서 멈추는 x
BOSS_ARENA_MIN_X, BOSS_ARENA_MAX_X = 140, 1460  # 보스가 움직이는 범위
GUARD_DRAW_DY = BOX_DRAW_DY              # 경비원 그림만 내려 그림 (박스·보스와 같은 높이 느낌)
BOSS_DRAW_DY = BOX_DRAW_DY               # 보스 그림·효과만 내려 그림 (박스와 같은 높이 느낌, 판정은 그대로)
BOSS_BB_W, BOSS_BB_H = 90, 190          # 몸 충돌 박스 (발 기준, 닿아도 피해 없음)
BOSS_HEAD_H = 192                       # 발에서 모자 꼭대기까지 = 키 (PixelLab 그림 96칸 x 2, 경비원과 같음), 느낌표 자리
BOSS_INTRO_TIME = 1.5                   # 오른쪽 밖에서 걸어 들어오는 시간 (초), 체력바도 이 동안 차오름
BOSS_WALK_SPEED = (90, 120)             # px/s
BOSS_WALK_TIME, BOSS_WALK_STOP = 1.5, 300   # 걷기 최대 시간, 이 거리 안이면 멈추고 쓸기
BOSS_IDLE_TIME = (0.8, 0.5)             # 패턴 사이 숨 고르기 (초)
BOSS_NEAR = 380                         # 박스와 가로 거리가 이 이하면 가까움
PATTERN_WEIGHTS = {'near': {'sweep': 55, 'slam': 45},            # 가까우면 쓰레받기(끌어당기기)는 안 씀
                   'far': {'sweep': 15, 'slam': 40, 'dustpan': 45}}    # 멀 때 쓸기는 걸어가서
BOSS_ANGRY_TIME = 1.0                   # 2페이즈로 넘어갈 때 화남 (무적)
BOSS_ANGRY_FPS, BOSS_ANGRY_SHAKE = 10, 2    # 화남 그림이 없을 때: 숨 고르기 2장을 빠르게 + 좌우 떨림 (px)
BOSS_TELE_SHAKE = (1, 2)                # 예고(힘 모으기) 중 좌우 떨림 px: 앞 절반, 뒤 절반
BOSS_TELE_GLOW = (0.25, 0.75)           # 예고 중 테두리 빛 세기: 시작 -> 공격 직전
BOSS_TELE_GLOW_PX, BOSS_TELE_TWINKLE = 2, 22    # 테두리 빛 두께(px, 1도트), 반짝이는 빠르기(rad/s)
BOSS_TELE_GLOW_COLOR = (255, 214, 110)  # 테두리 빛 색 (따뜻한 노랑)
DANGER_ALPHA = (0.35, 1.0)              # 예고 중 위험 범위(빨간 빗금) 불투명도: 테두리 빛이 가장 어두울 때 ~ 밝을 때 (같이 깜빡임)
BOSS_ANGRY_FX_DY = 80                   # 화남 효과(boss-angry) 원점: 발에서 위로, 화남 표시가 모자 아래 관자놀이에 오게
BOSS_HIT_INVINCIBLE = 0.4               # 몸통박치기에 맞은 뒤 무적 (하얗게 깜빡임)
BOSS_FLASH_STEP = 0.08                  # 하얗게 깜빡이는 간격 (초)
BOSS_STAGGER_TIME, BOSS_STAGGER_PUSH = 0.4, 30      # 빈틈·숨 고르기에 맞으면 휘청 시간(맞음 그림 4장 한 번), 뒤로 밀리는 거리
BOSS_HIT_SHAKE = (0.1, 2)               # 맞을 때 화면 흔들림 (초, px)
BOSS_DOWN_TIME = 1.8                    # 쓰러짐 (휘청 0.3 -> 주저앉음 0.5 -> 누움) 뒤 +4시간까지
BOSS_DOWN_STEPS = (0.3, 0.8)            # 쓰러짐 그림이 바뀌는 시간 (휘청 -> 주저앉음 -> 누움)
BOSS_DAY_SPEEDUP = 1.0                  # 날마다 빨라지는 배율 (다음 주, 지금은 1.0)
# 패턴 시간: ((예고, 공격, 빈틈) 1페이즈, 2페이즈)
SWEEP_TIMES = ((1.0, 0.25, 1.0), (0.8, 0.25, 0.7))       # 11/28 예고 0.6/0.45 -> 1.0/0.8 (뒤로 물러날 시간)
# 쓸기 판정 (11/28 사용자 그림): 아래에서 위로 휘두름 -> 몸 앞 좁고 높은 기둥 + 머리 위를 넘어 등 뒤까지 가는 띠 ('ㄱ'자)
# (뒤쪽 x, 앞쪽 x, 아래, 위): x는 보스 가운데에서 보는 쪽(+)·등 쪽(-) 거리, 높이는 바닥에서 (공격 내내 같은 범위)
SWEEP_ZONES = ((50, 200, 0, 445), (-300, 200, 195, 445))
DUSTPAN_TIMES = ((0.8, 1.6, 0), (0.6, 1.8, 0))   # 예고, 끌어당기기 최대 시간, (빈틈 없음: 바로 쓸기·내려찍기)
DUSTPAN_OFFSET = 58                     # 쓰레받기 자리: 보스 앞 거리 (보스 그림이 쓰레받기를 놓는 자리, 박스를 이쪽으로 끔), 판정 없음
PULL_FX_DX = 118                        # 끌어당김 먼지 효과: 보스 앞 거리 (쓰레받기 입구 앞)
PULL_STOP_DIST = 250                    # 박스가 보스와 이 거리 안으로 끌려오면 바로 쓸기·내려찍기 (11/28)
PULL_NEXT = ('sweep', 'slam')           # 끌어당긴 뒤 무작위로 고르는 공격 (보통 예고부터)
DUSTPAN_SHAKE = 1                       # 쓸어 담는 동안 보스 그림 좌우 떨림 (px)
PULL_SPEED = (220, 260)                 # 박스를 쓰레받기 쪽으로 끄는 속도 (박스 걷기 310보다 느리게)
SLAM_BOSS_TIMES = ((0.9, 0.15, 1.0), (0.75, 0.15, 0.8))   # 11/28 예고 0.7/0.55 -> 0.9/0.75
# 내려찍기 판정 (11/28 사용자 그림): 찍는 순간 한 번에 (충격파가 굴러가지 않고 바람이 덮음)
SLAM_ZONE = (60, 205, 0, 190)           # 찍는 자리 (보스 앞 거리 x 2, 바닥에서 높이 x 2), SWEEP_ZONES와 같은 형식
SLAM_WIND_H = 40                        # 바닥을 덮는 바람 높이 (점프 110으로 넘음), 무대 양끝까지
SLAM_WIND_WALLS = ((20, 400, 280), (1500, 1580, 210))   # 무대 양끝에서 바람이 솟구치는 곳 (왼 x, 오른 x, 높이), 무대 고정 좌표, 점프로 못 넘음
SLAM_HIT_TIME = 0.1                     # 찍은 자리·바람 판정이 켜져 있는 시간
SLAM_BOSS_REPEAT_GAP = 0.8              # 2페이즈 두 번째 찍기까지 (11/29 0.5 -> 0.8: 점프 체공 약 0.61초, 착지 뒤 다시 뛸 여유 0.2 ~ 0.3초)
SLAM_BOSS_SHAKE = (0.2, 4)              # 찍을 때 화면 흔들림 (초, px)
BOSS_KNOCK_VX, BOSS_KNOCK_VY = 260, 300   # 박스가 맞아 튕기는 속도
BOSS_HIT_STUN = 0.3                     # 박스가 맞고 착지한 뒤 멈춤 (초)
BOSS_HIT_INVINCIBLE_BOX = 1.0           # 박스가 맞은 순간부터 무적 (초)
TAPE_LOSE_TIME = 0.6                    # 떨어져 나가는 테이프 연출 시간 (초)
TAPE_LOSE_VX, TAPE_LOSE_VY, TAPE_LOSE_SPIN = 120, 380, 9    # 튀어 오르는 속도 (px/s), 도는 속도 (rad/s)
WIN_TEXT_TIME, WIN_FADE_TIME = 1.5, 0.2  # +4시간 글자 보이는 시간, 끝에 흐려지는 시간
WIN_BONUS_MINUTES = 240                 # 이기면 +4시간
BOSS_HP_X, BOSS_HP_Y = 1340, 770        # 체력바 가운데 (화면 좌표, 플레이 칸 오른쪽 위)
BOSS_HP_CELL_X0, BOSS_HP_CELL_GAP = -138, 45    # 첫 칸 가운데 (체력바 가운데에서), 칸 간격 (px)
BOSS_HP_FLASH, BOSS_HP_BLINK = 0.15, 0.5    # 줄어든 칸이 하얗게 남는 시간, 2페이즈 틀 깜빡임 간격 (초)

# 허수아비
DUMMY_X, DUMMY_W, DUMMY_H = 1200, 84, 144
DUMMY_HIT_TIME, DUMMY_SHAKE = 0.15, 4   # 초, px
DUMMY_FONT_SIZE, DUMMY_TEXT_GAP = 32, 24    # 맞은 횟수 글자 크기, 머리 위 간격

# 그림일기 화면
FONT_PATH = 'resource/font/Gaegu-Bold.ttf'     # 손글씨 글꼴 (TTF로 그리는 글자)
TIP_FONT_SIZE = 44                      # 원고지 팁 중 font_sheet.png에 없는 글자를 TTF로 그리는 크기 (시트 글자와 같음)
TIP_FONT_COLOR = (45, 40, 60)           # 그 글자 색 (시트 연필색)
UI_LIFE_X, UI_LIFE_GAP, UI_LIFE_Y = 688, 56, 160       # 생명 칸 (바닥 띠 가운데, 5칸 가운데 x 800)
UI_LIFE_EMPTY_ALPHA = 0.25              # 빈 생명 칸 불투명도
UI_HEADER_Y, UI_NOW_X = 856, 868                        # 위쪽 칸 글자 높이, 지금 칸 가운데
UI_DAY_X, UI_HOUR_X, UI_MIN_X = 1218, 1328, 1474        # 도망친 지 칸 숫자 가운데
HEAD_POP_GAP = 18                       # 박스 머리 위 글자(+20분·+1시간·+4시간·가득 참!) 아랫변과 머리 사이 (손글씨 그림: tools/handwriting/make_ui_text.py)
SCORE_POP_RISE, SCORE_POP_TIME = 22, 1.0    # 떠오르는 높이(px), 보이는 시간(초, 뒤 절반에 흐려짐)
SCORE_BUMP_H, SCORE_BUMP_TIME = 6, 0.25     # 그때 도망친 지 숫자가 통 튀는 높이(px), 시간(초)
TIP_INTERVAL, TIP_CHAR_TIME = 6, 0.05   # 팁 바뀌는 간격, 한 글자 써지는 시간 (초)
UI_TIP_X, UI_TIP_Y = 52.5, 54           # 원고지 첫 칸 가운데
MARKER_ARROW_X, MARKER_Y = 44, 360      # 화면 밖 경비원 표시: ← 가운데 x (그림 칸 왼쪽 안, 고정), 세로 가운데 (11/30: 모자가 커지면 ←가 틀에 잘려 → 모자를 ← 오른쪽으로)
MARKER_MIN_SCALE, MARKER_FAR = 0.35, 1000  # 가장 작은 배율 (모자 그림 크기 기준), 이 거리부터 가장 작음
MARKER_ARROW_GAP = 4                    # 화살표와 모자 사이 (px)
MARKER_BLINK_DIST, MARKER_BLINK_TIME = 200, 0.15    # 이 거리 이하면 깜빡임, 깜빡이는 간격(초)
PAPER = True                            # 플레이 칸에 종이 결(resource/paper.png, 1560 x 700)을 곱하기로 덮음 (크레용 그림이 한 종이 위에 그려진 느낌)
PLAY_EDGE_PATH = 'resource/play_edge.png'   # 그림 칸 테두리 덮개 (tools/frame/make_play_edge.py), 없으면 아래 띠로
FRAME_STRIP_W = 27                    # 테두리 덮개 폭
FRAME_STRIP_BOTTOM, FRAME_STRIP_TOP = 100, 820      # 테두리 덮개 위아래
# 밤 방해물 (그림 resource/parts/night_*.png, 없으면 단색 사각형, 색 = (r, g, b, 알파 0 ~ 1)), 걸리면 바로 게임 오버
DRUNK_SPEED, DRUNK_TURN_PAUSE = 120, 0.5    # 취객 배회 속도 (px/s, 박스 걷기 310보다 느림), 끝에서 멈추는 시간 (초)
DRUNK_BB_W, DRUNK_BB_H = 70, 170        # 취객 몸 (발 = 도로): 머리 380 > 도로 점프 발 최고 320 -> 넘을 수 없음
DRUNK_COLOR = (150, 80, 200, 1.0)       # 보라
CAT_W, CAT_H = 50, 40                   # 고양이 사각형 (그림이 없을 때, 창틀 윗면에 앉음)
CAT_RANGE = 295                         # 깨기 범위: 고양이 가운데에서 박스 가까운 쪽 끝까지 이 안 + 2층이면 깸
#   = 같은 건물 옆 창틀 어디에 서 있어도 깨는 거리 (11/30 140 -> 295): 고양이 가운데 -> 옆 창틀 먼 쪽 끝의 최대
#     창문 3개 건물(창문 구역 480): 창틀 사이 최대 = 480 - 창틀 3 × 90 - 다른 사이 최소 50 = 160
#     -> 반 창틀 45 + 사이 160 + 창틀 90 = 295 (창문 2개 건물은 최대 275)
CAT_BB_W, CAT_BB_H = 70, 140            # 고양이 몸 판정 (아랫변 = 창틀 윗면): 닿으면 패배, 창틀 점프(최고 110)로 못 넘게 높게 (405 + 140 = 545 < 지붕 570)
CAT_WAKE_TIME = 1.0                     # 깨기 그림 16장 시간 (초), 범위 밖이면 같은 속도로 거꾸로 (다시 잠)
CAT_COLOR = (240, 140, 40, 1.0)         # 주황
CAT_RANGE_DEBUG_COLOR = (120, 255, 120)  # F1 깨기 범위 띠 (몸 판정은 다른 충돌 박스처럼 빨강)
DRONE_W, DRONE_H = 70, 30               # 드론 사각형
DRONE_HEIGHT = 176                      # 불빛 윗변(드론 렌즈 아래 끝) = 그 자리 지붕 윗면 + 이 값 (11/29 200 -> 176: 지붕 점프 몸 윗변 최고 746과 같은 높이)
DRONE_LIGHT_W = 200                     # 불빛 아랫변 폭 (지붕에 닿는 쪽)
DRONE_LIGHT_TOP_W = 40                  # 불빛 윗변 폭 (렌즈 쪽): 렌즈에서 지붕으로 퍼지는 사다리꼴, 판정도 같은 모양 (11/30)
DRONE_COLOR = (70, 70, 78, 1.0)         # 진회색
DRONE_LIGHT_COLOR = (255, 236, 110, 0.35)   # 반투명 노랑
NIGHT_END_TIME = 1.5                    # 밤 끝 문구 '아침이 밝았다!' (초) 뒤 다음 날 낮
PAGE_TURN_TIME = 0.9                    # 다음 날로 넘어갈 때 일기장 한 장 넘기기 (초, page_turn.py)
PAGE_TURN_STRIPS = 32                   # 넘어가는 장을 나누는 세로 띠 수
PAGE_TURN_CURL = 0.7                    # 바깥쪽 끝이 더 들리는 정도 (라디안, 넘기는 중간에 가장 큼)
PAGE_TURN_END_ANGLE = 0.25              # 90도를 넘어 더 넘기는 각도 (라디안): 끝에 장이 화면 밖으로
PAGE_TURN_FOCAL = 3.5                   # 원근 거리 (화면 폭 배), 작을수록 들린 끝이 크게 보임
PAGE_TURN_DARK = 0.45                   # 기울수록 어두워지는 정도 (0 ~ 1)
PAGE_TURN_BACK = (246, 240, 226)        # 뒷면 종이색
PAGE_TURN_SHADOW, PAGE_TURN_SHADOW_W = 0.35, 120     # 새 장 위 그림자 진하기(0 ~ 1)·폭(px)
# 결과 화면 (지는 순간 장 넘김 -> 결과 그림 -> 원고지 사유 -> 기록 도장 -> 아무 키, result.py)
RESULT_IMG_X, RESULT_IMG_Y = 800, 460   # 결과 그림 가운데 = 그림 칸 가운데 (resource/result/result_<cause>.png)
RESULT_IMG_W, RESULT_IMG_H = 1560, 700  # 그림 칸 전체 (크기가 다른 그림은 이 크기로 늘려 그림)
RESULT_MISSING_COLOR = (250, 246, 236, 1.0)   # 그림 파일이 없을 때 그림 칸을 덮는 종이색
RESULT_MISSING_TEXT_SIZE = 40           # 그때 가운데 "result_<cause>.png 준비 중" 글자 크기
RESULT_MISSING_TEXT_COLOR = (90, 90, 110)
RESULT_STAMP_DELAY = 0.3                # 사유 문장을 다 쓴 뒤 도장까지 (초)
RESULT_STAMP_TIME, RESULT_STAMP_BLEED_TIME = 0.15, 0.1   # 도장이 내려와 닿는 시간 (가속), 닿은 뒤 번졌다 돌아오는 시간
RESULT_STAMP_START_SCALE, RESULT_STAMP_START_ALPHA = 2.5, 0.3     # 도장이 나타날 때 크기 배율·알파
RESULT_STAMP_BLEED = 1.06               # 닿은 뒤 잉크가 번지듯 커지는 배율
RESULT_STAMP_X, RESULT_STAMP_Y = 1390, 280    # 도장 가운데 (그림 칸 오른쪽 아래)
RESULT_STAMP_SIZE = 320                 # 도장 크기 (resource/result/stamp.png, 안쪽 빈 원 지름 약 210)
RESULT_STAMP_OFFSET = {'guard': (0, 0), 'janitor': (0, 0), 'cat': (0, 0), 'drunk': (0, 0), 'drone': (0, 0)}  # 그림마다 도장 자리 조정
RESULT_STAMP_INNER, RESULT_STAMP_TEXT_MARGIN = 210, 14   # 글자가 들어갈 안쪽 원 지름, 원 안쪽 여백 (넘치면 글자를 줄임)
RESULT_STAMP_TEXT = (('label', 22, 48), ('day', 36, 8), ('time', 28, -38))  # 도장 글자: (줄, 크기, 가운데에서 높이) '도망친 시간' / 'N일' / 'N시간 N분'
RESULT_STAMP_RINGS = ((126, 146), (111, 118))     # stamp.png가 없을 때 코드로 그리는 원 테두리 두 줄 (안·바깥 반지름)
RESULT_INK = (214, 24, 24)              # 도장 글자 색 (테두리 빨강에 맞춤)
RESULT_STAMP_PAPER = 0.65               # 도장 밑 종이 원 알파 (밤 그림에서도 빨간 도장이 보이게)
RESULT_STAMP_PAPER_SIZE = 0.84          # 종이 원 지름 = 도장 크기의 이 배율 (도장과 같이 커졌다 줄어듦)
RESULT_STAMP_PAPER_COLOR = (253, 251, 245)   # #FDFBF5
RESULT_NEW_DELAY, RESULT_NEW_POP_TIME, RESULT_NEW_POP_SCALE = 0.15, 0.12, 1.6   # "신기록!": 도장이 닿은 뒤 (초), 커졌다 줄어드는 시간, 처음 배율
RESULT_NEW_DX, RESULT_NEW_DY, RESULT_NEW_ANGLE = -20, 178, 8    # 도장 가운데에서 "신기록!" 가운데까지 (도장 위), 기울기 (도, 반시계)
RESULT_SHAKE = (0.15, 6)                # 도장이 닿는 순간 흔들림 (초, px)
# 선생님 도장 (11/30, tools/handwriting/make_teacher_stamp.py): 신기록이면 teacher_praise '칭찬해요!', 아니면 teacher_sorry '아쉬워요ㅜㅜ'
RESULT_TEACHER_DELAY = 0.45             # 기록 도장이 닿은 뒤 선생님 도장이 내려오기 시작할 때까지 (초), 내려오는 모습은 기록 도장과 같음
RESULT_TEACHER_X, RESULT_TEACHER_Y = 1150, 205   # 선생님 도장 가운데 (기록 도장 왼쪽 아래)
RESULT_TEACHER_OFFSET = {'guard': (0, 0), 'janitor': (0, 0), 'cat': (0, 0), 'drunk': (60, 230), 'drone': (0, 0)}  # 그림마다 자리 조정 (취객: 납작한 박스를 피해 위 담장으로)
RESULT_TEACHER_ANGLE = 12               # 기울기 (도, 반시계)
RESULT_TEACHER_PAPER_SIZE = 0.8         # 밑 종이 원 지름 = 도장 크기의 이 배율 (알파는 RESULT_STAMP_PAPER)
RESULT_TEACHER_SHAKE = (0.1, 3)         # 닿는 순간 흔들림 (초, px)
RESULT_KEY_DELAY, RESULT_ARROW_BLINK = 0.4, 0.5   # 도장이 닿은 뒤 화살표·아무 키까지, 화살표 깜빡임 간격 (초)
RESULT_ARROW_X, RESULT_ARROW_Y = UI_TIP_X + 23 * 65, UI_TIP_Y    # 원고지 24번째 칸 가운데 (칸 폭 65 = font_data.draw_tip)
NIGHT_TEXT_SIZE = 72                    # 밤 끝 문구 글자 크기 (Gaegu Bold)
NIGHT_TEXT_COLOR = (252, 248, 232)      # 문구 글자 색 (종이색), 그림자는 아래
NIGHT_TEXT_SHADOW, NIGHT_TEXT_SHADOW_DY = (40, 40, 64), 4
NIGHT_TEXT_Y = 460                      # 문구 가운데 높이 (그림 칸 가운데)
# 밤 화면 (그림 없이 코드로 그리는 반투명 사각형, 색 = (r, g, b, 알파 0 ~ 1))
NIGHT_TINT = (20, 24, 60, 0.55)         # 어두운 판: 그림 칸 전체, 배경·건물 위 / 불 켜진 창문·방해물·박스 아래
NIGHT_SILL_TINT = (110, 110, 150)       # 밤 창틀 색 곱 (불 켜진 창문 위에 다시 그리는 창틀을 어둡게)
FRAME_TOP_LINE = 807                  # 플레이 칸 위 테두리 선 아래 끝 (선은 807 ~ 810, 하늘이 덮으므로 다시 그림)

# 타이틀 화면 (w4_4, title_mode.py, 그림 resource/title/) — 좌표는 위가 0인 화면 좌표
TITLE_KEY_DELAY = 0.3                   # 들어온 뒤 이 시간 동안 키를 받지 않음 (결과 화면에서 누른 키·반복 입력으로 바로 넘어가지 않게)
TITLE_TEXT_POS = (620, 520)             # 제목·설명 그림 가운데 (crayon_pos.json의 title_text)
TITLE_HOVER_TIME = 0.1                  # 크레파스 들림·내려감 (초)
TITLE_LIFT, TITLE_SLIDE = 6, 0          # 들릴 때 위·왼쪽 (px), 옆으로는 밀지 않음 (뒤쪽 끝이 화면 오른쪽에서 잘려 있어 빈틈이 보임)
TITLE_SHADOW_SHIFT = (2, 6)             # 들릴 때 그림자를 오른쪽·아래로 (px, 들린 만큼 멀어짐)
TITLE_SHADOW_HOVER_ALPHA = 0.8          # 들릴 때 그림자 알파 배율
TITLE_LIFT_SHADOW_TOP_MARGIN = 3        # 들린 그림자 그림(tools/title/make_lift_shadow.py): 크레파스 윗변에서 이만큼 위부터 이웃 그림자를 지움 (px)
TITLE_LIFT_SHADOW_BLUR = 5              # 다 들렸을 때 그림자 흐림 반지름 (px, *_shadow_soft.png)
TITLE_LIFT_SHADOW_FILL_LOOK = 10       # 크레파스 밑을 채울 때 아랫변 밑 이만큼 안에서 가장 진한 줄(접촉선)을 찾음 (px)
TITLE_REST_FADE = 0.05                  # 들림이 0 근처인 마지막 이 시간 동안 *_rest 조각과 들린 그림을 엇갈려 흐림 (바뀌는 순간이 튀지 않게)
TITLE_PRESS_TIME, TITLE_PRESS_DOWN = 0.08, 2   # 누르면 이 시간 동안 아래로 눌렸다가 동작 (초, px)
TITLE_POLY_COLOR = (255, 60, 60)        # F1 클릭 판정 다각형
TITLE_HELP_FADE = 0.2                   # 제목 <-> 설명 엇갈려 흐림 (초)
# 설명 글자 그림 resource/title/help_text.png (tools/handwriting/make_help_text.py가 이 값으로 만듦, 가운데 = TITLE_TEXT_POS)
TITLE_HELP_LINES = ('박스는 저절로 달려요 (보스·밤은 ← → 로 걷기)',
                    'Space : 점프      ↓ + Space : 아래로 내려가기',
                    'Shift : 테이프 줍기 (보스전에서는 몸통박치기)',
                    '경비원에게 잡히지 말고, 밤에는 취객·고양이·드론을 피하세요!')
TITLE_HELP_COLOR, TITLE_HELP_ANGLE = (68, 48, 34), 8.75     # 제목 그림과 같은 색, 일기장 기울기 (도, 오른쪽이 내려감)
TITLE_HELP_MAX_W = 980                  # 가장 긴 줄 폭 (기울이기 전 px, 그림 칸 폭 약 1120 안), 넘지 않는 가장 큰 글자 크기
TITLE_HELP_MAX_SIZE, TITLE_HELP_LINE_GAP = 52, 1.7     # 글자 크기 최대, 줄 간격 (글자 크기 배)
# 흔들리는 나뭇잎 그림자 (§7): title_bg_flat + shadow_mul 2번(곱하기) + shadow_add 2번(더하기), 1번 = A, 2번 = B 오프셋
TITLE_SWAY_A = ((3, 0.9, 0.0), (2, 1.3, 0.5))     # (x, y) 각각 (진폭 px, 각속도 rad/s, 위상): d = 진폭 · sin(각속도 · t + 위상)
TITLE_SWAY_B = ((4, 0.6, 2.0), (2, 1.1, 1.2))
TITLE_GUST_EVERY = (6, 10)              # 바람: 지난 바람 뒤 이 범위 무작위 초마다
TITLE_GUST_TIME, TITLE_GUST_MUL = 1.5, 2.0   # 바람 동안 진폭 배율 (sin 모양으로 1 -> 2 -> 1, 부드럽게)
TITLE_BOX_PATCH_POS = (1300, 0)         # box_patch.png 왼쪽 위 (상자는 빛 무늬 층 위에 그대로)

# 게임 시작 전환: 책상 위 일기장으로 다가가 똑바로 돌려 화면에 꽉 채운 뒤(확대), 그 장을 넘겨 1일째 장으로 (page_turn.py)
TITLE_ZOOM_TIME = 0.6                   # 확대 (초), 끝과 겹쳐 넘기기 PAGE_TURN_TIME
TITLE_PRELOAD_BUDGET = 0.006             # 타이틀에서 프레임마다 게임 그림을 미리 읽는 시간 (초, 한 장이 더 걸리면 그 한 장까지)
TITLE_ZOOM_FLIP_OVERLAP = 0.15          # 확대가 끝나기 이만큼 전에 넘기기 시작 (초, 확대 끝의 느려짐과 넘기기 시작의 느림이 이어져 멈춘 듯 보이지 않게)
TITLE_ZOOM_CENTER = (632, 462)          # 다 확대했을 때 화면 가운데가 보는 타이틀 화면 자리 (px)
TITLE_ZOOM_W = 1170                     # 다 확대했을 때 화면 폭이 보는 타이틀 화면 폭 (px, 일기장 종이만 보이는 가장 큰 폭 근처)
TITLE_ZOOM_W_EASE = 1.5                 # 폭은 1 - (1 - k)^이 값으로 먼저 줄임 (돌면서 화면 모서리가 사진 밖으로 나가지 않게)

# 소리 (w4_5 SND, sound.py): 최종 볼륨 = 부른 볼륨 × SFX_GAIN[이름] × SFX_VOLUME (BGM은 BGM_GAIN[이름] × BGM_VOLUME), 0 ~ 1
from sdl2 import SDLK_F11, SDLK_m  # noqa: E402
BGM_VOLUME = 0.6                        # BGM 전체
SFX_VOLUME = 1.0                        # 효과음 전체
BGM_GAIN = {'bgm_result': 0.6}          # 곡마다 보정 (없으면 1.0), 결과 곡은 징글 뒤 작게
SFX_GAIN_DEFAULT = 0.8                  # 효과음마다 보정이 없을 때 (파일은 모두 최고 -3 dB로 같음)
SFX_GAIN = {'box_jump': 0.45, 'box_drop': 0.45, 'box_land': 0.5, 'ui_hover': 0.5, 'ui_click': 0.6,
            'box_pickup': 0.7, 'box_full': 0.5, 'drone_buzz': 0.5, 'drunk_hum': 0.55, 'boss_dustpan': 0.6,
            'window_rattle': 0.5, 'cat_sleep': 0.6, 'night_end': 0.8, 'stamp': 0.9, 'boss_down': 0.9,
            'result_jingle': 0.9, 'puddle_splash': 0.5}     # 작은 소리·자주 나는 소리를 줄임 (물웅덩이 11/30: 낮 방해 요소가 늘어 자주 남)
SFX_COOLDOWN = 0.05                     # 같은 효과음을 다시 내기까지 (초, 같은 프레임에 여러 번 불려도 한 번)
SOUND_CHANNELS = 16                     # 동시에 나는 효과음 수 (루프도 채널 하나씩)
LOOP_FADE = 0.2                         # 루프를 멈출 때 줄이는 시간 (초)
BGM_FADE, BGM_FADE_TITLE = 0.5, 1.0     # BGM 바뀔 때 줄이고 키우는 시간 (초), 타이틀 -> 게임은 더 길게
BGM_LOSE_FADE = 0.3                     # 졌을 때 BGM을 줄여 끄는 시간 (초)
RESULT_BGM_DELAY = 0.5                  # 결과 징글 뒤 결과 곡까지 (초)
RESULT_BGM_FADE = 1.0                   # 결과 곡을 키우는 시간 (초)
LAND_SOUND_MIN = 40                     # 착지 소리가 나는 최소 낙하 높이 (px, 꼭대기 -> 착지)
SFX_OFFSCREEN = 200                     # 화면 밖으로 이만큼 넘게 벗어난 방해물 소리는 내지 않음 (px)
SOUND_NEAR, SOUND_FAR = 200, 1200       # 거리 볼륨: NEAR 안은 1, FAR 밖은 0, 사이는 (1 - t)² (가로 거리 px)
                                        # FAR 11/30 900 -> 1200: 박스가 화면 x 400 ~ 640이라 화면 오른쪽 끝이 약 960 ~ 1200px (보일 때부터 들림)
SOUND_FLOOR_MUL = 0.7                   # 박스와 층이 다르면 거리 볼륨에 곱함
DRUNK_HICCUP_EVERY = (3, 7)             # 취객 딸꾹 간격 (초, 매번 무작위)
DRUNK_HICCUP_MIN = 0.05                 # 거리 볼륨이 이보다 클 때만 딸꾹
TITLE_QUIT_DELAY = 0.15                 # 그만하기: 누름 소리가 들리도록 이만큼 뒤 종료 (초)
MUTE_KEY = SDLK_m                       # 음소거 켜고 끄기 (모든 모드)
FULLSCREEN = True                       # 전체화면으로 시작 (screen.py, 바탕화면 해상도에 맞춰 늘림)
FULLSCREEN_KEY = SDLK_F11               # 전체화면 켜고 끄기 (모든 모드)
SOUND_UI_SIZE = 22                      # 음소거 표시·디버그 글자 크기
SOUND_MUTE_POS = (1560, 785)            # '소리 끔' 오른쪽 끝 x, 글자 가운데 y (화면 좌표, 아래가 0): 그림 칸 오른쪽 위 안
SOUND_MUTE_COLOR = (130, 130, 130)
SOUND_DEBUG_POS = (40, 130)             # F1 디버그: BGM·루프 목록 왼쪽 끝 x, 마지막 줄 가운데 y (위로 쌓음): 그림 칸 왼쪽 아래 안
SOUND_DEBUG_COLOR = (40, 40, 160)
SOUND_UI_BG = (253, 251, 245, 0.85)     # 글자 밑 종이색 판 (r, g, b, 알파 0 ~ 1), 어두운 밤·도로 위에서도 읽히게
SOUND_UI_PAD = 6                        # 판 여백 (px)
