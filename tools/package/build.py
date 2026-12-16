# 게임 패키징: PyInstaller로 폴더형 실행 파일을 만들고 resource/를 exe 옆에 복사한 뒤 zip으로 묶음
# 저장소 루트에서: python tools/package/build.py   (먼저 pip install pyinstaller)
# 결과: dist/BoxRun/BoxRun.exe (더블클릭으로 실행), dist/BoxRun.zip (배포용)
#   - resource/는 exe 옆에 그대로 둠 (게임이 'resource/...' 상대 경로로 읽음, main.py가 exe 폴더로 이동)
#   - 최고 기록은 exe 옆 save/best.json에 생김 (빌드에는 넣지 않음)
import os
import shutil
import subprocess
import sys

NAME = 'BoxRun'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DIST = os.path.join(ROOT, 'dist')
WORK = os.path.join(ROOT, 'build')
OUT = os.path.join(DIST, NAME)


def main():
    os.chdir(ROOT)
    shutil.rmtree(OUT, ignore_errors=True)
    subprocess.run([
        sys.executable, '-m', 'PyInstaller', 'project/main.py',
        '--name', NAME,
        '--onedir', '--windowed', '--noconfirm', '--clean',
        '--paths', 'project',
        '--collect-all', 'sdl2dll',     # SDL2, SDL2_image, SDL2_mixer(ogg), SDL2_ttf DLL
        '--distpath', DIST, '--workpath', WORK, '--specpath', WORK,
    ], check=True)

    shutil.copytree('resource', os.path.join(OUT, 'resource'))
    shutil.copy('THIRD_PARTY_NOTICES.md', OUT)

    zip_base = os.path.join(DIST, NAME)
    if os.path.exists(zip_base + '.zip'):
        os.remove(zip_base + '.zip')
    shutil.make_archive(zip_base, 'zip', DIST, NAME)
    print(f'\n완료: {os.path.join(OUT, NAME + ".exe")}\n배포: {zip_base}.zip')


if __name__ == '__main__':
    main()
