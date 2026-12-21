#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
ARCH="$(dpkg --print-architecture 2>/dev/null || uname -m)"
case "$ARCH" in
  amd64|x86_64) ELECTRON_ARCH="x64" ;;
  arm64|aarch64) ELECTRON_ARCH="arm64" ;;
  *) echo "Arquitetura de host não suportada para AppImage: $ARCH" >&2; exit 1 ;;
esac

if [[ ! -f backend/bin/autocar-backend && ! -f backend/bin/autocar-backend.exe ]]; then
  echo "Backend nativo ausente. Compile o backend para a arquitetura do host antes do AppImage." >&2
  exit 1
fi
BACKEND_FILE="$(file -b backend/bin/autocar-backend)"
if [[ "$ELECTRON_ARCH" == "x64" && "$BACKEND_FILE" != *"x86-64"* ]]; then
  echo "Backend incompatível com AppImage x64: $BACKEND_FILE" >&2
  exit 1
fi
if [[ "$ELECTRON_ARCH" == "arm64" && "$BACKEND_FILE" != *"aarch64"* ]]; then
  echo "Backend incompatível com AppImage arm64: $BACKEND_FILE" >&2
  exit 1
fi

rm -f release/*linux-*.AppImage
npx --no-install electron-builder --config electron-builder.linux.json --linux AppImage --"$ELECTRON_ARCH" --publish never
ARTIFACT="$(find release -maxdepth 1 -type f -name "*linux-$ELECTRON_ARCH.AppImage" -print -quit)"
[[ -n "$ARTIFACT" ]] || { echo "AppImage não foi gerado." >&2; exit 1; }
printf 'AppImage gerado para %s: %s\n' "$ELECTRON_ARCH" "$ARTIFACT"
