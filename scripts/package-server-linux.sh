#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
command -v dpkg-deb >/dev/null 2>&1 || { echo "Erro: dpkg-deb não encontrado." >&2; exit 1; }
command -v pyinstaller >/dev/null 2>&1 || { echo "Erro: PyInstaller não encontrado. Execute python3 -m pip install --user pyinstaller." >&2; exit 1; }
VERSION="$(node -p "require('./package.json').version")"
ARCH="$(dpkg --print-architecture)"
case "$ARCH" in
  amd64) EXPECTED_FILE='x86-64' ;;
  arm64) EXPECTED_FILE='ARM aarch64' ;;
  *) echo "Arquitetura Debian não suportada: $ARCH" >&2; exit 1 ;;
esac
./scripts/build-backend.sh
file backend/bin/autocar-backend | grep -q "$EXPECTED_FILE" || { echo "Backend compilado não corresponde à arquitetura $ARCH." >&2; exit 1; }
STAGE_DIR="$(mktemp -d)"
trap 'rm -rf "$STAGE_DIR"' EXIT
mkdir -p "$STAGE_DIR/DEBIAN" "$STAGE_DIR/opt/autocar-server" "$STAGE_DIR/etc/autocar" "$STAGE_DIR/etc/systemd/system" "$STAGE_DIR/usr/lib/autocar" "$STAGE_DIR/usr/share/doc/autocar-server"
install -m 0755 backend/bin/autocar-backend "$STAGE_DIR/opt/autocar-server/autocar-backend"
install -m 0644 deploy/autocar.env.example "$STAGE_DIR/etc/autocar/autocar.env.example"
install -m 0755 deploy/backup-sqlite.sh "$STAGE_DIR/usr/lib/autocar/backup-sqlite.sh"
install -m 0644 MANUAL-INSTALACAO.md "$STAGE_DIR/usr/share/doc/autocar-server/MANUAL-INSTALACAO.md" 2>/dev/null || true
install -m 0644 DEPLOY.md "$STAGE_DIR/usr/share/doc/autocar-server/DEPLOY.md"
cat > "$STAGE_DIR/etc/systemd/system/autocar-server.service" <<'EOF'
[Unit]
Description=AutoCar oficina backend (SQLite)
After=network.target
[Service]
Type=simple
User=autocar
Group=autocar
WorkingDirectory=/opt/autocar-server
EnvironmentFile=-/etc/autocar/autocar.env
Environment=AUTOCAR_ENV=production
Environment=AUTOCAR_HOST=127.0.0.1
Environment=AUTOCAR_PORT=8765
Environment=AUTOCAR_DATA_DIR=/var/lib/autocar
Environment=PYTHONDONTWRITEBYTECODE=1
ExecStart=/opt/autocar-server/autocar-backend
Restart=on-failure
RestartSec=5
NoNewPrivileges=true
PrivateTmp=true
ProtectHome=true
ProtectSystem=strict
ReadWritePaths=/var/lib/autocar
UMask=0077
[Install]
WantedBy=multi-user.target
EOF
cat > "$STAGE_DIR/DEBIAN/control" <<EOF
Package: autocar-server
Version: $VERSION
Section: admin
Priority: optional
Architecture: $ARCH
Maintainer: AutoCar
Depends: adduser, systemd
Description: Servidor AutoCar para oficina mecânica
 Backend SQLite local com autenticação, OS, estoque, vendas e financeiro.
EOF
cat > "$STAGE_DIR/DEBIAN/postinst" <<'EOF'
#!/bin/sh
set -eu
if ! id autocar >/dev/null 2>&1; then
  adduser --system --group --home /var/lib/autocar --no-create-home autocar
fi
install -d -o autocar -g autocar -m 0700 /var/lib/autocar /var/backups/autocar
install -d -o root -g autocar -m 0750 /etc/autocar
if [ ! -f /etc/autocar/autocar.env ]; then
  cp /etc/autocar/autocar.env.example /etc/autocar/autocar.env
  chown root:autocar /etc/autocar/autocar.env
  chmod 0640 /etc/autocar/autocar.env
fi
systemctl daemon-reload >/dev/null 2>&1 || true
printf '%s\n' 'AutoCar Server instalado. Configure /etc/autocar/autocar.env antes de iniciar autocar-server.service.'
EOF
chmod 0755 "$STAGE_DIR/DEBIAN/postinst"
cat > "$STAGE_DIR/DEBIAN/prerm" <<'EOF'
#!/bin/sh
set -eu
if command -v systemctl >/dev/null 2>&1; then
  systemctl stop autocar-server.service >/dev/null 2>&1 || true
  systemctl disable autocar-server.service >/dev/null 2>&1 || true
fi
EOF
chmod 0755 "$STAGE_DIR/DEBIAN/prerm"
OUTPUT="$ROOT_DIR/release/autocar-server-${VERSION}-${ARCH}.deb"
mkdir -p "$ROOT_DIR/release"
rm -f "$OUTPUT"
dpkg-deb --build --root-owner-group "$STAGE_DIR" "$OUTPUT" >/dev/null
dpkg-deb --info "$OUTPUT" >/dev/null
echo "Servidor Debian gerado: $OUTPUT"
