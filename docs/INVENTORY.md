# INVENTARIO — VPS GPU AgenticOS (capturado 2026-12-09)

Inventario de **todo lo instalado desde cero** en el VPS, con versiones reales
(leídas del sistema en el momento de la captura). Lo que NO está aquí es
imagen del proveedor / stock de Ubuntu.

## 1. Hardware / host
| Item | Valor |
|------|-------|
| Proveedor | HostedAI (repo `apt.hosted.ai` en `sources.list.d`) |
| SO | Ubuntu 24.04.1 LTS (Noble Numbat) |
| Kernel | 6.8.0-149-generic |
| CPU | AMD EPYC 7402 (2 sockets, 48 cores, 96 vCPU, AVX/AVX2) |
| RAM | 64 GB (sin swap) |
| Disco | 89 GB NVMe (`/dev/root`, ~60 GB usados al capturar) |
| GPU | NVIDIA GeForce **RTX 4090** 24 GB (buses 01/61/a1/c1) + ASPEED (BMC) |
| User | `ubuntu` (uid 1000), acceso SSH, sudo sin password |

## 2. GPU / CUDA
| Item | Valor | Fuente |
|------|-------|--------|
| Driver | **NVRM 580.196.07** (kernel module, no paquete apt) | imagen/proveedor |
| CUDA Toolkit | **12.6** (nvcc `release 12.6, V12.6.85`) | repo NVIDIA `cuda.list` |
| NCCL | 2.23.4-1+cuda12.6 (`libnccl2`, `libnccl-dev`) | repo NVIDIA |
| Nsight | nsight-compute 2024.3.2 | repo NVIDIA |
| Paquete apt base | `cuda-toolkit-12-6` + metapackages 12-6 | `dpkg` |
| `nvidia-smi` | presente (`/usr/bin/nvidia-smi`, CUDA 13.0 runtime report) | — |

> El driver 580.196.07 no se instala con apt (no aparece en `dpkg`): lo
> aporta la imagen del VPS. Para reproducirlo en otro VPS hay que instalarlo
> por el proveedor o con `nvidia-driver-580` + reboot.

## 3. Herramientas del sistema (apt)
Instalados a propósito (más allá del stock):
`git 2.43.0`, `python3.12`, `python3-venv`, `python3-dev`,
`build-essential 12.10` (gcc/make 13.3), `ffmpeg 6.1.1`, `wget`, `curl`,
`unzip`, `ca-certificates`.

## 4. Node.js
| Item | Valor |
|------|-------|
| Node | v26.12.1 |
| npm | 12.2.2 |
| pnpm | 12.15.0 |
| Proveniencia | instalado por Hermes en `~/.hermes/tools/` (no apt); se replica vía NodeSource en `00_system.sh` |

## 5. ComfyUI (motor de generación)
| Item | Valor |
|------|-------|
| Repo | `comfyanonymous/ComfyUI`, **v0.48.0**, commit `9d1abc0` |
| Clonado en | `~/ComfyUI` (depth 1) |
| Python | venv en `~/ComfyUI/venv` (Python 3.12) |
| PyTorch | `torch 2.11.0+cu128`, `torchvision 0.26.0+cu128`, `torchaudio 2.11.0+cu128` |
| Paquetes venv | 110 (listado exacto: `config/requirements-pinned.txt`) |
| Comando de arranque | `python main.py --listen 127.0.0.1 --port 8188` |
| Custom nodes | 1 propio: `custom_nodes/websocket_image_save.py` (`SaveImageWebsocket`) |
| Requisitos fuente | `ComfyUI/requirements.txt` (incluye comfyui-frontend 1.61.13, etc.) |

Paquetes destacados del venv (los relevantes):
`transformers 5.27.0`, `tokenizers 0.23.3`, `sentencepiece 0.2.3`,
`safetensors 0.8.0`, `av 19.0.2`, `kornia 0.9.2`, `spandrel 0.4.2`,
`comfy-aimdo 0.6.2`, `comfy-kitchen 0.2.43`, `comfyui-frontend-package 1.61.13`,
`triton 3.6.0`, `numpy 2.5.4`, `pillow 13.0.0`.

## 6. Modelos de difusión (~45 GB)
Ruta base: `~/ComfyUI/models/`. Descargados de Hugging Face con `wget -c`.

### FLUX.1 (imagen, 4-step, fp8)
| Archivo | Carpeta | Tamaño |
|---------|---------|--------|
| `flux1-schnell-fp8.safetensors` | diffusion_models | 17 GB |
| `clip_l.safetensors` | text_encoders | 235 MB |
| `t5xxl_fp8_e4m3fn.safetensors` | text_encoders | 4.6 GB |
| `ae.safetensors` | vae | 320 MB |
| *(symlink)* `checkpoints/flux1-schnell-fp8.safetensors` | checkpoints | → diffusion_models |

### Wan 2.1 (video, image-to-video 480p 14B, fp8)
| Archivo | Carpeta | Tamaño |
|---------|---------|--------|
| `wan2.1_i2v_480p_14B_fp8_e4m3fn.safetensors` | diffusion_models | 16 GB |
| `umt5_xxl_fp8_e4m3fn_scaled.safetensors` | text_encoders | 6.3 GB |
| `wan_2.1_vae.safetensors` | vae | 243 MB |
| `clip_vision_h.safetensors` | clip_vision | 1.2 GB |

## 7. Servicios en ejecución (todos como usuario `ubuntu`, sin systemd)
| Servicio | Comando | Puerto | Log |
|----------|---------|--------|-----|
| ComfyUI | `python main.py --listen 127.0.0.1 --port 8188` | 8188 (localhost) | `~/comfy.log` |
| Dashboard | `python3 -m http.server 8899 --directory ~/gpu-status` | 8899 (0.0.0.0) | `~/gpu-status/http.log` |
| Updater | `while true; do python3 ~/gpu-status/update.py; sleep 10; done` | — | `~/gpu-status/updater.log` |
| cloudflared | `~/cloudflared tunnel --no-autoupdate --url http://127.0.0.1:8899` | (trycloudflare) | `~/tunnel.log` |
| SSH | (stock) | 22 | — |

- El dashboard expone `index.html` (UI) + `status.json` (actualizado cada
  10 s: util GPU, VRAM, cola de ComfyUI, progreso de bloques, disco).
- El túnel es **quick tunnel sin cuenta**: URL aleatoria `*.trycloudflare.com`
  en cada arranque (al capturar: `moving-stadium-introductory-phentermine.trycloudflare.com`).

## 8. Binarios en el home (instalados a mano)
| Archivo | Qué es |
|---------|--------|
| `~/cloudflared` | binario cloudflared 2026.12.0 (~40 MB) |
| `~/setup.sh` | el script original de instalación (copiado a `scripts/setup-original.sh`) |

## 9. Scripts de generación (`~/gen_*.py`, API de ComfyUI en :8188)
| Script | Uso |
|--------|-----|
| `gen_test.py`  | test mínimo de FLUX (1 imagen 1024², 4 steps) |
| `gen_batch.py` | batch de imágenes FLUX (envía workflow, espera en `/history`) |
| `gen_video.py` | video **Wan 2.1** i2v 480p (UNETLoader + CLIPVision + WanImageToVideo) |
| `gen_mas.py`   | generación "del Compañero" (branding AgenticOS), i2v + imagen |
| `gen_wan.py`   | (vacío en el VPS — placeholder) |

Todos hablan con `http://127.0.0.1:8188/prompt` + `/history/{id}` vía
`urllib` (sin dependencias extra). Copiados en `gen/`.

## 10. Dashboard (`~/gpu-status/`)
| Archivo | Rol |
|---------|-----|
| `index.html` | UI oscura (GPU, VRAM, cola, bloques de contenido, disco) |
| `update.py`  | recolector: escribe `status.json` cada 10 s |
| `updater.sh` | bucle del updater |
| `status.json`| estado serializado (generado en runtime) |
| `http.log`   | log de http.server |

Copiados en `gpu-dashboard/` (sin `status.json` ni logs de runtime).

## 11. Otros repos / herramientas en el home (contexto, no del core)
| Item | Nota |
|------|------|
| `~/open-higgsfield` | repo Next.js (`wide-trace/open-higgsfield`, commit `b16a0ef`). **No corre** en el VPS; se documenta solo. |
| `~/.hermes/` | instalación de Hermes Agent (v1.0.0, local `2e0157dd93`) + Node/python propios. Es la capa del agente, **no** parte del pipeline GPU. |
| `~/.composio/` | Composio CLI (conectores). Capa del agente. |
| `~/geo-promo/` | arte estático (PNGs de contenido). Sin código. |
| `~/agenticos_out/` | salida de assets. |

## 12. Lo que NO se reinstala (intencional)
- **Driver NVIDIA 580.196.07**: lo trae la imagen del proveedor; reinstalarlo
  requiere reboot y es arriesgado. `01_gpu_cuda.sh` solo lo verifica.
- **`.git` de ComfyUI** y el `venv` (8.4 GB): se regeneran.
- **Modelos** (45 GB): se re-descargan con `wget -c` (reanuda).
- **URL del túnel**: aleatoria por diseño (quick tunnel).
- **Outputs** en `~/ComfyUI/output/` e `input/`: arte de producción, no config.
- **Hermes/Composio**: capa del agente, fuera del alcance de este repos.

## 13. Requisitos mínimos para reproducir
- VPS **Ubuntu 24.04** con **RTX 4090** (o GPU NVIDIA con driver ≥ 580).
- **~60 GB libres** en disco (45 GB modelos + 8 GB venv + sistema).
- Usuario con **sudo**.
- Salidas a `huggingface.co` y `download.pytorch.org`.
