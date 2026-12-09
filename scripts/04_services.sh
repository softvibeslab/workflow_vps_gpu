#!/usr/bin/env bash
# ============================================================
# 04_services.sh — Levanta ComfyUI, el dashboard GPU y el túnel
# Procesos reales del VPS (todos como usuario, sin systemd):
#   - ComfyUI ....... python main.py --listen 127.0.0.1 --port 8188   (~/ComfyUI)
#   - Dashboard ..... python3 -m http.server 8899 --directory ~/gpu-status
#   - Updater ....... loop: python3 ~/gpu-status/update.py  (cada 10 s)
#   - cloudflared ... ~/cloudflared tunnel --no-autoupdate --url http://127.0.0.1:8899
#                     (quick tunnel trycloudflare, URL aleatoria por arranque)
# Idempotente: mata y relanza solo lo que ya corre; deja el resto.
# ============================================================
set -uo pipefail
log(){ echo "[$(date -u +%H:%M:%S)] $*"; }
HOME_DIR=${HOME_DIR:-$HOME}
REPO="$HOME_DIR/workflow_vps_gpu"

is_up(){ curl -s -o /dev/null -m 3 "http://127.0.0.1:$1"; }

# --- 0. Copiar archivos custom del repo a ~/ (dashboard + scripts de generación) ---
log "1/4 Sincronizo dashboard y scripts de generación a ~/"
mkdir -p "$HOME_DIR/gpu-status"
cp "$REPO"/gpu-dashboard/index.html "$REPO"/gpu-dashboard/update.py "$REPO"/gpu-dashboard/updater.sh "$HOME_DIR/gpu-status/"
chmod +x "$HOME_DIR/gpu-status/updater.sh"
cp "$REPO"/gen/gen_test.py "$REPO"/gen/gen_batch.py "$REPO"/gen/gen_video.py "$REPO"/gen/gen_wan.py "$REPO"/gen/gen_mas.py "$HOME_DIR/" 2>/dev/null || true

# --- 1. ComfyUI (puerto 8188) ---
if is_up 8188; then
  log "2/4 ComfyUI ya escuchando en :8188"
else
  log "2/4 Levanto ComfyUI en :8188"
  cd "$HOME_DIR/ComfyUI"
  nohup venv/bin/python main.py --listen 127.0.0.1 --port 8188 > "$HOME_DIR/comfy.log" 2>&1 &
  for i in $(seq 1 45); do is_up 8188 && { log "     listo"; break; }; sleep 4; done
fi

# --- 2. Dashboard http (puerto 8899) ---
if is_up 8899; then
  log "3/4 Dashboard ya escuchando en :8899"
else
  log "3/4 Levanto dashboard en :8899"
  nohup python3 -m http.server 8899 --directory "$HOME_DIR/gpu-status" \
    >> "$HOME_DIR/gpu-status/http.log" 2>&1 &
  sleep 2
fi

# --- 2b. Updater del dashboard (bucle) ---
if pgrep -f "gpu-status/update.py" >/dev/null 2>&1; then
  log "     updater ya corriendo"
else
  log "     lanzo updater (update.py cada 10 s)"
  setsid nohup bash -c 'while true; do python3 "$HOME_DIR/gpu-status/update.py"; sleep 10; done' \
    > "$HOME_DIR/gpu-status/updater.log" 2>&1 < /dev/null &
fi

# --- 3. Túnel cloudflare (quick, sin cuenta) ---
if pgrep -f "cloudflared tunnel" >/dev/null 2>&1; then
  log "4/4 cloudflared ya corriendo"
else
  log "4/4 Levanto quick tunnel de cloudflared -> :8899"
  nohup "$HOME_DIR/cloudflared" tunnel --no-autoupdate --url http://127.0.0.1:8899 \
    > "$HOME_DIR/tunnel.log" 2>&1 &
  sleep 12
  URL=$(grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' "$HOME_DIR/tunnel.log" | tail -1)
  [ -n "$URL" ] && log "     URL pública: $URL" || log "     revisa $HOME_DIR/tunnel.log por la URL"
fi

log "04_services OK"
