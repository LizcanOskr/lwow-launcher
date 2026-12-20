Name:           lwow-launcher
Version:        0.1.0
Release:        1%{?dist}
Summary:        Lanzador Linux para servidores y addons de World of Warcraft 3.3.5a
License:        MIT
URL:            https://github.com/LizcanOskr/lwow-launcher
BuildArch:      noarch

Requires:       python3
Requires:       python3-pyqt6
Recommends:     wine
Recommends:     git
Recommends:      p7zip
Recommends:      unrar

Source0:        lwow-launcher-0.1.0.tar.gz

%description
LWoW Launcher es un lanzador escrito en Python y PyQt6 pensado para jugar a World of
Warcraft 3.3.5a en Linux a traves de Wine. Permite gestionar varios servidores con su
realmlist, aplicar perfiles de addons por servidor, instalar addons desde GitHub o
archivos ZIP/RAR, crear y restaurar backups de WTF y addons, y mostrar noticias del
servidor UltimoWoW cuando se usa ese servidor.

El paquete no incluye el juego, ni cliente alguno, ni configuraciones personales: cada
usuario debe usar su propia copia del cliente y elegir su carpeta desde la interfaz.

%prep
%setup -n lwow-launcher-0.1.0

%build
# Aplicacion Python: nada que compilar.

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}%{_datadir}/lwow-launcher/assets
mkdir -p %{buildroot}%{_bindir}
mkdir -p %{buildroot}%{_datadir}/applications
mkdir -p %{buildroot}%{_datadir}/icons/hicolor/scalable/apps

install -m 0755 lwow-launcher.py %{buildroot}%{_datadir}/lwow-launcher/lwow-launcher.py
install -m 0644 assets/README.md %{buildroot}%{_datadir}/lwow-launcher/assets/README.md

cat << 'BIN_EOF' > %{buildroot}%{_bindir}/lwow-launcher
#!/bin/bash
exec /usr/bin/python3 %{_datadir}/lwow-launcher/lwow-launcher.py "$@"
BIN_EOF
chmod 0755 %{buildroot}%{_bindir}/lwow-launcher

cat << 'DESK_EOF' > %{buildroot}%{_datadir}/applications/lwow-launcher.desktop
[Desktop Entry]
Type=Application
Name=LWoW Launcher
GenericName=Launcher de World of Warcraft 3.3.5a
Comment=Gestiona servidores y addons para WoW 3.3.5a con Wine
Exec=/usr/bin/lwow-launcher
Icon=lwow-launcher
Terminal=false
Categories=Game;RolePlaying;
Keywords=WoW;World of Warcraft;WotLK;3.3.5a;Addons;Wine;
StartupNotify=true
StartupWMClass=lwow-launcher.py
DESK_EOF

install -m 0644 packaging/lwow-launcher.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/lwow-launcher.svg

%files
%license LICENSE
%{_bindir}/lwow-launcher
%{_datadir}/lwow-launcher/lwow-launcher.py
%{_datadir}/lwow-launcher/assets/README.md
%{_datadir}/applications/lwow-launcher.desktop
%{_datadir}/icons/hicolor/scalable/apps/lwow-launcher.svg

%changelog
* Sun Dec 20 2026 LizcanOskr <lizcanoskr@local> - 0.1.0-1
- Primera version beta publica del LWoW Launcher empaquetado para Fedora.
