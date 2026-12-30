#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
sandbox=$(mktemp -d)
trap 'rm -rf -- "$sandbox"' EXIT
export HOME="$sandbox"
./install.sh --stage
if ./install.sh --stage >/dev/null 2>&1; then exit 1; fi
export PYTHONPATH="$HOME/.local/share/xfce43"
cp docs/*.jpg "$HOME/Imagens/Wallpapers/"
python "$PYTHONPATH/miniaturas.py" "$HOME"/Imagens/Wallpapers/*
python "$PYTHONPATH/carrossel.py" --test
python tests/testar-animacoes.py
python tests/testar-otimizacao.py
python tests/testar-paleta.py
python - <<'PY'
from unittest.mock import patch
import perfil as p, atalhos, carrossel, paleta
key='/backdrop/screen0/monitor0/workspace0/last-image'
values={('xfce4-desktop',key):'antes.jpg',('xfwm4','/general/workspace_count'):'4',
        ('xfce4-keyboard-shortcuts','/commands/custom/<Super>w'):'original'}
saved=values.copy()
def query(channel,flag,*args,**kw):
    if flag=='-l': return '\n'.join(k for c,k in values if c==channel)
    return values.get((channel,args[0]))
def write(channel,k,t,val):
    if val is None: values.pop((channel,k),None)
    else: values[channel,k]=str(val)
p.query,p.write=query,write
with patch.object(p.sp,'Popen'),patch.object(p.sp,'run'):
    p.apply([key])
    assert values[atalhos.channel,atalhos.key]==atalhos.command
    assert values[atalhos.channel,'/commands/custom/<Super>w']==carrossel.command
    assert p.startup.exists() and paleta.auto.exists()
    p.restore()
    assert values==saved,(values,saved)
    assert not p.startup.exists() and not paleta.auto.exists()
print('Instalação e restauração simuladas com sucesso.')
PY
