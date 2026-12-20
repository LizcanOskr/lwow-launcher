#!/usr/bin/env python3
# LWoW Launcher - lanzador PyQt6 para gestionar servidores y addons de WoW 3.3.5a.
# Copyright (c) 2026 LizcanOskr - licencia MIT (ver LICENSE).
# El proyecto no incluye ni distribuye el juego, ni cliente, ni configuraciones personales.
from __future__ import annotations

import json
import html
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.error
import urllib.request
import zipfile
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import QPoint, QRect, QSize, Qt, QTimer, QUrl
from PyQt6.QtGui import (
    QColor,
    QDesktopServices,
    QFontMetrics,
    QIcon,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QRegion,
)
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QButtonGroup,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QGridLayout,
    QStyle,
    QStyledItemDelegate,
    QStyleOptionButton,
    QStyleOptionViewItem,
    QVBoxLayout,
    QWidget,
)


APP_DIR = Path.home() / ".local/share/lwow-launcher"
LEGACY_APP_DIR = Path.home() / ".local/share/wow-private-launcher"
CONFIG_FILE = APP_DIR / "config.json"
ADDONS_META_FILE = APP_DIR / "addons-meta.json"
ADDONS_DB_FILE = APP_DIR / "addons.json"
ADDONS_LIBRARY = APP_DIR / "addons"
ADDON_BACKUPS_DIR = APP_DIR / "backups" / "addons"
ADDON_LOG_FILE = APP_DIR / "addons.log"
def resolve_assets_dir() -> Path:
    """Carpeta de assets: datos del usuario, carpeta junto al script y ruta del RPM."""
    module_dir = Path(__file__).resolve().parent
    for candidate in (
        APP_DIR / "assets",
        module_dir / "assets",
        module_dir.parent / "assets",
        Path("/usr/share/lwow-launcher/assets"),
    ):
        try:
            if candidate.is_dir():
                return candidate
        except OSError:
            continue
    return APP_DIR / "assets"


ASSETS_DIR = resolve_assets_dir()
BACKGROUND_SERVER = ASSETS_DIR / "BackGround_1.jpg"
BACKGROUND_ADDONS = ASSETS_DIR / "BackGround_2.jpg"
PARCHMENT = ASSETS_DIR / "Pergamino.jpg"
DEFAULT_CLIENT_DIR = Path.home() / "Games/WoW"
DEFAULT_WINEPREFIX = APP_DIR / "wineprefix"
BLIZZARD_PREFIX = "Blizzard_"
TARGET_INTERFACE = 30300
WTF_BACKUPS_DIR = APP_DIR / "wtf-backups"
ULTIMOWOW_NEWS_URL = "https://ultimowow.com/es/api/launcher-news?key=UW_LAUNCHER_e3637b2arqic1MG"
KNOWN_LOCALES = ("esMX", "esES", "enUS", "enGB", "deDE", "frFR", "ruRU")
REQUIRED_WOW_FILES = (
    "Wow.exe",
    "Data/common.MPQ",
    "Data/common-2.MPQ",
    "Data/expansion.MPQ",
    "Data/lichking.MPQ",
    "Data/patch.MPQ",
    "Data/patch-2.MPQ",
    "Data/patch-3.MPQ",
)
WINDOW_RADIUS = 14
ACCENT_READY = "#a6d414"
ACCENT_WARNING = "#c96f16"
ACCENT_ERROR = "#c43a34"
ANTHRACITE = "#17191c"
ANTHRACITE_2 = "#23272c"


TITLE_STYLE = """
    font-size: 26px;
    font-weight: 800;
    padding: 4px 8px;
    background: transparent;
"""

BUTTON_STYLE = """
    QPushButton {
        color: #f2f2f2;
        background: rgba(23, 25, 28, 0.92);
        border: 1px solid rgba(255, 255, 255, 0.28);
        border-radius: 6px;
        padding: 9px 14px;
        font-weight: 700;
    }
    QPushButton:hover {
        background: rgba(35, 39, 44, 0.96);
        border-color: rgba(255, 255, 255, 0.46);
    }
    QPushButton:pressed {
        background: rgba(9, 10, 12, 0.98);
    }
    QPushButton:disabled {
        color: rgba(255, 255, 255, 0.35);
        background: rgba(20, 20, 20, 0.48);
        border-color: rgba(255, 255, 255, 0.12);
    }
"""

STATUS_STYLE = """
    background: rgba(12, 13, 15, 0.82);
    border-radius: 5px;
    padding: 6px 8px;
"""

SCROLL_STYLE = f"""
    QScrollArea {{
        background: transparent;
        border: none;
    }}
    QScrollBar:vertical {{
        background: rgba(10, 10, 10, 0.36);
        width: 10px;
        margin: 0;
        border-radius: 5px;
    }}
    QScrollBar::handle:vertical {{
        background: rgba(255, 255, 255, 0.46);
        min-height: 28px;
        border-radius: 5px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: rgba(255, 255, 255, 0.72);
    }}
    QScrollBar::add-line:vertical,
    QScrollBar::sub-line:vertical {{
        height: 0;
    }}
"""

PROGRESS_STYLE = f"""
    QProgressBar {{
        background: rgba(10, 10, 10, 0.72);
        border: 2px solid rgba(0, 0, 0, 0.92);
        border-radius: 6px;
        min-height: 14px;
        text-align: center;
        color: white;
    }}
    QProgressBar::chunk {{
        background: {ACCENT_WARNING};
        border-radius: 5px;
    }}
"""

START_BUTTON_STYLE = """
    QPushButton {
        color: #f5f5f5;
        background: rgba(62, 122, 47, 0.94);
        border: 1px solid rgba(0, 0, 0, 0.70);
        border-radius: 6px;
        padding: 9px 14px;
        font-weight: 800;
    }
    QPushButton:hover { background: rgba(73, 145, 55, 0.96); }
    QPushButton:pressed { background: rgba(45, 92, 35, 0.98); }
    QPushButton:disabled {
        color: rgba(255,255,255,0.42);
        background: rgba(50, 70, 46, 0.55);
    }
"""

EXIT_BUTTON_STYLE = """
    QPushButton {
        color: #f5f5f5;
        background: rgba(145, 40, 36, 0.94);
        border: 1px solid rgba(0, 0, 0, 0.70);
        border-radius: 6px;
        padding: 9px 14px;
        font-weight: 800;
    }
    QPushButton:hover { background: rgba(170, 50, 45, 0.96); }
    QPushButton:pressed { background: rgba(115, 28, 26, 0.98); }
"""

CANCEL_BUTTON_STYLE = """
    QPushButton {
        color: #f5f5f5;
        background: rgba(185, 58, 26, 0.96);
        border: 1px solid rgba(0, 0, 0, 0.70);
        border-radius: 6px;
        padding: 9px 14px;
        font-weight: 800;
    }
    QPushButton:hover { background: rgba(210, 70, 32, 0.98); }
    QPushButton:pressed { background: rgba(150, 44, 20, 0.98); }
"""

DELETE_ICON_STYLE = """
    QPushButton {
        color: #c85f5b;
        background: transparent;
        border: none;
        padding: 0;
        font-size: 18px;
        font-weight: 800;
    }
    QPushButton:hover {
        color: #dc7772;
        background: rgba(200, 95, 91, 0.12);
        border-radius: 5px;
    }
    QPushButton:pressed {
        color: #a94b47;
        background: rgba(200, 95, 91, 0.18);
        border-radius: 5px;
    }
"""


def update_icon_style(color: str, hover_color: str | None = None) -> str:
    hover = hover_color or color
    return f"""
        QPushButton {{
            color: {color};
            background: transparent;
            border: none;
            padding: 0;
            font-size: 18px;
            font-weight: 900;
        }}
        QPushButton:hover:enabled {{
            color: {hover};
            background: rgba(255, 255, 255, 0.08);
            border-radius: 5px;
        }}
        QPushButton:disabled {{
            color: {color};
            background: transparent;
            border: none;
        }}
    """


DEFAULT_CONFIG = {
    "client_dir": str(DEFAULT_CLIENT_DIR),
    "wineprefix": str(DEFAULT_WINEPREFIX),
    "window_mode": "fullscreen",
    "selected_server_id": "",
    "servers": [],
}


def default_addon_entry(addon_id: str, name: str, description: str, category: str, folders: list[str]) -> dict:
    return {
        "id": addon_id,
        "name": name,
        "description": description,
        "category": category,
        "interface": TARGET_INTERFACE,
        "installFolders": folders,
        "providers": [
            {
                "type": "localzip",
                "version": "",
                "notes": "Pendiente de fuente fiable verificada.",
            }
        ],
        "notes": "Añade proveedores GitHub, WoWInterface o Felbite cuando tengas URLs verificadas.",
    }


DEFAULT_ADDONS_DB = [
    default_addon_entry("questhelper", "QuestHelper", "Ayuda de misiones para WotLK 3.3.5a.", "Quests", ["QuestHelper"]),
    default_addon_entry("carbonite", "Carbonite", "Mapa y ayudas de misión.", "Map", ["Carbonite"]),
    default_addon_entry("atlasloot", "AtlasLoot Enhanced", "Consulta de botines.", "Loot", ["AtlasLoot", "AtlasLootFu"]),
    default_addon_entry("dbm", "Deadly Boss Mods", "Avisos de jefes.", "Raid", ["DBM-Core"]),
    default_addon_entry("recount", "Recount", "Medidor de daño y estadísticas.", "Combat", ["Recount"]),
    default_addon_entry("gearscore-lite", "GearScore Lite", "Puntuación de equipo.", "Character", ["GearScoreLite"]),
    default_addon_entry("bagnon", "Bagnon", "Bolsas unificadas.", "Inventory", ["Bagnon"]),
    default_addon_entry("bartender4", "Bartender4", "Barras de acción.", "Action Bars", ["Bartender4"]),
    default_addon_entry("postal", "Postal", "Mejoras de correo.", "Mail", ["Postal"]),
    default_addon_entry("auctionator", "Auctionator", "Mejoras de subasta.", "Auction", ["Auctionator"]),
]


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9._-]+", "-", value)
    return value.strip("-") or "servidor"


def migrate_legacy_data() -> None:
    """Traslada los datos de la instalacion local previa (wow-private-launcher)."""
    APP_DIR.mkdir(parents=True, exist_ok=True)
    for name in ("config.json", "addons.json", "addons-meta.json"):
        source = LEGACY_APP_DIR / name
        destination = APP_DIR / name
        if source.is_file() and not destination.exists():
            shutil.copy2(source, destination)
    legacy_library = LEGACY_APP_DIR / "addons"
    if legacy_library.is_dir() and not (APP_DIR / "addons").exists():
        shutil.copytree(legacy_library, APP_DIR / "addons", symlinks=True)
    legacy_assets = LEGACY_APP_DIR / "assets"
    target_assets = APP_DIR / "assets"
    if legacy_assets.is_dir():
        target_assets.mkdir(parents=True, exist_ok=True)
        for image in ("BackGround_1.jpg", "BackGround_2.jpg", "Pergamino.jpg"):
            source = legacy_assets / image
            destination = target_assets / image
            if source.is_file() and not destination.exists():
                shutil.copy2(source, destination)


def load_config() -> dict:
    APP_DIR.mkdir(parents=True, exist_ok=True)
    migrate_legacy_data()
    ADDONS_LIBRARY.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_FILE.exists():
        save_config(DEFAULT_CONFIG)
        return json.loads(json.dumps(DEFAULT_CONFIG))
    with CONFIG_FILE.open("r", encoding="utf-8") as f:
        config = json.load(f)
    changed = False
    for key, value in DEFAULT_CONFIG.items():
        if key not in config:
            config[key] = value
            changed = True
    if not isinstance(config.get("servers"), list):
        config["servers"] = []
        changed = True
    config["servers"] = [server for server in config["servers"] if isinstance(server, dict)]
    server_ids = {server.get("id") for server in config["servers"]}
    if config.get("selected_server_id") and config["selected_server_id"] not in server_ids:
        config["selected_server_id"] = config["servers"][0]["id"] if config["servers"] else ""
        changed = True
    if changed:
        save_config(config)
    return config


def save_config(config: dict) -> None:
    APP_DIR.mkdir(parents=True, exist_ok=True)
    tmp = CONFIG_FILE.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
        f.write("\n")
    tmp.replace(CONFIG_FILE)


def load_addons_meta() -> dict:
    if not ADDONS_META_FILE.exists():
        return {}
    try:
        with ADDONS_META_FILE.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_addons_meta(meta: dict) -> None:
    APP_DIR.mkdir(parents=True, exist_ok=True)
    tmp = ADDONS_META_FILE.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
        f.write("\n")
    tmp.replace(ADDONS_META_FILE)


def load_addons_db() -> list[dict]:
    APP_DIR.mkdir(parents=True, exist_ok=True)
    if not ADDONS_DB_FILE.exists():
        save_addons_db(DEFAULT_ADDONS_DB)
        return json.loads(json.dumps(DEFAULT_ADDONS_DB))
    try:
        with ADDONS_DB_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def save_addons_db(data: list[dict]) -> None:
    APP_DIR.mkdir(parents=True, exist_ok=True)
    tmp = ADDONS_DB_FILE.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    tmp.replace(ADDONS_DB_FILE)


def addon_log(message: str) -> None:
    APP_DIR.mkdir(parents=True, exist_ok=True)
    with ADDON_LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now().isoformat(timespec='seconds')} {message}\n")


def strip_disabled_name(name: str) -> str:
    return name[:-9] if name.endswith(".disabled") else name


def clean_addon_title(title: str, fallback: str = "Addon", version: str = "") -> str:
    value = re.sub(r"\|c[0-9a-fA-F]{8}|\|r", "", title or "")
    value = re.sub(r"\[[^\]]+\]", "", value)
    if version:
        escaped = re.escape(version.strip())
        value = re.sub(rf"\s+v?{escaped}\s*$", "", value, flags=re.IGNORECASE)
    value = re.sub(r"\s*[-–—:|]+\s*$", "", value)
    value = re.sub(r"\s+", " ", value).strip()
    return value or fallback


def parse_toc(toc_file: Path) -> dict:
    fields = {
        "Interface": "",
        "Title": "",
        "Version": "",
        "Author": "",
        "Notes": "",
        "X-Website": "",
        "X-GitHub": "",
        "X-Curse-Project-ID": "",
        "X-WoWI-ID": "",
        "RequiredDeps": "",
        "Dependencies": "",
        "OptionalDeps": "",
        "LoadOnDemand": "",
    }
    try:
        for line in toc_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not line.startswith("##"):
                continue
            key_value = line[2:].split(":", 1)
            if len(key_value) != 2:
                continue
            key = key_value[0].strip()
            if key in fields:
                fields[key] = key_value[1].strip()
    except Exception:
        pass
    return fields


def primary_toc(addon_dir: Path) -> Path | None:
    base = strip_disabled_name(addon_dir.name)
    direct = addon_dir / f"{base}.toc"
    if direct.exists():
        return direct
    toc_files = sorted(addon_dir.glob("*.toc"))
    if not toc_files:
        return None
    preferred = [toc for toc in toc_files if "wrath" in toc.name.lower() or "wotlk" in toc.name.lower()]
    return preferred[0] if preferred else toc_files[0]


def addon_id_from_name(name: str) -> str:
    return slugify(strip_disabled_name(name))


def parse_toc_list(value: str) -> list[str]:
    parts = re.split(r"[, ]+", value or "")
    return [part.strip() for part in parts if part.strip()]


def analyze_addon_dependencies(addons: list[dict]) -> None:
    by_folder = {addon["folder"].lower(): addon for addon in addons}
    for addon in addons:
        required = addon.get("requiredDeps", [])
        optional = addon.get("optionalDeps", [])
        missing_required = []
        disabled_required = []
        installed_optional = []
        missing_optional = []
        for dep in required:
            if dep.startswith(BLIZZARD_PREFIX):
                continue
            dep_addon = by_folder.get(dep.lower())
            if dep_addon is None:
                missing_required.append(dep)
            elif not dep_addon.get("enabled"):
                disabled_required.append(dep)
        for dep in optional:
            if dep.startswith(BLIZZARD_PREFIX):
                installed_optional.append(dep)
                continue
            dep_addon = by_folder.get(dep.lower())
            if dep_addon is None:
                missing_optional.append(dep)
            else:
                installed_optional.append(dep)
        addon["missingRequiredDeps"] = missing_required
        addon["disabledRequiredDeps"] = disabled_required
        addon["installedOptionalDeps"] = installed_optional
        addon["missingOptionalDeps"] = missing_optional
        if missing_required or disabled_required:
            addon["dependencyState"] = "error"
        elif required or optional:
            addon["dependencyState"] = "ok"
        else:
            addon["dependencyState"] = "none"


def addon_record_from_dir(addon_dir: Path, known: dict, enabled: bool, library_only: bool = False) -> dict | None:
    toc = primary_toc(addon_dir)
    if toc is None:
        return None
    fields = parse_toc(toc)
    folder_name = strip_disabled_name(addon_dir.name)
    interface = fields.get("Interface", "")
    try:
        interface_int = int(re.sub(r"\D", "", interface) or "0")
    except ValueError:
        interface_int = 0
    source_url = fields.get("X-GitHub") or fields.get("X-Website") or known.get("downloadUrl", "")
    required_deps = parse_toc_list(fields.get("RequiredDeps", "") or fields.get("Dependencies", ""))
    optional_deps = parse_toc_list(fields.get("OptionalDeps", ""))
    load_on_demand = (fields.get("LoadOnDemand", "") or "").strip().lower() in {"1", "true", "yes"}
    return {
        "id": known.get("id") or addon_id_from_name(folder_name),
        "folder": folder_name,
        "path": str(addon_dir),
        "toc": str(toc),
        "title": clean_addon_title(fields.get("Title") or known.get("name") or "", folder_name, fields.get("Version") or ""),
        "version": fields.get("Version") or "",
        "author": fields.get("Author") or "",
        "notes": fields.get("Notes") or known.get("description", ""),
        "interface": interface,
        "compatible": interface_int == TARGET_INTERFACE,
        "compatibilityState": "compatible" if interface_int == TARGET_INTERFACE else "unknown" if not interface_int else "incompatible",
        "enabled": enabled,
        "libraryOnly": library_only,
        "sourceUrl": source_url,
        "source": known.get("source") or ("GitHub" if "github.com" in source_url.lower() else "manual"),
        "provider": "",
        "curseProjectId": fields.get("X-Curse-Project-ID") or known.get("curseProjectId", ""),
        "wowInterfaceId": fields.get("X-WoWI-ID") or known.get("wowInterfaceId", ""),
        "installFolders": known.get("installFolders") or [folder_name],
        "requiredDeps": required_deps,
        "optionalDeps": optional_deps,
        "loadOnDemand": load_on_demand,
        "updateState": "unknown",
        "remoteVersion": "",
        "downloadUrl": known.get("downloadUrl", ""),
        "pageUrl": fields.get("X-Website") or known.get("pageUrl", ""),
    }


def scan_installed_addons(client_dir: Path) -> list[dict]:
    root = game_addons_dir(client_dir)
    addons = []
    db_by_folder = {}
    for entry in load_addons_db():
        for folder in entry.get("installFolders", []):
            db_by_folder[folder.lower()] = entry

    seen_folders = set()
    if root.exists():
        for child in sorted(root.iterdir(), key=lambda path: strip_disabled_name(path.name).casefold()):
            if not child.is_dir() or child.name.startswith("."):
                continue
            folder_name = strip_disabled_name(child.name)
            known = db_by_folder.get(folder_name.lower(), {})
            record = addon_record_from_dir(child, known, not child.name.endswith(".disabled"), False)
            if record is not None:
                addons.append(record)
                seen_folders.add(folder_name.lower())

    if ADDONS_LIBRARY.exists():
        for child in sorted(ADDONS_LIBRARY.iterdir(), key=lambda path: strip_disabled_name(path.name).casefold()):
            if not child.is_dir() or child.name.startswith("."):
                continue
            folder_name = strip_disabled_name(child.name)
            if folder_name.lower() in seen_folders:
                continue
            known = db_by_folder.get(folder_name.lower(), {})
            record = addon_record_from_dir(child, known, False, True)
            if record is not None:
                addons.append(record)
    analyze_addon_dependencies(addons)
    return addons


def normalize_version(version: str) -> list:
    parts = re.findall(r"\d+|[a-zA-Z]+", version.lower().lstrip("v"))
    normalized = []
    for part in parts:
        normalized.append(int(part) if part.isdigit() else part)
    return normalized


def version_newer(remote: str, local: str) -> bool:
    if not remote:
        return False
    if not local:
        return True
    return normalize_version(remote) > normalize_version(local)


@dataclass
class AddonProviderResult:
    provider: str
    version: str = ""
    download_url: str = ""
    page_url: str = ""
    changelog: str = ""
    author: str = ""
    name: str = ""
    status: str = "unknown"
    message: str = ""


class IAddonProvider(ABC):
    provider_type = "base"
    priority = 100

    @abstractmethod
    def search(self, query: str) -> list[dict]:
        raise NotImplementedError

    @abstractmethod
    def download(self, provider_config: dict) -> str:
        raise NotImplementedError

    @abstractmethod
    def check_latest_version(self, provider_config: dict) -> AddonProviderResult:
        raise NotImplementedError

    @abstractmethod
    def get_addon_information(self, provider_config: dict) -> AddonProviderResult:
        raise NotImplementedError

    # Compatibilidad con la nomenclatura pedida en la arquitectura.
    def Search(self, query: str) -> list[dict]:  # noqa: N802
        return self.search(query)

    def Download(self, provider_config: dict) -> str:  # noqa: N802
        return self.download(provider_config)

    def CheckLatestVersion(self, provider_config: dict) -> AddonProviderResult:  # noqa: N802
        return self.check_latest_version(provider_config)

    def GetAddonInformation(self, provider_config: dict) -> AddonProviderResult:  # noqa: N802
        return self.get_addon_information(provider_config)


class GitHubProvider(IAddonProvider):
    provider_type = "github"
    priority = 10
    api_base = "https://api.github.com"

    def github_request(self, path: str) -> dict | list | None:
        req = urllib.request.Request(
            f"{self.api_base}{path}",
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "LWoW Launcher",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )
        with urllib.request.urlopen(req, timeout=15) as response:
            return json.loads(response.read().decode("utf-8", errors="replace"))

    def repo_from_config(self, provider_config: dict) -> str:
        repo = str(provider_config.get("repo") or "").strip().strip("/")
        if repo:
            return repo
        page_url = str(provider_config.get("pageUrl") or provider_config.get("url") or "")
        parsed = urllib.parse.urlparse(page_url)
        if parsed.netloc.lower() == "github.com":
            parts = [part for part in parsed.path.split("/") if part]
            if len(parts) >= 2:
                return f"{parts[0]}/{parts[1]}"
        return ""

    def search(self, query: str) -> list[dict]:
        search_text = query.strip() or "wow addon wotlk"
        encoded = urllib.parse.quote(f"{search_text} wow addon", safe="")
        payload = self.github_request(f"/search/repositories?q={encoded}&sort=stars&order=desc&per_page=10")
        if not isinstance(payload, dict):
            return []
        return payload.get("items", [])

    def download(self, provider_config: dict) -> str:
        latest = self.check_latest_version(provider_config)
        return latest.download_url

    def check_latest_version(self, provider_config: dict) -> AddonProviderResult:
        repo = self.repo_from_config(provider_config)
        if not repo or "/" not in repo:
            return AddonProviderResult("GitHub", status="manual", message="Repositorio GitHub no configurado.")
        try:
            release = self.github_request(f"/repos/{repo}/releases/latest")
            if isinstance(release, dict) and release.get("tag_name"):
                return AddonProviderResult(
                    provider="GitHub",
                    version=str(release.get("tag_name") or ""),
                    download_url=str(release.get("zipball_url") or ""),
                    page_url=str(release.get("html_url") or f"https://github.com/{repo}/releases"),
                    changelog=str(release.get("body") or ""),
                    author=str((release.get("author") or {}).get("login") or repo.split("/", 1)[0]),
                    name=str(release.get("name") or repo.rsplit("/", 1)[-1]),
                    status="ok",
                )
        except urllib.error.HTTPError as exc:
            if exc.code != 404:
                return AddonProviderResult("GitHub", status="unknown", message=f"GitHub HTTP {exc.code}")
        except Exception as exc:
            return AddonProviderResult("GitHub", status="unknown", message=str(exc))
        try:
            tags = self.github_request(f"/repos/{repo}/tags?per_page=1")
            if isinstance(tags, list) and tags:
                tag = tags[0]
                return AddonProviderResult(
                    provider="GitHub",
                    version=str(tag.get("name") or ""),
                    download_url=str(tag.get("zipball_url") or ""),
                    page_url=f"https://github.com/{repo}/tags",
                    author=repo.split("/", 1)[0],
                    name=repo.rsplit("/", 1)[-1],
                    status="ok",
                )
        except Exception as exc:
            return AddonProviderResult("GitHub", status="unknown", message=str(exc))
        return AddonProviderResult("GitHub", status="manual", message="Sin releases ni tags verificables.")

    def get_addon_information(self, provider_config: dict) -> AddonProviderResult:
        repo = self.repo_from_config(provider_config)
        if not repo:
            return AddonProviderResult("GitHub", status="manual")
        try:
            info = self.github_request(f"/repos/{repo}")
        except Exception as exc:
            return AddonProviderResult("GitHub", status="unknown", message=str(exc))
        if not isinstance(info, dict):
            return AddonProviderResult("GitHub", status="unknown")
        return AddonProviderResult(
            provider="GitHub",
            page_url=str(info.get("html_url") or f"https://github.com/{repo}"),
            author=str((info.get("owner") or {}).get("login") or repo.split("/", 1)[0]),
            name=str(info.get("name") or repo.rsplit("/", 1)[-1]),
            changelog=str(info.get("description") or ""),
            status="ok",
        )


class StaticDownloadProvider(IAddonProvider):
    provider_type = "static"
    provider_label = "Manual"
    priority = 50

    def search(self, query: str) -> list[dict]:
        return []

    def download(self, provider_config: dict) -> str:
        return str(provider_config.get("downloadUrl") or "")

    def check_latest_version(self, provider_config: dict) -> AddonProviderResult:
        download_url = self.download(provider_config)
        version = str(provider_config.get("version") or provider_config.get("knownVersion") or "")
        status = "ok" if version and download_url else "manual"
        message = "" if status == "ok" else "Actualización manual: falta versión o URL directa fiable."
        return AddonProviderResult(
            provider=self.provider_label,
            version=version,
            download_url=download_url,
            page_url=str(provider_config.get("pageUrl") or ""),
            author=str(provider_config.get("author") or ""),
            name=str(provider_config.get("name") or ""),
            status=status,
            message=message,
        )

    def get_addon_information(self, provider_config: dict) -> AddonProviderResult:
        return self.check_latest_version(provider_config)


class WoWInterfaceProvider(StaticDownloadProvider):
    provider_type = "wowinterface"
    provider_label = "WoWInterface"
    priority = 20


class FelbiteProvider(StaticDownloadProvider):
    provider_type = "felbite"
    provider_label = "Felbite"
    priority = 30


class LocalZipProvider(StaticDownloadProvider):
    provider_type = "localzip"
    provider_label = "ZIP manual"
    priority = 40


ADDON_PROVIDERS: dict[str, IAddonProvider] = {
    provider.provider_type: provider
    for provider in (GitHubProvider(), WoWInterfaceProvider(), FelbiteProvider(), LocalZipProvider())
}
PROVIDER_PRIORITY = {key: provider.priority for key, provider in ADDON_PROVIDERS.items()}


def normalize_provider_config(provider_config: dict) -> dict:
    config = dict(provider_config)
    provider_type = str(config.get("type") or config.get("source") or "").lower()
    if provider_type in {"github", "wowinterface", "felbite", "localzip"}:
        config["type"] = provider_type
    return config


def providers_from_entry(entry: dict) -> list[dict]:
    providers = [normalize_provider_config(provider) for provider in entry.get("providers", []) if isinstance(provider, dict)]
    if providers:
        return sorted(providers, key=lambda provider: PROVIDER_PRIORITY.get(provider.get("type", ""), 99))
    legacy_source = str(entry.get("source") or "").lower()
    if legacy_source == "github" or "github.com" in str(entry.get("pageUrl") or entry.get("downloadUrl") or "").lower():
        provider = {"type": "github", "repo": "", "pageUrl": entry.get("pageUrl", "") or entry.get("downloadUrl", "")}
        return [provider]
    if legacy_source == "wowinterface":
        return [{"type": "wowinterface", "pageUrl": entry.get("pageUrl", ""), "downloadUrl": entry.get("downloadUrl", ""), "version": entry.get("knownVersion", "")}]
    if legacy_source == "felbite":
        return [{"type": "felbite", "pageUrl": entry.get("pageUrl", ""), "downloadUrl": entry.get("downloadUrl", ""), "version": entry.get("knownVersion", "")}]
    if entry.get("downloadUrl"):
        return [{"type": "localzip", "downloadUrl": entry.get("downloadUrl", ""), "version": entry.get("knownVersion", "")}]
    return [{"type": "localzip", "version": entry.get("knownVersion", ""), "notes": entry.get("notes", "")}]


def addon_db_entry_for(addon: dict) -> dict:
    addon_id = addon.get("id") or addon_id_from_name(addon.get("folder", ""))
    folder = str(addon.get("folder") or "").lower()
    for entry in load_addons_db():
        folders = [str(item).lower() for item in entry.get("installFolders", [])]
        if entry.get("id") == addon_id or folder in folders:
            return entry
    return {}


def best_provider_for_addon(addon: dict) -> tuple[IAddonProvider | None, dict]:
    entry = addon_db_entry_for(addon)
    providers = providers_from_entry(entry)
    source_url = addon.get("sourceUrl") or addon.get("pageUrl") or addon.get("downloadUrl") or ""
    if source_url and "github.com" in source_url.lower():
        providers.insert(0, {"type": "github", "pageUrl": source_url})
    for provider_config in providers:
        provider = ADDON_PROVIDERS.get(provider_config.get("type", ""))
        if provider is not None:
            return provider, provider_config
    return None, {}


def upsert_addon_provider(addon: dict, provider_config: dict, provider_info: AddonProviderResult | None = None) -> dict:
    db = load_addons_db()
    addon_id = addon.get("id") or addon_id_from_name(addon.get("folder", ""))
    entry = None
    folder = addon.get("folder", "")
    for item in db:
        folders = [str(value).lower() for value in item.get("installFolders", [])]
        if item.get("id") == addon_id or folder.lower() in folders:
            entry = item
            break
    if entry is None:
        entry = {
            "id": addon_id,
            "name": addon.get("title") or folder or addon_id,
            "description": addon.get("notes", ""),
            "category": "Manual",
            "interface": TARGET_INTERFACE,
            "installFolders": [folder] if folder else [],
            "providers": [],
            "notes": "",
        }
        db.append(entry)
    entry.setdefault("providers", [])
    provider_type = provider_config.get("type")
    replaced = False
    for index, existing in enumerate(entry["providers"]):
        if existing.get("type") == provider_type:
            entry["providers"][index] = provider_config
            replaced = True
            break
    if not replaced:
        entry["providers"].append(provider_config)
    folders = set(entry.get("installFolders", []))
    if folder:
        folders.add(folder)
    entry["installFolders"] = sorted(folders, key=str.casefold)
    if provider_info is not None:
        entry["name"] = addon.get("title") or provider_info.name or entry.get("name")
        if provider_info.page_url:
            entry["pageUrl"] = provider_info.page_url
    save_addons_db(db)
    addon_log(f"linked {folder} to provider {provider_type}")
    return entry


def check_addon_remote(addon: dict) -> dict:
    provider, provider_config = best_provider_for_addon(addon)
    if provider is None:
        addon["updateState"] = "manual"
        addon["provider"] = "Manual"
        addon["remoteVersion"] = "Actualización manual"
        return addon
    remote = provider.check_latest_version(provider_config)
    addon["provider"] = remote.provider
    addon["remoteVersion"] = remote.version or remote.message
    addon["remoteDownloadUrl"] = remote.download_url
    addon["remotePageUrl"] = remote.page_url
    addon["remoteChangelog"] = remote.changelog
    if remote.status != "ok":
        addon["updateState"] = "manual" if remote.status == "manual" else "unknown"
        return addon
    addon["updateState"] = "available" if version_newer(remote.version, addon.get("version", "")) else "current"
    return addon


def read_addon_title(addon_dir: Path) -> str:
    toc_files = sorted(addon_dir.glob("*.toc"))
    for toc in toc_files:
        try:
            for line in toc.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.lower().startswith("## title:"):
                    title = line.split(":", 1)[1].strip()
                    title = re.sub(r"\|c[0-9a-fA-F]{8}|\|r", "", title)
                    title = re.sub(r"\s+", " ", title).strip()
                    if title:
                        return title
        except Exception:
            continue
    return addon_dir.name


def tcp_online(host: str, port: int = 3724, timeout: float = 2.0) -> bool | None:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except socket.timeout:
        return None
    except OSError:
        return False


def find_wow_exe(client_dir: Path) -> Path | None:
    direct = client_dir / "Wow.exe"
    if direct.exists():
        return direct
    direct = client_dir / "wow.exe"
    if direct.exists():
        return direct
    for path in client_dir.rglob("*"):
        if path.is_file() and path.name.lower() == "wow.exe":
            return path
    return None


def client_root(config: dict) -> Path:
    return Path(config["client_dir"]).expanduser()


def is_wow_running() -> bool:
    try:
        result = subprocess.run(
            ["pgrep", "-afi", "Wow.exe"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=2,
            check=False,
        )
        return result.returncode == 0 and bool(result.stdout.strip())
    except Exception:
        return False


def validate_client_files(client_dir: Path) -> tuple[bool, list[str], list[str]]:
    missing: list[str] = []
    empty: list[str] = []
    for rel_path in REQUIRED_WOW_FILES:
        path = client_dir / rel_path
        if not path.exists():
            if rel_path == "Wow.exe" and find_wow_exe(client_dir) is not None:
                continue
            missing.append(rel_path)
        elif path.is_file() and path.stat().st_size <= 0:
            empty.append(rel_path)
    return not missing and not empty, missing, empty


def latest_error_log(client_dir: Path) -> Path | None:
    candidates = []
    for folder_name in ("Errors", "logs", "Logs"):
        folder = client_dir / folder_name
        if folder.exists():
            candidates.extend(path for path in folder.rglob("*") if path.is_file())
    candidates.extend(path for path in client_dir.glob("*.err") if path.is_file())
    candidates.extend(path for path in client_dir.glob("*.log") if path.is_file())
    if not candidates:
        return None
    return max(candidates, key=lambda path: path.stat().st_mtime)


def diagnose_error_log(client_dir: Path) -> tuple[str, str]:
    log = latest_error_log(client_dir)
    if log is None:
        return "No se encontró ningún log de error.", ""
    text = log.read_text(encoding="utf-8", errors="ignore")[-12000:]
    lower = text.lower()
    suggestions: list[str] = []
    if "not enough memory" in lower or "memoria" in lower or "unable to allocate" in lower:
        suggestions.append("Puede ser falta de memoria asignable. Prueba a desactivar addons pesados.")
    if "access violation" in lower or "violaci" in lower:
        suggestions.append("Hay una violación de acceso. Suele venir de addons incompatibles, cliente corrupto o ajustes gráficos.")
    if ".mpq" in lower or ".wdt" in lower or "corrupt" in lower or "corrupto" in lower:
        suggestions.append("Aparecen referencias a archivos de datos. Conviene verificar el cliente base.")
    if "directx" in lower or "d3d" in lower:
        suggestions.append("Aparecen errores gráficos. En este MacBook conviene mantener OpenGL y evitar DXVK/Vulkan.")
    if "connection" in lower or "timeout" in lower:
        suggestions.append("Aparecen errores de conexión. Revisa realmlist y estado del servidor.")
    if not suggestions:
        suggestions.append("No hay una causa clara en el log. Revisa las últimas líneas del detalle.")
    detail = f"Archivo: {log}\n\n" + "\n".join(suggestions) + "\n\nUltimas lineas:\n" + text[-3000:]
    return "Diagnóstico generado desde el último log.", detail


def list_library_addons() -> list[str]:
    ADDONS_LIBRARY.mkdir(parents=True, exist_ok=True)
    addons = []
    for child in ADDONS_LIBRARY.iterdir():
        if child.is_dir() and not child.name.startswith("."):
            addons.append(child.name)
    return sorted(addons, key=str.casefold)


def image_url(path: Path) -> str:
    return QUrl.fromLocalFile(str(path)).toString()


def page_style(background: Path) -> str:
    if not background.exists():
        return "background-color: #19120c;"
    return f"""
        QWidget#PageRoot {{
            background-image: url("{image_url(background)}");
            background-position: center;
            background-repeat: no-repeat;
            background-color: #19120c;
        }}
    """


def parchment_style(selector: str) -> str:
    return f"""
        {selector} {{
            background: transparent;
            color: #241304;
            font-size: 15px;
            font-weight: 650;
        }}
    """


def draw_cover_pixmap(painter: QPainter, rect: QRect, pixmap: QPixmap) -> None:
    if pixmap.isNull():
        painter.fillRect(rect, Qt.GlobalColor.black)
        return
    scaled = pixmap.scaled(
        rect.size(),
        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
        Qt.TransformationMode.SmoothTransformation,
    )
    x = rect.x() + (rect.width() - scaled.width()) // 2
    y = rect.y() + (rect.height() - scaled.height()) // 2
    painter.drawPixmap(x, y, scaled)


def draw_outlined_text(
    painter: QPainter,
    rect: QRect,
    text: str,
    alignment: Qt.AlignmentFlag | Qt.Alignment,
    point_size: int | None = None,
    bold: bool = False,
) -> None:
    painter.save()
    font = painter.font()
    if point_size is not None:
        font.setPointSize(point_size)
    font.setBold(bold)
    painter.setFont(font)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    flags = int(alignment | Qt.TextFlag.TextWordWrap)
    text_rect = rect.adjusted(4, 4, -4, -4)
    painter.setPen(QColor(0, 0, 0, 235))
    for dx, dy in (
        (-2, -2),
        (0, -2),
        (2, -2),
        (-2, 0),
        (2, 0),
        (-2, 2),
        (0, 2),
        (2, 2),
    ):
        painter.drawText(text_rect.translated(dx, dy), flags, text)
    painter.setPen(QColor(255, 255, 255))
    painter.drawText(text_rect, flags, text)
    painter.restore()


class OutlinedLabel(QLabel):
    def __init__(self, text: str = "", point_size: int | None = None, bold: bool = False) -> None:
        super().__init__(text)
        self.outline_point_size = point_size
        self.outline_bold = bold
        self.setStyleSheet("background: transparent; color: transparent;")
        self.setContentsMargins(4, 4, 4, 4)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        draw_outlined_text(
            painter,
            self.rect(),
            self.text(),
            self.alignment() or Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            self.outline_point_size,
            self.outline_bold,
        )


class ElidedOutlinedLabel(OutlinedLabel):
    def __init__(self, text: str = "", point_size: int | None = None, bold: bool = False) -> None:
        super().__init__(text, point_size, bold)
        self.setMinimumWidth(0)
        self.setToolTip(text)

    def setText(self, text: str) -> None:  # noqa: N802
        super().setText(text)
        self.setToolTip(text)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        font = painter.font()
        if self.outline_point_size is not None:
            font.setPointSize(self.outline_point_size)
        font.setBold(self.outline_bold)
        painter.setFont(font)
        metrics = painter.fontMetrics()
        text = metrics.elidedText(self.text(), Qt.TextElideMode.ElideRight, max(20, self.width() - 8))
        draw_outlined_text(
            painter,
            self.rect(),
            text,
            self.alignment() or Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            self.outline_point_size,
            self.outline_bold,
        )


class GlowIconButton(QPushButton):
    def __init__(
        self,
        icon_text: str,
        color: str,
        hover_color: str | None = None,
        width: int = 24,
        height: int = 22,
        point_size: int = 13,
    ) -> None:
        super().__init__(icon_text)
        self.icon_color = QColor(color)
        self.hover_icon_color = QColor(hover_color or color)
        self.icon_point_size = point_size
        self.setFixedSize(width, height)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("QPushButton { background: transparent; border: none; padding: 0; }")

    def set_icon_color(self, color: str, hover_color: str | None = None) -> None:
        self.icon_color = QColor(color)
        self.hover_icon_color = QColor(hover_color or color)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        font = painter.font()
        font.setPointSize(self.icon_point_size)
        font.setBold(True)
        painter.setFont(font)
        rect = self.rect()
        color = self.hover_icon_color if self.underMouse() and self.isEnabled() else self.icon_color
        if not self.isEnabled():
            color = QColor("#55595f")
        painter.setPen(QColor(0, 0, 0, 230))
        for dx, dy in ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)):
            painter.drawText(rect.translated(dx, dy), int(Qt.AlignmentFlag.AlignCenter), self.text())
        painter.setPen(color)
        painter.drawText(rect, int(Qt.AlignmentFlag.AlignCenter), self.text())


class ElidedLabel(QLabel):
    def __init__(self, text: str = "") -> None:
        super().__init__("")
        self.full_text = text
        self.setMinimumWidth(0)
        self.setWordWrap(False)
        self.update_elided_text()

    def set_full_text(self, text: str) -> None:
        self.full_text = text
        self.update_elided_text()

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self.update_elided_text()

    def update_elided_text(self) -> None:
        metrics = QFontMetrics(self.font())
        self.setText(metrics.elidedText(self.full_text, Qt.TextElideMode.ElideRight, max(0, self.width())))


class OutlinedItemDelegate(QStyledItemDelegate):
    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        if opt.state & QStyle.StateFlag.State_Selected:
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            painter.setBrush(QColor(66, 31, 10, 210))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(opt.rect.adjusted(4, 4, -4, -4), 5, 5)
            painter.restore()
        text = opt.text
        opt.text = ""
        opt.widget.style().drawControl(QStyle.ControlElement.CE_ItemViewItem, opt, painter, opt.widget)
        draw_outlined_text(
            painter,
            option.rect.adjusted(12, 0, -12, 0),
            text,
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            11,
            True,
        )


class OutlinedCheckBox(QCheckBox):
    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        opt = QStyleOptionButton()
        self.initStyleOption(opt)
        text = opt.text
        opt.text = ""
        self.style().drawControl(QStyle.ControlElement.CE_CheckBox, opt, painter, self)
        text_rect = self.style().subElementRect(QStyle.SubElement.SE_CheckBoxContents, opt, self)
        draw_outlined_text(
            painter,
            text_rect,
            text,
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            11,
            True,
        )


class BackgroundPage(QWidget):
    def __init__(self, image_path: Path | None = None) -> None:
        super().__init__()
        self.pixmap = QPixmap(str(image_path)) if image_path else QPixmap()
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        path = QPainterPath()
        path.addRoundedRect(0, 0, self.width(), self.height(), WINDOW_RADIUS, WINDOW_RADIUS)
        painter.setClipPath(path)
        painter.fillRect(self.rect(), QColor(18, 19, 22, 245))
        super().paintEvent(event)


class ParchmentPanel(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.pixmap = QPixmap(str(PARCHMENT))
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        if self.pixmap.isNull():
            painter.fillRect(self.rect(), Qt.GlobalColor.transparent)
        else:
            draw_cover_pixmap(painter, self.rect(), self.pixmap)
        super().paintEvent(event)


class DarkParchmentPanel(ParchmentPanel):
    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        path = QPainterPath()
        path.addRoundedRect(0, 0, self.width(), self.height(), 10, 10)
        painter.setClipPath(path)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 150))
        super(ParchmentPanel, self).paintEvent(event)


class WifiStatusIcon(QWidget):
    def __init__(self, status: str = "unknown") -> None:
        super().__init__()
        self.status = status
        self.setFixedSize(18, 18)

    def set_status(self, status: str) -> None:
        self.status = status
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        color = {
            "online": QColor(166, 212, 20),
            "offline": QColor(196, 58, 52),
            "unknown": QColor(141, 146, 153),
            "checking": QColor(141, 146, 153),
        }.get(self.status, QColor(141, 146, 153))
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        pen = QPen(color, 1.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        center_x = self.width() / 2
        base_y = self.height() - 4
        for radius in (4, 7, 10):
            rect = QRect(
                int(center_x - radius),
                int(base_y - radius),
                radius * 2,
                radius * 2,
            )
            painter.drawArc(rect, 45 * 16, 90 * 16)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color)
        painter.drawEllipse(QPoint(int(center_x), int(base_y)), 1, 1)


class ServerRow(QWidget):
    def __init__(self, server: dict, selected: bool, status: str, callbacks: dict) -> None:
        super().__init__()
        self.server = server
        self.callbacks = callbacks
        self.setMinimumHeight(40)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(10)
        self.check = QLabel("✓" if selected else "")
        self.check.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.check.setFixedSize(24, 24)
        check_color = ACCENT_READY if status == "online" else "#8d9299"
        self.check.setStyleSheet(
            f"color: {check_color}; font-size: 20px; font-weight: 900;"
            "background: rgba(0,0,0,0.42); border-radius: 12px;"
        )
        self.name = OutlinedLabel(server.get("name", "Servidor"), 9, True)
        self.name.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.dot = WifiStatusIcon(status)
        self.set_status(status)
        delete_button = GlowIconButton("🗑", "#d93632", "#f15b55")
        delete_button.clicked.connect(lambda: callbacks["delete"](server["id"]))
        layout.addWidget(self.check)
        layout.addWidget(self.name, 1)
        layout.addWidget(self.dot)
        layout.addWidget(delete_button)

    def set_status(self, status: str) -> None:
        self.dot.set_status(status)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            child = self.childAt(event.position().toPoint())
            if isinstance(child, QPushButton):
                return
            self.callbacks["select"](self.server["id"])
            event.accept()


class AddonCheckBox(QCheckBox):
    def __init__(self) -> None:
        super().__init__()
        self.setFixedSize(24, 24)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.setChecked(not self.isChecked())
            event.accept()
            return
        super().mousePressEvent(event)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        box = QRect(3, 3, 18, 18)
        painter.setPen(QPen(QColor(230, 230, 230, 210), 2))
        painter.setBrush(QColor(0, 0, 0, 150))
        painter.drawRoundedRect(box, 4, 4)
        if self.isChecked():
            painter.setPen(QPen(QColor(166, 212, 20), 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            painter.drawLine(7, 13, 11, 17)
            painter.drawLine(11, 17, 19, 7)


class AddonRow(QWidget):
    def __init__(self, addon: str, display_name: str, enabled: bool, update_state: str, callbacks: dict) -> None:
        super().__init__()
        self.addon = addon
        self.callbacks = callbacks
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(38)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(6, 2, 10, 2)
        layout.setSpacing(6)
        self.checkbox = AddonCheckBox()
        self.checkbox.setChecked(enabled)
        self.checkbox.stateChanged.connect(lambda: callbacks["toggle"](addon, self.checkbox.isChecked()))
        label = ElidedOutlinedLabel(display_name, 9, True)
        label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        delete_button = GlowIconButton("🗑", "#d93632", "#f15b55")
        delete_button.clicked.connect(lambda: callbacks["delete"](addon))
        update_button = GlowIconButton("↻", "#5f646b", "#7a8088")
        update_enabled = update_state == "available"
        update_color = "#93bd1b" if update_enabled else "#5f646b"
        update_button.set_icon_color(update_color, "#a6d414" if update_enabled else "#7a8088")
        update_button.setEnabled(update_enabled)
        if update_enabled:
            update_button.clicked.connect(lambda: callbacks["update"](addon))
        layout.addWidget(self.checkbox)
        layout.addWidget(label, 1)
        layout.addWidget(delete_button)
        layout.addWidget(update_button)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            child = self.childAt(event.position().toPoint())
            if isinstance(child, QPushButton):
                return
            self.checkbox.setChecked(not self.checkbox.isChecked())
            event.accept()
            return
        super().mousePressEvent(event)


class NewsItemWidget(QWidget):
    def __init__(self, item: dict) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 7, 8, 8)
        layout.setSpacing(3)
        self.setStyleSheet(
            """
            QWidget {
                background: rgba(0, 0, 0, 0.34);
                border-radius: 6px;
            }
            QLabel {
                color: #f2f2f2;
                background: transparent;
            }
            """
        )
        title_text = html.unescape(str(item.get("title", "Sin titulo")))
        date_text = html.unescape(str(item.get("date", "")))
        content = html.unescape(str(item.get("content", "")))
        content = re.sub(r"<br\\s*/?>|</br>", "\n", content, flags=re.IGNORECASE)
        content = re.sub(r"<[^>]+>", " ", content)
        content = re.sub(r"[ \t]+", " ", content)
        content = re.sub(r"\n\s+", "\n", content).strip()
        link = item.get("link")

        title = QLabel(title_text)
        title.setWordWrap(True)
        title.setStyleSheet("font-size: 12px; font-weight: 800; color: #ffffff;")
        date = QLabel(date_text)
        date.setStyleSheet("font-size: 10px; color: rgba(255,255,255,0.66);")
        body = QLabel(content)
        body.setWordWrap(True)
        body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        body.setStyleSheet("font-size: 10px; color: rgba(255,255,255,0.86);")
        layout.addWidget(title)
        layout.addWidget(date)
        layout.addWidget(body)
        if link:
            link_label = QLabel(f'<a href="{html.escape(str(link))}">Abrir noticia</a>')
            link_label.setOpenExternalLinks(True)
            link_label.setStyleSheet("font-size: 10px; color: #a6d414;")
            layout.addWidget(link_label)


class InstalledAddonRow(QWidget):
    def __init__(self, addon: dict, selected: bool, callbacks: dict) -> None:
        super().__init__()
        self.addon = addon
        self.callbacks = callbacks
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(38)
        self.setObjectName("InstalledAddonRow")
        self.selected = selected
        self.setStyleSheet(
            f"""
            QWidget#InstalledAddonRow {{
                background: transparent;
                border: none;
            }}
            QWidget#InstalledAddonIcons {{
                background: transparent;
                border: none;
            }}
            QLabel {{
                background: transparent;
                border: none;
                color: #f2f2f2;
            }}
            """
        )
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(7)
        self.checkbox = AddonCheckBox()
        self.checkbox.setChecked(bool(addon.get("enabled")))
        if addon.get("dependencyState") == "error":
            self.checkbox.setEnabled(False)
            self.checkbox.setToolTip("No se puede activar mientras falten dependencias obligatorias.")
        self.checkbox.stateChanged.connect(lambda: callbacks["toggle"](addon["id"]))
        version = addon.get("version") or ""
        title_text = clean_addon_title(addon.get("title") or "", addon.get("folder", "Addon"), version)
        title = ElidedLabel(title_text)
        title.setStyleSheet("font-size: 11px; font-weight: 800; color: #ffffff;")
        title.update_elided_text()
        version_label = QLabel(version)
        version_label.setWordWrap(False)
        version_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        version_label.setFixedWidth(88 if version else 0)
        version_label.setStyleSheet("font-size: 10px; font-weight: 800; color: rgba(255,255,255,0.82);")
        if addon.get("compatibilityState") == "compatible":
            compatible = "compatible 3.3.5a"
        elif addon.get("compatibilityState") == "unknown":
            compatible = "iface desconocida"
        else:
            compatible = f"incompatible iface {addon.get('interface') or '?'}"
        title.setToolTip(f"{title_text}\nVersión: {version or 'sin versión'}\n{compatible}")
        delete_button = GlowIconButton("🗑", "#d93632", "#f15b55", width=22, height=22, point_size=12)
        delete_button.setToolTip("Borrar addon con backup")
        delete_button.clicked.connect(lambda: callbacks["delete"](addon["id"]))
        update_button = GlowIconButton("↻", "#6f767d", "#8a929a", width=22, height=22, point_size=13)
        update_button.setToolTip("Actualizar addon")
        if addon.get("updateState") == "available":
            update_button.set_icon_color("#6f9e25", "#93bd1b")
        update_button.clicked.connect(lambda: callbacks["update"](addon["id"]))
        deps_button = GlowIconButton("⚠", "#c99020", "#e0ad3a", width=22, height=22, point_size=12)
        deps_button.setToolTip("Dependencias pendientes")
        deps_button.clicked.connect(lambda: callbacks["dependencies"](addon["id"]))
        if not (addon.get("missingRequiredDeps") or addon.get("disabledRequiredDeps")):
            deps_button.setText("")
            deps_button.setEnabled(False)
            deps_button.setToolTip("")
        compat_button = GlowIconButton("!", "#c85f5b", "#f08a80", width=22, height=22, point_size=12)
        compat_button.setToolTip("Compatibilidad del addon")
        compat_button.clicked.connect(lambda: callbacks["compatibility"](addon["id"]))
        if addon.get("compatibilityState") == "compatible":
            compat_button.setText("")
            compat_button.setEnabled(False)
            compat_button.setToolTip("")
        icon_box = QWidget()
        icon_box.setObjectName("InstalledAddonIcons")
        icon_box.setFixedWidth(106)
        icon_layout = QHBoxLayout(icon_box)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_layout.setSpacing(6)
        icon_layout.addWidget(compat_button, 0, Qt.AlignmentFlag.AlignVCenter)
        icon_layout.addWidget(deps_button, 0, Qt.AlignmentFlag.AlignVCenter)
        icon_layout.addWidget(delete_button, 0, Qt.AlignmentFlag.AlignVCenter)
        icon_layout.addWidget(update_button, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(self.checkbox, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(title, 1, Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(version_label, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(icon_box, 0, Qt.AlignmentFlag.AlignVCenter)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect = self.rect().adjusted(0, 0, -1, -1)
        if self.selected:
            painter.setBrush(QColor(166, 212, 20, 42))
            painter.setPen(QPen(QColor(166, 212, 20, 140), 1))
        else:
            painter.setBrush(QColor(0, 0, 0, 62))
            painter.setPen(QPen(QColor(255, 255, 255, 28), 1))
        painter.drawRoundedRect(rect, 6, 6)
        super().paintEvent(event)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            child = self.childAt(event.position().toPoint())
            if isinstance(child, (QPushButton, QCheckBox)):
                return
            self.callbacks["select"](self.addon["id"])
            event.accept()
            return
        super().mousePressEvent(event)


def game_addons_dir(client_dir: Path) -> Path:
    interface = client_dir / "Interface"
    preferred = interface / "AddOns"
    legacy = interface / "Addons"
    if preferred.exists() or not legacy.exists():
        return preferred
    return legacy


def write_realmlist(client_dir: Path, server: dict) -> None:
    data_dir = client_dir / "Data"
    locale = server.get("locale") or "esES"
    targets: list[Path] = []
    preferred = data_dir / locale
    if preferred.exists():
        targets.append(preferred)
    for known_locale in KNOWN_LOCALES:
        target = data_dir / known_locale
        if target.exists() and target not in targets:
            targets.append(target)
    for child in data_dir.iterdir() if data_dir.exists() else []:
        if child.is_dir() and child.name not in {"Cache"} and child not in targets:
            targets.append(child)
    if not targets and data_dir.exists():
        preferred.mkdir(parents=True, exist_ok=True)
        targets.append(preferred)
    for target in targets:
        (target / "realmlist.wtf").write_text(
            f"set realmlist {server['realmlist']}\n", encoding="utf-8"
        )


def set_wtf(config_file: Path, key: str, value: str) -> None:
    lines = config_file.read_text(encoding="utf-8", errors="ignore").splitlines()
    replacement = f'SET {key} "{value}"'
    changed = False
    for index, line in enumerate(lines):
        if re.match(rf"^SET\s+{re.escape(key)}\s+", line):
            lines[index] = replacement
            changed = True
    if not changed:
        lines.append(replacement)
    config_file.write_text("\n".join(lines) + "\n", encoding="utf-8")


def apply_safe_wine_settings(client_dir: Path, window_mode: str = "fullscreen") -> None:
    wtf_dir = client_dir / "WTF"
    wtf_dir.mkdir(parents=True, exist_ok=True)
    config_file = wtf_dir / "Config.wtf"
    if not config_file.exists():
        config_file.write_text("", encoding="utf-8")
    current = config_file.read_text(encoding="utf-8", errors="ignore")
    current = current.replace('"SET ', '"\nSET ')
    config_file.write_text(current, encoding="utf-8")
    screen_size = "1280x800"
    screen = QApplication.primaryScreen()
    if screen is not None:
        size = screen.geometry().size()
        if size.width() > 0 and size.height() > 0:
            screen_size = f"{size.width()}x{size.height()}"
    borderless_fullscreen = window_mode != "windowed"
    settings = {
        "locale": "esES",
        "gxApi": "opengl",
        "gxWindow": "1",
        "gxMaximize": "1" if borderless_fullscreen else "0",
        "gxResolution": screen_size,
        "gxWindowedResolution": screen_size,
        "gxRefresh": "60",
        "gxMultisampleQuality": "0.000000",
        "gxMultisample": "1",
        "textureFilteringMode": "0",
        "shadowLevel": "0",
        "projectedTextures": "0",
        "groundEffectDensity": "16",
        "groundEffectDist": "70",
        "environmentDetail": "0.5",
        "weatherDensity": "0",
        "Sound_EnableAllSound": "1",
        "Sound_OutputDriverName": "SystemDefault",
    }
    for key, value in settings.items():
        set_wtf(config_file, key, value)


def set_window_mode(client_dir: Path, mode: str) -> None:
    wtf_dir = client_dir / "WTF"
    wtf_dir.mkdir(parents=True, exist_ok=True)
    config_file = wtf_dir / "Config.wtf"
    if not config_file.exists():
        config_file.write_text("", encoding="utf-8")
    set_wtf(config_file, "gxWindow", "1")
    set_wtf(config_file, "gxMaximize", "0" if mode == "windowed" else "1")


def screenshots_dir(client_dir: Path) -> Path:
    return client_dir / "Screenshots"


def screenshots_count(client_dir: Path) -> int:
    folder = screenshots_dir(client_dir)
    if not folder.exists():
        return 0
    return sum(1 for path in folder.iterdir() if path.is_file())


def backup_wtf(client_dir: Path) -> Path:
    wtf_dir = client_dir / "WTF"
    if not wtf_dir.exists():
        raise RuntimeError("No se encontró la carpeta WTF. Inicia el juego al menos una vez.")
    WTF_BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
    backup = WTF_BACKUPS_DIR / f"WTF_Backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
    with zipfile.ZipFile(backup, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in wtf_dir.rglob("*"):
            if path.is_file():
                zf.write(path, path.relative_to(client_dir))
    return backup


def list_wtf_backups() -> list[Path]:
    WTF_BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
    return sorted(WTF_BACKUPS_DIR.glob("WTF_Backup_*.zip"), key=lambda path: path.stat().st_mtime, reverse=True)


def restore_latest_wtf(client_dir: Path) -> Path:
    backups = list_wtf_backups()
    if not backups:
        raise RuntimeError("No hay backups WTF guardados.")
    backup = backups[0]
    wtf_dir = client_dir / "WTF"
    if wtf_dir.exists():
        shutil.rmtree(wtf_dir)
    with zipfile.ZipFile(backup) as zf:
        for member in zf.namelist():
            if member.startswith("WTF/") and not member.endswith("/"):
                zf.extract(member, client_dir)
    return backup


def toggle_client_addons(client_dir: Path) -> str:
    addons = client_dir / "Interface" / "AddOns"
    backup = client_dir / "Interface" / "AddOns.bak"
    if addons.exists():
        if backup.exists():
            raise RuntimeError("Ya existe AddOns.bak. Elimínalo o reactiva manualmente antes de continuar.")
        addons.rename(backup)
        return "Addons del cliente desactivados."
    if backup.exists():
        backup.rename(addons)
        return "Addons del cliente reactivados."
    raise RuntimeError("No existe Interface/AddOns ni Interface/AddOns.bak.")


def fetch_ultimowow_news(limit: int = 5) -> list[dict]:
    request = urllib.request.Request(
        ULTIMOWOW_NEWS_URL,
        headers={"User-Agent": "LWoW Launcher"},
    )
    with urllib.request.urlopen(request, timeout=12) as response:
        payload = json.loads(response.read().decode("utf-8", errors="replace"))
    if not payload.get("success"):
        return []
    return payload.get("data", [])[:limit]


def is_ultimowow_server(server: dict | None) -> bool:
    if not server:
        return False
    fields = " ".join(
        str(server.get(key, "")) for key in ("id", "name", "realmlist")
    ).lower()
    return "ultimowow" in fields or "logon.ultimowow.com" in fields


def apply_addon_profile(client_dir: Path, enabled_addons: list[str]) -> None:
    target_dir = game_addons_dir(client_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    enabled = set(enabled_addons)
    library_root = ADDONS_LIBRARY.resolve()

    for child in target_dir.iterdir():
        if child.name.startswith(BLIZZARD_PREFIX):
            continue
        if child.is_symlink():
            try:
                resolved = child.resolve()
            except FileNotFoundError:
                child.unlink()
                continue
            if library_root in resolved.parents or resolved == library_root:
                child.unlink()

    for addon in enabled:
        source = ADDONS_LIBRARY / addon
        if not source.is_dir():
            continue
        destination = target_dir / addon
        if destination.exists() or destination.is_symlink():
            continue
        destination.symlink_to(source, target_is_directory=True)


def find_addon_dirs(root: Path) -> list[Path]:
    addon_dirs = []
    if any(root.glob("*.toc")):
        addon_dirs.append(root)
    for child in root.iterdir():
        if child.is_dir() and any(child.glob("*.toc")):
            addon_dirs.append(child)
    return addon_dirs


def install_addon_dir(source: Path, source_url: str | None = None) -> list[str]:
    installed = []
    meta = load_addons_meta()
    for addon_dir in find_addon_dirs(source):
        name = addon_dir.name
        destination = ADDONS_LIBRARY / name
        if destination.exists():
            shutil.rmtree(destination)
        shutil.copytree(addon_dir, destination, symlinks=True)
        meta[name] = {
            **meta.get(name, {}),
            "name": read_addon_title(destination),
            "source_url": source_url or meta.get(name, {}).get("source_url", ""),
            "update_state": "unknown",
        }
        installed.append(name)
    save_addons_meta(meta)
    return installed


def download_addon(url: str) -> list[str]:
    parsed = urllib.parse.urlparse(url)
    if parsed.netloc.lower() == "github.com" and not parsed.path.endswith(".zip"):
        repo_parts = [part for part in parsed.path.split("/") if part]
        if len(repo_parts) >= 2:
            repo_url = f"https://github.com/{repo_parts[0]}/{repo_parts[1]}.git"
            if shutil.which("git"):
                with tempfile.TemporaryDirectory() as tmp:
                    target = Path(tmp) / "repo"
                    subprocess.run(
                        ["git", "clone", "--depth", "1", repo_url, str(target)],
                        check=True,
                    )
                    return install_addon_dir(target, repo_url)
            url = f"https://github.com/{repo_parts[0]}/{repo_parts[1]}/archive/refs/heads/master.zip"

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        archive = tmp_dir / "addon.zip"
        urllib.request.urlretrieve(url, archive)
        with zipfile.ZipFile(archive) as zf:
            zf.extractall(tmp_dir / "extract")
        installed = []
        for child in (tmp_dir / "extract").iterdir():
            if child.is_dir():
                installed.extend(install_addon_dir(child, url))
        return installed


def install_addon_archive(archive_path: Path) -> list[str]:
    suffix = archive_path.suffix.lower()
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        extract_dir = tmp_dir / "extract"
        extract_dir.mkdir(parents=True, exist_ok=True)
        if suffix == ".zip":
            with zipfile.ZipFile(archive_path) as zf:
                zf.extractall(extract_dir)
        elif suffix == ".rar":
            if shutil.which("unrar"):
                subprocess.run(
                    ["unrar", "x", "-o+", str(archive_path), str(extract_dir) + "/"],
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                )
            elif shutil.which("7z"):
                subprocess.run(
                    ["7z", "x", str(archive_path), f"-o{extract_dir}", "-y"],
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                )
            else:
                raise RuntimeError("No se encontró unrar ni 7z para extraer archivos .rar.")
        else:
            raise RuntimeError(f"Formato no soportado: {archive_path.name}")

        installed = install_addon_dir(extract_dir)
        if installed:
            return installed
        for child in extract_dir.iterdir():
            if child.is_dir():
                installed.extend(install_addon_dir(child))
        return sorted(set(installed), key=str.casefold)


def install_addon_archives(paths: list[Path]) -> list[str]:
    installed: list[str] = []
    for path in paths:
        installed.extend(install_addon_archive(path))
    return sorted(set(installed), key=str.casefold)


def safe_extract_zip(zip_path: Path, target_dir: Path) -> None:
    target = target_dir.resolve()
    with zipfile.ZipFile(zip_path) as zf:
        for member in zf.infolist():
            destination = (target_dir / member.filename).resolve()
            if target not in destination.parents and destination != target:
                raise RuntimeError(f"Ruta no segura dentro del ZIP: {member.filename}")
        zf.extractall(target_dir)


def extract_archive_safe(archive_path: Path, target_dir: Path) -> None:
    suffix = archive_path.suffix.lower()
    if suffix == ".zip":
        safe_extract_zip(archive_path, target_dir)
        return
    if suffix == ".rar":
        if shutil.which("unrar"):
            subprocess.run(
                ["unrar", "x", "-o+", str(archive_path), str(target_dir) + "/"],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
            return
        if shutil.which("7z"):
            subprocess.run(
                ["7z", "x", str(archive_path), f"-o{target_dir}", "-y"],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
            return
        raise RuntimeError("No se encontró unrar ni 7z para extraer archivos .rar.")
    raise RuntimeError(f"Formato no soportado: {archive_path.name}")


def find_addon_dirs_recursive(root: Path) -> list[Path]:
    result = []
    for path in root.rglob("*"):
        if path.is_dir() and any(path.glob("*.toc")):
            if not any(parent in result for parent in path.parents):
                result.append(path)
    if root.is_dir() and any(root.glob("*.toc")) and root not in result:
        result.insert(0, root)
    return sorted(result, key=lambda path: path.name.casefold())


def backup_client_addon_folder(addons_root: Path, folder_name: str, stamp: str) -> Path | None:
    source = addons_root / folder_name
    if not source.exists():
        source = addons_root / f"{folder_name}.disabled"
    if not source.exists():
        return None
    backup_root = ADDON_BACKUPS_DIR / stamp
    backup_root.mkdir(parents=True, exist_ok=True)
    destination = backup_root / source.name
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(source, destination, symlinks=True)
    return destination


def restore_addon_backup(addons_root: Path, backup_dir: Path) -> None:
    if not backup_dir.exists():
        raise RuntimeError("El backup no existe.")
    destination = addons_root / strip_disabled_name(backup_dir.name)
    disabled_destination = addons_root / f"{strip_disabled_name(backup_dir.name)}.disabled"
    for path in (destination, disabled_destination):
        if path.exists() or path.is_symlink():
            if path.is_symlink() or path.is_file():
                path.unlink()
            else:
                shutil.rmtree(path)
    target = addons_root / backup_dir.name
    shutil.copytree(backup_dir, target, symlinks=True)


def download_to_temp(url: str, temp_dir: Path) -> Path:
    parsed = urllib.parse.urlparse(url)
    name = Path(parsed.path).name or "addon.zip"
    if not name.lower().endswith(".zip"):
        name = f"{name}.zip"
    archive = temp_dir / name
    req = urllib.request.Request(url, headers={"User-Agent": "LWoW Launcher"})
    with urllib.request.urlopen(req, timeout=45) as response:
        data = response.read()
    archive.write_bytes(data)
    return archive


def install_addon_archive_to_client(client_dir: Path, archive_path: Path, source_url: str = "") -> list[str]:
    addons_root = game_addons_dir(client_dir)
    addons_root.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    installed: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        extract_root = Path(tmp) / "extract"
        extract_root.mkdir(parents=True, exist_ok=True)
        extract_archive_safe(archive_path, extract_root)
        addon_dirs = find_addon_dirs_recursive(extract_root)
        if not addon_dirs:
            raise RuntimeError("No se detectaron carpetas de addon con archivo .toc.")
        meta = load_addons_meta()
        for addon_dir in addon_dirs:
            folder_name = addon_dir.name
            backup_client_addon_folder(addons_root, folder_name, stamp)
            for existing in (addons_root / folder_name, addons_root / f"{folder_name}.disabled"):
                if existing.exists() or existing.is_symlink():
                    if existing.is_symlink() or existing.is_file():
                        existing.unlink()
                    else:
                        shutil.rmtree(existing)
            shutil.copytree(addon_dir, addons_root / folder_name, symlinks=True)
            fields = parse_toc(primary_toc(addons_root / folder_name) or addon_dir / f"{folder_name}.toc")
            meta[folder_name] = {
                **meta.get(folder_name, {}),
                "name": fields.get("Title") or folder_name,
                "source_url": source_url or meta.get(folder_name, {}).get("source_url", ""),
                "version": fields.get("Version", ""),
                "update_state": "unknown",
            }
            installed.append(folder_name)
        save_addons_meta(meta)
    addon_log(f"installed {installed} from {archive_path}")
    return installed


def install_addon_url_to_client(client_dir: Path, url: str) -> list[str]:
    if "github.com" in url.lower() and not url.lower().endswith(".zip"):
        provider = ADDON_PROVIDERS["github"]
        remote = provider.check_latest_version({"type": "github", "pageUrl": url})
        if remote.status != "ok" or not remote.download_url:
            raise RuntimeError("No se pudo encontrar release/tag descargable en GitHub.")
        url = remote.download_url
    with tempfile.TemporaryDirectory() as tmp:
        archive = download_to_temp(url, Path(tmp))
        return install_addon_archive_to_client(client_dir, archive, url)


def toggle_installed_addon(addon: dict) -> str:
    path = Path(addon["path"])
    if not path.exists():
        raise RuntimeError("La carpeta del addon ya no existe.")
    if path.name.endswith(".disabled"):
        destination = path.with_name(strip_disabled_name(path.name))
        message = "Addon activado"
    else:
        destination = path.with_name(f"{path.name}.disabled")
        message = "Addon desactivado"
    if destination.exists():
        raise RuntimeError(f"Ya existe {destination.name}.")
    path.rename(destination)
    addon_log(f"toggle {path} -> {destination}")
    return message


def activate_library_addon(client_dir: Path, addon: dict) -> str:
    source = Path(addon["path"])
    if not source.exists():
        raise RuntimeError("La carpeta del addon ya no existe en la biblioteca.")
    addons_root = game_addons_dir(client_dir)
    addons_root.mkdir(parents=True, exist_ok=True)
    destination = addons_root / addon["folder"]
    disabled_destination = addons_root / f"{addon['folder']}.disabled"
    if destination.exists() or destination.is_symlink():
        return "Addon ya activado"
    if disabled_destination.exists():
        disabled_destination.rename(destination)
        return "Addon activado"
    destination.symlink_to(source, target_is_directory=True)
    addon_log(f"activated library addon {source} -> {destination}")
    return "Addon activado"


def restore_latest_addon_backup(client_dir: Path) -> Path:
    backups = sorted(ADDON_BACKUPS_DIR.glob("*/*"), key=lambda path: path.stat().st_mtime, reverse=True)
    if not backups:
        raise RuntimeError("No hay backups de addons.")
    restore_addon_backup(game_addons_dir(client_dir), backups[0])
    addon_log(f"restored backup {backups[0]}")
    return backups[0]


def addon_has_update(addon_name: str) -> bool | None:
    addon_dir = ADDONS_LIBRARY / addon_name
    git_dir = addon_dir / ".git"
    if not git_dir.exists():
        return None
    try:
        subprocess.run(
            ["git", "-C", str(addon_dir), "remote", "update"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=12,
            check=False,
        )
        result = subprocess.run(
            ["git", "-C", str(addon_dir), "rev-list", "--count", "HEAD..@{upstream}"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=6,
            check=False,
        )
        if result.returncode != 0:
            return None
        return int(result.stdout.strip() or "0") > 0
    except Exception:
        return None


def update_addon(addon_name: str) -> bool:
    addon_dir = ADDONS_LIBRARY / addon_name
    if not (addon_dir / ".git").exists():
        return False
    result = subprocess.run(
        ["git", "-C", str(addon_dir), "pull", "--ff-only"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=30,
        check=False,
    )
    if result.returncode == 0:
        meta = load_addons_meta()
        meta.setdefault(addon_name, {})["name"] = read_addon_title(addon_dir)
        meta[addon_name]["update_state"] = "current"
        save_addons_meta(meta)
        return True
    return False


@dataclass
class ServerRef:
    index: int
    data: dict


class FramelessDialog(QDialog):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.drag_position: QPoint | None = None
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)
        self.setAutoFillBackground(False)

    def apply_rounded_mask(self) -> None:
        radius = 10
        width = self.width()
        height = self.height()
        region = QRegion(radius, 0, width - radius * 2, height)
        region += QRegion(0, radius, width, height - radius * 2)
        region += QRegion(0, 0, radius * 2, radius * 2, QRegion.RegionType.Ellipse)
        region += QRegion(width - radius * 2, 0, radius * 2, radius * 2, QRegion.RegionType.Ellipse)
        region += QRegion(0, height - radius * 2, radius * 2, radius * 2, QRegion.RegionType.Ellipse)
        region += QRegion(width - radius * 2, height - radius * 2, radius * 2, radius * 2, QRegion.RegionType.Ellipse)
        self.setMask(region)

    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        self.apply_rounded_mask()

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self.apply_rounded_mask()

    def center_on_screen(self) -> None:
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        frame = self.frameGeometry()
        frame.moveCenter(area.center())
        self.move(frame.topLeft())

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setPen(QPen(QColor(255, 255, 255, 70), 1))
        painter.setBrush(QColor(23, 25, 28, 246))
        painter.drawRoundedRect(self.rect().adjusted(0, 0, -1, -1), 10, 10)
        super().paintEvent(event)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        if self.drag_position is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        self.drag_position = None
        event.accept()


class AddServerDialog(FramelessDialog):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Añadir servidor")
        self.setModal(True)
        self.resize(420, 250)
        self.setStyleSheet(
            """
            QDialog { background: transparent; color: white; }
            QLabel { color: white; font-weight: 700; }
            QLineEdit {
                background: #0f1012;
                color: white;
                border: 1px solid rgba(255,255,255,0.34);
                border-radius: 5px;
                padding: 8px;
            }
            """
            + BUTTON_STYLE
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(8)
        title = OutlinedLabel("Añadir servidor", 14, True)
        title.setMinimumHeight(34)
        layout.addWidget(title)
        layout.addWidget(QLabel("Nombre"))
        self.name = QLineEdit()
        layout.addWidget(self.name)
        layout.addWidget(QLabel("IP o dominio del login"))
        self.realmlist = QLineEdit()
        self.realmlist.setPlaceholderText("ejemplo: logon.servidor.com o 123.123.123.123")
        layout.addWidget(self.realmlist)
        layout.addWidget(QLabel("Idioma"))
        self.locale = QLineEdit("esES")
        layout.addWidget(self.locale)
        buttons = QHBoxLayout()
        cancel = QPushButton("Cancelar")
        accept = QPushButton("Añadir")
        cancel.clicked.connect(self.reject)
        accept.clicked.connect(self.accept)
        buttons.addStretch()
        buttons.addWidget(cancel)
        buttons.addWidget(accept)
        layout.addLayout(buttons)

    def server(self) -> dict:
        name = self.name.text().strip()
        return {
            "id": slugify(name),
            "name": name,
            "realmlist": self.realmlist.text().strip(),
            "locale": self.locale.text().strip() or "esES",
            "enabled_addons": [],
        }

    def accept(self) -> None:
        if not self.name.text().strip() or not self.realmlist.text().strip():
            QMessageBox.warning(self, "Faltan datos", "Indica nombre e IP o dominio.")
            return
        host = self.realmlist.text().strip()
        status = tcp_online(host)
        if status is not True:
            QMessageBox.warning(
                self,
                "Servidor no verificado",
                f"No se pudo conectar a {host}:3724. Revisa la IP o dominio.",
            )
            return
        super().accept()


class AddAddonsDialog(FramelessDialog):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.selected_files: list[Path] = []
        self.setWindowTitle("Añadir addons")
        self.setModal(True)
        self.resize(540, 250)
        self.setStyleSheet(
            """
            QDialog { background: transparent; color: white; }
            QLabel { color: white; font-weight: 700; }
            QLineEdit {
                background: #0f1012;
                color: white;
                border: 1px solid rgba(255,255,255,0.34);
                border-radius: 5px;
                padding: 8px;
            }
            """
            + BUTTON_STYLE
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)
        title = OutlinedLabel("Añadir addons", 14, True)
        title.setMinimumHeight(34)
        layout.addWidget(title)
        layout.addWidget(QLabel("Enlace GitHub o ZIP"))
        self.input = QLineEdit()
        self.input.setPlaceholderText("https://github.com/usuario/addon o enlace .zip")
        layout.addWidget(self.input)

        files_row = QHBoxLayout()
        choose_files = QPushButton("Cargar ZIP/RAR")
        choose_files.clicked.connect(self.choose_files)
        open_folder = QPushButton("Abrir carpeta")
        open_folder.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(str(ADDONS_LIBRARY))))
        files_row.addWidget(choose_files)
        files_row.addWidget(open_folder)
        files_row.addStretch()
        layout.addLayout(files_row)

        self.files_label = QLabel("Ningún archivo seleccionado")
        self.files_label.setWordWrap(True)
        self.files_label.setStyleSheet("color: rgba(255,255,255,0.72); font-weight: 600;")
        layout.addWidget(self.files_label)

        buttons = QHBoxLayout()
        cancel = QPushButton("Cancelar")
        accept = QPushButton("Añadir")
        cancel.clicked.connect(self.reject)
        accept.clicked.connect(self.accept)
        buttons.addStretch()
        buttons.addWidget(cancel)
        buttons.addWidget(accept)
        layout.addLayout(buttons)

    def text(self) -> str:
        return self.input.text().strip()

    def choose_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Seleccionar addons",
            str(Path.home() / "Descargas"),
            "Addons comprimidos (*.zip *.rar);;Todos los archivos (*)",
        )
        self.selected_files = [Path(path) for path in files]
        if self.selected_files:
            names = ", ".join(path.name for path in self.selected_files)
            self.files_label.setText(names)
        else:
            self.files_label.setText("Ningún archivo seleccionado")

    def archive_paths(self) -> list[Path]:
        return self.selected_files


class SearchAddonsDialog(FramelessDialog):
    def __init__(self, parent: QWidget | None = None, initial_query: str = "", exact_name: bool = False) -> None:
        super().__init__(parent)
        self.results: list[dict] = []
        self.selected_repo = ""
        self.exact_name = exact_name
        self.setWindowTitle("Buscar addons")
        self.setModal(True)
        self.resize(660, 470)
        self.setStyleSheet(
            """
            QDialog { background: transparent; color: white; }
            QLabel { color: white; font-weight: 650; }
            QLineEdit {
                background: #0f1012;
                color: white;
                border: 1px solid rgba(255,255,255,0.34);
                border-radius: 5px;
                padding: 8px;
            }
            """
            + BUTTON_STYLE
            + SCROLL_STYLE
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(8)
        title = OutlinedLabel("Buscar addons", 14, True)
        title.setMinimumHeight(32)
        layout.addWidget(title)

        search_row = QHBoxLayout()
        self.input = QLineEdit(initial_query)
        self.input.setPlaceholderText("Nombre del addon, ejemplo: QuestHelper")
        search_button = QPushButton("Buscar")
        popular_button = QPushButton("Populares")
        search_button.clicked.connect(self.search)
        popular_button.clicked.connect(self.search_popular)
        search_row.addWidget(self.input, 1)
        search_row.addWidget(search_button)
        search_row.addWidget(popular_button)
        layout.addLayout(search_row)

        self.results_container = QWidget()
        self.results_layout = QVBoxLayout(self.results_container)
        self.results_layout.setContentsMargins(0, 0, 0, 0)
        self.results_layout.setSpacing(6)
        self.results_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        placeholder_text = (
            "Búsqueda exacta de dependencia. Solo se mostrarán coincidencias claras."
            if self.exact_name
            else "Busca por nombre o usa Populares. La popularidad usa estrellas de GitHub como aproximación."
        )
        placeholder = QLabel(placeholder_text)
        placeholder.setWordWrap(True)
        placeholder.setStyleSheet("color: rgba(255,255,255,0.72); background: rgba(0,0,0,0.24); border-radius: 6px; padding: 8px;")
        self.results_layout.addWidget(placeholder)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.results_container)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        layout.addWidget(scroll, 1)

        buttons = QHBoxLayout()
        cancel = QPushButton("Cancelar")
        install = QPushButton("Instalar seleccionado")
        cancel.clicked.connect(self.reject)
        install.clicked.connect(self.accept)
        buttons.addStretch()
        buttons.addWidget(cancel)
        buttons.addWidget(install)
        layout.addLayout(buttons)

        if initial_query:
            QTimer.singleShot(100, self.search)

    def clear_results(self) -> None:
        while self.results_layout.count():
            item = self.results_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def search_popular(self) -> None:
        self.exact_name = False
        self.input.setText("wotlk")
        self.search()

    def search(self) -> None:
        query = self.input.text().strip() or "wotlk"
        self.clear_results()
        loading = QLabel("Buscando en GitHub...")
        loading.setStyleSheet("color: rgba(255,255,255,0.75); padding: 8px;")
        self.results_layout.addWidget(loading)
        QApplication.processEvents()
        try:
            self.results = ADDON_PROVIDERS["github"].search(query)
        except Exception as exc:
            self.clear_results()
            error = QLabel(f"No se pudo buscar: {exc}")
            error.setWordWrap(True)
            error.setStyleSheet("color: #f0b0a8; padding: 8px;")
            self.results_layout.addWidget(error)
            return
        if self.exact_name:
            normalized_query = slugify(query).replace("-", "").lower()
            self.results = [
                result
                for result in self.results
                if slugify(str(result.get("name") or result.get("full_name", "").rsplit("/", 1)[-1])).replace("-", "").lower()
                == normalized_query
            ]
        self.clear_results()
        if not self.results:
            empty = QLabel("No se encontraron repositorios.")
            empty.setStyleSheet("color: rgba(255,255,255,0.72); padding: 8px;")
            self.results_layout.addWidget(empty)
            return
        for result in self.results:
            repo = str(result.get("full_name") or "")
            stars = result.get("stargazers_count", 0)
            description = result.get("description") or "sin descripción"
            button = QPushButton(f"{repo}\n★ {stars} | {description}")
            button.setMinimumHeight(54)
            button.setStyleSheet(BUTTON_STYLE + "QPushButton { text-align: left; font-size: 10px; }")
            button.clicked.connect(lambda checked=False, selected=repo: self.select_repo(selected))
            self.results_layout.addWidget(button)

    def select_repo(self, repo: str) -> None:
        self.selected_repo = repo
        for index in range(self.results_layout.count()):
            widget = self.results_layout.itemAt(index).widget()
            if isinstance(widget, QPushButton):
                if widget.text().startswith(repo):
                    widget.setStyleSheet(BUTTON_STYLE + "QPushButton { text-align: left; font-size: 10px; border-color: #a6d414; }")
                else:
                    widget.setStyleSheet(BUTTON_STYLE + "QPushButton { text-align: left; font-size: 10px; }")

    def accept(self) -> None:
        if not self.selected_repo:
            QMessageBox.information(self, "Buscar addons", "Selecciona un addon primero.")
            return
        super().accept()


class LauncherWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.config = load_config()
        self.selected_server: ServerRef | None = None
        self.server_rows: dict[str, ServerRow] = {}
        self.addon_rows: dict[str, AddonRow] = {}
        self.installed_addons: list[dict] = []
        self.selected_installed_addon_id: str | None = None
        self.server_status: dict[str, str] = {}
        self.addon_update_state: dict[str, str] = {}
        self.is_busy = False
        self.progress_bars: list[QProgressBar] = []
        self.progress_labels: list[OutlinedLabel] = []
        self.progress_buttons: list[QPushButton] = []
        self.exit_buttons: list[QPushButton] = []
        self.drag_position: QPoint | None = None
        self.setWindowTitle("LWoW Servidores")
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.resize(500, 430)
        self.setMinimumSize(460, 390)
        self.setStyleSheet(BUTTON_STYLE)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.server_page = self.build_server_page()
        self.addons_page = self.build_addons_page()
        self.stack.addWidget(self.server_page)
        self.stack.addWidget(self.addons_page)
        self.refresh_servers()
        self.refresh_client_status()
        self.startup_verify_servers()
        self.apply_rounded_mask()
        if not self.config.get("servers"):
            self.set_progress(0, "Añade un servidor para empezar", "warning")
        QTimer.singleShot(0, self.apply_rounded_mask)

    def apply_rounded_mask(self) -> None:
        width = self.width()
        height = self.height()
        radius = WINDOW_RADIUS
        region = QRegion(radius, 0, width - radius * 2, height)
        region += QRegion(0, radius, width, height - radius * 2)
        region += QRegion(0, 0, radius * 2, radius * 2, QRegion.RegionType.Ellipse)
        region += QRegion(width - radius * 2, 0, radius * 2, radius * 2, QRegion.RegionType.Ellipse)
        region += QRegion(0, height - radius * 2, radius * 2, radius * 2, QRegion.RegionType.Ellipse)
        region += QRegion(
            width - radius * 2,
            height - radius * 2,
            radius * 2,
            radius * 2,
            QRegion.RegionType.Ellipse,
        )
        self.setMask(region)

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self.apply_rounded_mask()

    def center_on_screen(self) -> None:
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        frame = self.frameGeometry()
        frame.moveCenter(area.center())
        self.move(frame.topLeft())

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = (
                event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            )
            event.accept()

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        if self.drag_position is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        self.drag_position = None
        event.accept()

    def build_progress_footer(self) -> QVBoxLayout:
        footer = QVBoxLayout()
        footer.setSpacing(4)
        top = QHBoxLayout()
        top.setSpacing(10)
        label = OutlinedLabel("", 9, True)
        label.setMinimumHeight(26)
        label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        progress = QProgressBar()
        progress.setRange(0, 100)
        progress.setValue(0)
        progress.setTextVisible(False)
        progress.setStyleSheet(PROGRESS_STYLE)
        button = QPushButton("Iniciar")
        button.setMinimumWidth(110)
        button.setStyleSheet(START_BUTTON_STYLE)
        button.clicked.connect(self.primary_action)
        self.progress_labels.append(label)
        self.progress_bars.append(progress)
        self.progress_buttons.append(button)
        top.addWidget(progress, 1)
        top.addWidget(button)
        footer.addLayout(top)
        footer.addWidget(label)
        return footer

    def set_progress(self, value: int, text: str, state: str = "warning") -> None:
        color = {
            "ready": ACCENT_READY,
            "warning": ACCENT_WARNING,
            "error": ACCENT_ERROR,
        }.get(state, ACCENT_WARNING)
        style = PROGRESS_STYLE.replace(f"background: {ACCENT_WARNING};", f"background: {color};")
        for bar in self.progress_bars:
            bar.setValue(value)
            bar.setStyleSheet(style)
        for label in self.progress_labels:
            label.setText(text)

    def set_primary_enabled(self, enabled: bool, text: str = "Iniciar") -> None:
        for button in self.progress_buttons:
            button.setEnabled(enabled or text in {"Cancelar", "Reparar", "Actualizar"})
            button.setText(text)
            button.setStyleSheet(CANCEL_BUTTON_STYLE if text == "Cancelar" else START_BUTTON_STYLE)

    def set_busy_buttons(self, busy: bool) -> None:
        if busy:
            self.set_primary_enabled(True, "Cancelar")

    def exit_or_cancel(self) -> None:
        if self.is_busy:
            self.is_busy = False
            self.set_progress(0, "Cancelado", "warning")
            self.set_busy_buttons(False)
            self.set_primary_enabled(True, "Iniciar")
            return
        self.close()

    def toggle_maximize(self) -> None:
        if self.isMaximized():
            self.showNormal()
            self.center_on_screen()
        else:
            self.showMaximized()

    def startup_verify_servers(self) -> None:
        for server in self.config["servers"]:
            self.server_status[server["id"]] = "checking"
        self.refresh_servers()
        QTimer.singleShot(80, self.verify_servers_only)

    def verify_servers_only(self) -> None:
        for server in self.config["servers"]:
            status = tcp_online(server.get("realmlist", ""))
            self.server_status[server["id"]] = "online" if status is True else "offline" if status is False else "unknown"
        self.refresh_servers()

    def startup_verify(self) -> None:
        self.is_busy = True
        self.set_busy_buttons(True)
        self.set_primary_enabled(False, "Iniciar")
        self.set_progress(8, "Verificando cliente...", "warning")
        QTimer.singleShot(80, self.verify_client)

    def verify_client(self) -> None:
        is_ultimo = is_ultimowow_server(self.selected_server.data if self.selected_server else None)
        client_dir = client_root(self.config)
        ok, missing, empty = validate_client_files(client_dir)
        if find_wow_exe(client_dir) is None:
            self.is_busy = False
            self.set_busy_buttons(False)
            self.set_progress(100, "Falta Wow.exe", "error")
            self.set_primary_enabled(True, "Reparar")
            self.refresh_client_status()
            return
        if is_ultimo and not ok:
            problem = ", ".join(missing[:2] + empty[:2])
            self.set_progress(35, f"Aviso UltimoWoW: faltan {problem}", "warning")
            self.refresh_client_status()
            QApplication.processEvents()
        elif not is_ultimo:
            self.set_progress(35, "Verificación UltimoWoW omitida para este servidor", "warning")
            self.refresh_client_status()
            QApplication.processEvents()
        self.refresh_client_status()
        self.set_progress(45, "Verificando addons...", "warning")
        QTimer.singleShot(80, self.verify_addons)

    def verify_servers(self) -> None:
        for server in self.config["servers"]:
            self.server_status[server["id"]] = "checking"
        self.refresh_servers()
        for server in self.config["servers"]:
            status = tcp_online(server.get("realmlist", ""))
            self.server_status[server["id"]] = "online" if status is True else "offline" if status is False else "unknown"
        self.set_progress(70, "Verificando addons...", "warning")
        self.refresh_servers()
        QTimer.singleShot(80, self.verify_addons)

    def verify_addons(self) -> None:
        meta = load_addons_meta()
        for addon in list_library_addons():
            if meta.get(addon, {}).get("source_url") or (ADDONS_LIBRARY / addon / ".git").exists():
                has_update = addon_has_update(addon)
                self.addon_update_state[addon] = "available" if has_update else "current" if has_update is False else "unknown"
            else:
                self.addon_update_state[addon] = "unknown"
        self.is_busy = False
        self.set_busy_buttons(False)
        selected_status = self.current_server_status()
        if selected_status != "online":
            self.set_progress(100, "Servidor no disponible o sin estado", "error")
            self.set_primary_enabled(False, "Iniciar")
        else:
            self.set_progress(100, "Listo", "ready")
            self.set_primary_enabled(True, "Iniciar")
        self.refresh_addons()

    def refresh_addons_and_updates(self) -> None:
        self.is_busy = True
        self.set_busy_buttons(True)
        self.set_progress(15, "Actualizando lista de addons...", "warning")
        self.refresh_addons()
        meta = load_addons_meta()
        addons = list_library_addons()
        total = max(len(addons), 1)
        for index, addon in enumerate(addons, start=1):
            self.set_progress(15 + int(index / total * 70), f"Comprobando {addon}...", "warning")
            QApplication.processEvents()
            if meta.get(addon, {}).get("source_url") or (ADDONS_LIBRARY / addon / ".git").exists():
                has_update = addon_has_update(addon)
                self.addon_update_state[addon] = "available" if has_update else "current" if has_update is False else "unknown"
            else:
                self.addon_update_state[addon] = "unknown"
        self.set_progress(100, "Lista de addons actualizada", "ready")
        self.is_busy = False
        self.set_busy_buttons(False)
        self.set_primary_enabled(True, "Iniciar")
        self.refresh_addons()

    def current_server_status(self) -> str:
        server_id = self.config.get("selected_server_id")
        return self.server_status.get(server_id, "unknown")

    def primary_action(self) -> None:
        text = self.sender().text() if self.sender() else ""
        if text == "Cancelar":
            self.exit_or_cancel()
            return
        if text in {"Reparar", "Actualizar"}:
            self.startup_verify()
            return
        if self.stack.currentWidget() == self.addons_page:
            self.launch_game()
            return
        self.open_selected_server()

    def build_server_page(self) -> QWidget:
        page = BackgroundPage(None)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(22, 8, 8, 20)
        layout.setSpacing(10)

        top = QHBoxLayout()
        minimize = GlowIconButton("-", "#b8bec6", "#ffffff", width=32, height=22, point_size=13)
        minimize.clicked.connect(self.showMinimized)
        close = GlowIconButton("×", "#b8bec6", "#ffffff", width=24, height=22, point_size=13)
        close.clicked.connect(self.close)
        top.addStretch()
        top.addWidget(minimize)
        top.addWidget(close)
        layout.addLayout(top)

        panel = DarkParchmentPanel()
        panel.setFixedSize(430, 275)
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(36, 28, 36, 28)
        panel_layout.setSpacing(12)
        title = OutlinedLabel("SERVIDORES", 20, True)
        title.setStyleSheet(TITLE_STYLE)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setMinimumHeight(42)
        header = QHBoxLayout()
        refresh_servers = GlowIconButton("↻", "#d7dce2", "#ffffff")
        refresh_servers.setToolTip("Actualizar servidores")
        refresh_servers.clicked.connect(self.refresh_server_statuses)
        header.addStretch()
        header.addWidget(title, 1)
        header.addWidget(refresh_servers)
        self.server_rows_container = QWidget()
        self.server_rows_layout = QVBoxLayout(self.server_rows_container)
        self.server_rows_layout.setContentsMargins(0, 0, 0, 0)
        self.server_rows_layout.setSpacing(3)
        self.server_rows_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.server_scroll = QScrollArea()
        self.server_scroll.setWidgetResizable(True)
        self.server_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.server_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.server_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.server_scroll.setStyleSheet(SCROLL_STYLE)
        self.server_scroll.setWidget(self.server_rows_container)
        panel_layout.addLayout(header)
        panel_layout.addWidget(self.server_scroll)

        center = QHBoxLayout()
        center.addStretch()
        center.addWidget(panel)
        center.addStretch()
        layout.addLayout(center)

        layout.addStretch()

        buttons = QHBoxLayout()
        add_button = QPushButton("Añadir servidor")
        client_button = QPushButton("Carpeta del juego")
        select_button = QPushButton("Seleccionar")
        select_button.setStyleSheet(START_BUTTON_STYLE)
        add_button.clicked.connect(self.add_server)
        client_button.clicked.connect(self.choose_client_dir)
        select_button.clicked.connect(self.open_selected_server)
        buttons.addWidget(add_button)
        buttons.addWidget(client_button)
        buttons.addStretch()
        buttons.addWidget(select_button)
        layout.addLayout(buttons)
        return page

    def build_addons_page(self) -> QWidget:
        page = BackgroundPage(None)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 8, 8, 24)
        layout.setSpacing(10)
        top = QHBoxLayout()
        back = QPushButton("Servidores")
        back.clicked.connect(self.show_server_page)
        self.server_title = OutlinedLabel("", 18, True)
        self.server_title.setStyleSheet(TITLE_STYLE)
        self.server_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.server_title.setMinimumHeight(44)
        top.addWidget(back)
        minimize = GlowIconButton("-", "#b8bec6", "#ffffff", width=32, height=22, point_size=13)
        minimize.clicked.connect(self.showMinimized)
        maximize = GlowIconButton("□", "#b8bec6", "#ffffff", width=20, height=20, point_size=11)
        maximize.clicked.connect(self.toggle_maximize)
        close = GlowIconButton("×", "#b8bec6", "#ffffff", width=24, height=22, point_size=13)
        close.clicked.connect(self.close)
        top.addStretch()
        top.addWidget(self.server_title)
        top.addStretch()
        top.addWidget(minimize)
        top.addWidget(maximize)
        top.addWidget(close)

        middle = QHBoxLayout()
        middle.setSpacing(14)
        middle.addStretch(1)

        panel = DarkParchmentPanel()
        panel.setFixedSize(580, 350)
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(0, 0, 0, 18)
        panel_layout.setSpacing(8)

        addons_header_widget = QWidget()
        addons_header_widget.setStyleSheet(
            "QWidget { background: #000000; border-top-left-radius: 10px; border-top-right-radius: 10px; }"
        )
        addons_header = QHBoxLayout()
        addons_header_widget.setLayout(addons_header)
        addons_header.setContentsMargins(22, 3, 12, 3)
        addons_header.setSpacing(6)
        all_label = OutlinedLabel("seleccionar todos", 7, True)
        all_label.setMinimumHeight(24)
        all_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        addons_title = OutlinedLabel("ADDONS", 18, True)
        addons_title.setMinimumHeight(34)
        addons_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.all_addons_checkbox = AddonCheckBox()
        self.all_addons_checkbox.setToolTip("Marcar o desmarcar todos los addons")
        self.all_addons_checkbox.stateChanged.connect(self.toggle_all_addons)
        addons_header.addWidget(self.all_addons_checkbox, 0, Qt.AlignmentFlag.AlignVCenter)
        addons_header.addWidget(all_label, 0, Qt.AlignmentFlag.AlignVCenter)
        addons_header.addStretch()
        addons_header.addWidget(addons_title, 1)
        addons_header.addStretch()
        panel_layout.addWidget(addons_header_widget)

        self.addons_container = QWidget()
        self.addons_container.setObjectName("AddonsPanel")
        self.addons_container.setStyleSheet(
            parchment_style("QWidget#AddonsPanel")
            + """
            QWidget#AddonsPanel {
                background: transparent;
            }
            QCheckBox {
                color: #241304;
                min-height: 28px;
                padding: 8px 8px;
                spacing: 10px;
                font-size: 15px;
                font-weight: 650;
            }
            QCheckBox:hover {
                background: rgba(255, 239, 191, 0.45);
                border-radius: 5px;
            }
            QLabel {
                color: #241304;
                font-weight: 700;
            }
            """
        )
        self.addons_layout = QVBoxLayout(self.addons_container)
        self.addons_layout.setContentsMargins(16, 10, 18, 10)
        self.addons_layout.setSpacing(4)
        self.addons_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.addons_container)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet(SCROLL_STYLE)

        layout.addLayout(top)
        layout.addStretch(1)
        panel_layout.addWidget(scroll)
        middle.addWidget(panel)
        client_column = QVBoxLayout()
        client_column.setSpacing(8)
        self.client_panel = self.build_client_panel()
        client_column.addWidget(self.client_panel)
        self.client_wtf_buttons = QWidget()
        wtf_buttons = QHBoxLayout(self.client_wtf_buttons)
        wtf_buttons.setContentsMargins(0, 0, 0, 0)
        wtf_buttons.setSpacing(8)
        backup_button = QPushButton("Backup WTF")
        restore_button = QPushButton("Restaurar WTF")
        backup_button.clicked.connect(self.backup_wtf_action)
        restore_button.clicked.connect(self.restore_wtf_action)
        wtf_buttons.addWidget(backup_button)
        wtf_buttons.addWidget(restore_button)
        client_column.addWidget(self.client_wtf_buttons)
        middle.addLayout(client_column)
        middle.addStretch(1)
        layout.addLayout(middle)
        layout.addStretch(1)
        bottom_grid = QGridLayout()
        bottom_grid.setSpacing(7)
        addon_buttons = [
            ("Buscar", self.scan_installed_addons_action),
            ("Instalar addon", self.install_addon_action),
            ("Buscar addons", lambda checked=False: self.search_new_addons_action()),
            ("Buscar proveedor", self.search_selected_addon_provider_action),
            ("Actualizar addon", self.update_selected_addon_action),
            ("Actualizar verificables", self.update_all_verifiable_action),
            ("Abrir AddOns", self.open_client_addons_folder_action),
            ("Restaurar backup", self.restore_addon_backup_action),
        ]
        for index, (text, callback) in enumerate(addon_buttons):
            button = QPushButton(text)
            button.clicked.connect(callback)
            bottom_grid.addWidget(button, index // 4, index % 4)
        layout.addLayout(bottom_grid)
        layout.addLayout(self.build_progress_footer())
        return page

    def build_client_panel(self) -> QWidget:
        panel = DarkParchmentPanel()
        panel.setFixedSize(300, 350)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        title = OutlinedLabel("NOTICIAS", 16, True)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setMinimumHeight(34)
        layout.addWidget(title)

        self.news_container = QWidget()
        self.news_layout = QVBoxLayout(self.news_container)
        self.news_layout.setContentsMargins(0, 0, 0, 0)
        self.news_layout.setSpacing(7)
        self.news_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.news_placeholder = QLabel("Cargando noticias...")
        self.news_placeholder.setWordWrap(True)
        self.news_placeholder.setStyleSheet(
            "color: rgba(255,255,255,0.78); background: rgba(0,0,0,0.24); border-radius: 6px; padding: 8px; font-size: 11px;"
        )
        self.news_layout.addWidget(self.news_placeholder)
        self.news_layout.addStretch()

        news_scroll = QScrollArea()
        news_scroll.setWidgetResizable(True)
        news_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        news_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        news_scroll.setFrameShape(QFrame.Shape.NoFrame)
        news_scroll.setStyleSheet(SCROLL_STYLE)
        news_scroll.setWidget(self.news_container)
        layout.addWidget(news_scroll, 1)
        return panel

    def refresh_client_status(self) -> None:
        if not hasattr(self, "client_panel"):
            return
        is_ultimo = is_ultimowow_server(self.selected_server.data if self.selected_server else None)
        if hasattr(self, "client_panel"):
            self.client_panel.setVisible(is_ultimo)
        if hasattr(self, "client_wtf_buttons"):
            self.client_wtf_buttons.setVisible(is_ultimo)
        if not is_ultimo:
            return
        self.load_news_panel()

    def clear_news_panel(self) -> None:
        if not hasattr(self, "news_layout"):
            return
        while self.news_layout.count():
            item = self.news_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def load_news_panel(self) -> None:
        if not hasattr(self, "news_layout"):
            return
        if getattr(self, "news_loaded", False):
            return
        self.news_loaded = True
        self.clear_news_panel()
        loading = QLabel("Cargando noticias...")
        loading.setWordWrap(True)
        loading.setStyleSheet(
            "color: rgba(255,255,255,0.78); background: rgba(0,0,0,0.24); border-radius: 6px; padding: 8px; font-size: 11px;"
        )
        self.news_layout.addWidget(loading)
        QApplication.processEvents()
        try:
            news = fetch_ultimowow_news(limit=10)
        except Exception as exc:
            loading.setText(f"No se pudieron cargar noticias.\n{exc}")
            return
        self.clear_news_panel()
        if not news:
            empty = QLabel("No hay noticias disponibles.")
            empty.setWordWrap(True)
            empty.setStyleSheet(
                "color: rgba(255,255,255,0.78); background: rgba(0,0,0,0.24); border-radius: 6px; padding: 8px; font-size: 11px;"
            )
            self.news_layout.addWidget(empty)
        else:
            for item in news:
                self.news_layout.addWidget(NewsItemWidget(item))
        self.news_layout.addStretch()

    def verify_client_action(self) -> None:
        if not is_ultimowow_server(self.selected_server.data if self.selected_server else None):
            QMessageBox.information(self, "UltimoWoW", "Esta verificación solo se usa con el servidor UltimoWoW.")
            return
        client_dir = client_root(self.config)
        ok, missing, empty = validate_client_files(client_dir)
        self.refresh_client_status()
        if ok:
            QMessageBox.information(self, "Cliente verificado", "Todos los archivos base están presentes.")
            self.set_progress(100, "Cliente verificado", "ready")
            return
        details = []
        if missing:
            details.append("Faltan:\n" + "\n".join(missing))
        if empty:
            details.append("Archivos vacíos:\n" + "\n".join(empty))
        QMessageBox.warning(
            self,
            "Aviso de cliente modificado",
            "\n\n".join(details)
            + "\n\nNo se va a reparar ni modificar nada automáticamente. Puede ser normal si usas un cliente modificado.",
        )
        self.set_progress(100, "Aviso de cliente modificado", "warning")

    def show_news(self) -> None:
        if not is_ultimowow_server(self.selected_server.data if self.selected_server else None):
            QMessageBox.information(self, "UltimoWoW", "Las noticias integradas solo corresponden a UltimoWoW.")
            return
        self.set_progress(20, "Cargando noticias...", "warning")
        QApplication.processEvents()
        try:
            news = fetch_ultimowow_news()
        except Exception as exc:
            self.set_progress(100, "No se pudieron cargar noticias", "error")
            QMessageBox.warning(self, "Noticias", str(exc))
            return
        if not news:
            self.set_progress(100, "Sin noticias", "warning")
            QMessageBox.information(self, "Noticias", "No hay noticias disponibles.")
            return
        lines = []
        for item in news:
            title = html.unescape(str(item.get("title", "Sin titulo")))
            date = html.unescape(str(item.get("date", "")))
            content = re.sub(r"<[^>]+>", " ", html.unescape(str(item.get("content", ""))))
            content = re.sub(r"\s+", " ", content).strip()
            lines.append(f"{date}\n{title}\n{content[:220]}")
        QMessageBox.information(self, "Noticias UltimoWoW", "\n\n".join(lines))
        self.set_progress(100, "Noticias cargadas", "ready")

    def backup_wtf_action(self) -> None:
        if not is_ultimowow_server(self.selected_server.data if self.selected_server else None):
            QMessageBox.information(self, "UltimoWoW", "Esta herramienta solo está activa para UltimoWoW.")
            return
        if is_wow_running():
            QMessageBox.warning(self, "WoW abierto", "Cierra WoW antes de crear backups de WTF.")
            return
        try:
            backup = backup_wtf(client_root(self.config))
        except Exception as exc:
            QMessageBox.warning(self, "Backup WTF", str(exc))
            self.set_progress(100, "No se pudo crear backup WTF", "error")
            return
        self.refresh_client_status()
        self.set_progress(100, "Backup WTF creado", "ready")
        QMessageBox.information(self, "Backup WTF", f"Backup creado:\n{backup}")

    def restore_wtf_action(self) -> None:
        if not is_ultimowow_server(self.selected_server.data if self.selected_server else None):
            QMessageBox.information(self, "UltimoWoW", "Esta herramienta solo está activa para UltimoWoW.")
            return
        if is_wow_running():
            QMessageBox.warning(self, "WoW abierto", "Cierra WoW antes de restaurar WTF.")
            return
        backups = list_wtf_backups()
        if not backups:
            QMessageBox.information(self, "Restaurar WTF", "No hay backups WTF guardados.")
            return
        answer = QMessageBox.question(
            self,
            "Restaurar WTF",
            f"Se restaurará el backup más reciente:\n{backups[0].name}\n\nEsto reemplazará la carpeta WTF actual.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            restored = restore_latest_wtf(client_root(self.config))
        except Exception as exc:
            QMessageBox.warning(self, "Restaurar WTF", str(exc))
            self.set_progress(100, "No se pudo restaurar WTF", "error")
            return
        self.refresh_client_status()
        self.set_progress(100, "WTF restaurado", "ready")
        QMessageBox.information(self, "Restaurar WTF", f"Restaurado:\n{restored.name}")

    def toggle_client_addons_action(self) -> None:
        if not is_ultimowow_server(self.selected_server.data if self.selected_server else None):
            QMessageBox.information(self, "UltimoWoW", "Esta herramienta solo está activa para UltimoWoW.")
            return
        if is_wow_running():
            QMessageBox.warning(self, "WoW abierto", "Cierra WoW antes de activar o desactivar la carpeta AddOns.")
            return
        try:
            message = toggle_client_addons(client_root(self.config))
        except Exception as exc:
            QMessageBox.warning(self, "Addons del cliente", str(exc))
            return
        self.set_progress(100, message, "ready")
        QMessageBox.information(self, "Addons del cliente", message)

    def open_screenshots_action(self) -> None:
        if not is_ultimowow_server(self.selected_server.data if self.selected_server else None):
            QMessageBox.information(self, "UltimoWoW", "Esta herramienta solo está activa para UltimoWoW.")
            return
        folder = screenshots_dir(client_root(self.config))
        folder.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))
        self.refresh_client_status()

    def clear_screenshots_action(self) -> None:
        if not is_ultimowow_server(self.selected_server.data if self.selected_server else None):
            QMessageBox.information(self, "UltimoWoW", "Esta herramienta solo está activa para UltimoWoW.")
            return
        client_dir = client_root(self.config)
        folder = screenshots_dir(client_dir)
        count = screenshots_count(client_dir)
        if count == 0:
            QMessageBox.information(self, "Capturas", "No hay capturas para borrar.")
            return
        answer = QMessageBox.question(
            self,
            "Borrar capturas",
            f"¿Borrar {count} capturas de pantalla?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        for path in folder.iterdir():
            if path.is_file():
                path.unlink()
        self.refresh_client_status()
        self.set_progress(100, "Capturas borradas", "ready")

    def set_window_mode_action(self, mode: str) -> None:
        if not is_ultimowow_server(self.selected_server.data if self.selected_server else None):
            QMessageBox.information(self, "UltimoWoW", "Esta herramienta solo está activa para UltimoWoW.")
            return
        if is_wow_running():
            QMessageBox.warning(self, "WoW abierto", "Cierra WoW antes de cambiar el modo de pantalla.")
            return
        try:
            set_window_mode(client_root(self.config), mode)
        except Exception as exc:
            QMessageBox.warning(self, "Modo de pantalla", str(exc))
            return
        self.config["window_mode"] = mode
        save_config(self.config)
        self.refresh_client_status()
        label = "ventana" if mode == "windowed" else "pantalla completa"
        self.set_progress(100, f"Modo {label} guardado", "ready")

    def diagnose_errors_action(self) -> None:
        if not is_ultimowow_server(self.selected_server.data if self.selected_server else None):
            QMessageBox.information(self, "UltimoWoW", "Esta herramienta solo está activa para UltimoWoW.")
            return
        title, detail = diagnose_error_log(client_root(self.config))
        box = QMessageBox(self)
        box.setWindowTitle("Diagnóstico de errores")
        box.setText(title)
        if detail:
            box.setDetailedText(detail)
        box.exec()

    def refresh_servers(self) -> None:
        while self.server_rows_layout.count():
            item = self.server_rows_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        self.server_rows.clear()
        selected_id = self.config.get("selected_server_id")
        for server in self.config["servers"]:
            status = self.server_status.get(server["id"], "unknown")
            row = ServerRow(
                server,
                server["id"] == selected_id,
                status,
                {"select": self.select_server, "delete": self.delete_server},
            )
            self.server_rows[server["id"]] = row
            self.server_rows_layout.addWidget(row)
        if not self.config.get("servers"):
            empty = OutlinedLabel("Sin servidores todavía.", 9, True)
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
            empty.setMinimumHeight(48)
            self.server_rows_layout.addWidget(empty)
        self.server_rows_layout.addStretch()
        if not self.is_busy:
            self.set_primary_enabled(self.current_server_status() == "online", "Iniciar")

    def select_server(self, server_id: str) -> None:
        if self.config.get("selected_server_id") == server_id:
            return
        self.config["selected_server_id"] = server_id
        save_config(self.config)
        self.refresh_servers()

    def refresh_server_statuses(self) -> None:
        self.is_busy = True
        self.set_busy_buttons(True)
        self.set_primary_enabled(False, "Iniciar")
        self.set_progress(15, "Actualizando servidores...", "warning")
        for server in self.config["servers"]:
            self.server_status[server["id"]] = "checking"
        self.refresh_servers()
        total = max(len(self.config["servers"]), 1)
        for index, server in enumerate(self.config["servers"], start=1):
            self.set_progress(15 + int(index / total * 75), f"Comprobando {server.get('name', 'Servidor')}...", "warning")
            QApplication.processEvents()
            status = tcp_online(server.get("realmlist", ""))
            self.server_status[server["id"]] = "online" if status is True else "offline" if status is False else "unknown"
        self.is_busy = False
        self.set_busy_buttons(False)
        if self.current_server_status() == "online":
            self.set_progress(100, "Servidores actualizados", "ready")
            self.set_primary_enabled(True, "Iniciar")
        else:
            self.set_progress(100, "Servidor seleccionado no disponible", "error")
            self.set_primary_enabled(False, "Iniciar")
        self.refresh_servers()

    def delete_server(self, server_id: str) -> None:
        if len(self.config["servers"]) <= 1:
            QMessageBox.warning(self, "No se puede borrar", "Debe quedar al menos un servidor.")
            return
        server = next((srv for srv in self.config["servers"] if srv["id"] == server_id), None)
        if server is None:
            return
        answer = QMessageBox.question(
            self,
            "Eliminar servidor",
            f"¿Eliminar {server.get('name', 'Servidor')}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self.config["servers"] = [srv for srv in self.config["servers"] if srv["id"] != server_id]
        self.server_status.pop(server_id, None)
        if self.config.get("selected_server_id") == server_id:
            self.config["selected_server_id"] = self.config["servers"][0]["id"]
        save_config(self.config)
        self.refresh_servers()

    def choose_client_dir(self) -> None:
        current = Path(self.config["client_dir"]).expanduser()
        start = current if current.is_dir() else Path.home()
        chosen = QFileDialog.getExistingDirectory(
            self,
            "Selecciona la carpeta del juego (la que contiene Wow.exe)",
            str(start),
        )
        if not chosen:
            return
        client_dir = Path(chosen)
        self.config["client_dir"] = chosen
        save_config(self.config)
        message = f"Carpeta del juego guardada:\n{chosen}"
        if find_wow_exe(client_dir) is None:
            message += "\n\nNo se encontró Wow.exe dentro. Revisa la carpeta."
        self.set_progress(100, "Carpeta del juego guardada", "ready")
        QMessageBox.information(self, "Carpeta del juego", message)
        self.refresh_client_status()

    def add_server(self) -> None:
        dialog = AddServerDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            server = dialog.server()
            ids = {srv["id"] for srv in self.config["servers"]}
            base_id = server["id"]
            counter = 2
            while server["id"] in ids:
                server["id"] = f"{base_id}-{counter}"
                counter += 1
            self.config["servers"].append(server)
            if not self.config.get("selected_server_id"):
                self.config["selected_server_id"] = server["id"]
            save_config(self.config)
            self.refresh_servers()

    def open_selected_server(self) -> None:
        selected_id = self.config.get("selected_server_id")
        if self.server_status.get(selected_id, "unknown") != "online":
            return
        index = next(
            (idx for idx, server in enumerate(self.config["servers"]) if server["id"] == selected_id),
            0,
        )
        self.selected_server = ServerRef(index=index, data=self.config["servers"][index])
        self.setWindowTitle("LWoW Launcher")
        self.server_title.setText(self.selected_server.data["name"])
        self.setMinimumSize(820, 520)
        self.resize(980, 620)
        self.center_on_screen()
        self.stack.setCurrentWidget(self.addons_page)
        self.refresh_addons()
        self.refresh_client_status()
        self.startup_verify()

    def show_server_page(self) -> None:
        self.setWindowTitle("LWoW Servidores")
        self.setMinimumSize(460, 390)
        self.resize(500, 430)
        self.center_on_screen()
        self.stack.setCurrentWidget(self.server_page)

    def refresh_addons(self) -> None:
        while self.addons_layout.count():
            item = self.addons_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        self.addon_rows.clear()

        if self.selected_server is None:
            return
        self.installed_addons = scan_installed_addons(client_root(self.config))
        installed_ids = {addon["id"] for addon in self.installed_addons}
        if self.selected_installed_addon_id not in installed_ids:
            self.selected_installed_addon_id = self.installed_addons[0]["id"] if self.installed_addons else None
        if not self.installed_addons:
            label = OutlinedLabel("No hay addons instalados en Interface/AddOns.", 9, True)
            self.addons_layout.addWidget(label)
        if hasattr(self, "all_addons_checkbox"):
            selectable_addons = [addon for addon in self.installed_addons if addon.get("dependencyState") != "error"]
            self.all_addons_checkbox.blockSignals(True)
            self.all_addons_checkbox.setChecked(bool(selectable_addons) and all(addon.get("enabled") for addon in selectable_addons))
            self.all_addons_checkbox.blockSignals(False)
        for addon in self.installed_addons:
            addon["updateState"] = self.addon_update_state.get(addon["id"], addon.get("updateState", "unknown"))
            row = InstalledAddonRow(
                addon,
                addon["id"] == self.selected_installed_addon_id,
                {
                    "select": self.select_installed_addon,
                    "toggle": self.toggle_addon_by_id,
                    "delete": self.delete_installed_addon_by_id,
                    "update": self.update_addon_by_id,
                    "dependencies": self.show_addon_dependencies_by_id,
                    "compatibility": self.show_addon_compatibility_by_id,
                },
            )
            self.addons_layout.addWidget(row)
        self.addons_layout.addStretch()

    def select_installed_addon(self, addon_id: str) -> None:
        self.selected_installed_addon_id = addon_id
        self.refresh_addons()

    def selected_installed_addon(self) -> dict | None:
        for addon in self.installed_addons:
            if addon["id"] == self.selected_installed_addon_id:
                return addon
        return None

    def installed_addon_by_id(self, addon_id: str) -> dict | None:
        for addon in self.installed_addons:
            if addon["id"] == addon_id:
                return addon
        self.installed_addons = scan_installed_addons(client_root(self.config))
        for addon in self.installed_addons:
            if addon["id"] == addon_id:
                return addon
        return None

    def scan_installed_addons_action(self) -> None:
        self.refresh_addons()
        count = len(self.installed_addons)
        self.set_progress(100, f"Addons detectados: {count}", "ready")

    def install_addon_action(self) -> None:
        dialog = AddAddonsDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        url = dialog.text()
        archive_paths = dialog.archive_paths()
        if not url and not archive_paths:
            return
        self.set_progress(12, "Instalando addon...", "warning")
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            installed: list[str] = []
            if url:
                installed.extend(install_addon_url_to_client(client_root(self.config), url))
            for archive_path in archive_paths:
                installed.extend(install_addon_archive_to_client(client_root(self.config), archive_path))
        except Exception as exc:
            self.set_progress(100, "Error instalando addon", "error")
            QMessageBox.critical(self, "No se pudo instalar", str(exc))
            return
        finally:
            QApplication.restoreOverrideCursor()
        self.refresh_addons()
        self.set_progress(100, "Addon instalado", "ready")
        QMessageBox.information(self, "Addon instalado", "\n".join(sorted(set(installed))) or "Instalado.")

    def search_new_addons_action(self, initial_query: str = "", exact_name: bool = False) -> None:
        if not isinstance(initial_query, str):
            initial_query = ""
        dialog = SearchAddonsDialog(self, initial_query, exact_name)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        repo = dialog.selected_repo
        self.set_progress(15, f"Preparando {repo}...", "warning")
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            remote = ADDON_PROVIDERS["github"].check_latest_version({"type": "github", "repo": repo})
            if remote.status != "ok" or not remote.download_url:
                raise RuntimeError("El repositorio no tiene release o tag descargable.")
            installed = install_addon_url_to_client(client_root(self.config), remote.download_url)
            for folder in installed:
                addon = {"id": addon_id_from_name(folder), "folder": folder, "title": folder}
                upsert_addon_provider(addon, {"type": "github", "repo": repo}, remote)
        except Exception as exc:
            self.set_progress(100, "Error instalando addon", "error")
            QMessageBox.critical(self, "No se pudo instalar", str(exc))
            return
        finally:
            QApplication.restoreOverrideCursor()
        self.refresh_addons()
        self.set_progress(100, "Addon instalado", "ready")
        QMessageBox.information(self, "Addon instalado", "\n".join(sorted(set(installed))) or repo)

    def update_selected_addon_action(self) -> None:
        addon = self.selected_installed_addon()
        self.update_addon(addon)

    def show_addon_dependencies_by_id(self, addon_id: str) -> None:
        addon = self.installed_addon_by_id(addon_id)
        if addon is None:
            return
        missing = addon.get("missingRequiredDeps", [])
        disabled = addon.get("disabledRequiredDeps", [])
        optional = addon.get("missingOptionalDeps", [])
        if not missing and not disabled:
            QMessageBox.information(self, "Dependencias", "No faltan dependencias obligatorias.")
            return
        details = []
        if missing:
            details.append("Faltan dependencias obligatorias:\n" + "\n".join(f"- {item}" for item in missing))
        if disabled:
            details.append("Dependencias obligatorias desactivadas:\n" + "\n".join(f"- {item}" for item in disabled))
        if optional:
            details.append("Dependencias opcionales no instaladas:\n" + "\n".join(f"- {item}" for item in optional[:8]))
        text = "\n\n".join(details)
        buttons = QMessageBox.StandardButton.Ok
        if missing:
            buttons |= QMessageBox.StandardButton.Yes
        answer = QMessageBox.question(
            self,
            "Dependencias del addon",
            text + ("\n\n¿Buscar una coincidencia exacta para la primera dependencia faltante?" if missing else ""),
            buttons,
            QMessageBox.StandardButton.Ok,
        )
        if missing and answer == QMessageBox.StandardButton.Yes:
            self.search_new_addons_action(missing[0], exact_name=True)

    def show_addon_compatibility_by_id(self, addon_id: str) -> None:
        addon = self.installed_addon_by_id(addon_id)
        if addon is None:
            return
        interface = addon.get("interface") or "no declarada"
        if addon.get("compatibilityState") == "unknown":
            message = (
                f"{addon.get('title') or addon.get('folder')} no declara una versión Interface clara en su .toc.\n\n"
                f"Versión esperada para WotLK 3.3.5a: {TARGET_INTERFACE}\n"
                f"Interface detectada: {interface}\n\n"
                "Puede funcionar, pero el launcher no puede confirmarlo automáticamente."
            )
        else:
            message = (
                f"{addon.get('title') or addon.get('folder')} parece no ser compatible con este cliente.\n\n"
                f"Versión esperada para WotLK 3.3.5a: {TARGET_INTERFACE}\n"
                f"Interface detectada: {interface}\n\n"
                "Puedes mantenerlo instalado, pero es más probable que cause errores o no cargue correctamente."
            )
        QMessageBox.warning(self, "Compatibilidad del addon", message)

    def search_selected_addon_provider_action(self) -> None:
        addon = self.selected_installed_addon()
        if addon is None:
            QMessageBox.information(self, "Buscar proveedor", "Selecciona un addon primero.")
            return
        query = re.sub(r"\|c[0-9a-fA-F]{8}|\|r", "", addon.get("title") or addon.get("folder", ""))
        query = re.sub(r"[^A-Za-z0-9 _.-]+", " ", query).strip() or addon.get("folder", "")
        self.set_progress(20, f"Buscando {query} en GitHub...", "warning")
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            github = ADDON_PROVIDERS["github"]
            results = github.search(query)
        except Exception as exc:
            QApplication.restoreOverrideCursor()
            self.set_progress(100, "Error consultando proveedor", "error")
            QMessageBox.warning(self, "Buscar proveedor", str(exc))
            return
        finally:
            if QApplication.overrideCursor() is not None:
                QApplication.restoreOverrideCursor()
        if not results:
            self.set_progress(100, "Sin resultados en GitHub", "error")
            QMessageBox.information(self, "Buscar proveedor", "No se encontraron proyectos fiables por API.")
            return
        best = results[0]
        preview = "\n".join(
            f"- {item.get('full_name', item.get('name', 'Repositorio'))}: {item.get('description') or 'sin descripción'}"
            for item in results[:5]
        )
        repo = str(best.get("full_name") or "")
        info = ADDON_PROVIDERS["github"].get_addon_information({"type": "github", "repo": repo})
        answer = QMessageBox.question(
            self,
            "Vincular proveedor",
            "Se usará el primer resultado de GitHub para comprobar actualizaciones.\n\n"
            f"Addon local: {addon.get('title') or addon.get('folder')}\n"
            f"Repositorio elegido: {repo}\n\n"
            f"Resultados encontrados:\n{preview}\n\n"
            "¿Vincular este repositorio?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            self.set_progress(100, "Búsqueda cancelada", "warning")
            return
        upsert_addon_provider(addon, {"type": "github", "repo": repo}, info)
        checked = check_addon_remote(addon)
        self.addon_update_state[checked["id"]] = checked.get("updateState", "unknown")
        self.refresh_addons()
        state = checked.get("updateState", "unknown")
        if state == "available":
            self.set_progress(100, "Proveedor vinculado: actualización disponible", "ready")
        elif state == "current":
            self.set_progress(100, "Proveedor vinculado: addon actualizado", "ready")
        else:
            self.set_progress(100, "Proveedor vinculado", "ready")

    def update_addon_by_id(self, addon_id: str) -> None:
        self.update_addon(self.installed_addon_by_id(addon_id))

    def update_addon(self, addon: dict | None) -> None:
        if addon is None:
            QMessageBox.information(self, "Actualizar addon", "Selecciona un addon primero.")
            return
        addon = check_addon_remote(addon)
        self.addon_update_state[addon["id"]] = addon.get("updateState", "unknown")
        if addon.get("updateState") == "manual":
            QMessageBox.information(self, "Actualizar addon", "Este addon no tiene fuente verificable. Actualización manual.")
            self.refresh_addons()
            return
        if addon.get("updateState") != "available":
            QMessageBox.information(self, "Actualizar addon", "No se detectó una versión nueva verificable.")
            self.refresh_addons()
            return
        answer = QMessageBox.question(
            self,
            "Actualizar addon",
            f"Actualizar {addon.get('title')} a {addon.get('remoteVersion')}?\nSe creará backup antes de sobrescribir.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            install_addon_url_to_client(client_root(self.config), addon["remoteDownloadUrl"])
        except Exception as exc:
            try:
                restore_latest_addon_backup(client_root(self.config))
                restore_note = "\nSe restauró el backup de addon más reciente."
            except Exception as restore_exc:
                restore_note = f"\nNo se pudo restaurar backup automáticamente: {restore_exc}"
            QMessageBox.critical(self, "Actualizar addon", str(exc))
            addon_log(f"update failed {addon.get('folder')}: {exc}{restore_note}")
            self.set_progress(100, "Error actualizando addon", "error")
            QMessageBox.warning(self, "Restauración de backup", restore_note.strip())
            return
        self.refresh_addons()
        self.set_progress(100, "Addon actualizado", "ready")

    def update_all_verifiable_action(self) -> None:
        self.set_progress(10, "Comprobando addons verificables...", "warning")
        QApplication.processEvents()
        updated = []
        skipped = []
        for addon in scan_installed_addons(client_root(self.config)):
            checked = check_addon_remote(addon)
            self.addon_update_state[checked["id"]] = checked.get("updateState", "unknown")
            if checked.get("updateState") == "available" and checked.get("remoteDownloadUrl"):
                try:
                    install_addon_url_to_client(client_root(self.config), checked["remoteDownloadUrl"])
                    updated.append(checked.get("title", checked["id"]))
                except Exception as exc:
                    try:
                        restore_latest_addon_backup(client_root(self.config))
                    except Exception as restore_exc:
                        addon_log(f"auto restore failed after update-all error: {restore_exc}")
                    skipped.append(f"{checked.get('title', checked['id'])}: {exc}")
            else:
                skipped.append(checked.get("title", checked["id"]))
        self.refresh_addons()
        self.set_progress(100, f"Actualizados: {len(updated)}", "ready")
        QMessageBox.information(
            self,
            "Actualizar verificables",
            "Actualizados:\n"
            + ("\n".join(updated) if updated else "Ninguno")
            + "\n\nOmitidos/manuales:\n"
            + ("\n".join(skipped[:20]) if skipped else "Ninguno"),
        )

    def toggle_selected_addon_action(self) -> None:
        addon = self.selected_installed_addon()
        self.toggle_installed_addon_ui(addon)

    def toggle_addon_by_id(self, addon_id: str) -> None:
        self.toggle_installed_addon_ui(self.installed_addon_by_id(addon_id))

    def toggle_installed_addon_ui(self, addon: dict | None) -> None:
        if addon is None:
            QMessageBox.information(self, "Activar/desactivar", "Selecciona un addon primero.")
            return
        if addon.get("dependencyState") == "error" and not addon.get("enabled"):
            QMessageBox.warning(
                self,
                "Dependencias pendientes",
                "No se puede activar este addon mientras falten dependencias obligatorias.",
            )
            self.refresh_addons()
            return
        try:
            if addon.get("libraryOnly") and not addon.get("enabled"):
                message = activate_library_addon(client_root(self.config), addon)
            else:
                message = toggle_installed_addon(addon)
        except Exception as exc:
            QMessageBox.warning(self, "Activar/desactivar", str(exc))
            return
        self.refresh_addons()
        self.set_progress(100, message, "ready")

    def delete_installed_addon_by_id(self, addon_id: str) -> None:
        addon = self.installed_addon_by_id(addon_id)
        if addon is None:
            return
        answer = QMessageBox.question(
            self,
            "Borrar addon",
            f"¿Borrar {addon.get('title') or addon.get('folder')}?\nSe creará backup antes de borrar.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            self.delete_installed_addon(addon)
        except Exception as exc:
            QMessageBox.warning(self, "Borrar addon", str(exc))
            return
        self.refresh_addons()
        self.set_progress(100, "Addon borrado con backup", "ready")

    def delete_installed_addon(self, addon: dict) -> None:
        path = Path(addon["path"])
        if not path.exists():
            raise RuntimeError("La carpeta del addon ya no existe.")
        addons_root = game_addons_dir(client_root(self.config))
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_client_addon_folder(addons_root, strip_disabled_name(path.name), stamp)
        if path.is_symlink() or path.is_file():
            path.unlink()
        else:
            shutil.rmtree(path)
        addon_log(f"deleted {path} after backup {stamp}")

    def open_client_addons_folder_action(self) -> None:
        folder = game_addons_dir(client_root(self.config))
        folder.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))

    def restore_addon_backup_action(self) -> None:
        answer = QMessageBox.question(
            self,
            "Restaurar backup",
            "Se restaurará el backup de addon más reciente. ¿Continuar?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            backup = restore_latest_addon_backup(client_root(self.config))
        except Exception as exc:
            QMessageBox.warning(self, "Restaurar backup", str(exc))
            return
        self.refresh_addons()
        self.set_progress(100, "Backup de addon restaurado", "ready")
        QMessageBox.information(self, "Restaurar backup", f"Restaurado:\n{backup}")

    def toggle_all_addons(self) -> None:
        if self.selected_server is None:
            return
        addons = scan_installed_addons(client_root(self.config))
        checked = self.all_addons_checkbox.isChecked()
        for addon in addons:
            if addon.get("dependencyState") == "error":
                continue
            if bool(addon.get("enabled")) != checked:
                try:
                    if addon.get("libraryOnly") and checked:
                        activate_library_addon(client_root(self.config), addon)
                    else:
                        toggle_installed_addon(addon)
                except Exception as exc:
                    addon_log(f"toggle-all failed {addon.get('folder')}: {exc}")
        self.refresh_addons()
        active = [addon["folder"] for addon in scan_installed_addons(client_root(self.config)) if addon.get("enabled")]
        self.selected_server.data["enabled_addons"] = active
        self.config["servers"][self.selected_server.index] = self.selected_server.data
        save_config(self.config)

    def toggle_addon(self, addon: str, checked: bool) -> None:
        if self.selected_server is None:
            return
        enabled = set(self.selected_server.data.get("enabled_addons", []))
        if checked:
            enabled.add(addon)
        else:
            enabled.discard(addon)
        self.selected_server.data["enabled_addons"] = sorted(enabled, key=str.casefold)
        self.config["servers"][self.selected_server.index] = self.selected_server.data
        save_config(self.config)
        if hasattr(self, "all_addons_checkbox"):
            addons = list_library_addons()
            self.all_addons_checkbox.blockSignals(True)
            self.all_addons_checkbox.setChecked(bool(addons) and all(name in enabled for name in addons))
            self.all_addons_checkbox.blockSignals(False)

    def delete_addon(self, addon: str) -> None:
        answer = QMessageBox.question(
            self,
            "Eliminar addon",
            f"¿Eliminar {addon} de la biblioteca global?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        target = ADDONS_LIBRARY / addon
        if target.exists():
            shutil.rmtree(target)
        meta = load_addons_meta()
        meta.pop(addon, None)
        save_addons_meta(meta)
        for server in self.config["servers"]:
            server["enabled_addons"] = [name for name in server.get("enabled_addons", []) if name != addon]
        save_config(self.config)
        self.refresh_addons()

    def update_single_addon(self, addon: str) -> None:
        self.set_progress(20, f"Actualizando {addon}...", "warning")
        ok = update_addon(addon)
        if ok:
            self.addon_update_state[addon] = "current"
            self.set_progress(100, f"{addon} actualizado", "ready")
        else:
            self.set_progress(100, f"No se pudo actualizar {addon}", "error")
        self.refresh_addons()

    def save_addon_selection(self) -> None:
        if self.selected_server is None:
            return
        enabled = [addon["folder"] for addon in scan_installed_addons(client_root(self.config)) if addon.get("enabled")]
        self.selected_server.data["enabled_addons"] = enabled
        self.config["servers"][self.selected_server.index] = self.selected_server.data
        save_config(self.config)

    def add_addons(self) -> None:
        dialog = AddAddonsDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        url = dialog.text()
        archive_paths = dialog.archive_paths()
        if not url and not archive_paths:
            return
        self.set_progress(12, "Añadiendo addons...", "warning")
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            installed: list[str] = []
            if url:
                self.set_progress(24, "Descargando addon...", "warning")
                installed.extend(download_addon(url))
            if archive_paths:
                self.set_progress(54, "Extrayendo archivos...", "warning")
                installed.extend(install_addon_archives(archive_paths))
            installed = sorted(set(installed), key=str.casefold)
        except Exception as exc:
            self.set_progress(100, "Error añadiendo addons", "error")
            QMessageBox.critical(self, "No se pudo instalar", str(exc))
            return
        finally:
            QApplication.restoreOverrideCursor()
        if not installed:
            self.set_progress(100, "No se detectaron addons", "error")
            QMessageBox.warning(
                self,
                "Sin addons detectados",
                "No se encontraron carpetas con archivo .toc.",
            )
        else:
            self.set_progress(100, "Addons instalados", "ready")
            QMessageBox.information(self, "Addons instalados", "\n".join(installed))
        self.refresh_addons()

    def launch_game(self) -> None:
        if self.selected_server is None:
            return
        self.save_addon_selection()
        client_dir = Path(self.config["client_dir"]).expanduser()
        wineprefix = Path(self.config["wineprefix"]).expanduser()
        wow_exe = find_wow_exe(client_dir)
        if wow_exe is None:
            QMessageBox.critical(self, "No se encontró Wow.exe", str(client_dir))
            return
        try:
            write_realmlist(client_dir, self.selected_server.data)
            self.config["window_mode"] = "fullscreen"
            save_config(self.config)
            apply_safe_wine_settings(client_dir, "fullscreen")
            apply_addon_profile(client_dir, self.selected_server.data.get("enabled_addons", []))
        except Exception as exc:
            QMessageBox.critical(self, "No se pudo preparar el cliente", str(exc))
            return

        env = os.environ.copy()
        env["WINEPREFIX"] = str(wineprefix)
        env["WINEDEBUG"] = "-all"
        env["WINEDLLOVERRIDES"] = env.get(
            "WINEDLLOVERRIDES", "dxgi,d3d9,d3d10,d3d10core,d3d11=b"
        )
        try:
            subprocess.Popen(["wine", str(wow_exe)], cwd=str(wow_exe.parent), env=env)
        except Exception as exc:
            QMessageBox.critical(self, "No se pudo arrancar Wine", str(exc))
            return
        self.set_progress(100, f"Arrancado: {self.selected_server.data['name']}", "ready")


def main() -> int:
    # En Plasma Wayland, Qt/Wayland puede ignorar mascaras de ventanas sin marco.
    # XWayland respeta mejor el recorte redondeado de este launcher.
    os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
    app = QApplication(sys.argv)
    app.setApplicationName("LWoW Launcher")
    app.setApplicationDisplayName("LWoW Launcher")
    app.setDesktopFileName("lwow-launcher")
    icon = QIcon.fromTheme("lwow-launcher")
    if not icon.isNull():
        app.setWindowIcon(icon)
    app.setOrganizationName("LWoW")
    window = LauncherWindow()
    window.show()
    QTimer.singleShot(0, window.center_on_screen)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
