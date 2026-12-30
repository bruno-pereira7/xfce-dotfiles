import colorsys, collections, json, re, sys, os, tempfile, fcntl
from pathlib import Path
import gi
import subprocess
import perfil as p
from miniaturas import preview, cache
base=p.base
backup=base/'antes-paletas'
state=backup/'temas.json'
disabled=base/'paleta-desligada'
themes=p.home/'.themes'
auto=p.auto.with_name('xfce43-paleta.desktop')
settings=[('xsettings','/Net/ThemeName'),('xfwm4','/general/theme')]
batch=20

def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists() and path.read_text()==data: return
    with tempfile.NamedTemporaryFile('w',dir=path.parent,delete=False) as f:
        f.write(data)
    os.replace(f.name,path)

def rgb(h,l,s):
    return '#%02x%02x%02x'%tuple(round(x*255) for x in colorsys.hls_to_rgb(h,l,s))

def luminance(color):
    def linear(v):
        return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
    return sum(k*linear(int(color[i:i+2],16)/255) for i,k in zip((1,3,5),(.2126,.7152,.0722)))

def contrast(colors):
    # Preservar o destaque e escurecer apenas o fundo da barra se necessário.
    while (luminance(colors['accent'])+.05)/(luminance(colors['hover'])+.05)<4.5:
        old=colors['hover']
        colors['hover']='#%02x%02x%02x'%tuple(int(int(old[i:i+2],16)*.95) for i in (1,3,5))
        if old==colors['hover']: break
    return colors

def palette(path,data=None):
    thumb=preview(path)
    dest=cache.parent/'paletas-v2'/(thumb.stem+'.json')
    if dest.exists(): return json.loads(dest.read_text())
    if data is None:
        data=subprocess.check_output(['ffmpeg','-nostdin','-loglevel','error','-threads','1',
        '-i',str(thumb if thumb.exists() else path),'-filter_threads','1','-vf','scale=64:48',
        '-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'],timeout=12)
    if len(data)!=64*48*3: raise ValueError('Imagem inválida')
    dominant=collections.Counter()
    vivid=collections.Counter()
    for i in range(0,len(data),3):
        h,s,v=colorsys.rgb_to_hsv(*(n/255 for n in data[i:i+3]))
        k=round(h*24)%24
        dominant[k]+=s*v
        vivid[k]+=s**3*v**2
    d=max(dominant,key=dominant.get)/24
    if sum(dominant.values())<60: d=.57
    a=max(vivid,key=lambda k:vivid[k]*(1+3*min(abs(k/24-d),1-abs(k/24-d))))/24
    if sum(vivid.values())<8: a=d
    colors=dict(bg=rgb(d,.105,.23),surface=rgb(d,.16,.24),hover=rgb(d,.215,.25),
                fg=rgb(d,.935,.28),muted=rgb(d,.735,.22),accent=rgb(a,.73,.66),
                ink=rgb(a,.08,.25),edge=rgb(a,.42,.44))
    contrast(colors)
    save(dest,json.dumps(colors))
    return colors

def warm(paths):
    for i in range(0,len(paths),batch):
        for path in paths[i:i+batch]:
            try: palette(path)
            except Exception as e: print(path,e,file=sys.stderr)

def render(c,name):
    theme=themes/name
    panel=(backup/'panel.css').read_text()
    panel=panel.replace('19,30,36',','.join(str(int(c['bg'][i:i+2],16)) for i in (1,3,5)))
    for old,key in zip(['#deedf0','#40565e','#adcbd3','#122328'],['fg','hover','accent','ink']):
        panel=panel.replace(old,c[key])
    panel=panel.replace(".xfce4-panel","window.xfce4-panel")
    css=(Path('/usr/share/themes/Adwaita-dark/gtk-3.0/gtk.css').read_text()+'\n'+"""
@define-color theme_bg_color {surface};
@define-color theme_base_color {bg};
@define-color theme_fg_color {fg};
@define-color theme_text_color {fg};
@define-color theme_selected_bg_color {accent};
@define-color theme_selected_fg_color {ink};
window.background, .background, toolbar, menubar, menu, popover, .sidebar, notebook > header {{
 background-color:{surface}; color:{fg}; background-image:none;
}}
.view, treeview.view, textview text, entry, .navigation-sidebar {{
 background-color:{bg}; color:{fg};
}}
headerbar, .titlebar {{ background-image:none; background-color:{hover}; color:{fg}; }}
headerbar:backdrop, .titlebar:backdrop {{ background-color:{surface}; color:{muted}; }}
button:hover, row:hover {{ background-image:none; background-color:{hover}; color:{fg}; }}
selection, .view:selected, row:selected, menuitem:hover, button.suggested-action,
progressbar progress, scale highlight, switch:checked {{
 background-image:none; background-color:{accent}; color:{ink};
}}
entry:focus {{ border-color:{accent}; box-shadow:inset 0 0 0 1px {accent}; }}
notebook > header tab:checked {{ box-shadow:inset 0 -2px {accent}; }}
""".format(**c)+panel)
    save(theme/'gtk-3.0/gtk.css',css)
    src=Path('/usr/share/themes/Default/xfwm4')
    frame=theme/'xfwm4'
    mapping=dict(active_color_2='hover',active_mid_2='hover',active_hilight_2='accent',
        active_shadow_2='edge',active_text_color='fg',inactive_color_2='surface',
        inactive_mid_2='surface',inactive_shadow_2='bg',inactive_text_color='muted')
    for file in src.glob('*.xpm'):
        save(frame/file.name,re.sub(r'c #[\da-fA-F]{6} s (\w+)',lambda m:'c '+c[mapping[m[1]]],file.read_text()))
    rc=(src/'themerc').read_text()
    save(frame/'themerc',re.sub('^active_text_color=.*','active_text_color='+c['accent'],
        re.sub('^inactive_text_color=.*','inactive_text_color='+c['muted'],rc,flags=re.M),flags=re.M))
    term=(backup/'terminal.toml').read_text()
    for old,key in [('#131e24','bg'),('#deedf0','fg'),('#25363b','hover'),('#9dd5d8','accent')]:
        term=term.replace(old,c[key])
    return term+'\n[colors.selection]\nbackground="{accent}"\ntext="{ink}"\n[colors.cursor]\ncursor="{accent}"\ntext="{ink}"\n'.format(**c)

def apply(path):
    if disabled.exists() or not path.is_file(): return
    with (base/'paleta.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if disabled.exists(): return
        c=palette(path)
        current=[p.query(ch,'-p',key) for ch,key in settings]
        if not state.exists(): save(state,json.dumps(current))
        last=base/'paleta-atual.json'
        if last.exists() and json.loads(last.read_text())==[current[0],c] and current[0]==current[1]: return
        name='XFCE43-B' if current[0]=='XFCE43-A' else 'XFCE43-A'
        term=render(c,name)
        save(base/'panel.css','/* Painel incluído no tema GTK XFCE43. */\n')
        save(base/'terminal.toml',term)
        for ch,key in settings: p.write(ch,key,'string',name)
        save(last,json.dumps([name,c]))

def watch():
    gi.require_version('Xfconf','0')
    from gi.repository import GLib,Xfconf
    Xfconf.init()
    ch=Xfconf.Channel.get('xfce4-desktop')
    channels={name:Xfconf.Channel.get(name) for name,_ in settings}
    pending=[0]
    def update(path):
        pending[0]=0
        image=Path(path)
        if not image.is_file() or disabled.exists(): return False
        # A escolha pelo carrossel já pode ter atualizado ambos os temas.
        last=base/'paleta-atual.json'
        if last.is_file() and preview(image).is_file():
            name,colors=json.loads(last.read_text())
            if all(channels[ch].get_string(key,'')==name for ch,key in settings) and palette(image)==colors:
                return False
        apply(image)
        return False
    def changed(channel,key,value):
        if key.endswith('/workspace0/last-image'):
            if pending[0]: GLib.source_remove(pending[0])
            pending[0]=GLib.timeout_add(150,update,channel.get_string(key,''))
    ch.connect('property-changed',changed)
    for k in p.query('xfce4-desktop','-l').splitlines():
        if k.endswith('/workspace0/last-image'):
            changed(ch,k,None)
            break
    GLib.MainLoop().run()

def restore():
    with (base/"paleta.lock").open("w") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        disabled.touch()
        for file in ['panel.css','terminal.toml']: save(base/file,(backup/file).read_text())
        if state.exists():
            for (ch,key),old in zip(settings,json.loads(state.read_text())): p.write(ch,key,'string',old)

if __name__=='__main__':
    if sys.argv[1]=='watch': watch()
    elif sys.argv[1]=='restaurar':
        restore()
    elif sys.argv[1]=='ativar':
        disabled.unlink(missing_ok=True)
        for k in p.query('xfce4-desktop','-l').splitlines():
            if k.endswith('/workspace0/last-image'):
                apply(Path(p.query('xfce4-desktop','-p',k)))
                break
    else: apply(Path(sys.argv[1]))
