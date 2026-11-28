#!/usr/bin/env python3
"""ditado-tray — ícone na barra superior do GNOME (AyatanaAppIndicator3).

Usa /usr/bin/python3 (sistema) para acessar gi.repository.
"""
import os
import subprocess
import signal

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("AyatanaAppIndicator3", "0.1")
from gi.repository import Gtk, AyatanaAppIndicator3, GLib

HOME = os.path.expanduser("~")
DITADO_BIN = os.path.join(HOME, ".local", "bin", "ditado")
if not os.path.isfile(DITADO_BIN):
    DITADO_BIN = "/usr/bin/ditado"

ICON_IDLE = "microphone-sensitivity-low-symbolic"
ICON_REC  = "microphone-sensitivity-high-symbolic"


def is_recording():
    pidfile = os.path.join(HOME, ".cache", "ditado", "rec.pid")
    if not os.path.isfile(pidfile):
        return False
    try:
        with open(pidfile) as fh:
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
    subprocess.Popen(["gnome-text-editor", cfg], start_new_session=True)


def quit_app(_):
    Gtk.main_quit()


class DitadoTray:
    def __init__(self):
        self.indicator = AyatanaAppIndicator3.Indicator.new(
            "ditado-tray",
            ICON_IDLE,
            AyatanaAppIndicator3.IndicatorCategory.APPLICATION_STATUS
        )
        self.indicator.set_status(AyatanaAppIndicator3.IndicatorStatus.ACTIVE)
        self.indicator.set_title("ditado")

        # Cria widgets do menu UMA VEZ
        self.state_item = Gtk.MenuItem()
        self.state_item.set_sensitive(False)

        self.sep1 = Gtk.SeparatorMenuItem()

        self.action_item = Gtk.MenuItem()
        self.action_item.connect("activate", self._on_action)

        self.config_item = Gtk.MenuItem(label="Abrir configuração")
        self.config_item.connect("activate", open_config)

        self.sep2 = Gtk.SeparatorMenuItem()

        self.quit_item = Gtk.MenuItem(label="Sair")
        self.quit_item.connect("activate", quit_app)

        self.menu = Gtk.Menu()
        self.menu.append(self.state_item)
        self.menu.append(self.sep1)
        self.menu.append(self.action_item)
        self.menu.append(self.config_item)
        self.menu.append(self.sep2)
        self.menu.append(self.quit_item)
        self.menu.show_all()

        self.indicator.set_menu(self.menu)

        # Atualiza estado inicial
        self._refresh()

    def _on_action(self, _):
        if is_recording():
            ditado_stop(_)
        else:
            ditado_toggle(_)

    def _refresh(self):
        recording = is_recording()

        if recording != getattr(self, '_last_state', None):
            self._last_state = recording
            self.indicator.set_icon_full(
                ICON_REC if recording else ICON_IDLE,
                "ditado gravando" if recording else "ditado parado"
            )
            self.state_item.set_label("🎙  Gravando..." if recording else "⏹  Parado")
            self.action_item.set_label("Parar ditado" if recording else "Iniciar ditado")

        return True

    def run(self):
        GLib.timeout_add(500, self._refresh)
        Gtk.main()


def main():
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    tray = DitadoTray()
    tray.run()


if __name__ == "__main__":
    main()
