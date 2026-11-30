# pixelfx 도구: 고정 버전 설치, 이펙트 찾기, 스프라이트 시트(PNG+JSON) 굽기
# 저장소 루트에서 실행:
#   python tools/pixelfx/fx.py setup                    고정 커밋의 pixelfx와 Node 준비 (.tools/, git에 안 올라감)
#   python tools/pixelfx/fx.py list frost               이펙트 찾기 (id, 이름, 태그, 설명)
#   python tools/pixelfx/fx.py preview fire/torch       미리보기 contact.png 만들기 (.tools/pixelfx-out/)
#   python tools/pixelfx/fx.py bake impacts/dust-puff   planning/pixel_src/fx/dust-puff.png + .json (도트 원본) 만들고
#                                                      크레용으로 바꿔 resource/fx/에 (tools/crayon/build.py --fx)
#       --name 이름   --opts '{"palette":["#102","#fff"]}'   --seed 3   --fps 12   --shrink 2   --tint '#e8dcc8' --tint-k 0.5
#   python tools/pixelfx/fx.py new impacts/my-hit [--loop]   새 이펙트 초안 -> tools/pixelfx/custom/impacts/my-hit.js
#   python tools/pixelfx/fx.py tool check.mjs impacts/my-hit  pixelfx node 도구 그대로 실행 (act.mjs 등)
#   python tools/pixelfx/fx.py baked                    resource/fx에 구워 둔 이펙트 목록
#   python tools/pixelfx/fx.py menu                     번호로 고르는 메뉴 (인자 없이 실행해도 메뉴)
import argparse
import hashlib
import json
import os
import platform
import shutil
import struct
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]      # 저장소 루트
TOOLS = ROOT / '.tools'
CHECKOUT = TOOLS / 'pixelfx'
NODE_DIR = TOOLS / 'node'
OUT = TOOLS / 'pixelfx-out'
FX_DIR = ROOT / 'planning' / 'pixel_src' / 'fx'     # 구운 도트 원본 (게임은 크레용으로 바꾼 resource/fx를 읽음)
CUSTOM = Path(__file__).parent / 'custom'
PIN = json.loads((Path(__file__).parent / 'pin.json').read_text(encoding='utf-8'))
COMMIT = PIN['pixelfx']['commit']
NODE_VERSION = PIN['node']['version']
# Patch Pixel 폰트는 MIT가 아니고 이 게임에서 쓰지 않으므로 받은 뒤 지움 (갤러리 빌드에만 쓰임)
FONT_DIR = CHECKOUT / 'gallery' / 'fonts'


def run(cmd, **kw):
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


# ---------- Node ----------

def node_major(exe):
    try:
        out = subprocess.run([str(exe), '--version'], capture_output=True, text=True, check=True).stdout
        return int(out.strip().lstrip('v').split('.')[0])
    except (OSError, subprocess.CalledProcessError, ValueError):
        return 0


def node_dist():
    # 이 컴퓨터에 맞는 Node 배포 파일 이름
    system = platform.system()
    machine = platform.machine().lower()
    arch = 'arm64' if machine in ('arm64', 'aarch64') else 'x64'
    if system == 'Windows':
        return f'node-v{NODE_VERSION}-win-{arch}', 'zip'
    if system == 'Darwin':
        return f'node-v{NODE_VERSION}-darwin-{arch}', 'tar.gz'
    return f'node-v{NODE_VERSION}-linux-{arch}', 'tar.xz'


def portable_node():
    name, _ = node_dist()
    base = NODE_DIR / name
    return base / 'node.exe' if platform.system() == 'Windows' else base / 'bin' / 'node'


def find_node():
    # 시스템 Node가 18 이상이면 그것, 아니면 .tools/node의 고정 버전
    system_node = shutil.which('node')
    if system_node and node_major(system_node) >= 18:
        return system_node
    if portable_node().exists():
        return str(portable_node())
    return None


def install_node():
    name, ext = node_dist()
    url = f'https://nodejs.org/dist/v{NODE_VERSION}/{name}.{ext}'
    sums_url = f'https://nodejs.org/dist/v{NODE_VERSION}/SHASUMS256.txt'
    NODE_DIR.mkdir(parents=True, exist_ok=True)
    archive = NODE_DIR / f'{name}.{ext}'
    print(f'Node {NODE_VERSION} 받는 중: {url}')
    urllib.request.urlretrieve(url, archive)
    sums = urllib.request.urlopen(sums_url).read().decode()
    want = next(line.split()[0] for line in sums.splitlines() if line.endswith(f'{name}.{ext}'))
    got = hashlib.sha256(archive.read_bytes()).hexdigest()
    if got != want:
        archive.unlink()
        sys.exit(f'Node 파일 해시가 맞지 않음: {got} != {want}')
    if ext == 'zip':
        with zipfile.ZipFile(archive) as z:
            z.extractall(NODE_DIR)
    else:
        with tarfile.open(archive) as t:
            t.extractall(NODE_DIR, filter='data')
    archive.unlink()


# ---------- pixelfx 체크아웃 ----------

def checkout_commit():
    if not (CHECKOUT / '.git').exists():
        return None
    out = subprocess.run(['git', '-C', str(CHECKOUT), 'rev-parse', 'HEAD'], capture_output=True, text=True)
    return out.stdout.strip() or None


def install_pixelfx():
    if checkout_commit() != COMMIT:
        print(f'pixelfx {COMMIT[:7]} 받는 중')
        CHECKOUT.mkdir(parents=True, exist_ok=True)
        if not (CHECKOUT / '.git').exists():
            run(['git', 'init', '-q', CHECKOUT])
            run(['git', '-C', CHECKOUT, 'remote', 'add', 'origin', PIN['pixelfx']['repo']])
        run(['git', '-C', CHECKOUT, 'fetch', '-q', '--depth', '1', 'origin', COMMIT])
        run(['git', '-C', CHECKOUT, '-c', 'advice.detachedHead=false', 'checkout', '-q', '--force', COMMIT])
    if FONT_DIR.exists():
        # 작업 트리에서만 지움 (체크아웃이 '변경됨'으로 보이지 않게 skip-worktree 표시)
        for f in FONT_DIR.glob('*.woff2'):
            rel = f.relative_to(CHECKOUT).as_posix()
            run(['git', '-C', CHECKOUT, 'update-index', '--skip-worktree', rel])
            f.unlink()


def setup():
    install_pixelfx()
    if find_node() is None:
        install_node()
    node = find_node()
    if node is None:
        sys.exit('Node를 준비하지 못함')
    print(f'pixelfx {PIN["pixelfx"]["version"]} @ {COMMIT[:7]}  ({CHECKOUT})')
    print(f'node {subprocess.run([node, "--version"], capture_output=True, text=True).stdout.strip()}  ({node})')


def require():
    # 다른 명령 전에: 고정 커밋과 Node가 없으면 준비
    if checkout_commit() != COMMIT or find_node() is None or any(FONT_DIR.glob('*.woff2')):
        setup()
    return find_node()


def sync_custom():
    # 이 게임용으로 만든 이펙트(tools/pixelfx/custom/<분류>/<이름>.js)는 저장소에 두고, 실행 전에 체크아웃에 복사
    for f in CUSTOM.rglob('*.js'):
        dst = CHECKOUT / 'src' / 'fx' / f.relative_to(CUSTOM)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f, dst)


def node_tool(script, *args, capture=False):
    node = require()
    sync_custom()
    return subprocess.run([node, f'tools/{script}', *[str(a) for a in args]], cwd=CHECKOUT, check=True,
                          capture_output=capture, text=capture)


# ---------- 명령 ----------

def cmd_list(words):
    node_tool('list.mjs', *words)


def render_args(fx_id, opts, seed, fps):
    args = [fx_id, '--out', OUT]
    if opts:
        json.loads(opts)    # 잘못된 JSON은 여기서 바로 알림
        args += ['--opts', opts]
    if seed is not None:
        args += ['--seed', seed]
    if fps is not None:
        args += ['--fps', fps]
    return args


def cmd_preview(fx_id, opts=None, seed=None, fps=None):
    node_tool('render.mjs', *render_args(fx_id, opts, seed, fps))
    print(f'미리보기: {OUT / fx_id / "contact.png"}')


def read_png(path):
    # RGBA 8bit PNG 읽기 (pixelfx 시트용, 필터 복원 포함) -> (w, h, [bytearray 줄])
    data = Path(path).read_bytes()
    w, h = struct.unpack('>II', data[16:24])
    if data[24] != 8 or data[25] != 6:
        sys.exit(f'RGBA 8bit PNG만 읽음: {path}')
    i, idat = 8, b''
    while i < len(data):
        n = struct.unpack('>I', data[i:i + 4])[0]
        if data[i + 4:i + 8] == b'IDAT':
            idat += data[i + 8:i + 8 + n]
        i += 12 + n
    raw = zlib.decompress(idat)
    stride = w * 4
    rows, prev = [], bytearray(stride)
    for y in range(h):
        f = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for x in range(stride):
            a = line[x - 4] if x >= 4 else 0
            b = prev[x]
            c = prev[x - 4] if x >= 4 else 0
            if f == 1:
                line[x] = (line[x] + a) & 255
            elif f == 2:
                line[x] = (line[x] + b) & 255
            elif f == 3:
                line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line)
        prev = line
    return w, h, rows


def write_png(path, w, h, rows):
    raw = b''.join(b'\x00' + bytes(r) for r in rows)

    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
    Path(path).write_bytes(png + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def shrink_sheet(png_path, data, n):
    # 시트를 1/n로 줄임: n x n 칸마다 가장 진한(알파 큰) 픽셀을 남김 (얇은 선·점이 사라지지 않게)
    # 게임에서 n배 크게 그리면 원래 크기 그대로, 픽셀은 굵어짐 (다른 그림의 픽셀 크기에 맞출 때)
    w, h, rows = read_png(png_path)
    W, H = w // n, h // n
    out = []
    for Y in range(H):
        line = bytearray(W * 4)
        for X in range(W):
            best = max(((rows[Y * n + dy][(X * n + dx) * 4:(X * n + dx) * 4 + 4])
                        for dy in range(n) for dx in range(n)), key=lambda p: p[3])
            line[X * 4:X * 4 + 4] = best
        out.append(line)
    write_png(png_path, W, H, out)
    for f in data['frames']:
        for key in ('frame', 'spriteSourceSize', 'sourceSize'):
            for k in f[key]:
                f[key][k] //= n
    data['meta']['size'] = {'w': W, 'h': H}
    px = data['meta']['pixelfx']
    px['frameSize'] = [v // n for v in px['frameSize']]
    px['pivot'] = [v // n for v in px['pivot']]


def tint_sheet(png_path, color, k):
    # 밝은 장면용: 모든 픽셀 색을 color 쪽으로 k만큼 섞음 (알파는 그대로)
    # pixelfx의 연기·먼지 그늘은 어두운 배경 기준이라 낮 장면에서 검게 보일 때 씀
    w, h, rows = read_png(png_path)
    c = [int(color.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    for r in rows:
        for x in range(w):
            if r[x * 4 + 3]:
                for i in range(3):
                    r[x * 4 + i] = round(r[x * 4 + i] * (1 - k) + c[i] * k)
    write_png(png_path, w, h, rows)


def cmd_bake(fx_id, name=None, opts=None, seed=None, fps=None, shrink=1, tint=None, tint_k=0.5, no_actor=False):
    # 렌더 -> 시트(PNG+JSON) -> resource/fx/<name>.png/.json, shrink > 1이면 1/shrink로 줄임
    if '/' not in fx_id:
        sys.exit('이펙트 id는 <분류>/<이름> (예: impacts/dust-puff)')
    # no_actor: 몸에 붙는 효과(status/rage 등)가 시트에 대신 그려 넣는 사람 그림을 빼고 효과만
    node_tool('render.mjs', *render_args(fx_id, opts, seed, fps), '--sheet', *(['--no-actor'] if no_actor else []))
    src_name = fx_id.split('/')[1]
    name = name or src_name
    src = OUT / fx_id
    FX_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src / f'{src_name}.png', FX_DIR / f'{name}.png')
    data = json.loads((src / f'{src_name}.json').read_text(encoding='utf-8'))
    data['meta']['image'] = f'{name}.png'
    if shrink > 1:
        shrink_sheet(FX_DIR / f'{name}.png', data, shrink)
    if tint:
        tint_sheet(FX_DIR / f'{name}.png', tint, tint_k)
    # 다시 구울 때 같은 결과가 나오도록 출처를 적어 둠
    data['meta']['pixelfx']['source'] = {'commit': COMMIT, 'opts': json.loads(opts) if opts else None,
                                         'seed': seed, 'fps': fps, 'shrink': shrink}
    if no_actor:
        data['meta']['pixelfx']['source']['no_actor'] = True
    if tint:
        data['meta']['pixelfx']['source']['tint'] = [tint, tint_k]
    (FX_DIR / f'{name}.json').write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding='utf-8')
    px = data['meta']['pixelfx']
    print(f'{FX_DIR / name}.png/.json  ({px["frames"]}프레임, {px["frameSize"][0]}x{px["frameSize"][1]}, '
          f'{px["fps"]}fps, loop={px["loop"]}, pivot={px["pivot"]})')
    print(f'미리보기: {src / "contact.png"}')
    subprocess.run([sys.executable, str(ROOT / 'tools' / 'crayon' / 'build.py'), '--fx', name], check=True)


def cmd_new(fx_id, loop=False):
    # 새 이펙트 초안: 체크아웃에 만든 뒤 저장소 tools/pixelfx/custom/ 으로 복사 (앞으로는 custom 쪽을 고침)
    dst = CUSTOM / f'{fx_id}.js'
    if dst.exists():
        sys.exit(f'이미 있음: {dst}')
    node_tool('new.mjs', fx_id, *(['--loop'] if loop else []))
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(CHECKOUT / 'src' / 'fx' / f'{fx_id}.js', dst)
    print(f'고칠 파일: {dst}')


def cmd_baked():
    if not FX_DIR.exists():
        print('구워 둔 이펙트 없음')
        return
    for f in sorted(FX_DIR.glob('*.json')):
        px = json.loads(f.read_text(encoding='utf-8'))['meta']['pixelfx']
        print(f'{f.stem:24} {px["id"]:28} {px["frames"]:3}프레임 {px["fps"]}fps loop={px["loop"]}')


def ask(prompt):
    try:
        return input(prompt).strip()
    except EOFError:
        return 'q'


def cmd_menu():
    while True:
        print('\n[pixelfx] 1 찾기  2 미리보기  3 굽기(resource/fx)  4 구워 둔 목록  5 설치 확인  q 끝')
        c = ask('> ')
        try:
            if c == '1':
                cmd_list(ask('찾을 말 (예: dust hit): ').split())
            elif c == '2':
                cmd_preview(ask('이펙트 id (예: fire/torch): '), ask('opts JSON (없으면 Enter): ') or None)
            elif c == '3':
                fx_id = ask('이펙트 id: ')
                cmd_bake(fx_id, ask('저장 이름 (없으면 Enter): ') or None, ask('opts JSON (없으면 Enter): ') or None)
            elif c == '4':
                cmd_baked()
            elif c == '5':
                setup()
            elif c in ('q', '0', ''):
                return
        except (subprocess.CalledProcessError, ValueError) as e:
            print(f'실패: {e}')


def main():
    p = argparse.ArgumentParser(description='pixelfx 도구 (고정 버전)')
    sub = p.add_subparsers(dest='cmd')
    sub.add_parser('setup')
    s = sub.add_parser('list')
    s.add_argument('words', nargs='*')
    for name in ('preview', 'bake'):
        s = sub.add_parser(name)
        s.add_argument('id')
        s.add_argument('--opts')
        s.add_argument('--seed', type=int)
        s.add_argument('--fps', type=int)
        if name == 'bake':
            s.add_argument('--name')
            s.add_argument('--shrink', type=int, default=1, help='시트를 1/N로 줄임 (게임에서 N배로 그려 픽셀 크기 맞춤)')
            s.add_argument('--tint', help='굽고 나서 모든 색을 이 색(#rrggbb) 쪽으로 섞음 (낮 장면에서 어두운 연기 그늘 밝히기)')
            s.add_argument('--tint-k', type=float, default=0.5, help='--tint 섞는 정도 (0 ~ 1)')
            s.add_argument('--no-actor', action='store_true', help='효과만 굽기 (대신 그려 넣는 사람 그림 빼기)')
    s = sub.add_parser('new')
    s.add_argument('id')
    s.add_argument('--loop', action='store_true')
    s = sub.add_parser('tool', help='pixelfx의 node 도구를 그대로 실행 (예: tool check.mjs impacts/x)')
    s.add_argument('script')
    s.add_argument('args', nargs=argparse.REMAINDER)
    sub.add_parser('baked')
    sub.add_parser('menu')
    a = p.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')    # Git Bash 등에서 한글이 깨지지 않게
    os.chdir(ROOT)
    if a.cmd == 'setup':
        setup()
    elif a.cmd == 'list':
        cmd_list(a.words)
    elif a.cmd == 'preview':
        cmd_preview(a.id, a.opts, a.seed, a.fps)
    elif a.cmd == 'bake':
        cmd_bake(a.id, a.name, a.opts, a.seed, a.fps, a.shrink, a.tint, a.tint_k, a.no_actor)
    elif a.cmd == 'new':
        cmd_new(a.id, a.loop)
    elif a.cmd == 'tool':
        try:
            node_tool(a.script, *a.args)
        except subprocess.CalledProcessError as e:
            sys.exit(e.returncode)
    elif a.cmd == 'baked':
        cmd_baked()
    else:
        cmd_menu()


if __name__ == '__main__':
    main()
