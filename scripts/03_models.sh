#!/usr/bin/env bash
# ============================================================
# 03_models.sh — Descarga los modelos de difusión (FLUX + Wan 2.1)
# Total ~45 GB. Usa `wget -c` (reanuda si se corta la red).
# Estos son EXACTAMENTE los archivos que hay en el VPS:
#
#  FLUX (imagen, 4 steps):
#    diffusion_models/flux1-schnell-fp8.safetensors        17 GB
#    text_encoders/clip_l.safetensors                       0.2 GB
#    text_encoders/t5xxl_fp8_e4m3fn.safetensors             4.6 GB
#    vae/ae.safetensors                                     0.3 GB
#    (+ symlink checkpoints/flux1-schnell-fp8 -> diffusion_models/...)
#
#  Wan 2.1 (video, i2v 480p 14B):
#    diffusion_models/wan2.1_i2v_480p_14B_fp8_e4m3fn.safetensors   16 GB
#    text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors          6.3 GB
#    vae/wan_2.1_vae.safetensors                                 0.2 GB
#    clip_vision/clip_vision_h.safetensors                       1.2 GB
# ============================================================
set -uo pipefail
log(){ echo "[$(date -u +%H:%M:%S)] $*"; }
HOME_DIR=${HOME_DIR:-$HOME}
M="$HOME_DIR/ComfyUI/models"
B=https://huggingface.co
# Fallo tolerante: un modelo que falle no detiene el resto.
dl(){ local u="$1" o="$2";
  log "  -> $(basename "$o")"
  if [ -f "$M/$o" ] && [ -s "$M/$o" ]; then log "     ya existe"; return 0; fi
  mkdir -p "$M/$(dirname "$o")"
  wget -c -q -O "$M/$o" "$B/$u" && log "     OK" || log "     FAIL $o"
}

log "Descargo modelos FLUX (imagen)"
dl Comfy-Org/flux1-schnell/resolve/main/flux1-schnell-fp8.safetensors            diffusion_models/flux1-schnell-fp8.safetensors
dl comfyanonymous/flux_text_encoders/resolve/main/clip_l.safetensors             text_encoders/clip_l.safetensors
dl comfyanonymous/flux_text_encoders/resolve/main/t5xxl_fp8_e4m3fn.safetensors   text_encoders/t5xxl_fp8_e4m3fn.safetensors
dl Comfy-Org/flux1-dev/resolve/main/ae.safetensors                               vae/ae.safetensors
ln -sf "$M/diffusion_models/flux1-schnell-fp8.safetensors" "$M/checkpoints/flux1-schnell-fp8.safetensors"

log "Descargo modelos Wan 2.1 (video i2v)"
dl Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/diffusion_models/wan2.1_i2v_480p_14B_fp8_e4m3fn.safetensors   diffusion_models/wan2.1_i2v_480p_14B_fp8_e4m3fn.safetensors
dl Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors          text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors
dl Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/vae/wan_2.1_vae.safetensors                                      vae/wan_2.1_vae.safetensors
dl Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/clip_vision/clip_vision_h.safetensors                            clip_vision/clip_vision_h.safetensors

log "Resumen de modelos:"
du -h "$M"/*/*.safetensors 2>/dev/null
log "03_models OK"
