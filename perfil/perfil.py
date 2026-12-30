from pathlib import Path
import subprocess as sp, sys,json,time,os
base=Path(__file__).resolve().parent
home=Path.home()
css=home/'.config/gtk-3.0/gtk.css'
auto=home/'.config/autostart/xfce43.desktop'
startup=auto.with_name('xfce43-mosaico.desktop')
daemon=[sys.executable,str(base/'mosaico.py')]
backup=base/'backup.json'
line=f'@import url("{base}/panel.css");\n'
def query(c,*args,check=True):
    r=sp.run(['xfconf-query','-c',c,*args],capture_output=True,text=True,check=check)
    return r.stdout.rstrip('\n') if not r.returncode else None
def write(c,k,t,v):
    if v is None: query(c,'-p',k,'-r',check=False)
    else: query(c,'-p',k,'-n','-t',t,'-s',str(v))
def plan(monitors):
    data=[]
    def add(c,k,v,t='string'): data.append([c,k,t,v])
    add('xsettings','/Net/ThemeName','Adwaita-dark')
    for k,t,v in [('workspace_count','int',9),('easy_click','string','Super'),('use_compositing','bool','true'),('tile_on_move','bool','true'),('show_frame_shadow','bool','true')]:
        add('xfwm4','/general/'+k,v,t)
    # Preservar o wallpaper atual até o usuário escolher outro.
    for k in monitors:
        add('xfce4-desktop',k,query('xfce4-desktop','-p',k))
    add('xfce4-desktop','/backdrop/single-workspace-mode','true','bool')
    add('xfce4-desktop','/backdrop/single-workspace-number',0,'int')
    for k,v,t in [('panels/panel-1/size',36,'uint'),('panels/panel-1/icon-size',18,'uint'),('panels/panel-2/autohide-behavior',2,'uint'),('plugins/plugin-1/show-button-title','false','bool'),('plugins/plugin-4/rows',1,'uint'),('plugins/plugin-8/digital-time-format','%H:%M','string')]:
        add('xfce4-panel','/'+k,v,t)
    win=f'python {base}/window.py '
    apps={'t':f'alacritty --config-file {base}/terminal.toml','d':'xfce4-appfinder','i':'xfce4-settings-manager','b':'exo-open --launch WebBrowser','e':'thunar','w':'xfdesktop-settings','o':win+'opacity'}
    for key,mode in [('space','toggle'),('Left','left'),('Right','right')]:
        apps[key]=' '.join(daemon+[mode])
    wm={'q':'close_window_key','f':'fullscreen_key','Up':'maximize_window_key','Down':'hide_window_key'}
    for i in range(1,10):
        wm[str(i)]=f'workspace_{i}_key'
        wm['<Shift>'+str(i)]=f'move_window_workspace_{i}_key'
    for group,values in [('commands',apps),('xfwm4',wm)]:
        for k,v in values.items():
            add('xfce4-keyboard-shortcuts',f'/{group}/custom/<Super>'+k,v)
    return data
def restore():
    import carrossel
    import atalhos,paleta
    if not backup.exists(): raise RuntimeError('Backup do perfil ausente')
    if paleta.state.exists(): paleta.restore()
    paleta.auto.unlink(missing_ok=True)
    if query(atalhos.channel,'-p',atalhos.key,check=False)==atalhos.command:
        write(atalhos.channel,atalhos.key,'string',None)
    carrossel.undo()
    startup.unlink(missing_ok=True)
    sp.run(daemon+['stop'],timeout=10)
    if backup.exists():
        for row in reversed(json.loads(backup.read_text())): write(*row)
    if css.exists() and css.read_text().startswith(line):
        old=css.read_text()[len(line):]
        if old or (base/'css-original').exists(): css.write_text(old)
        else: css.unlink()
    auto.unlink(missing_ok=True)
def apply(monitors):
    css.parent.mkdir(parents=True,exist_ok=True)
    startup.parent.mkdir(parents=True,exist_ok=True)
    rows=plan(monitors)
    # Plugins e painéis variam entre distribuições.
    existing=query('xfce4-panel','-l').splitlines()
    rows=[row for row in rows if row[0]!='xfce4-panel' or row[1] in existing]
    if not backup.exists():
        original=[[c,k,t,query(c,'-p',k,check=False)] for c,k,t,v in rows]
        if css.exists(): (base/'css-original').write_bytes(css.read_bytes())
        tmp=backup.with_suffix('.tmp')
        tmp.write_text(json.dumps(original,indent=2))
        tmp.replace(backup)
    try:
        for row in rows:
            if row[1] not in monitors: write(*row)
        old=css.read_text() if css.exists() else ''
        if not old.startswith(line): css.write_text(line+old)
        startup.write_text('[Desktop Entry]\nType=Application\nName=Mosaico XFCE\nOnlyShowIn=XFCE;\nExec='+' '.join(daemon)+' start\nTerminal=false\n')
        import carrossel
        carrossel.install()
        import atalhos,paleta
        atalhos.install()
        paleta.auto.write_text('[Desktop Entry]\nType=Application\nName=Paleta XFCE 43PR\nOnlyShowIn=XFCE;\nExec=/usr/bin/python '+str(base/'paleta.py')+' watch\nTerminal=false\n')
        sp.Popen(daemon+['start'],start_new_session=True,stdout=sp.DEVNULL,stderr=sp.DEVNULL)
    except Exception:
        restore()
        raise
    auto.unlink(missing_ok=True)
if __name__=='__main__':
    os.umask(0o077)
    if 'login' in sys.argv: time.sleep(6)
    query('xfwm4','-l')
    if 'restaurar' in sys.argv: restore()
    else:
        keys=[k for k in query('xfce4-desktop','-l').splitlines() if k.endswith('/workspace0/last-image')]
        if not keys: raise SystemExit('Selecione um wallpaper no XFCE antes de instalar.')
        apply(keys)
    sp.run(['xfce4-panel','-r'])
