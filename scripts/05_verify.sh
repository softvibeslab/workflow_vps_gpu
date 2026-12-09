#!/usr/bin/env bash
# ============================================================
# 05_verify.sh — Smoke test del VPS reconstruido
# Comprueba que GPU + ComfyUI + modelos + dashboard responden.
# Sale con código != 0 si algo crítico falla.
# ============================================================
set -uo pipefail
FAIL=0
HOME_DIR=${HOME_DIR:-$HOME}
M="$HOME_DIR/ComfyUI/models"

ok(){ echo "  [OK]   $*"; }
bad(){ echo "  [FAIL] $*"; FAIL=1; }

echo "== GPU =="
if command -v nvidia-smi >/dev/null 2>&1 && nvidia-smi -L >/dev/null 2>&1; then
  ok "nvidia-smi: $(nvidia-smi --query-gpu=name,driver_version --format=csv,noheader | head -1)"
else
  bad "nvidia-smi no disponible / GPU no visible"
fi

echo "== ComfyUI API =="
if curl -s -o /dev/null -m 5 http://127.0.0.1:8188/system_stats; then
  ok "ComfyUI responde en :8188"
else
  bad "ComfyUI no responde en :8188"
fi

echo "== Torch/CUDA =="
if "$HOME_DIR/ComfyUI/venv/bin/python" -c "import torch,sys; sys.exit(0 if torch.cuda.is_available() else 1)" 2>/dev/null; then
  ok "torch.cuda.is_available() = True"
else
  bad "torch no ve la GPU"
fi

echo "== Modelos =="
for f in \
  diffusion_models/flux1-schnell-fp8.safetensors \
  diffusion_models/wan2.1_i2v_480p_14B_fp8_e4m3fn.safetensors \
  text_encoders/clip_l.safetensors \
  text_encoders/t5xxl_fp8_e4m3fn.safetensors \
  text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors \
  vae/ae.safetensors \
  vae/wan_2.1_vae.safetensors \
  clip_vision/clip_vision_h.safetensors ; do
  if [ -s "$M/$f" ]; then ok "$f"; else bad "falta $f"; fi
done

echo "== Dashboard / túnel =="
if curl -s -o /dev/null -m 5 http://127.0.0.1:8899/status.json; then
  ok "dashboard :8899/status.json"
else
  bad "dashboard no responde en :8899"
fi
URL=$(grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' "$HOME_DIR/tunnel.log" 2>/dev/null | tail -1)
[ -n "$URL" ] && ok "túnel: $URL" || bad "sin URL de túnel en tunnel.log"

echo
if [ "$FAIL" -eq 0 ]; then echo "VERIFICACION OK — VPS operativo"; else echo "VERIFICACION FALLÓ — revisa los [FAIL]"; fi
exit $FAIL
