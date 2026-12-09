import json, time, urllib.request, os, shutil

BASE = "http://127.0.0.1:8188"
OUT = os.path.expanduser("~/ComfyUI/output")
INP = os.path.expanduser("~/ComfyUI/input")
CANON = "The Companion of AgenticOS is a chibi low-poly robot with a faceted slate-gray body, a black visor face with two oval glowing green eyes and a green smile, glowing green hexagons on its torso and a cluster of hexagons on its back, a central antenna with a green orb and two small side antennae. Short rounded proportions, kind expression, always on dark brand backgrounds."
NEGW = "low quality, blurry, deformed, distorted, static, frozen, watermark, text, subtitles"

def submit(wf):
    req = urllib.request.Request(BASE+"/prompt", data=json.dumps({"prompt": wf}).encode(), headers={"Content-Type":"application/json"})
    return json.loads(urllib.request.urlopen(req).read())["prompt_id"]

def wait(pid, tag, limit=1500):
    t0 = time.time()
    while time.time() - t0 < limit:
        time.sleep(4)
        h = json.loads(urllib.request.urlopen(f"{BASE}/history/{pid}").read())
        if pid in h:
            st = h[pid]["status"]; s = st.get("status_str")
            if s == "error":
                for m in st.get("messages", []):
                    if m and m[0] == "execution_error": print(tag, "ERR", m[1].get("exception_message","")[:250], flush=True)
            print(tag, "DONE", round(time.time()-t0,1), "s", s, flush=True)
            return h[pid]
    print(tag, "TIMEOUT", flush=True); return None

def flux(prompt, w, h, seed, prefix):
    return {
     "1": {"class_type":"CheckpointLoaderSimple","inputs":{"ckpt_name":"flux1-schnell-fp8.safetensors"}},
     "4": {"class_type":"CLIPTextEncode","inputs":{"clip":["1",1],"text":prompt}},
     "5": {"class_type":"CLIPTextEncode","inputs":{"clip":["1",1],"text":""}},
     "6": {"class_type":"EmptyLatentImage","inputs":{"width":w,"height":h,"batch_size":1}},
     "7": {"class_type":"ModelSamplingFlux","inputs":{"model":["1",0],"max_shift":1.15,"base_shift":0.5,"width":w,"height":h}},
     "8": {"class_type":"KSampler","inputs":{"model":["7",0],"positive":["4",0],"negative":["5",0],"latent_image":["6",0],"seed":seed,"steps":4,"cfg":1.0,"sampler_name":"euler","scheduler":"simple","denoise":1.0}},
     "9": {"class_type":"VAEDecode","inputs":{"samples":["8",0],"vae":["1",2]}},
     "10":{"class_type":"SaveImage","inputs":{"images":["9",0],"filename_prefix":prefix}}}

def wan(seed_img, prompt, prefix, w, h, frames):
    return {
     "1": {"class_type":"UNETLoader","inputs":{"unet_name":"wan2.1_i2v_480p_14B_fp8_e4m3fn.safetensors","weight_dtype":"default"}},
     "2": {"class_type":"CLIPLoader","inputs":{"clip_name":"umt5_xxl_fp8_e4m3fn_scaled.safetensors","type":"wan","device":"default"}},
     "3": {"class_type":"CLIPVisionLoader","inputs":{"clip_name":"clip_vision_h.safetensors"}},
     "4": {"class_type":"VAELoader","inputs":{"vae_name":"wan_2.1_vae.safetensors"}},
     "5": {"class_type":"LoadImage","inputs":{"image":seed_img}},
     "6": {"class_type":"CLIPVisionEncode","inputs":{"clip_vision":["3",0],"image":["5",0],"crop":"center"}},
     "7": {"class_type":"CLIPTextEncode","inputs":{"clip":["2",0],"text":prompt}},
     "8": {"class_type":"CLIPTextEncode","inputs":{"clip":["2",0],"text":NEGW}},
     "9": {"class_type":"WanImageToVideo","inputs":{"positive":["7",0],"negative":["8",0],"vae":["4",0],"width":w,"height":h,"length":frames,"batch_size":1,"clip_vision_output":["6",0],"start_image":["5",0]}},
     "10":{"class_type":"ModelSamplingSD3","inputs":{"model":["1",0],"shift":8.0}},
     "11":{"class_type":"KSampler","inputs":{"model":["10",0],"positive":["9",0],"negative":["9",1],"latent_image":["9",2],"seed":7,"steps":20,"cfg":5.0,"sampler_name":"uni_pc","scheduler":"simple","denoise":1.0}},
     "12":{"class_type":"VAEDecode","inputs":{"samples":["11",0],"vae":["4",0]}},
     "13":{"class_type":"CreateVideo","inputs":{"images":["12",0],"fps":16.0}},
     "14":{"class_type":"SaveVideo","inputs":{"video":["13",0],"filename_prefix":prefix,"format":"mp4","codec":"auto"}}}

# Espera a que el piloto (1.5) termine antes de encolar esto
print("MAS_ESPERANDO_PILOTO", flush=True)
for _ in range(90):
    try:
        log = open(os.path.expanduser("~/video.log")).read()
        if "1.5 DONE" in log or "VIDEO_BATCH_DONE" in log: break
    except Exception: pass
    time.sleep(30)
print("MAS_BATCH_START", flush=True)

FLUXJOBS = [
 ("4.1", flux(CANON+" Standing next to a big glowing clock of light, countdown mood, empty dark space above for text overlay, premium editorial illustration, no text.", 1024, 1024, 41, "bloque4/4.1_cuenta_regresiva_v1")),
 ("4.2", flux("A living pyramid valley at dawn, golden morning light, paths of green light waking up, a new day beginning, low-poly game world, premium stylized 3D illustration, no text.", 1216, 704, 42, "bloque4/4.2_hoy_es_el_taller_v1")),
 ("4.3", flux(CANON+" Presenting an empty holographic panel floating beside it, space for text overlay later, dark brand background, premium editorial illustration, no text.", 1024, 1024, 43, "bloque4/4.3_oferta_fundador_v1")),
 ("4.4", flux("A tall door of green light slightly ajar in complete darkness, warm light escaping through the gap, cinematic, deep blacks, no text.", 1024, 1024, 44, "bloque4/4.4_pocos_lugares_v1")),
 ("4.5", flux("A great hive of golden and green glowing hexagons fully lit in celebration, particles of light rising like fireworks, night, low-poly world, premium stylized 3D illustration, no text.", 1216, 704, 45, "bloque4/4.5_cierre_v1")),
]
for tag, w_ in FLUXJOBS:
    wait(submit(w_), tag)

COVER_PROMPT = "slow cinematic push-in, gentle light shimmer, floating dust of green light, seamless loop, the artwork stays completely unchanged"
for i in range(1, 9):
    wait(submit(wan(f"portada_{i}.webp", COVER_PROMPT, f"bloque3b/3B.{i}_portada_animada_v1", 480, 480, 49)), f"3B.{i}")

# 4.6 y 4.7: semilla FLUX -> copiar a input -> Wan
SEEDS = [
 ("4.6", "Abstract background of glowing green hexagons floating in darkness, soft depth of field, premium motion-graphics still, no text.", 832, 1472, 46, "semilla_hexagonos.png",
  "glowing green hexagons slowly pulsing and drifting upward, particles of light floating, seamless loop, dark background", "bloque4/4.6_loop_hexagonos_v1"),
 ("4.7", "A path of green light winding through a dark low-poly valley toward a glowing pyramid, cinematic vertical composition, no text.", 832, 1472, 47, "semilla_camino.png",
  "camera slowly advancing along a path of green light through a dark valley, light flowing forward, seamless loop", "bloque4/4.7_loop_camino_v1"),
]
for tag, prompt, w, h, seed, seedname, vprompt, vprefix in SEEDS:
    r = wait(submit(flux(prompt, w, h, seed, "bloque4/seed_"+tag)), tag+"_seed")
    try:
        imgs = []
        for node in r["outputs"].values():
            for im in node.get("images", []): imgs.append(os.path.join(OUT, im.get("subfolder",""), im["filename"]))
        if imgs: shutil.copy(imgs[0], os.path.join(INP, seedname)); print(tag, "SEED_OK", seedname, flush=True)
    except Exception as e:
        print(tag, "SEED_ERR", str(e)[:150], flush=True); continue
    wait(submit(wan(seedname, vprompt, vprefix, 480, 832, 49)), tag)
print("MAS_BATCH_DONE", flush=True)
