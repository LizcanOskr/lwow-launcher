#!/usr/bin/env bash
# Construye el tarball de fuentes y el RPM de LWoW Launcher.
set -euo pipefail

repo="$(cd "$(dirname "$0")" && pwd)"
version="0.1.0"
name="lwow-launcher"
topdir="$HOME/rpmbuild"

mkdir -p "$topdir/SOURCES" "$topdir/SPECS" "$topdir/BUILD" "$topdir/RPMS/noarch" "$repo/dist"

tarball="$topdir/SOURCES/${name}-${version}.tar.gz"
staging="$(mktemp -d)"
trap 'rm -rf "$staging"' EXIT

mkdir -p "$staging/${name}-${version}"
rsync -a --exclude '.git' --exclude 'dist' --exclude 'docs/screenshots' "$repo"/ "$staging/${name}-${version}/"

tar -czf "$tarball" -C "$staging" "${name}-${version}"
cp "$repo/packaging/${name}.spec" "$topdir/SPECS/${name}.spec"

rpmbuild -bb "$topdir/SPECS/${name}.spec"

find "$topdir/RPMS" -name "${name}-${version}-*.rpm" -exec cp -v {} "$repo/dist/" \;
echo "RPM listo en $repo/dist/"
