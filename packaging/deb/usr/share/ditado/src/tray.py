#!/usr/bin/env python3
"""ditado-tray — ícone na barra superior usando pystray (compatível Wayland/GNOME).

Mostra microfone cinza (parado) ou vermelho (gravando).
Menu: Ativar, Parar, Config, Sair.
"""
import os
import subprocess
import sys
import time
import threading

import pystray
from PIL import Image, ImageDraw

HOME = os.path.expanduser("~")
DITADO_BIN = os.path.join(HOME, ".local", "bin", "ditado")
if not os.path.isfile(DITADO_BIN):
    DITADO_BIN = "/usr/bin/ditado"


def _icon(color: str) -> Image.Image:
    """Desenha um ícone de microfone 64×64."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # corpo do mic
    draw.ellipse([20, 8, 44, 32], fill=color, outline="black", width=2)
    # base
    draw.arc([12, 16, 52, 48], start=0, end=180, fill=color, width=4)
    # haste
    draw.line([(32, 32), (32, 52)], fill=color, width=4)
    # pé
    draw.line([(20, 52), (44, 52)], fill=color, width=4)
    return img


ICON_IDLE = _icon("#808080")   # cinza
ICON_REC  = _icon("#ff4444")   # vermelho


def is_recording() -> bool:
    rec = os.path.join(HOME, ".cache", "ditado", "rec.raw")
    pid = os.path.join(HOME, ".cache", "ditado", "rec.pid")
    if not os.path.isfile(pid):
        return False
    try:
        with open(pid) as fh:
            p = int(fh.read().strip())
        os.kill(p, 0)
        return True
    except (OSError, ValueError):
        return False


def ditado_toggle(icon, item):
    subprocess.Popen([DITADO_BIN, "toggle"], start_new_session=True)


def ditado_stop(icon, item):
    subprocess.Popen([DITADO_BIN, "stop"], start_new_session=True)


def open_config(icon, item):
    cfg = os.path.join(HOME, ".config", "ditado", "config.toml")
    subprocess.Popen(["xdg-open", cfg], start_new_session=True)


def quit_app(icon, item):
    icon.stop()


def build_menu(icon):
    recording = is_recording()
    return pystray.Menu(
        pystray.MenuItem(
            "🎙  Gravando..." if recording else "⏹  Parado",
            None,
            enabled=False
        ),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Parar ditado", ditado_stop) if recording else pystray.MenuItem("Iniciar ditado", ditado_toggle),
        pystray.MenuItem("Abrir configuração", open_config),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Sair", quit_app),
    )


def refresh(icon):
    recording = is_recording()
    icon.icon = ICON_REC if recording else ICON_IDLE
    icon.menu = build_menu(icon)


def main():
    icon = pystray.Icon(
        "ditado-tray",
        ICON_IDLE,
        "Ditado — parado",
        menu=build_menu(None)
    )

    def loop():
        while icon.running:
            refresh(icon)
            time.sleep(0.5)

    t = threading.Thread(target=loop, daemon=True)
    icon.run(setup=lambda icon: t.start())


if __name__ == "__main__":
    main()
