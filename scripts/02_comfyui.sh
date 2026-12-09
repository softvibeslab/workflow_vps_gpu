#!/usr/bin/env bash
# ============================================================
# 02_comfyui.sh — Clona ComfyUI y levanta el venv con PyTorch CUDA
# Estado real del VPS:
#   - ComfyUI v0.48.0  (commit 9d1abc0, 2026-12-09)
#   - venv en ~/ComfyUI/venv (Python 3.12 del sistema)
#   - torch 2.11.0+cu128, torchaudio/torchvision 2.11.0+cu128
#   - ~110 paquetes (ver config/requirements-pinned.txt)
# NOTA: el setup.sh original usaba --index-url cu124, pero el VPS quedó
#       con +cu128 (PyTorch 2.11). Alineamos a cu128 para reproducir.
# ============================================================
set -euo pipefail
log(){ echo "[$(date -u +%H:%M:%S)] $*"; }
HOME_DIR=${HOME_DIR:-$HOME}
CU_IDX=${CU_IDX:-https://download.pytorch.org/whl/cu128}

log "1/3 Clono ComfyUI (depth 1)"
cd "$HOME_DIR"
if [ -d ComfyUI/.git ]; then
  log "ComfyUI ya existe -> actualizo"
  cd ComfyUI && git pull --ff-only || log "AVISO: git pull falló, sigo con lo local"
  cd "$HOME_DIR"
else
  git clone --depth 1 https://github.com/comfyanonymous/ComfyUI.git
fi
cd "$HOME_DIR/ComfyUI"
log "ComfyUI @ $(git rev-parse --short HEAD) ($(git log -1 --format=%cs))"

log "2/3 Creo/activo venv (python3 del sistema)"
if [ ! -d venv ]; then
  python3 -m venv venv
fi
# shellcheck disable=SC1091
source venv/bin/activate
pip install -q --upgrade pip

log "3/3 Instalo PyTorch (CUDA) + requisitos"
pip install -q torch torchvision torchaudio --index-url "$CU_IDX"
pip install -q -r requirements.txt

# Custom node local (websocket_image_save.py)
mkdir -p custom_nodes
cp "$HOME_DIR/workflow_vps_gpu/config/custom_nodes/websocket_image_save.py" custom_nodes/ 2>/dev/null || \
  log "AVISO: no copié websocket_image_save.py (ajusta la ruta si cambias el nombre del repo)"

log "torch: $(python -c 'import torch; print(torch.__version__, "cuda=" + str(torch.cuda.is_available()))')"
log "02_comfyui OK"
