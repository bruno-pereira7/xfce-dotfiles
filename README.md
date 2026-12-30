# XFCE 43PR

Mosaico automático, janelas flutuantes e um tema que acompanha o papel de parede. Inspirado nos [dotfiles de 43PR](https://github.com/43PR/dotfiles).

![Carrossel de papéis de parede](docs/carrossel.jpg)

| [Guia de atalhos](docs/atalhos.jpg) | [Paletas automáticas](docs/paletas.jpg) |
| :---: | :---: |
| ![Atalhos do XFCE 43PR](docs/atalhos.jpg) | ![Cores extraídas de seis imagens](docs/paletas.jpg) |

## Instalação

Use **XFCE 4.20 em X11**, Xfwm4 e Python 3.11+. Escolha um papel de parede no XFCE antes de instalar.

<details>
<summary>Dependências para Arch e CachyOS</summary>

```bash
sudo pacman -S --needed git python python-gobject python-cairo libwnck3 \
  qt6-declarative ffmpeg alacritty xorg-xprop libnotify gnome-themes-extra \
  xfce4-appfinder xfce4-settings thunar exo
```

</details>

Execute o instalador **sem sudo**. Ele salva as configurações anteriores em `~/.local/share/xfce43/`.

```bash
git clone https://github.com/bruno-pereira7/xfce-dotfiles.git
cd xfce-dotfiles
./install.sh --check
./install.sh
```

Adicione imagens a `~/Imagens/Wallpapers/`, encerre a sessão e entre novamente.

## Uso

- **Super + W** abre o carrossel. Use **←** e **→** para navegar, **Enter** para aplicar e **Esc** para cancelar.
- **Super + Espaço** alterna entre mosaico e janela flutuante.
- **Super + H** mostra todos os atalhos.

Para restaurar o perfil anterior, execute `./install.sh --restore` na pasta do repositório e entre novamente no XFCE.

---

Prévias com imagens de Anik200 e da coleção [BitterSweetcandyshop](https://github.com/BitterSweetcandyshop/wallpapers).
