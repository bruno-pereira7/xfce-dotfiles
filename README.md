# XFCE 43PR · xfce-dotfiles

Um perfil para **XFCE 4.20, X11 e Xfwm4** com mosaico automático, janelas flutuantes e cores que acompanham o wallpaper. Desenvolvido no CachyOS, com inspiração nos [dotfiles de 43PR](https://github.com/43PR/dotfiles).

![Carrossel de wallpapers aberto sobre uma paisagem ferroviária ao pôr do sol](docs/carrossel.jpg)

**Super + W** abre o carrossel. Use ← e → ou a roda do mouse para navegar. Enter ou clique aplica a imagem. Esc cancela. A paleta muda só depois da confirmação.

[Instalação](#instalação-rápida) · [Atalhos](#atalhos) · [Wallpapers](#wallpapers-e-paletas) · [Restauração](#restauração)

## Instalação rápida

Use uma sessão **XFCE em X11** com Python 3.11 ou posterior. Escolha uma imagem de fundo nas configurações do XFCE antes de começar. No CachyOS ou Arch com XFCE já instalado, confira as dependências adicionais.

```bash
sudo pacman -S --needed git python python-gobject python-cairo libwnck3 \
  qt6-declarative ffmpeg alacritty xorg-xprop libnotify gnome-themes-extra \
  xfce4-appfinder xfce4-settings thunar exo
```

O perfil usa a fonte FantasqueSansM Nerd Font Mono. O sistema pode substituir a fonte se ela não estiver instalada.

```bash
git clone https://github.com/bruno-pereira7/xfce-dotfiles.git
cd xfce-dotfiles
./install.sh --check
./install.sh
```

Execute o instalador **sem sudo**. Ele configura nove áreas de trabalho, atalhos, tema, mosaico, ocultação dos painéis e ícones da área de trabalho. Salva o estado anterior em `~/.local/share/xfce43/` e interrompe a instalação se encontrar um perfil 43PR existente. A disposição de plugins do painel pode variar entre instalações.

Adicione imagens a `~/Imagens/Wallpapers/`. Encerre a sessão, entre novamente e pressione **Super + H**. Se esse atalho já estiver ocupado, abra o guia com `python ~/.local/share/xfce43/atalhos.py`.

## Atalhos

![Guia de teclas Super + H em duas colunas](docs/atalhos.jpg)

| Combinação | Ação |
| --- | --- |
| Super + H | Mostrar o guia de comandos |
| Super + W | Escolher o wallpaper |
| Super + T / E | Abrir Alacritty / Thunar |
| Super + B / D / I | Abrir navegador / busca de aplicativos / configurações |
| Super + Espaço | Alternar entre mosaico e modo flutuante |
| Super + ← / → | Encaixar à esquerda / direita |
| Super + ↑ / ↓ | Maximizar ou restaurar / minimizar |
| Super + O | Alternar opacidade da janela |
| Super + F / Q | Alternar tela cheia / fechar janela |
| Super + 1…9 | Mudar de área de trabalho |
| Super + Shift + 1…9 | Enviar a janela para outra área |

Abra três terminais com Super + T. O mosaico divide a tela automaticamente. Pressione Super + Espaço para destacar o terminal ativo e repita para encaixá-lo novamente.

## Wallpapers e paletas

![Seis imagens de exemplo e as cinco cores extraídas de cada uma](docs/paletas.jpg)

O carrossel mantém uma fila circular de **20 imagens**, com 15 posições visíveis. As miniaturas e paletas ficam em `~/.cache/xfce43/`. A cor dominante orienta os fundos e uma cor de destaque identifica seleções, o relógio e a janela ativa. O tema acompanha GTK 3, Xfwm4 e o Alacritty aberto pelo perfil. Aplicativos com tema próprio podem manter suas cores.

Use JPG, JPEG, PNG, BMP ou WebP na pasta de wallpapers, sem subpastas. Para importar a coleção opcional [BitterSweetcandyshop/wallpapers](https://github.com/BitterSweetcandyshop/wallpapers), use o comando abaixo. Ele aproveita `~/Downloads/wallpapers-main.zip` se disponível ou baixa o arquivo pelo curl. Reserve 7 GiB livres para o download e processamento.

```bash
~/.local/share/xfce43/importar-bitter
```

O importador ignora duplicatas por conteúdo e gera paletas em lotes de 20. Reabra o carrossel depois da importação. A biblioteca completa fica fora do Git.

As duas capturas mostram os componentes QML do projeto renderizados sem tela sobre imagens da coleção local. A galeria usa amostras identificadas como Anik200. As prévias do carrossel incluem também imagens da coleção BitterSweetcandyshop. Os direitos dos wallpapers pertencem aos respectivos autores.

## Comandos úteis

```bash
# Testar o carrossel sem trocar o wallpaper
python ~/.local/share/xfce43/carrossel.py --test

# Desligar ou reativar a sincronização de cores
python ~/.local/share/xfce43/paleta.py restaurar
python ~/.local/share/xfce43/paleta.py ativar
```

### Picom opcional

O Xfwm4 continua gerenciando as janelas. Para experimentar cantos arredondados, transparência e animações de abertura e fechamento, rode `~/.local/share/xfce43/ativar-efeitos`. Esse comando pode pedir senha para instalar o Picom pelo pacman. A configuração usa GLX e regras do Picom 13. O resultado depende da GPU e do driver. Para voltar ao compositor do Xfwm4, rode `~/.local/share/xfce43/efeitos restaurar`.

## Restauração

Execute na pasta do repositório, na sessão do usuário que instalou.

```bash
./install.sh --restore
```

Entre novamente no XFCE. O instalador guarda o perfil retirado em `~/.local/share/xfce43.restaurado-<data>` e preserva a pasta de wallpapers. O comando só aceita instalações criadas por este instalador.

## Testes

```bash
./tests/smoke.sh
```

O teste usa um diretório pessoal temporário, as imagens de demonstração, o Qt sem tela e uma simulação do Xfconf. Ele verifica o carrossel, as paletas, a organização das janelas e a restauração. A aparência, os atalhos globais e a aceleração gráfica precisam de validação na sessão real.
