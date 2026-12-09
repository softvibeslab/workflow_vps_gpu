import json, time, urllib.request

def run(wf, tag, limit=300):
    t0=time.time()
    req=urllib.request.Request("http://127.0.0.1:8188/prompt", data=json.dumps({"prompt":wf}).encode(), headers={"Content-Type":"application/json"})
    pid=json.loads(urllib.request.urlopen(req).read())["prompt_id"]
    while time.time()-t0 < limit:
        time.sleep(3)
        h=json.loads(urllib.request.urlopen(f"http://127.0.0.1:8188/history/{pid}").read())
        if pid in h:
            st=h[pid]["status"]
            print(tag, "DONE", round(time.time()-t0,1), "s", st.get("status_str"), flush=True)
            if st.get("status_str")=="error":
                for m in st.get("messages",[]):
                    if m and m[0]=="execution_error": print(tag, "ERR", m[1].get("exception_message","")[:250], flush=True)
            return
    print(tag, "TIMEOUT", flush=True)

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

CANON = "The Companion of AgenticOS is a chibi low-poly robot with a faceted slate-gray body, a black visor face with two oval glowing green eyes and a green smile, glowing green hexagons on its torso and a cluster of hexagons on its back, a central antenna with a green orb and two small side antennae. Short rounded proportions, kind expression, always on dark brand backgrounds."
WORLD = " Low-poly game world at brand dusk, near-black background, glowing green accents, gold light details, premium stylized 3D illustration, no text."
JOBS = [
 ("3.1", flux(CANON+" Standing beside a glowing campfire in a low-poly camp with tents of light, a valley of a living pyramid in the dark background."+WORLD, 1216, 704, 11, "bloque3/3.1_mundo_campamento_v1")),
 ("3.2", flux("A low-poly work table seen from a low angle with six glowing green context nodes floating above it connected by lines of light, a workshop of light in a dark valley."+WORLD, 1216, 704, 12, "bloque3/3.2_mundo_taller_v1")),
 ("3.3", flux("Blue towers of automation in a low-poly citadel, rivers of data flowing between them, night, blue and green lights, a living pyramid silhouette behind."+WORLD, 1216, 704, 13, "bloque3/3.3_mundo_ciudadela_v1")),
 ("3.4", flux("Aerial view of a great hive made of golden and green glowing hexagons, the heart of a low-poly world at night, paths of light converging into it."+WORLD, 1216, 704, 14, "bloque3/3.4_mundo_colmena_v1")),
 ("3.5", flux(CANON+" Standing beside a glowing campfire in a low-poly camp with tents of light at dawn, soft golden morning light, a valley of a living pyramid in the background. Low-poly game world, glowing green accents, premium stylized 3D illustration, no text.", 1216, 704, 15, "bloque3/3.5_mundo_campamento_amanecer_v1")),
 ("3.6", flux("A low-poly work table with six glowing green context nodes floating above it, at dawn, soft golden morning light entering a workshop of light. Low-poly game world, glowing green accents, premium stylized 3D illustration, no text.", 1216, 704, 16, "bloque3/3.6_mundo_taller_amanecer_v1")),
 ("3.7", flux("Blue towers of automation in a low-poly citadel at dawn, rivers of data, soft golden morning sky, blue and green lights. Low-poly game world, premium stylized 3D illustration, no text.", 1216, 704, 17, "bloque3/3.7_mundo_ciudadela_amanecer_v1")),
 ("3.8", flux("Aerial view of a great hive of golden and green glowing hexagons at dawn, soft golden morning light, paths of light converging into it. Low-poly game world, premium stylized 3D illustration, no text.", 1216, 704, 18, "bloque3/3.8_mundo_colmena_amanecer_v1")),
 ("3.10", flux("Podcast cover background without text, diptych: on the left a chat inbox overflowing with chaotic glowing message bubbles, on the right the same inbox calm and ordered with a soft green glow, dark charcoal background, premium editorial illustration, deep blacks, one green accent color, no text, no letters", 1024, 1024, 20, "bloque3/3.10_momentum_whatsapp_v1")),
 ("3.11", flux("Podcast cover background without text, an hourglass returning time: green light sand falling upwards, dark charcoal background, premium editorial illustration, deep blacks, one glowing green accent color, no text, no letters", 1024, 1024, 21, "bloque3/3.11_momentum_reloj_v1")),
 ("3.12", flux("Podcast cover background without text, a single glowing green neuron lighting up in complete darkness, delicate synapse sparks, dark charcoal background, premium editorial illustration, deep blacks, one green accent color, no text, no letters", 1024, 1024, 22, "bloque3/3.12_momentum_neurona_v1")),
 ("3.13", flux("Two paths of light splitting apart in darkness, a small silhouette choosing the luminous green path, the other path fading grey, cinematic vertical composition, deep blacks, green and gold light, no text", 832, 1472, 23, "bloque3/3.13_lineas_caminos_v1")),
 ("3.14", flux("A mirror of light: the same small silhouette in two different mornings, one grey and chaotic, one calm and green-lit, reflected across a vertical beam of light, cinematic vertical composition, deep blacks, no text", 832, 1472, 24, "bloque3/3.14_lineas_espejo_v1")),
 ("3.15", flux("Golden threads of possible futures crossing a black sky like a web of variants, one thread glowing brighter green, cinematic vertical composition, deep blacks, no text", 832, 1472, 25, "bloque3/3.15_lineas_hilos_v1")),
 ("3.16", flux(CANON+" Standing as a guardian beside a tall door of green light in darkness, golden threads in the black sky, cinematic vertical composition, no text.", 832, 1472, 26, "bloque3/3.16_lineas_guardian_v1")),
]
print("BATCH_START", flush=True)
for tag, wf in JOBS:
    run(wf, tag)
print("BATCH_DONE", flush=True)
