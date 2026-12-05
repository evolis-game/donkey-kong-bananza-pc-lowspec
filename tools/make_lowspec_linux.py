"""Build DKB-LowSpec Linux release artifacts from an unpacked upstream Linux base:
1. libtotkrt.a (x86-64-v3, Steam Runtime 3 sniper sysroot)
2. dkb-lowspec-patch-v<VERSION>-linux-x86_64.tar.gz (lightweight runtime patch)
3. DKB-LowSpec-Setup-v<VERSION>-linux-x86_64.tar.gz (portable setup + setup.sh/play.sh)
4. DKB-LowSpec-Setup-v<VERSION>-x86_64.AppImage (optional, when --appimagetool is passed)
"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

APPRUN_SH = """#!/bin/sh
set -e
HERE="$(dirname "$(readlink -f "$0")")"
export PYTHONDONTWRITEBYTECODE=1
exec "$HERE/python/bin/python3" -m installer.gui "$@"
"""

SETUP_SH = """#!/bin/sh
exec "$(dirname "$(readlink -f "$0")")/AppRun" "$@"
"""

PLAY_SH = """#!/bin/sh
exec "$(dirname "$(readlink -f "$0")")/AppRun" --play "$@"
"""

DESKTOP_FILE = """[Desktop Entry]
Type=Application
Name=DKB Low-Spec Setup
Comment=Builds Donkey Kong Bananza for this PC with Low-Spec iGPU & Steam Deck optimizations
Exec=AppRun
Icon=dkb-setup
Categories=Game;
Terminal=false
"""


def build_runtime_lib(repo: Path, upstream_base: Path, out_dir: Path, build_sysroot: Path | None = None) -> Path:
    py = upstream_base / 'python' / 'bin' / 'python3'
    llvm = upstream_base / 'llvm'
    sysroot = build_sysroot.resolve() if build_sysroot else (llvm / 'sysroot')
    deps = upstream_base / 'runtime' / 'deps'
    ninja = upstream_base / 'bin' / 'ninja'

    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(py), str(repo / 'tools' / 'build_game.py'),
        '--make-runtime-lib',
        '--out', str(out_dir),
        '--runtime', str(repo / 'runtime'),
        '--toolchain', str(llvm),
        '--deps', str(deps),
        '--ninja', str(ninja),
    ]
    if sysroot.is_dir():
        cmd += ['--sysroot', str(sysroot)]
    print('Building Linux libtotkrt.a (x86-64-v3)...')
    subprocess.run(cmd, cwd=repo, check=True)
    lib = out_dir / 'libtotkrt.a'
    if not lib.is_file():
        raise RuntimeError(f'Missing built library: {lib}')
    return lib


def copy_tree_symlinks(src: Path, dst: Path):
    shutil.copytree(src, dst, symlinks=True, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))


def stage_linux_folder(repo: Path, upstream_base: Path, lib: Path, stage: Path, version: str, update_repo: str | None):
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)

    # Copy base toolchain & Python from unpacked upstream Linux AppImage
    for d in ('python', 'llvm', 'bin', 'licenses', 'data'):
        src = upstream_base / d
        if src.is_dir():
            copy_tree_symlinks(src, stage / d)
    for f in ('THIRD_PARTY_NOTICES.md',):
        src = upstream_base / f
        if src.is_file():
            shutil.copy2(src, stage / f)

    # Ensure translator binaries match layout.py expectations (totk_xlate / dkb_xlate)
    bin_dir = stage / 'bin'
    if (bin_dir / 'dkb_xlate').is_file() and not (bin_dir / 'totk_xlate').exists():
        shutil.copy2(bin_dir / 'dkb_xlate', bin_dir / 'totk_xlate')
    if (bin_dir / 'dkb_xlate.id').is_file() and not (bin_dir / 'totk_xlate.id').exists():
        shutil.copy2(bin_dir / 'dkb_xlate.id', bin_dir / 'totk_xlate.id')

    # Copy our customized installer, recomp, tools, runtime
    for d in ('installer', 'recomp', 'tools', 'runtime'):
        shutil.copytree(repo / d, stage / d, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    up_deps = upstream_base / 'runtime' / 'deps'
    if up_deps.is_dir() and not (stage / 'runtime' / 'deps').exists():
        copy_tree_symlinks(up_deps, stage / 'runtime' / 'deps')

    shutil.copy2(lib, stage / 'runtime' / 'libtotkrt.a')
    shutil.copy2(repo / 'dkb.ini.example', stage / 'dkb.ini.example')
    if (repo / 'recomplauncher.json').is_file():
        shutil.copy2(repo / 'recomplauncher.json', stage / 'recomplauncher.json')
    (stage / 'VERSION').write_text(version + '\n', encoding='utf-8')
    if update_repo:
        (stage / 'update_repo.txt').write_text(update_repo + '\n', encoding='utf-8')

    # Copy desktop icon PNG from upstream (fallback: extract largest frame from runtime/dkb.ico via Pillow if present)
    icon_dst = stage / 'dkb-setup.png'
    for candidate in ('dkb-setup.png', 'totk-setup.png', '.DirIcon'):
        p = upstream_base / candidate
        if p.is_file():
            shutil.copy2(p, icon_dst)
            break
    if not icon_dst.is_file():
        ico = repo / 'runtime' / 'dkb.ico'
        if ico.is_file():
            try:
                from PIL import Image
                Image.open(ico).save(icon_dst)
            except Exception as e:
                print(f'Warning: could not generate {icon_dst}: {e}', file=sys.stderr)
    if icon_dst.is_file():
        shutil.copy2(icon_dst, stage / '.DirIcon')

    # Write RecompLauncher-compliant unpacked entrypoints
    for fname, text in (('AppRun', APPRUN_SH), ('setup.sh', SETUP_SH), ('play.sh', PLAY_SH)):
        p = stage / fname
        p.write_text(text, encoding='utf-8', newline='\n')
        p.chmod(0o755)
    (stage / 'dkb-setup.desktop').write_text(DESKTOP_FILE, encoding='utf-8', newline='\n')
    print(f'Staged Linux setup folder: {stage}')


def write_tarball(folder: Path, out_tar: Path):
    out_tar.parent.mkdir(parents=True, exist_ok=True)
    # Use system tar to preserve symlinks and Unix executable bits cleanly
    subprocess.run(['tar', '-czf', str(out_tar), '-C', str(folder), '.'], check=True)
    print(f'Created Linux tarball: {out_tar} ({out_tar.stat().st_size / 1024**2:.1f} MB)')


def build_appimage(stage: Path, out_appimage: Path, appimagetool: Path):
    out_appimage.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, ARCH='x86_64')
    cmd = [str(appimagetool.resolve()), '--appimage-extract-and-run', str(stage), str(out_appimage)]
    subprocess.run(cmd, env=env, check=True)
    out_appimage.chmod(0o755)
    print(f'Created AppImage: {out_appimage} ({out_appimage.stat().st_size / 1024**2:.1f} MB)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--upstream-base', type=Path, required=True, help='Unpacked upstream Linux AppImage directory')
    ap.add_argument('--out', type=Path, default=ROOT / 'dist-linux', help='Output directory')
    ap.add_argument('--version', default=(ROOT / 'VERSION').read_text(encoding='utf-8').strip())
    ap.add_argument('--update-repo', help='Public GitHub owner/repo for updates')
    ap.add_argument('--build-sysroot', type=Path, help='Full Steam Runtime 3 sniper sysroot for compiling runtime/')
    ap.add_argument('--appimagetool', type=Path, help='Optional path to appimagetool-x86_64.AppImage')
    args = ap.parse_args()

    out = args.out.resolve()
    upstream = args.upstream_base.resolve()
    rt_out = out / 'rtlib-build'
    lib = build_runtime_lib(ROOT, upstream, rt_out, args.build_sysroot)

    safe_ver = args.version.replace('+', '-')
    stage = out / 'DKB-LowSpec-Setup-linux'
    stage_linux_folder(ROOT, upstream, lib, stage, args.version, args.update_repo)

    tar_path = out / f'DKB-LowSpec-Setup-v{safe_ver}-linux-x86_64.tar.gz'
    write_tarball(stage, tar_path)

    if args.appimagetool:
        app_path = out / f'DKB-LowSpec-Setup-v{safe_ver}-x86_64.AppImage'
        build_appimage(stage, app_path, args.appimagetool)


if __name__ == '__main__':
    main()
