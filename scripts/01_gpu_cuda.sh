#!/usr/bin/env bash
# ============================================================
# 01_gpu_cuda.sh — Driver NVIDIA + Toolkit CUDA 12.6
# El VPS ya venía con:
#   - Driver NVRM 580.196.07 (kernel module, no apt) -> lo instala HostedAI/a la imagen
#   - CUDA Toolkit 12.6 (nvcc release 12.6, V12.6.85) vía repo NVIDIA
#   - NCCL 2.23.4-1+cuda12.6
# Si el driver ya está presente, este script SOLO asegura el toolkit.
# ============================================================
set -euo pipefail
log(){ echo "[$(date -u +%H:%M:%S)] $*"; }
SUDO=${SUDO:-sudo}

# --- 0. ¿El driver ya está? (lo más común en VPS GPU) ---
if command -v nvidia-smi >/dev/null 2>&1 && nvidia-smi -L >/dev/null 2>&1; then
  log "Driver NVIDIA ya presente: $(nvidia-smi --query-gpu=name --format=csv,noheader | head -1)"
  log "Versión driver: $(cat /proc/driver/nvidia/version 2>/dev/null | head -1 || echo n/a)"
  DRIVER_OK=1
else
  log "AVISO: no detecto nvidia-smi. Si tu VPS no trae el driver pre-instalado,"
  log "      instálalo ANTES con tu proveedor (ej. apt install nvidia-driver-580)"
  log "      y reinicia. Este script no fuerza el driver (peligroso sin reboot)."
  DRIVER_OK=0
fi

# --- 1. Repo NVIDIA para CUDA 12.6 (Ubuntu 24.04 noble) ---
if [ -f /etc/apt/sources.list.d/cuda.list ]; then
  log "Repo CUDA ya configurado"
else
  log "Añado repo NVIDIA CUDA (ubuntu2404)"
  curl -fsSL https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2404/x86_64/3bf863cc.pub \
    | $SUDO gpg --dearmor --yes -o /usr/share/keyrings/cuda-archive-keyring.gpg 2>/dev/null || true
  $SUDO tee /etc/apt/sources.list.d/cuda.list >/dev/null <<'EOF'
deb [signed-by=/usr/share/keyrings/cuda-archive-keyring.gpg] https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2404/x86_64/ /
EOF
  $SUDO apt-get update -qq || true
fi

# --- 2. Toolkit 12.6 + NCCL ---
if command -v nvcc >/dev/null 2>&1 && nvcc --version 2>/dev/null | grep -q 'release 12.6'; then
  log "CUDA 12.6 ya instalado: $(nvcc --version | grep -o 'release 12.6')"
else
  log "Instalo cuda-toolkit-12-6 + NCCL"
  $SUDO apt-get install -y -qq cuda-toolkit-12-6 libnccl2 libnccl-dev || \
    log "AVISO: el toolkit no se pudo instalar por apt (quizá falta el driver base). Revisa."
fi

# --- 3. PATH de CUDA ---
if ! grep -q 'CUDA_PATH' "$HOME/.bashrc" 2>/dev/null; then
  cat >> "$HOME/.bashrc" <<'EOF'

# CUDA toolkit
export CUDA_HOME=/usr/local/cuda
export PATH="$CUDA_HOME/bin:$PATH"
export LD_LIBRARY_PATH="$CUDA_HOME/lib64:${LD_LIBRARY_PATH:-}"
EOF
  log "PATH de CUDA añadido a .bashrc"
fi

log "nvcc: $(nvcc --version 2>/dev/null | tail -1 || echo 'no disponible aún')"
log "01_gpu_cuda OK (driver_ok=$DRIVER_OK)"
