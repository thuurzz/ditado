# Ditado

Ditado por voz estilo macOS no Ubuntu/GNOME Wayland.

Transcreve sua fala em texto e cola no campo de texto ativo, 100% local (nenhum áudio sai da máquina).

## Características

- **Ativação por duplo Ctrl**: aperte Ctrl duas vezes rapidamente para começar a ditado
- **Desativação por Ctrl simples**: enquanto estiver ditando, aperte Ctrl uma vez para parar e colar o texto
- **100% local**: usa `faster-whisper` com modelo `medium` na GPU (RTX 4070) ou CPU
- **GNOME/Wayland**: cola via `wl-copy` + `Ctrl+V` injetado por `/dev/uinput`
- **Português do Brasil**: configurado para pt-BR com pontuação automática

## Instalação

```bash
# 1. Clone
git clone https://github.com/thuurzz/ditado.git
cd ditado

# 2. Copie o script
mkdir -p ~/.local/bin
chmod +x bin/ditado bin/tapkeys
cp bin/ditado ~/.local/bin/
mkdir -p ~/.local/share/ditado
cp bin/tapkeys ~/.local/share/ditado/

# 3. Configuração
mkdir -p ~/.config/ditado
cp config/config.toml.example ~/.config/ditado/config.toml

# 4. Instale as dependências Python no venv
~/.local/bin/ditado doctor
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

Ou via terminal:

```bash
ditado toggle    # inicia/para
ditado start     # inicia
ditado stop      # para e cola
ditado status    # verifica estado
ditado doctor    # diagnostica instalação
```

## Serviço systemd (opcional)

Para rodar o listener de duplo Ctrl em background:

```bash
ditado hotkey double-ctrl
systemctl --user enable --now ditado-double-ctrl
```

## Dependências

- `faster-whisper`
- `wl-clipboard` (para colar no Wayland)
- `pw-record` ou `parecord` (PipeWire)
- `notify-send` (notificações)
- NVIDIA drivers + CUDA (opcional, para GPU)

## Arquitetura

- `bin/ditado` — CLI principal (Python 3)
- `bin/tapkeys` — binário C que injeta teclas via `/dev/uinput` (não precisa de `ydotool`)
- `config/config.toml` — configurações do usuário

## Licença

MIT
