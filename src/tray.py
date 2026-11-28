#!/usr/bin/env python3
"""ditado-tray — ícone na barra superior do GNOME (AppIndicator).

Mostra microfone cinza (parado) ou vermelho (gravando).
Menu direito: Ativar, Parar, Abrir config, Sair.
"""
import os
import subprocess
import sys
import time

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("AppIndicator3", "0.1")
from gi.repository import Gtk, AppIndicator3, GLib

HOME = os.path.expanduser("~")
DITADO_BIN = os.path.join(HOME, ".local", "bin", "ditado")
if not os.path.isfile(DITADO_BIN):
    DITADO_BIN = "/usr/bin/ditado"

# Ícones do tema GNOME (usamos nomes padrão)
ICON_IDLE = "microphone-sensitivity-low-symbolic"   # cinza
ICON_REC  = "microphone-sensitivity-high-symbolic"  # vermelho (tema pinta)


def is_recording():
    """Verifica se o ditado está gravando pelo arquivo rec.raw."""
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


def ditado_toggle(_):
    subprocess.Popen([DITADO_BIN, "toggle"], start_new_session=True)


def ditado_stop(_):
    subprocess.Popen([DITADO_BIN, "stop"], start_new_session=True)


def open_config(_):
    cfg = os.path.join(HOME, ".config", "ditado", "config.toml")
    subprocess.Popen(["xdg-open", cfg], start_new_session=True)


def quit_app(_):
    Gtk.main_quit()


def build_menu(indicator):
    menu = Gtk.Menu()

    # Estado
    state_item = Gtk.MenuItem()
    if is_recording():
        state_item.set_label("🎙  Gravando...")
    else:
        state_item.set_label("⏹  Parado")
    state_item.set_sensitive(False)
    menu.append(state_item)
    menu.append(Gtk.SeparatorMenuItem())

    # Ações
    if is_recording():
        item_stop = Gtk.MenuItem(label="Parar ditado")
        item_stop.connect("activate", ditado_stop)
        menu.append(item_stop)
    else:
        item_start = Gtk.MenuItem(label="Iniciar ditado")
        item_start.connect("activate", ditado_toggle)
        menu.append(item_start)

    item_config = Gtk.MenuItem(label="Abrir configuração")
    item_config.connect("activate", open_config)
    menu.append(item_config)

    menu.append(Gtk.SeparatorMenuItem())

    item_quit = Gtk.MenuItem(label="Sair")
    item_quit.connect("activate", quit_app)
    menu.append(item_quit)

    menu.show_all()
    return menu


def refresh(indicator):
    recording = is_recording()
    indicator.set_icon_full(
        ICON_REC if recording else ICON_IDLE,
        "ditado gravando" if recording else "ditado parado"
    )
    indicator.set_menu(build_menu(indicator))
    return True  # continua chamando


def main():
    indicator = AppIndicator3.Indicator.new(
        "ditado-tray",
        ICON_IDLE,
        AppIndicator3.IndicatorCategory.APPLICATION_STATUS
    )
    indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)
    indicator.set_menu(build_menu(indicator))

    # Atualiza a cada 500 ms
    GLib.timeout_add(500, refresh, indicator)

    Gtk.main()


if __name__ == "__main__":
    main()
