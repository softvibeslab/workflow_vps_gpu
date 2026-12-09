#!/usr/bin/env python3
"""Recolector del dashboard GPU AgenticOS: escribe status.json junto a index.html."""
import json, os, shutil, subprocess, time, urllib.request
from datetime import datetime, timezone, timedelta

HOME = os.path.expanduser("~")
OUT = os.path.join(HOME, "gpu-status", "status.json")
START = datetime(2026, 12, 9, 20, 8, 0, tzinfo=timezone.utc)  # «Tu GPU está lista» ~15:08 EST
CANCUN = timezone(timedelta(hours=-5))

def run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return ""

def main():
    now = datetime.now(timezone.utc)
    # GPU
    gpu = {"util": 0, "vram_usada": "—", "vram_total": "—", "vram_pct": 0, "temp": "—"}
    raw = run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu",
               "--format=csv,noheader,nounits"])
    if raw:
        try:
            u, mu, mt, t = [x.strip() for x in raw.split(",")]
            gpu = {"util": int(float(u)), "vram_usada": f"{int(float(mu))/1024:.1f} GB",
                   "vram_total": f"{int(float(mt))/1024:.0f} GB",
                   "vram_pct": round(float(mu) / float(mt) * 100), "temp": f"{t} °C"}
        except Exception:
            pass
    # Instalación (marcas del setup.log)
    log = ""
    try:
        log = open(os.path.join(HOME, "setup.log")).read()
    except Exception:
        pass
    fases = [("APT_DONE", "Paquetes del sistema"), ("COMFY_INSTALLED", "ComfyUI + PyTorch"),
             ("FLUX_DONE", "Modelos FLUX (imagen)"), ("WAN_DONE", "Modelos Wan (video)"),
             ("COMFY_READY", "ComfyUI respondiendo"), ("SETUP_DONE", "Instalación completa")]
    instalacion = [{"nombre": n, "hecho": (k in log)} for k, n in fases]
    # Modelos en disco
    modelos = []
    mroot = os.path.join(HOME, "ComfyUI", "models")
    for dp, _, fns in os.walk(mroot):
        for fn in fns:
            if fn.endswith(".safetensors"):
                p = os.path.join(dp, fn)
                gb = os.path.getsize(p) / 1e9
                if gb > 0.05:
                    modelos.append({"nombre": fn, "gb": round(gb, 1)})
    modelos.sort(key=lambda m: -m["gb"])
    # ComfyUI vivo
    comfy = {"activo": False, "en_cola": 0, "corriendo": 0}
    try:
        urllib.request.urlopen("http://127.0.0.1:8188/system_stats", timeout=3)
        comfy["activo"] = True
        q = json.loads(urllib.request.urlopen("http://127.0.0.1:8188/queue", timeout=3).read())
        comfy["en_cola"] = len(q.get("queue_pending", []))
        comfy["corriendo"] = len(q.get("queue_running", []))
    except Exception:
        pass
    # Inventario por bloque (salidas de ComfyUI)
    bloques = [("bloque1", "Bloque 1 · Piloto del taller", 5), ("bloque2", "Bloque 2 · Loops del Compañero", 6),
               ("bloque3", "Bloque 3 · Imágenes", 16), ("bloque3b", "Bloque 3B · Portadas animadas", 8),
               ("bloque4", "Bloque 4 · Lanzamiento", 7)]
    inv, total = [], 0
    oroot = os.path.join(HOME, "ComfyUI", "output")
    for d, nombre, tot in bloques:
        n = 0
        p = os.path.join(oroot, d)
        if os.path.isdir(p):
            n = sum(1 for f in os.listdir(p) if f.lower().endswith((".png", ".jpg", ".mp4", ".webp")))
        inv.append({"nombre": nombre, "hechas": n, "total": tot})
        total += n
    # Reloj de créditos
    trans = now - START
    mins = int(trans.total_seconds() // 60)
    nxt = START + timedelta(hours=1)
    faltan = int((nxt - now).total_seconds() // 60)
    reloj = {"transcurrido": f"{mins} min",
             "siguiente_cargo": (f"~{nxt.astimezone(CANCUN).strftime('%H:%M')} (en {faltan} min)" if faltan >= 0
                                 else "ya cayó el 2º cargo")}
    data = {"actualizado": now.astimezone(CANCUN).strftime("%H:%M:%S"), "gpu": gpu,
            "comfyui": comfy, "instalacion": instalacion, "modelos": modelos,
            "disco_libre": f"{shutil.disk_usage('/').free/1e9:.0f} GB",
            "inventario": {"total": total, "bloques": inv}, "reloj": reloj}
    tmp = OUT + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, ensure_ascii=False)
    os.replace(tmp, OUT)

if __name__ == "__main__":
    main()
