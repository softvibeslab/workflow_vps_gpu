#!/usr/bin/env bash
# ============================================================
# install.sh — Reconstruye TODO el VPS GPU AgenticOS desde cero
#
# Uso:
#   ./install.sh                 # todo, en orden
#   SKIP_MODELS=1 ./install.sh   # salta la descarga de modelos (45 GB)
#   SKIP_SERVICES=1 ./install.sh # no levanta ComfyUI/dashboard/túnel
#
# Orden de ejecución (ver docs/WORKFLOW.md para el detalle):
#   00_system.sh    -> apt, Node.js, cloudflared
#   01_gpu_cuda.sh  -> driver (preexistente) + CUDA toolkit 12.6
#   02_comfyui.sh   -> clone ComfyUI + venv + PyTorch CUDA
#   03_models.sh    -> FLUX + Wan 2.1  (~45 GB, wget -c)
#   04_services.sh  -> ComfyUI :8188, dashboard :8899, túnel
#   05_verify.sh    -> smoke test
#
# Requiere: usuario con sudo, ~60 GB libres en disco, GPU RTX 4090 visible.
# ============================================================
set -uo pipefail
cd "$(dirname "$0")"
chmod +x *.sh
START=$(date +%s)
log(){ echo "[$(date -u +%H:%M:%S)] $*"; }

log "===== INSTALL VPS GPU AgenticOS ====="
log "00_system.sh"
./00_system.sh

log "01_gpu_cuda.sh"
./01_gpu_cuda.sh

log "02_comfyui.sh"
./02_comfyui.sh

if [ "${SKIP_MODELS:-0}" = "1" ]; then
  log "SKIP_MODELS=1 -> salto 03_models.sh"
else
  log "03_models.sh  (puede tardar: ~45 GB)"
  ./03_models.sh
fi

if [ "${SKIP_SERVICES:-0}" = "1" ]; then
  log "SKIP_SERVICES=1 -> salto 04_services.sh"
else
  log "04_services.sh"
  ./04_services.sh
fi

log "05_verify.sh"
./05_verify.sh
STATUS=$?

ELAPSED=$(( ( $(date +%s) - START ) / 60 ))
log "===== FIN en ${ELAPSED} min (exit=$STATUS) ====="
exit $STATUS
