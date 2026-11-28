# Ditado

Ditado por voz estilo macOS no Ubuntu/GNOME Wayland.

Transcreve sua fala em texto e cola no campo de texto ativo, 100% local (nenhum áudio sai da máquina).

## Características

- **Ativação por duplo Ctrl**: aperte Ctrl duas vezes rapidamente para começar a ditado
- **Desativação por Ctrl simples**: enquanto estiver ditando, aperte Ctrl uma vez para parar e colar o texto
- **100% local**: usa `faster-whisper` com modelo `medium` na GPU (RTX 4070) ou CPU
- **GNOME/Wayland**: cola via `wl-copy` + `Ctrl+V` injetado por `/dev/uinput`
- **Português do Brasil**: configurado para pt-BR com pontuação automática
- **Ícone na barra superior**: AppIndicator com menu de contexto (iniciar/parar/config/sair)

## Instalação

### Opção 1: Script install.sh (recomendado)

```bash
# 1. Clone
git clone https://github.com/thuurzz/ditado.git
cd ditado

# 2. Rode o instalador
chmod +x install.sh
./install.sh
```

O `install.sh` vai:
- Verificar se você está no Linux com Wayland
- Instalar dependências do sistema (apt)
- Criar um venv Python em `~/.local/share/ditado/venv`
- Instalar `faster-whisper` e baixar o modelo
- Compilar o `tapkeys` (injetor de teclas em C)
- Copiar o binário `ditado` para `~/.local/bin/`
- Criar a configuração em `~/.config/ditado/config.toml`
- Instalar o serviço systemd de duplo Ctrl
- Instalar o ícone na barra (tray) com autostart

### Opção 2: Pacote .deb

```bash
sudo dpkg -i packaging/ditado_0.1.0_amd64.deb
```

## Configuração

Edite `~/.config/ditado/config.toml`:

```toml
model = "medium"           # small | medium | large-v3-turbo
device = "cuda"            # cpu | cuda
compute_type = "float16"   # int8 | float16 | float32
language = "pt"
sample_rate = 16000
mode = "paste"             # paste (clipboard) ou type (ydotool)
auto_punctuation = true
append_space = true
```

## Uso

- **Duplo Ctrl** → ativa o ditado (aparece notificação "🎙 ditado ativo")
- Fale o que quiser
- **Ctrl simples** → para e cola o texto no campo ativo
- Ícone na barra: clique para ver menu com estado, iniciar/parar, abrir configuração ou sair

Ou via terminal:

```bash
ditado toggle    # inicia/para
ditado start     # inicia
ditado stop      # para e cola
ditado status    # verifica estado
ditado doctor    # diagnostica instalação
ditado double-ctrl  # listener de hotkey (duplo Ctrl)
```

## Serviço systemd (duplo Ctrl em background)

O instalador já configura o serviço automaticamente. Para verificar:

```bash
systemctl --user status ditado-double-ctrl
```

Para reiniciar:
```bash
systemctl --user restart ditado-double-ctrl
```

## Ícone na barra superior (tray)

O ícone aparece automaticamente após instalação (autostart no login).

- **Microfone baixo** (🎤): ditado parado
- **Microfone alto** (🎙): ditando
- Menu: Iniciar/Parar | Abrir configuração | Sair

Se o ícone não aparecer, rode manualmente:
```bash
python3 ~/.local/share/ditado/src/tray.py
```

## Dependências

- `faster-whisper`
- `wl-clipboard` (para colar no Wayland)
- `pw-record` ou `parecord` (PipeWire)
- `notify-send` (notificações)
- `gir1.2-ayatanaappindicator3-0.1` (ícone na barra)
- `gnome-text-editor` (ou outro editor de texto)
- NVIDIA drivers + CUDA (opcional, para GPU)

## Arquitetura

- `bin/ditado` — CLI principal (Python 3)
- `src/tapkeys.c` → `bin/tapkeys` — binário C que injeta teclas via `/dev/uinput`
- `src/tray.py` — ícone na barra superior (AyatanaAppIndicator3)
- `config/config.toml.example` — configurações do usuário
- `install.sh` — instalador automatizado
- `packaging/deb/` — pacote Debian

## Troubleshooting

**Erro `GLib-GIO-ERROR ... antialiasing`**
→ O pacote `gir1.2-ayatanaappindicator3-0.1` não está instalado. Rode:
```bash
sudo apt-get install -y gir1.2-ayatanaappindicator3-0.1
```

**Ícone some ou pisca**
→ Pode ser cache `.pyc` antigo. Limpe:
```bash
rm -rf ~/.local/share/ditado/src/__pycache__
```

**CUDA out of memory**
→ O modelo `medium` com CUDA float16 usa ~3,5 GB de VRAM. Se travar, mude para `device = "cpu"` e `compute_type = "int8"` no config.

## Licença

MIT
