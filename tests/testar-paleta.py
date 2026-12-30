import paleta as a, tempfile, tomllib, shutil, json
from pathlib import Path

def lum(color):
    def linear(v): return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
    return sum(k*linear(int(color[i:i+2],16)/255) for i,k in zip([1,3,5],[.2126,.7152,.0722]))
paths=list((Path.home()/'Imagens/Wallpapers').glob('*'))
with tempfile.TemporaryDirectory() as d:
    a.base=Path(d)
    a.themes=a.base/'.themes'
    a.state=a.base/'temas.json'
    a.disabled=a.base/'disabled'
    props=dict(zip(a.settings,['Adwaita-dark','Default']))
    a.p.query=lambda ch,flag,k: props[ch,k]
    a.p.write=lambda ch,k,t,v: props.update({(ch,k):v})
    ratios=[]
    for file in paths:
        c=a.palette(file)
        a.apply(file)
        assert len(set(props.values()))==1
        name=props[a.settings[0]]
        assert c['accent'] in (a.themes/name/'gtk-3.0/gtk.css').read_text()
        assert c['accent'] in (a.themes/name/'xfwm4/themerc').read_text()
        term=tomllib.loads((a.base/'terminal.toml').read_text())
        assert term['colors']['primary']['background']==c['bg']
        assert term['window']['opacity']==.93
        for light,dark in [('fg','surface'),('fg','hover'),('accent','ink'),('accent','bg'),('accent','hover')]:
            ratios.append((lum(c[light])+.05)/(lum(c[dark])+.05))
    print(len(paths),min(ratios),a.state.read_text())
    assert min(ratios)>=4.5
    a.restore()
    assert list(props.values())==['Adwaita-dark','Default']
    assert (a.base/'terminal.toml').read_bytes()==(a.backup/'terminal.toml').read_bytes()
    a.apply(paths[0])
    assert list(props.values())==['Adwaita-dark','Default']
