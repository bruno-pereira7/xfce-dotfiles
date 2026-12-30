import sys,json,subprocess
import perfil as p
channel='xfce4-keyboard-shortcuts'
key='/commands/custom/<Super>h'
command=f'/usr/bin/python {p.base}/atalhos.py'
entry=p.auto.with_name('xfce43-atalhos.desktop')

def install():
    keys=p.query(channel,'-l').splitlines()
    if key not in keys:
        p.write(channel,key,'string',command)
    if p.query(channel,'-p',key)==command:
        entry.unlink(missing_ok=True)

def guide():
    import tempfile
    from pathlib import Path
    try: colors=json.loads((p.base/'paleta-atual.json').read_text())[1]
    except (ValueError,OSError): colors=dict(bg='#131e24',accent='#adcbd3',fg='#deedf0',surface='#25363b')
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'Main.qml'
        path.write_text((p.base/'Atalhos.qml').read_text().replace('__COLORS__',json.dumps(colors)))
        subprocess.run(['/usr/lib/qt6/bin/qml',str(path)],check=True)

if __name__=='__main__':
    if 'login' in sys.argv: install()
    elif 'restaurar' in sys.argv:
        entry.unlink(missing_ok=True)
        if p.query(channel,'-p',key,check=False)==command: p.write(channel,key,'string',None)
    else: guide()
