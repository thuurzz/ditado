# Ditado por voz no Ubuntu (estilo macOS)

Fala → texto no campo onde o cursor estiver, em qualquer aplicativo.

## Como usar

1. Clique no campo de texto onde você quer escrever.
2. **Ctrl Ctrl** (aperta e solta Ctrl duas vezes) → começa a gravar (notificação "🎙 gravando").
3. Fale normalmente.
4. **Ctrl Ctrl** de novo → para, transcreve (~2-4 s) e cola o texto no cursor.

O gatilho exige dois toques **sozinhos** em Ctrl, dentro de 400 ms; um Ctrl que fez
parte de um atalho (Ctrl+C, Ctrl+V...) não conta.

O texto entra via clipboard + Ctrl+V, então **acentos funcionam**. O clipboard anterior é restaurado depois.

## Gatilhos

O padrão é o **duplo Ctrl**, feito por um serviço do usuário (`ditado-double-ctrl`)
que lê os teclados em `/dev/input` — o GNOME não sabe expressar "Ctrl apertado duas
vezes" como atalho.

```
ditado hotkey double-ctrl     # (re)instala o serviço do duplo Ctrl
ditado hotkey '<Super>space'  # ou um atalho do GNOME (pare o serviço antes, para não duplicar)
ditado hotkey                 # atalho do GNOME no padrão <Control><Alt>d
```

Precisa de permissão de leitura nos teclados e de escrita no `/dev/uinput`. No GNOME
Wayland o logind já entrega isso (ACL `uaccess`) ao usuário da sessão. Se o serviço
logar `Permission denied` em `/dev/input`, instale a regra udev:

```
sudo tee /etc/udev/rules.d/99-ditado-double-ctrl.rules >/dev/null <<'EOF'
KERNEL=="event[0-9]*", SUBSYSTEM=="input", ENV{ID_INPUT_KEYBOARD}=="1", TAG+="uaccess"
KERNEL=="uinput", SUBSYSTEM=="misc", GROUP="input", MODE="0660", TAG+="uaccess"
EOF
sudo udevadm control --reload
for d in /dev/input/event* /dev/uinput; do sudo udevadm trigger --action=change "$d"; done
```

## Diagnóstico

```
ditado doctor
```

Checa microfone, pipewire, ydotoold, modelo, atalho/serviço. Precisa de tudo `OK`.

## Configuração — `~/.config/ditado/config.toml`

- `model` — `small` (padrão, rápido) | `medium` (mais preciso, ~4x mais lento) | `large-v3-turbo`
- `mode` — `paste` (clipboard + Ctrl+V, padrão) | `type` (digita tecla a tecla, sem acentos)
- `source` — nome do microfone (`pw-record --target NOME`); vazio = padrão do sistema
- `append_space` — espaço no fim do texto
- `beep` — bipe curto ao iniciar/parar
- `replacements` — trocas fixas, ex. `{ "ponto" = "." }`

## Comandos

| comando | o que faz |
|---|---|
| `ditado` / `ditado toggle` | inicia ou para+cola |
| `ditado start` / `ditado stop` | separados |
| `ditado cancel` | descarta a gravação |
| `ditado status` | `gravando` / `parado` |
| `ditado text arquivo.wav` | transcreve arquivo e imprime (sem colar) |
| `ditado doctor` | diagnóstico |
| `ditado hotkey [comb\|double-ctrl]` | atalho do GNOME ou serviço do duplo Ctrl |
| `ditado double-ctrl [janela_ms]` | roda o listener (é o que o serviço executa) |

## Medido nesta máquina (ROG, RTX 4070 + i9-13980HX, 32 threads)

Áudio de 21,7 s, mesmo áudio e mesma referência para todos (só o modelo varia):

| modelo | dispositivo | inferência | RTF | WER | acertos |
|---|---|---|---|---|---|
| small | CPU int8 | 2,2 s | 0,10 | 20,0% | erra palavras ("põe" no lugar de "pão e") |
| medium | CPU int8 | 6,4 s | 0,29 | 4,0% | texto correto |
| medium | CUDA float16 | 1,27 s | 0,06 | 4,0% | texto correto |

O `medium` na GPU entrega o mesmo texto do `medium` na CPU em ~1/5 do tempo — é o
padrão (o WER de 4% é a palavra "ditado" virando "digitado", ruído do áudio sintético).

## Pontuação

`auto_punctuation = true` põe maiúscula inicial e ponto final (o falante não dita
pontuação). Perguntas só são detectadas quando começam com verbo/pronome de pergunta
("me manda…", "como…", "onde…") — não adivinha o resto.

## Por baixo do capô

- Captura: `pw-record` (PipeWire), 16 kHz mono s16, processo destacado.
- Transcrição: `faster-whisper` em `~/.local/share/ditado/venv` — 100% local, nada sai da máquina.
- Colagem: `wl-copy` + `tapkeys` (binário em `~/.local/share/ditado/`, escreve Ctrl+V no
  `/dev/uinput`). Não precisa de `ydotool`/`ydotoold`. Se a injeção falhar, o texto fica
  no clipboard e aparece um aviso vermelho.
- Estado e logs: `~/.cache/ditado/` (`record.log` mostra erro do microfone, se houver).
