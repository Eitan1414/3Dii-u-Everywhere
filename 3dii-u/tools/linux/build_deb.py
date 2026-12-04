#!/usr/bin/env python3
"""Assemble a native amd64 package from explicitly supplied, prebuilt dependencies.

See README.package.md for pinned inputs and build commands. No root privileges
or network access are needed by this packaging step.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
VERSION = '2.0+git20261204.90ac09e+linux1'


def copy_tree(source, destination):
    shutil.copytree(source, destination, symlinks=True,
                    ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.git'))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--sdk', type=Path, required=True)
    ap.add_argument('--python', type=Path, required=True)
    ap.add_argument('--shadergen', type=Path, required=True)
    ap.add_argument('--glslcompiler', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    a = ap.parse_args()
    for path in (a.sdk / 'devkitPPC/bin/powerpc-eabi-gcc',
                 a.sdk / 'tools/bin/elf2rpl', a.sdk / 'tools/bin/wuhbtool',
                 a.python / 'bin/python3', a.shadergen, a.glslcompiler,
                 ROOT / 'builder/bin/makerom',
                 ROOT / 'toolchain/aac_ppc/lib/libavcodec.a',
                 ROOT / 'third_party/cafeglsl_ppc/cafeglsl-1.0.0-rc1-wiiu-ppc/lib/libcafeglsl.a',
                 ROOT / 'third_party/cafeglsl_fallback/linux-x86_64/bin/glslcompiler'):
        if not path.is_file():
            ap.error(f'Missing dependency: {path}')
    a.output.mkdir(parents=True, exist_ok=True)
    package = a.output / ('3dii-u-builder_' + VERSION + '_amd64')
    if package.exists():
        ap.error(f'Remove the old staging directory first: {package}')
    base = package / 'opt/3dii-u-builder'
    engine = base / 'engine'
    engine.mkdir(parents=True)
    tracked = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
    for name in filter(None, tracked):
        if name.startswith('.git'):
            continue
        source, target = ROOT / name, engine / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    for source in (ROOT / 'tools/linux/build_deb.py', ROOT / 'tools/linux/README.package.md'):
        target = engine / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    for name in ('toolchain/aac_ppc',
                 'third_party/cafeglsl_ppc/cafeglsl-1.0.0-rc1-wiiu-ppc',
                 'third_party/cafeglsl_fallback/linux-x86_64'):
        copy_tree(ROOT / name, engine / name)
    (engine / 'builder/bin').mkdir(exist_ok=True)
    shutil.copy2(ROOT / 'builder/bin/makerom', engine / 'builder/bin/makerom')
    (engine / 'third_party/cafeglsl').mkdir(parents=True)
    shutil.copy2(a.glslcompiler, engine / 'third_party/cafeglsl/glslcompiler')
    (engine / 'bin').mkdir()
    shutil.copy2(a.shadergen, engine / 'bin/shadergen')
    (engine / 'stamp.txt').write_text(VERSION + '\n')
    for name in ('devkitPPC', 'wut', 'tools'):
        copy_tree(a.sdk / name, engine / 'devkitpro' / name)
    if (a.sdk / 'licenses').is_dir():
        copy_tree(a.sdk / 'licenses', engine / 'devkitpro/licenses')
    copy_tree(a.python, base / 'python')
    # Keep shared Qt libraries and their licences replaceable, as required by LGPL.
    # Remove SDK documentation and Python build headers, not runtime modules.
    for path in (base / 'python/include', base / 'python/share/man',
                 engine / 'devkitpro/devkitPPC/share/man',
                 engine / 'devkitpro/devkitPPC/share/info'):
        if path.exists():
            shutil.rmtree(path)
    documentation = package / 'usr/share/doc/3dii-u-builder'
    documentation.mkdir(parents=True)
    for name in ('LICENSE', 'THIRD_PARTY_LICENSES.md', 'tools/linux/README.package.md'):
        shutil.copy2(ROOT / name, documentation / Path(name).name)
    patch = subprocess.check_output(['git', 'diff', '--binary'], cwd=ROOT)
    (documentation / 'linux-port.patch').write_bytes(patch)
    (documentation / 'copyright').write_text(
        '3Dii U Builder: EUPL-1.2. Unofficial experimental native Linux package.\n'
        'The modified application source is installed in /opt/3dii-u-builder/engine.\n'
        'Full notices: THIRD_PARTY_LICENSES.md and dependency licence files.\n'
        'Python/Qt modules are installed as shared, replaceable components.\n'
        'Dependency source locations and exact revisions: README.package.md.\n')
    launcher = package / 'usr/bin/3dii-u-builder'
    launcher.parent.mkdir(parents=True)
    launcher.write_text('''#!/bin/sh
set -eu
app_dir="${THREEDII_PACKAGE_ROOT:-/opt/3dii-u-builder}"
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
export THREEDII_LINUX_PACKAGE=1
export SSL_CERT_FILE="${SSL_CERT_FILE:-/etc/ssl/certs/ca-certificates.crt}"
export THREEDII_JOBS="${THREEDII_JOBS:-2}"
unset PYTHONHOME PYTHONPATH
if [ "${1:-}" = "--safe-graphics" ]; then
    export QT_QUICK_BACKEND=software
    shift
fi
exec "$app_dir/python/bin/python3" -s -B "$app_dir/engine/builder/app.py" "$@"
''')
    launcher.chmod(0o755)
    desktop = package / 'usr/share/applications/3dii-u-builder.desktop'
    desktop.parent.mkdir(parents=True)
    desktop.write_text('''[Desktop Entry]
Type=Application
Name=3Dii U Builder (Linux experimental)
Comment=Build Wii U titles from your own Nintendo 3DS dumps
Comment[fr]=Construire des jeux Wii U depuis vos copies de jeux Nintendo 3DS
Exec=3dii-u-builder
Icon=3dii-u-builder
Terminal=false
Categories=Game;Development;
StartupNotify=true
Actions=SafeGraphics;

[Desktop Action SafeGraphics]
Name=Use software graphics
Name[fr]=Utiliser le rendu logiciel
Exec=3dii-u-builder --safe-graphics
''')
    icon = package / 'usr/share/icons/hicolor/256x256/apps/3dii-u-builder.png'
    icon.parent.mkdir(parents=True)
    script = ('import sys; sys.path.insert(0,sys.argv[1]); '
              'from PySide6.QtGui import QGuiApplication; q=QGuiApplication([]); '
              'import gui; assert gui.draw_icon(256).save(sys.argv[2])')
    subprocess.run([str(a.python / 'bin/python3'), '-c', script,
                    str(ROOT / 'builder'), str(icon)], check=True,
                   env=dict(os.environ, QT_QPA_PLATFORM='offscreen'))
    installed = sum(p.stat().st_size for p in package.rglob('*') if p.is_file()) // 1024
    control = package / 'DEBIAN'
    control.mkdir()
    (control / 'control').write_text(f'''Package: 3dii-u-builder
Version: {VERSION}
Architecture: amd64
Maintainer: Unofficial 3Dii U Linux packaging <noreply@example.invalid>
Section: games
Priority: optional
Installed-Size: {installed}
Depends: libc6 (>= 2.38), libstdc++6 (>= 12), libgcc-s1, zlib1g, libgl1, libegl1, libopengl0, libx11-6, libx11-xcb1, libxcb1, libxcb-cursor0, libxcb-icccm4, libxcb-image0, libxcb-keysyms1, libxcb-randr0, libxcb-render0, libxcb-render-util0, libxcb-shape0, libxcb-shm0, libxcb-sync1, libxcb-xfixes0, libxcb-xkb1, libxkbcommon0, libxkbcommon-x11-0, libfontconfig1, libfreetype6, libdbus-1-3, libglib2.0-0, libsm6, libice6, ca-certificates, xdg-utils, fonts-dejavu-core
Homepage: https://github.com/J-Glitch2502/3dii-u
Description: Experimental native Linux port of the 3Dii U Builder
 Turns your own Nintendo 3DS dumps into Wii U WUP or WUHB packages.
 Bundles Python, Qt, makerom, native shader tools and devkitPPC/wut.
 Includes no proprietary game dumps, console keys or Nintendo system files.
 This unofficial package has not been validated with a complete retail game.
''')
    sums = []
    for path in sorted(package.rglob('*')):
        if path.is_file() and not path.is_symlink() and control not in path.parents:
            sums.append(hashlib.md5(path.read_bytes()).hexdigest() + '  ' + str(path.relative_to(package)))
    (control / 'md5sums').write_text('\n'.join(sums) + '\n')
    deb = a.output / (package.name + '.deb')
    subprocess.run(['dpkg-deb', '--root-owner-group', '-Zxz', '-z6', '--threads-max=2',
                    '--build', str(package), str(deb)], check=True)
    print(json.dumps({'file': str(deb.resolve()), 'bytes': deb.stat().st_size,
                      'sha256': hashlib.sha256(deb.read_bytes()).hexdigest()}))


if __name__ == '__main__':
    main()
