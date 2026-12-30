import json, os, subprocess as sp, sys, tempfile
from pathlib import Path
import perfil as p

folder=p.home/'Imagens/Wallpapers'
extra=p.base/'limpo.json'
entry=p.auto.with_name('xfce43-limpo.desktop')
command=f'/usr/bin/python {p.base}/carrossel.py'
settings=[
    ('xfce4-desktop','/desktop-icons/style','int','0'),
    ('xfce4-panel','/panels/panel-1/autohide-behavior','uint','2'),
    ('xfce4-keyboard-shortcuts','/commands/custom/<Super>w','string',command)
]

def install():
    if not extra.exists():
        old=[]
        for c,k,t,v in settings:
            keys=p.query(c,'-l').splitlines()
            old.append([c,k,t,p.query(c,'-p',k) if k in keys else None])
        tmp=extra.with_suffix('.tmp')
        tmp.write_text(json.dumps(old,indent=2))
        tmp.replace(extra)
    for row in settings: p.write(*row)
    entry.unlink(missing_ok=True)

def undo():
    entry.unlink(missing_ok=True)
    if extra.exists():
        for row in json.loads(extra.read_text()): p.write(*row)

def catalog():
    from miniaturas import cache,filename
    prefix=cache.as_uri()+'/'
    available={e.name for e in os.scandir(cache) if e.is_file()} if cache.is_dir() else set()
    paths,images,missing=[],[],[]
    with os.scandir(folder) as files:
        entries=sorted(files,key=lambda e:e.name.casefold())
    for e in entries:
        if not e.name.lower().endswith(('.jpg','.jpeg','.png','.webp','.bmp')): continue
        try:
            if not e.is_file(): continue
            thumb=filename(e.path,e.stat())
        except FileNotFoundError:
            continue
        path=Path(e.path)
        paths.append(path)
        if thumb in available:
            images.append(prefix+thumb)
        else:
            images.append(path.as_uri())
            missing.append(path)
    return paths,images,missing

def choose(test=False):
    paths,images,missing=catalog()
    if not paths:
        sp.run(['notify-send','XFCE 43PR',f'Adicione imagens em {folder}'])
        return
    if missing and not test:
        sp.Popen([sys.executable, p.base/'miniaturas.py', *missing],
                 start_new_session=True, stdin=sp.DEVNULL, stdout=sp.DEVNULL, stderr=sp.DEVNULL)
    check="""Timer { interval: 400; running: true; onTriggered: root.move(21) }
    Timer { interval: 1800; running: true; onTriggered: {
        console.warn("CENTER",root.center,root.loaded); root.apply()
    }}""" if test else ''
    source=(p.base/'Carrossel.qml').read_text().replace('__TEST__',check).replace('__FILES__',json.dumps(images))
    env=os.environ.copy()
    env.update(QT_FORCE_STDERR_LOGGING='1',QT_LOGGING_RULES='qml.debug=true;qml.warning=true',QT_MESSAGE_PATTERN='%{message}')
    if test: env.update(QT_QPA_PLATFORM='offscreen',QT_QUICK_BACKEND='software')
    with tempfile.TemporaryDirectory() as d:
        file=Path(d)/'Main.qml'
        file.write_text(source)
        result=sp.run(['/usr/lib/qt6/bin/qml',str(file)],env=env,stdout=sp.PIPE,
                      stderr=sp.STDOUT,text=True,timeout=8 if test else None)
    if test or result.returncode: print(result.stdout)
    result.check_returncode()
    picks=[int(x.split()[-1]) for x in result.stdout.splitlines() if 'XFCE43_PICK ' in x]
    if test:
        assert picks==[((len(paths)-1)//2+21)%len(paths)]
        assert f'CENTER {(len(paths)-1)//2+21} 15' in result.stdout
    elif picks:
        chosen=paths[picks[-1]]
        if not chosen.exists(): return
        c='xfce4-desktop'
        keys=[k for k in p.query(c,'-l').splitlines() if k.endswith('/workspace0/last-image')]
        if not keys: raise RuntimeError('Nenhum monitor configurado no XFCE')
        for k in keys: p.write(c,k,'string',chosen)
        from paleta import apply
        apply(chosen)

if __name__=='__main__':
    if 'login' in sys.argv:
        import time
        time.sleep(6)
        install()
    elif 'restaurar' in sys.argv: undo()
    else: choose('--test' in sys.argv)
