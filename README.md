# LWoW Launcher

![Estado](https://img.shields.io/badge/estado-beta-orange) ![Plataforma](https://img.shields.io/badge/plataforma-Fedora%20Linux-blue) ![Licencia](https://img.shields.io/badge/licencia-MIT-green)

LWoW Launcher es un lanzador de escritorio escrito en **Python y PyQt6** para jugar a
**World of Warcraft 3.3.5a (WotLK)** en Linux a través de **Wine**. Su función es
gestionar varios servidores privados y los addons del cliente sin editar archivos a mano.

![Servidores](docs/screenshots/servidores.png)
![Addons](docs/screenshots/addons.png)

> **Importante:** este proyecto **no incluye ni distribuye el juego**, ni el cliente, ni
> ningún archivo del mismo, ni configuraciones personales. El lanzador solo funciona con
> una copia del cliente WoW 3.3.5a que **ya tengas**: instálala donde quieras y señala esa
> carpeta desde el botón "Carpeta del juego". Para obtener el cliente, úsalo desde una
> instalación oficial de Blizzard o desde tu propia copia ya adquirida; este repositorio
> no ofrece acceso a ninguna instalación del juego.
>
> Proyecto sin afiliación con Blizzard Entertainment. "World of Warcraft" y "Blizzard"
> son marcas de sus respectivos propietarios.

## Qué hace el lanzador

### Gestión de servidores

- Alta, borrado y selección de varios servidores privados, guardados en tu carpeta de datos.
- Estado de cada servidor en tiempo real: comprobación TCP contra el puerto 3724 del
  realmlist (icono verde = en línea, rojo = caído, gris = desconocido).
- Al iniciar el juego con un servidor seleccionado, el lanzador escribe
  `realmlist.wtf` con `set realmlist <tu servidor>` en los directorios de locale del
  cliente (`Data/esES`, `Data/enUS`, etc.), así no hay que editarlo a mano.
- Pantalla inicial sin ningún servidor preconfigurado: tú añades los que uses.

### Gestión de addons

- Detección de los addons instalados en `Interface/AddOns` del cliente, leyendo los
  metadatos reales de cada `.toc` (título, versión, autor, dependencias).
- Activar o desactivar addons individuales o todos a la vez (renombrado a `.disabled`).
- Borrado de addons **siempre con backup previo** en tu carpeta de datos, restaurable.
- Análisis de dependencias: avisa de dependencias obligatorias ausentes o desactivadas y
  de dependencias opcionales, y puede buscar la dependencia que falta por GitHub.
- Comprobación de compatibilidad con el cliente 3.3.5a usando el campo `Interface`
  (esperado `30300`): compatible / interfaz desconocida / incompatible.
- Perfiles de addons por servidor: cada servidor recuerda qué addons tiene activados y el
  lanzador los enlaza desde su biblioteca (`~/.local/share/lwow-launcher/addons`) hacia
  la carpeta del cliente.
- Instalación de addons desde:
  - un enlace de GitHub (descarga el último release o tag del repositorio),
  - un archivo `.zip` o `.rar` local,
  - una búsqueda integrada por GitHub (con modo "populares" y coincidencia exacta para dependencias).
- Comprobación de actualizaciones vía proveedores: GitHub (releases/tags) con vinculación
  del addon a su repositorio, y fuentes manuales/estáticas cuando no hay repositorio
  verificable. Actualizar un addon crea backup antes de sobrescribir y puede restaurar el
  backup si algo falla.

### Mantenimiento del cliente (solo lectura o con backup)

- Verificación de los archivos base del cliente 3.3.5a (`Wow.exe` y los MPQ de `Data`):
  informa de archivos ausentes o vacíos, **sin reparar ni modificar nada por su cuenta**.
- Backup y restauración de la carpeta `WTF` del cliente en un ZIP con fecha.
- Al arrancar el juego aplica ajustes seguros de `Config.wtf` para Wine (OpenGL,
  resolución de tu pantalla, modo ventana/maximizado, sonido del sistema) y variables de
  entorno estables para Wine (`WINEPREFIX` configurable, `WINEDEBUG=-all`).
- Noticias del servidor UltimoWoW integradas en el panel lateral, visibles solo cuando el
  servidor seleccionado es UltimoWoW.

### Interfaz

- Ventana sin marco con máscara redondeada, paneles tipo pergamino y botones pintados a
  mano con QPainter (texto con contorno, iconos con glow), funcional también bajo XWayland.

## Instalación (Fedora)

Descarga el RPM de la [release beta](../../releases) e instala:

```bash
sudo dnf install ./lwow-launcher-0.1.0-1.fc44.noarch.rpm
```

Dependencias que `dnf` resuelve: `python3-pyqt6`. Se recomiendan además: `wine`
(ejecutar el cliente), `git` (clonar addons), `p7zip` o `unrar` (abrir addons `.rar`).

Aparecerá como **LWoW Launcher** en el menú de aplicaciones (categoría Juegos).

## Primer uso

1. Abre LWoW Launcher.
2. Pulsa **Carpeta del juego** y elige la carpeta que contiene tu `Wow.exe`.
3. Pulsa **Añadir servidor**: nombre, dominio o IP del realmlist (por ejemplo
   `logon.tu-servidor.com`) y locale (por ejemplo `esES`). El lanzador comprueba que el
   login responda en el puerto 3724 antes de aceptarlo.
4. Selecciona el servidor (estado verde) y entra a la pantalla de addons.
5. Añade addons con los botones **Instalar addon** (enlace GitHub o ZIP/RAR) o
   **Buscar addons** (búsqueda en GitHub). Actívalos con su casilla.
6. Pulsa **Iniciar**: el lanzador escribe el realmlist, aplica los ajustes seguros de WTF,
   activa el perfil de addons y arranca el cliente con Wine.

Tus datos se guardan en `~/.local/share/lwow-launcher/` (`config.json`,
`addons.json`, biblioteca de addons, backups y registro). Si vienes de la versión local
previa (`wow-private-launcher`), los datos se migran automáticamente al primer arranque.

## Construir el RPM desde fuente

Requisitos: `rpm-build`, `rsync`, `python3-pyqt6` (para pruebas).

```bash
git clone https://github.com/LizcanOskr/lwow-launcher
cd lwow-launcher
./build-rpm.sh
```

El script genera el tarball de fuentes en `~/rpmbuild/SOURCES` y deja el RPM en `dist/`.
También puedes ejecutar la aplicación sin instalar: `python3 lwow-launcher.py`.

Para regenerar las capturas de pantalla: `python3 scripts/capture-screenshots.py`
(renderiza la app real en modo offscreen).

## Estructura del proyecto

```
lwow-launcher.py                 Aplicación completa (PyQt6, un único archivo)
assets/README.md                 Documentación de assets opcionales (fondos/pergamino)
packaging/lwow-launcher.spec     Spec RPM
packaging/lwow-launcher.svg       Icono de la aplicación (obra propia)
scripts/capture-screenshots.py   Generador de capturas reales
build-rpm.sh                     Construcción del RPM
docs/screenshots/                Capturas de la interfaz
```

Los fondos de imagen (`BackGround_1.jpg`, `BackGround_2.jpg`, `Pergamino.jpg`) no se
distribuyen porque son obra de terceros. Si quieres fondos, colócalos en
`~/.local/share/lwow-launcher/assets/` con esos nombres y la app los usará; sin ellos la
interfaz usa un color sólido oscuro.

## Estado beta

Versión funcional en Fedora con KDE Plasma (probada con PyQt6 y Wine sobre XWayland).
Puntos a conocer:

- La comprobación de actualizaciones de addons solo es automática para fuentes
  verificables (GitHub); el resto queda como actualización manual.
- El diagnóstico de errores del cliente es orientativo y solo lee logs existentes.
- Las funciones de noticias y verificación de archivos base están pensadas para el
  servidor UltimoWoW y solo se muestran con ese servidor seleccionado.

## Licencia

MIT. Ver [LICENSE](LICENSE). El proyecto no incluye ni distribuye software ni assets de
Blizzard Entertainment ni de terceros servidores; solo interactúa con archivos que ya
tengas en tu equipo.
