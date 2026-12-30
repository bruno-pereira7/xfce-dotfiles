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

Ao final da instalação, escolha se deseja baixar a [central de wallpapers](https://github.com/bruno-pereira7/central-wallpapers). Enter ou uma instalação sem terminal pula o download. Encerre a sessão e entre novamente.

## Wallpapers opcionais

Para baixar ou atualizar a coleção sob demanda, execute `wallpapers-sync` (ou `~/.local/bin/wallpapers-sync` se essa pasta estiver fora do PATH). Em um perfil já instalado, também é possível executar `python perfil/central.py` na pasta atualizada dos dotfiles.

O primeiro download precisa de Git, internet e vários GB livres para o cache em `~/.cache/xfce43/central/` e as imagens em `~/Imagens/Wallpapers/`. O comando acompanha a branch `main` da central e as revisões fixadas dos submódulos. Ele preserva arquivos locais, ignora conteúdo repetido, extrai o primeiro quadro dos GIFs e gera miniaturas. Para reimportar imagens removidas, apague apenas `~/.cache/xfce43/central/revisao` antes de sincronizar.

O login e o Super + W funcionam offline. Reabra o carrossel para ver novas imagens. A restauração do perfil mantém as imagens e o cache.

## Uso

- **Super + W** abre o carrossel. Use **←** e **→** para navegar, **Enter** para aplicar e **Esc** para cancelar.
- **Super + Espaço** alterna entre mosaico e janela flutuante.
- **Super + H** mostra todos os atalhos.

Para restaurar o perfil anterior, execute `./install.sh --restore` na pasta do repositório e entre novamente no XFCE.

