#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
base="$HOME/.local/share/xfce43"
auto="$HOME/.config/autostart"
sync_cmd="$HOME/.local/bin/wallpapers-sync"
mode=${1:-install}
case "$mode" in
  --check|--stage|--restore|install) ;;
  *) echo "Uso: ./install.sh [--check|--stage|--restore]" >&2; exit 2 ;;
esac
if [[ "$mode" == --restore ]]; then
  [[ -f "$base/.instalado-dotfiles" && -f "$base/backup.json" ]] || { echo 'Instalação gerenciada não encontrada.'; exit 1; }
  if [[ -f "$auto/xfce43-efeitos.desktop" ]]; then "$base/efeitos" restaurar; fi
  /usr/bin/python "$base/perfil.py" restaurar
  for name in XFCE43-A XFCE43-B; do
    if [[ -d "$HOME/.themes/$name" ]]; then mv -T "$HOME/.themes/$name" "$base/$name"; fi
  done
  if [[ -L "$sync_cmd" && "$(readlink "$sync_cmd")" == "$base/central.py" ]]; then
    unlink "$sync_cmd"
  fi
  mv -T -- "$base" "$base.restaurado-$(date +%s)"
  echo 'Configurações restauradas. Entre novamente na sessão.'
  exit
fi
for bin in python ffmpeg xprop xfconf-query xfce4-panel xfce4-appfinder xfce4-settings-manager exo-open notify-send thunar alacritty gdbus flock /usr/lib/qt6/bin/qml; do
  command -v "$bin" >/dev/null || { echo "Falta $bin. Consulte o README."; exit 1; }
done
/usr/bin/python - <<'PY'
import sys, gi, cairo
if sys.version_info < (3,11): raise SystemExit("Use Python 3.11 ou posterior.")
for lib,v in [('Gtk','3.0'),('GdkX11','3.0'),('Wnck','3.0'),('Xfconf','0')]:
    gi.require_version(lib,v)
from gi.repository import Gtk,GdkX11,Wnck,Xfconf
PY
test -f /usr/share/themes/Default/xfwm4/themerc || { echo 'Falta o tema Default do Xfwm4.'; exit 1; }
test -f /usr/share/themes/Adwaita-dark/gtk-3.0/gtk.css || { echo 'Falta o tema Adwaita-dark.'; exit 1; }
echo 'Dependências locais encontradas.'
if [[ "$mode" == --check ]]; then exit 0; fi
if [[ "$mode" == install ]]; then
  [[ "$EUID" != 0 && -n "${DISPLAY:-}" && "${XDG_SESSION_TYPE:-x11}" == x11 ]] || { echo 'Execute como usuário da sessão XFCE/X11.'; exit 1; }
  xfconf-query -c xfwm4 -l >/dev/null
  xfconf-query -c xfce4-desktop -l | grep '/workspace0/last-image$' >/dev/null || { echo 'Escolha uma imagem de fundo no XFCE primeiro.'; exit 1; }
fi
for item in "$base" "$auto"/xfce43-{mosaico,paleta,atalhos,limpo,efeitos}.desktop "$auto/xfce43.desktop" "$HOME/.themes"/XFCE43-{A,B}; do
  if [[ -e "$item" || -L "$item" ]]; then echo "Já existe: $item. Instalação cancelada para preservar o perfil."; exit 1; fi
done
umask 077
mkdir -p "$(dirname "$base")" "$HOME/Imagens/Wallpapers"
mkdir "$base"
cp -R perfil/. "$base/"
cp "$base"/antes-paletas/{terminal.toml,panel.css} "$base/"
touch "$base/.instalado-dotfiles"
if [[ "$mode" == --stage ]]; then echo "Cópia de teste em $base"; exit; fi
/usr/bin/python "$base/perfil.py"
echo 'Perfil instalado. Entre novamente no XFCE. Super + H mostra os atalhos.'

if mkdir -p "$HOME/.local/bin" && ln -sT "$base/central.py" "$sync_cmd"; then
  echo "Para atualizar os wallpapers, execute $sync_cmd"
else
  echo "Atalho indisponível. Execute python $base/central.py"
fi
if [[ -t 0 ]] && read -r -p 'Baixar a central de wallpapers agora? (vários GB) [s/N] ' answer; then
  case "$answer" in
    s|S|sim|Sim|SIM)
      /usr/bin/python "$base/central.py" || echo 'Perfil instalado. Tente sincronizar novamente mais tarde.' >&2 ;;
  esac
fi
