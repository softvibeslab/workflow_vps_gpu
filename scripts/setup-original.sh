#!/bin/bash
echo "=== SETUP START $(date -u +%H:%M:%S) ==="
sudo apt-get update -qq && sudo apt-get install -y -qq git python3-venv python3-dev ffmpeg build-essential > /dev/null
echo "APT_DONE $(date -u +%H:%M:%S)"
cd ~
[ -d ComfyUI ] || git clone --depth 1 https://github.com/comfyanonymous/ComfyUI.git
cd ComfyUI
python3 -m venv venv
source venv/bin/activate
pip install -q --upgrade pip
pip install -q torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124
pip install -q -r requirements.txt
echo "COMFY_INSTALLED $(date -u +%H:%M:%S)"
dl(){ wget -c -q -O "$2" "$1" && echo "OK $2" || echo "FAIL $2"; }
B=https://huggingface.co
dl $B/Comfy-Org/flux1-schnell/resolve/main/flux1-schnell-fp8.safetensors models/diffusion_models/flux1-schnell-fp8.safetensors
dl $B/comfyanonymous/flux_text_encoders/resolve/main/clip_l.safetensors models/text_encoders/clip_l.safetensors
dl $B/comfyanonymous/flux_text_encoders/resolve/main/t5xxl_fp8_e4m3fn.safetensors models/text_encoders/t5xxl_fp8_e4m3fn.safetensors
dl $B/Comfy-Org/flux1-dev/resolve/main/ae.safetensors models/vae/ae.safetensors
echo "FLUX_DONE $(date -u +%H:%M:%S)"
dl $B/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/diffusion_models/wan2.1_i2v_480p_14B_fp8_e4m3fn.safetensors models/diffusion_models/wan2.1_i2v_480p_14B_fp8_e4m3fn.safetensors
dl $B/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors models/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors
dl $B/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/vae/wan_2.1_vae.safetensors models/vae/wan_2.1_vae.safetensors
dl $B/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/clip_vision/clip_vision_h.safetensors models/clip_vision/clip_vision_h.safetensors
echo "WAN_DONE $(date -u +%H:%M:%S)"
nohup python main.py --listen 127.0.0.1 --port 8188 > ~/comfy.log 2>&1 &
for i in $(seq 1 30); do curl -s -o /dev/null http://127.0.0.1:8188/system_stats && { echo "COMFY_READY $(date -u +%H:%M:%S)"; break; }; sleep 4; done
df -h / | tail -1
echo "=== SETUP_DONE $(date -u +%H:%M:%S) ==="
