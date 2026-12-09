# WORKFLOW — Reconstruir el VPS GPU AgenticOS desde cero

Paso a paso de lo que hace `install.sh` y **por qué** está en ese orden.
Todos los scripts son **idempotentes**: re-ejecutar `install.sh` sobre un
VPS ya montado no lo rompe (verifica antes de actuar).

```
install.sh
  ├─ 00_system.sh    →  base: apt, Node, cloudflared
  ├─ 01_gpu_cuda.sh  →  driver (verifica) + CUDA toolkit 12.6
  ├─ 02_comfyui.sh   →  clone ComfyUI + venv + PyTorch CUDA
  ├─ 03_models.sh    →  modelos FLUX + Wan (~45 GB, reanudable)
  ├─ 04_services.sh  →  ComfyUI :8188 + dashboard :8899 + túnel
  └─ 05_verify.sh    →  smoke test (sale con error si algo crítico falla)
```

## Por qué ese orden

1. **Sistema primero** (`00`): ComfyUI necesita `python3-venv`, `build-essential`
   (compila wheels como `kornia`/`blake3`), y `ffmpeg` (decodificación de
   video de Wan). Node y cloudflared se instalan aquí para no bloquear el
   pipeline de la GPU.

2. **GPU/CUDA segundo** (`01`): hay que tener el toolkit **antes** de instalar
   PyTorch. Importante: el driver del VPS es de la imagen (HostedAI) y el
   script NO lo reinstala (requiere reboot). Si no hay driver, el script lo
   avisa y deja que instales con el proveedor antes de continuar.

3. **ComfyUI tercero** (`02`): clona el repo (depth 1, como en el VPS), crea
   el venv y pone PyTorch **cu128** (el VPS quedó con `torch 2.11.0+cu128`;
   el `setup.sh` original pidió cu124 pero el resultado real era cu128 —
   nos alineamos al estado real). Copia el custom node local.

4. **Modelos cuarto** (`03`): 45 GB, se descargan con `wget -c` (reanuda si
   se corta). Un modelo que falle NO detiene el resto (se reporta `FAIL` y
   sigue), para que puedas re-ejecutar solo lo faltante. Crea el symlink
   `checkpoints/flux1-schnell-fp8.safetensors` → `diffusion_models/...` que
   usa `gen_test.py` vía `CheckpointLoaderSimple`.

5. **Servicios quinto** (`04`): levanta ComfyUI (espera hasta que responde en
   :8188, máx ~3 min), el dashboard HTTP (:8899), el updater (bucle de
   `update.py`) y el túnel de cloudflared (quick tunnel, URL aleatoria).
   Sincroniza los archivos custom (dashboard + `gen_*.py`) de este repo a `~/`.

6. **Verificación último** (`05`): comprueba GPU visible, ComfyUI API,
   `torch.cuda.is_available()`, los 8 modelos presentes, dashboard y túnel.
   Sale con `exit != 0` si algo crítico falla (útil en CI/automação).

## Flags

| Variable | Efecto |
|----------|--------|
| `SKIP_MODELS=1` | salta los 45 GB de modelos (útil para probar el resto) |
| `SKIP_SERVICES=1` | no levanta ComfyUI/dashboard/túnel |
| `HOME_DIR` | cambia el home (por defecto `$HOME`) |
| `CU_IDX` | index de PyTorch (por defecto `whl/cu128`) |

## Verificación post-instalación

```bash
./scripts/05_verify.sh
curl -s http://127.0.0.1:8188/system_stats | python3 -m json.tool | head
curl -s http://127.0.0.1:8899/status.json | python3 -m json.tool
grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' ~/tunnel.log | tail -1
```

Test de generación mínimo (1 imagen FLUX):

```bash
python3 ~/gen_test.py     # espera ~30-60 s en una 4090 (4 steps)
```

Test de video Wan 2.1 (lento, varios minutos):

```bash
setsid nohup ~/ComfyUI/venv/bin/python ~/gen_video.py > ~/video.log 2>&1 < /dev/null &
```

## Diferencias respecto al `setup.sh` original

| Tema | setup.sh original | Este workflow |
|------|-------------------|---------------|
| PyTorch | `--index-url cu124` | `cu128` (estado real del VPS: `torch 2.11.0+cu128`) |
| `ae.safetensors` | `FAIL` (falló la descarga) | se reintenta (ahora sí descarga) |
| Driver/CUDA | no toca (asumía ya-instalado) | verifica driver + instala toolkit 12.6 |
| Servicios | solo ComfyUI | + dashboard + updater + túnel |
| Custom node | no copia | copia `websocket_image_save.py` |
| Idempotencia | re-clonaba/rompía | verifica y reutiliza |
| Verificación | solo "responde :8188" | `05_verify.sh` completo |

## Persistencia / producción (opcional, fuera del core)

El VPS actual corre todo con `nohup` y muere con el reboot. Para producción:
- **systemd units** para ComfyUI/dashboard (no están — el VPS no los tiene).
- **Named tunnel** de Cloudflare (quick tunnel = URL aleatoria por arranque).
- **Swap/monitoring**: no hay swap (64 GB RAM sobran, pero un hang de GPU
  podría matarlo).
- **Autostart** de `update.py` (hoy es un bucle `nohup`).

## Tiempos esperados (RTX 4090, 89 GB NVMe)

| Paso | Tiempo aprox |
|------|--------------|
| 00_system | 2–4 min |
| 01_gpu_cuda | 3–8 min (si el toolkit ya está, ~0) |
| 02_comfyui | 8–15 min (PyTorch cu128 ~2.5 GB + deps) |
| 03_models | 20–40 min (45 GB, depende de red) |
| 04_services | 1–3 min |
| 05_verify | 1 min |
| **Total** | **~40–70 min** |
