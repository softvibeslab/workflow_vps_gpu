# workflow_vps_gpu — Inventario y reconstrucción del VPS GPU AgenticOS

Este repositorio es el **inventario + workflow** para reconstruir desde cero
el VPS GPU donde corre el "AgenticOS" (generación de imagen/video con
ComfyUI sobre una RTX 4090), tal como quedó montado el 2026-12-09.

- `install.sh` → reconstruye todo en un solo comando.
- `docs/INVENTORY.md` → inventario detallado de **todo** lo instalado.
- `docs/WORKFLOW.md` → el paso a paso, explicado y con la lógica detrás.
- `scripts/` → los 6 scripts idempotentes que hacen el trabajo.
- `config/` → `requirements-pinned.txt` (pip freeze real del venv) y el
  custom node local.
- `gen/` → los scripts de generación (FLUX + Wan) que se usan contra la API.
- `gpu-dashboard/` → dashboard de estado en vivo (HTML + updater).
- `scripts/setup-original.sh` → el `setup.sh` original tal como corrió en el VPS.

## Reconstruir en un clic

```bash
git clone https://github.com/softvibeslab/workflow_vps_gpu.git
cd workflow_vps_gpu
chmod +x install.sh scripts/*.sh
./install.sh
```

Requiere un VPS **Ubuntu 24.04** con **RTX 4090** visible (`nvidia-smi`) y
**sudo**. Si solo quieres el sistema sin los 45 GB de modelos:
`SKIP_MODELS=1 ./install.sh`.

## Qué deja corriendo

| Servicio   | Puerto  | Qué es                                            |
|------------|---------|---------------------------------------------------|
| ComfyUI    | 127.0.0.1:8188 | Motor de generación (API + WebUI)             |
| Dashboard  | 0.0.0.0:8899   | Estado GPU/cola en vivo (`index.html`)          |
| Túnel      | — (trycloudflare) | Quick tunnel de cloudflared al dashboard    |

El túnel es un **quick tunnel sin cuenta**: genera una URL
`*.trycloudflare.com` **nueva en cada arranque** (se ve en `~/tunnel.log`).
Para una URL estable hay que crear un named tunnel de Cloudflare (fuera de
este repos).

## Resumen de versiones clave (lo que hay en el VPS)

| Componente     | Versión / detalle                                   |
|----------------|-----------------------------------------------------|
| SO             | Ubuntu 24.04.1 LTS (Noble), kernel 6.8.0-149       |
| GPU            | NVIDIA GeForce RTX 4090 (24 GB)                    |
| Driver NVIDIA  | 580.196.07 (kernel module, traído por el proveedor)|
| CUDA Toolkit   | 12.6 (nvcc V12.6.85) + NCCL 2.23.4-1+cuda12.6      |
| ComfyUI        | v0.48.0 (commit `9d1abc0`)                         |
| PyTorch        | torch 2.11.0+cu128 (+ torchvision/torchaudio)      |
| Python (venv)  | 3.12 del sistema, venv en `~/ComfyUI/venv`         |
| Node.js        | 26.12.1, npm 12.2.2                                 |
| cloudflared    | 2026.12.0 (binario en `~/cloudflared`)             |
| ffmpeg         | 6.1.1                                               |
| CPU / RAM      | AMD EPYC 7402 (96 vCPU) · 64 GB · 89 GB NVMe        |

> **Nota sobre el driver:** el VPS llega con el driver ya instalado
> (HostedAI). `01_gpu_cuda.sh` **no** reinstala el driver (eso requiere
> reboot); solo verifica que existe y asegura el toolkit CUDA por apt.
