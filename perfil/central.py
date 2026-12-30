#!/usr/bin/python
"""Atualiza o catálogo local a partir da revisão publicada na central."""
import fcntl
import hashlib
import os
from pathlib import Path
import shutil
import subprocess as sp
import tempfile

from miniaturas import build

URL = 'https://github.com/bruno-pereira7/central-wallpapers.git'
cache = Path.home()/'.cache/xfce43/central'
repo = cache/'repo'
folder = Path.home()/'Imagens/Wallpapers'
formats = {'.jpeg', '.jpg', '.png', '.webp', '.bmp'}


def git(*args):
    return sp.check_output(['git', '-C', repo, *args], timeout=3600,
                           env=dict(os.environ, GIT_TERMINAL_PROMPT='0', GIT_ALLOW_PROTOCOL='https'))


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def images():
    for raw in git('ls-files', '-z', '--recurse-submodules').split(b'\0'):
        if not raw:
            continue
        path = repo/os.fsdecode(raw)
        name = path.name.removesuffix('.~1~').removesuffix('_')
        if Path(name).suffix.lower() not in formats | {'.gif'}:
            continue
        if path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(repo.resolve()):
            yield path, name


def import_images():
    seen = {digest(p) for p in folder.iterdir() if p.is_file() and p.suffix.lower() in formats}
    for source, name in images():
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            if name.lower().endswith('.gif'):
                name = Path(name).stem+'.png'
                frame = Path(tmp)/name
                sp.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', source,
                        '-frames:v', '1', frame], check=True, timeout=60)
                source = frame
            key = digest(source)
            if key in seen:
                continue
            dest = folder/name
            if os.path.lexists(dest):
                dest = folder/(key+dest.suffix)
            staged = Path(tmp)/'image'
            shutil.copyfile(source, staged)
            os.link(staged, dest)
            seen.add(key)
            build([dest])


def sync():
    folder.mkdir(parents=True, exist_ok=True)
    repo.mkdir(parents=True, exist_ok=True)
    stamp = cache/'revisao'
    if not (repo/'.git').exists():
        git('init', '-q')
    if 'origin' not in git('remote').decode().splitlines():
        git('remote', 'add', 'origin', URL)
    git('fetch', '-q', '--depth=1', URL, 'refs/heads/main')
    revision = git('rev-parse', 'FETCH_HEAD').decode().strip()
    if stamp.exists() and stamp.read_text().strip() == revision and any(folder.iterdir()):
        print('Central já atualizada.')
        return
    git('checkout', '-q', '--detach', revision)
    git('submodule', 'sync')
    git('submodule', 'update', '--init', '--depth=1', '--checkout')
    import_images()
    stamp.write_text(revision+'\n')
    print('Central sincronizada', revision)


if __name__ == '__main__':
    os.umask(0o077)
    os.nice(10)
    cache.mkdir(parents=True, exist_ok=True)
    with (cache/'sync.lock').open('w') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit(0)
        try:
            sync()
        except (OSError, sp.SubprocessError) as error:
            raise SystemExit(f'Falha na sincronização: {error}') from None
