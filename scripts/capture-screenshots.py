#!/usr/bin/env python3
"""Genera capturas reales de LWoW Launcher renderizando la app en modo offscreen."""
from __future__ import annotations

import importlib.util
import os
import shutil
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

REPO = Path(__file__).resolve().parents[1]
SOURCE = REPO / "lwow-launcher.py"
OUT = REPO / "docs" / "screenshots"

LEGACY_ASSETS = Path.home() / ".local/share/wow-private-launcher/assets"
TARGET_ASSETS = Path.home() / ".local/share/lwow-launcher/assets"
LEGACY_CONFIG = Path.home() / ".local/share/wow-private-launcher/config.json"


def prepare_runtime_data() -> None:
    """Copia los assets y la config locales solo para la sesion de capturas."""
    TARGET_ASSETS.mkdir(parents=True, exist_ok=True)
    for name in ("BackGround_1.jpg", "BackGround_2.jpg", "Pergamino.jpg"):
        source = LEGACY_ASSETS / name
        destination = TARGET_ASSETS / name
        if source.is_file() and not destination.exists():
            shutil.copy2(source, destination)
    # La captura usa el cliente real del usuario para mostrar la lista de addons.
    client_dir = Path.home() / "Games/UltimoWoW"
    if client_dir.is_dir():
        config_path = TARGET_ASSETS.parent / "config.json"
        if not config_path.exists():
            import json

            config_path.write_text(
                json.dumps({"client_dir": str(client_dir)}, indent=2),
                encoding="utf-8",
            )


def main() -> int:
    prepare_runtime_data()
    spec = importlib.util.spec_from_file_location("lwow_launcher", SOURCE)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules["lwow_launcher"] = module
    spec.loader.exec_module(module)

    from PyQt6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    window = module.LauncherWindow()
    window.resize(500, 430)
    window.show()
    app.processEvents()
    OUT.mkdir(parents=True, exist_ok=True)

    window.config["servers"].append(
        {
            "id": "demo",
            "name": "Mi servidor",
            "realmlist": "logon.demo.example",
            "locale": "esES",
            "enabled_addons": [],
        }
    )
    index = len(window.config["servers"]) - 1
    window.config["selected_server_id"] = window.config["servers"][index]["id"]
    module.save_config(window.config)
    window.refresh_servers()

    pixmap = window.grab()
    pixmap.save(str(OUT / "servidores.png"))
    print("captura:", OUT / "servidores.png")

    window.selected_server = module.ServerRef(index=index, data=window.config["servers"][index])
    window.setWindowTitle("LWoW Launcher")
    window.server_title.setText("Mi servidor")
    window.stack.setCurrentWidget(window.addons_page)
    window.resize(980, 620)
    app.processEvents()
    window.refresh_addons()
    app.processEvents()

    pixmap = window.grab()
    pixmap.save(str(OUT / "addons.png"))
    print("captura:", OUT / "addons.png")

    window.close()
    app.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
