# 게임 그림 전체를 크레용 느낌으로 다시 만듦
# 원본 도트 그림: planning/pixel_src/ (resource/와 같은 경로) -> 결과: resource/
# 저장소 루트에서: python tools/crayon/build.py [--out resource] [--only 이름 ...]
# 도트 그림을 새로 만들었으면 (tools/pixelart/make_*_px.py는 resource/에 씀) 그 파일을 planning/pixel_src/로 옮긴 뒤 이 스크립트를 돌림
#
# 겹마다 세기가 다름 (아이가 하늘은 살살, 주인공은 꾹 눌러 칠하듯)
#   FG     앞쪽 (박스·경비원·보스·건물·부품·테이프·해): 굵은 결, 칠 많이 빠짐, 선 1px 굵게
#   SKY    하늘: 거의 가로 결, 아주 약하게
#   FAR    먼 배경 (산·도시·동네·공원 먼 수풀): 중간 세기, 선 그대로
#   NEAR   공원 앞 겹 (나무·울타리·벤치·가로등): 중간 세기, 선 굵게
#   CLOUD  구름: 계단을 크게 다듬고 약하게
#   GROUND 바닥 (동네 흙길·공원 흙): 가로 결, 약하게, 선 굵게
#   PUDDLE 물웅덩이: 약하게, 선 조금 굵게
# 만들어 내는 그림 (원본 없음)
#   parts/road.png      동네 흙길: 공원 바닥에서 풀을 걷고 회갈색, 굵은 땅 선, 밟힌 흙 줄 (옆에서 본 길)
#   parts/puddle_1·2    옆에서 본 물웅덩이: 위에서 본 웅덩이를 세로로 누르고 윗부분을 잘라 평평한 수면 + 물결 반짝임
#   parts/boss_glow.png 크레용 보스 시트의 흰 실루엣 (예고 테두리 빛)
#   paper.png           플레이 칸에 곱하기로 덮는 종이 결
import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crayon  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'planning', 'pixel_src')

FG = dict(grain_size=2.5, gap=0.85, outline=1.0)
SKY = dict(tile=True, gap=0.3, angle=5, grain_size=2.5, wobble=0.5)
FAR = dict(tile=True, gap=0.5, angle=20, grain_size=1.5)
NEAR = dict(tile=True, gap=0.6, angle=20, grain_size=2, outline=1.0)
CLOUD = dict(dot=4, gap=0.3, angle=5, grain_size=2)
GROUND = dict(tile=True, gap=0.35, angle=5, grain_size=2.5, outline=1.0)
PUDDLE = dict(gap=0.3, angle=5, grain_size=2, outline=0.5)

# (resource 기준 경로, 설정, 시트 칸 크기 또는 None)
JOBS = [
    ('box.png', FG, (128, 128)),
    ('tape.png', FG, None),
    ('placeholder/ph_sun.png', FG, None),
    ('parts/guard.png', FG, (198, 204)),
    ('parts/boss.png', FG, (356, 248)),
    *[(f'parts/{n}.png', FG, None) for n in (
        'building_wide_a', 'building_narrow_a', 'building_accel_a', 'building_narrow_pole',
        'pipe', 'pipe_bracket', 'pole', 'pole_peg', 'sill', 'window', 'window_lit', 'window_open',
        'pigeon_sit', 'pigeon_fly1', 'pigeon_fly2')],
    ('parts/night_drunk.png', FG, (256, 256)),     # 밤 방해물 (tools/pixelart/make_night_px.py가 도트 시트를 pixel_src에 씀)
    ('parts/night_cat.png', FG, (128, 128)),
    ('parts/night_drone.png', FG, (256, 256)),
    *[(f'parts/bg_sky_{n}.png', SKY, None) for n in ('dawn', 'morning', 'day', 'afternoon', 'evening')],
    *[(f'parts/{n}.png', FAR, None) for n in ('bg_mountain', 'bg_city', 'bg_town', 'bg_park_far')],
    ('parts/bg_park_near.png', NEAR, None),
    *[(f'parts/bg_cloud_{i}.png', CLOUD, None) for i in (1, 2, 3)],
    ('parts/park_ground.png', GROUND, None),
    ('parts/road.png', GROUND, None),           # make_dirt_road()로 만든 도트 흙길
    ('parts/puddle_1.png', PUDDLE, None),       # make_side_puddles()로 만든 도트 웅덩이
    ('parts/puddle_2.png', PUDDLE, None),
]


def make_dirt_road():
    # 공원 바닥 -> 동네 흙길 (도트), 공원과 같은 옆 단면이되 풀 대신 밟힌 흙, 회갈색
    g = np.array(Image.open(os.path.join(SRC, 'parts', 'park_ground.png')).convert('RGBA')).astype(np.float32)
    g[0:12] = g[40:52]                                  # 풀 자리에 아래 흙 무늬
    rgb = g[..., :3]
    gray = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    rgb[:] = (rgb * 0.62 + gray[..., None] * 0.38) * np.array([0.97, 0.96, 0.98], np.float32)
    g = np.clip(g, 0, 255).astype(np.uint8)
    g[0:4] = (66, 52, 42, 255)                          # 땅 선 2도트 (크레용 필터가 선으로 보는 진한 색)
    g[4:8] = (200, 182, 156, 255)                       # 밟혀 다져진 흙
    rng = np.random.default_rng(5)
    for x in range(0, g.shape[1], 2):                   # 다져진 흙 아래 끝을 들쭉날쭉
        if rng.random() < 0.4:
            g[8:10, x:x + 2] = (178, 160, 136, 255)
    return Image.fromarray(g)


def make_side_puddles():
    # 위에서 본 웅덩이 -> 옆에서 본 웅덩이 (도트): 세로로 눌러 아래 절반(둥글게 파인 부분)만, 맨 위 수면 + 반짝임
    # 수면 = 그림 맨 윗줄, 게임에서는 수면이 도로 윗면(ROAD_Y)에 오게 그림 (config.PUDDLE_DRAW_Y)
    out = []
    for i in (1, 2):
        p = Image.open(os.path.join(SRC, 'parts', f'puddle_{i}.png')).convert('RGBA')
        p = p.crop(p.getbbox())
        water = np.array(p.resize((p.width, 44), Image.NEAREST))[22:44].copy()
        a = water[..., 3] > 0
        water[0:2][a[0:2]] = (170, 216, 250, 255)       # 수면
        cols = np.where(a[0])[0]
        for k, x in enumerate(np.linspace(cols.min() + 24, cols.max() - 30, 3).astype(int) // 2 * 2):
            x += 6 * (i - 1) * (1 if k % 2 else -1)     # 두 장의 반짝임 자리를 조금 다르게
            water[2:4, x:x + 10] = (250, 252, 254, 255)
        out.append(Image.fromarray(water))
    return out


def make_paper(path):
    # 플레이 칸(1560 x 700)에 곱하기로 덮는 종이 결: 거의 흰색에 고운 알갱이·섬유·얼룩, 살짝 누런 종이
    rng = np.random.default_rng(7)
    h, w = 700, 1560
    tooth = crayon.standardize(crayon.blur(rng.random((h, w)).astype(np.float32), 0.8, True, True))
    fiber = crayon.standardize(crayon.grain(h, w, rng, 70, 1.5))
    blotch = crayon.standardize(crayon.value_noise(h, w, 90, rng))
    v = np.clip(246 + 5 * tooth + 3 * fiber + 3 * blotch, 222, 255)
    Image.fromarray(np.dstack([v, v * 0.995, v * 0.975]).round().astype(np.uint8), 'RGB').save(path)


def convert(job, src_dir, out_dir):
    rel, opts, cell = job
    src = Image.open(os.path.join(src_dir, rel)).convert('RGBA')
    opts = dict(opts)
    tile = opts.pop('tile', False)
    if cell:
        # 칸마다 따로, 같은 시드 -> 모든 장이 같은 결 (장이 바뀌어도 질감이 튀지 않음)
        cw, ch = cell
        img = Image.new('RGBA', src.size)
        for y in range(0, src.height, ch):
            for x in range(0, src.width, cw):
                piece = src.crop((x, y, x + cw, y + ch))
                if piece.getbbox():
                    img.paste(crayon.crayonize(piece, None, tile, **opts), (x, y))
    else:
        img = crayon.crayonize(src, None, tile, **opts)
    dst = os.path.join(out_dir, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    img.save(dst)
    return rel


def main():
    ap = argparse.ArgumentParser(description='게임 그림 전체 크레용 변환')
    ap.add_argument('--out', default=os.path.join(ROOT, 'resource'))
    ap.add_argument('--only', nargs='*', help='이 이름이 경로에 들어간 그림만 (예: road puddle)')
    args = ap.parse_args()

    # 만들어 내는 도트 그림은 임시 폴더에 두고 거기서 변환
    gen = os.path.join(args.out, '_crayon_gen')
    os.makedirs(os.path.join(gen, 'parts'), exist_ok=True)
    make_dirt_road().save(os.path.join(gen, 'parts', 'road.png'))
    for i, im in enumerate(make_side_puddles(), 1):
        im.save(os.path.join(gen, 'parts', f'puddle_{i}.png'))
    generated = {'parts/road.png', 'parts/puddle_1.png', 'parts/puddle_2.png'}

    jobs = [j for j in JOBS if not args.only or any(k in j[0] for k in args.only)]
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 1)) as ex:
        futs = [ex.submit(convert, j, gen if j[0] in generated else SRC, args.out) for j in jobs]
        for f in futs:
            print('ok', f.result())
    for rel in generated:
        os.remove(os.path.join(gen, rel))
    os.rmdir(os.path.join(gen, 'parts'))
    os.rmdir(gen)

    if not args.only or any(k in 'boss' for k in args.only):
        # 보스 예고 빛: 크레용 보스 시트와 같은 배치의 흰 실루엣
        boss = np.array(Image.open(os.path.join(args.out, 'parts', 'boss.png')).convert('RGBA'))
        glow = np.zeros_like(boss)
        glow[..., :3] = 255
        glow[..., 3] = boss[..., 3]
        Image.fromarray(glow).save(os.path.join(args.out, 'parts', 'boss_glow.png'))
        print('ok parts/boss_glow.png')
    if not args.only or 'paper' in args.only:
        make_paper(os.path.join(args.out, 'paper.png'))
        print('ok paper.png')


if __name__ == '__main__':
    main()
