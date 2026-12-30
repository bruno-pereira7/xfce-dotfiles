import hashlib, os, subprocess, tempfile
from pathlib import Path

cache = Path.home()/'.cache/xfce43/miniaturas-v1'

def filename(path,stat):
    key = hashlib.sha256(os.fsencode(path)+f':{stat.st_size}:{stat.st_mtime_ns}'.encode()).hexdigest()
    return key+'.jpg'

def preview(path):
    return cache/filename(path,path.stat())

def build(paths):
    cache.mkdir(parents=True, exist_ok=True)
    for path in paths:
        try:
            dest = preview(path)
            if dest.exists():
                continue
            with tempfile.NamedTemporaryFile(dir=cache, suffix='.jpg') as tmp:
                subprocess.run(['/usr/bin/ffmpeg','-nostdin','-loglevel','error','-y',
                    '-threads','2','-i',str(path),'-frames:v','1','-filter_threads','1',
                    '-vf',"scale=-2:'min(600,ih)':flags=lanczos",'-q:v','2',tmp.name],
                    check=True, timeout=15)
                if os.path.getsize(tmp.name):
                    os.link(tmp.name,dest)
        except (OSError,subprocess.SubprocessError) as e:
            print(path,e)

if __name__=='__main__':
    import sys, fcntl
    os.nice(10)
    cache.mkdir(parents=True, exist_ok=True)
    lock=(cache.parent/'miniaturas.lock').open('w')
    fcntl.flock(lock,fcntl.LOCK_EX)
    from paleta import warm, batch
    paths=list(map(Path,sys.argv[1:]))
    for i in range(0,len(paths),batch):
        group=paths[i:i+batch]
        build(group)
        warm(group)
