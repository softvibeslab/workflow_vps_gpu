#!/usr/bin/env bash
# ============================================================
# 00_system.sh — Paquete base del sistema (VPS GPU AgenticOS)
# Objetivo: dejar apt, Node.js y cloudflared listos sobre Ubuntu 24.04
# Idempotente: puede re-ejecutarse sin dañar nada.
# ============================================================
set -euo pipefail

log(){ echo "[$(date -u +%H:%M:%S)] $*"; }
SUDO=${SUDO:-sudo}

log "1/3 apt: actualizo e instalo herramientas base"
$SUDO apt-get update -qq
$SUDO apt-get install -y -qq \
  git python3 python3-venv python3-dev python3-pip \
  build-essential gcc make \
  ffmpeg wget curl unzip ca-certificates jq

log "2/3 Node.js (v26 vía nodesource; la versión exacta del VPS es 26.12.1)"
if ! command -v node >/dev/null 2>&1 || [[ "$(node -v)" != v26* ]]; then
  curl -fsSL https://deb.nodesource.com/setup_26.x | $SUDO -E bash -
  $SUDO apt-get install -y -qq nodejs
fi
log "node: $(node -v)  npm: $(npm -v)"

log "3/3 cloudflared (binario, v2026.12.0 en el VPS)"
if ! command -v cloudflared >/dev/null 2>&1; then
  ARCH=$(uname -m)
  case "$ARCH" in
    x86_64) CARCH=amd64 ;;
    aarch64|arm64) CARCH=arm64 ;;
    *) CARCH=amd64 ;;
  esac
  curl -fsSL "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-${CARCH}" \
    -o "$HOME/cloudflared"
  chmod +x "$HOME/cloudflared"
fi
log "cloudflared: $($HOME/cloudflared --version 2>/dev/null | head -1 || echo instalado)"

log "00_system OK"
