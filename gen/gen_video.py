import json, time, urllib.request

CH = "A small chibi low-poly robot with a black visor face, glowing green oval eyes and a green smile, glowing green hexagons on its torso, a central antenna with a green orb. "
NEG = "low quality, blurry, deformed, distorted, static, frozen, watermark, text, subtitles"

def wf(seed_img, prompt, prefix):
    return {
     "1": {"class_type":"UNETLoader","inputs":{"unet_name":"wan2.1_i2v_480p_14B_fp8_e4m3fn.safetensors","weight_dtype":"default"}},
     "2": {"class_type":"CLIPLoader","inputs":{"clip_name":"umt5_xxl_fp8_e4m3fn_scaled.safetensors","type":"wan","device":"default"}},
     "3": {"class_type":"CLIPVisionLoader","inputs":{"clip_name":"clip_vision_h.safetensors"}},
     "4": {"class_type":"VAELoader","inputs":{"vae_name":"wan_2.1_vae.safetensors"}},
     "5": {"class_type":"LoadImage","inputs":{"image":seed_img}},
     "6": {"class_type":"CLIPVisionEncode","inputs":{"clip_vision":["3",0],"image":["5",0],"crop":"center"}},
     "7": {"class_type":"CLIPTextEncode","inputs":{"clip":["2",0],"text":prompt}},
     "8": {"class_type":"CLIPTextEncode","inputs":{"clip":["2",0],"text":NEG}},
     "9": {"class_type":"WanImageToVideo","inputs":{"positive":["7",0],"negative":["8",0],"vae":["4",0],"width":480,"height":832,"length":81,"batch_size":1,"clip_vision_output":["6",0],"start_image":["5",0]}},
     "10":{"class_type":"ModelSamplingSD3","inputs":{"model":["1",0],"shift":8.0}},
     "11":{"class_type":"KSampler","inputs":{"model":["10",0],"positive":["9",0],"negative":["9",1],"latent_image":["9",2],"seed":7,"steps":20,"cfg":5.0,"sampler_name":"uni_pc","scheduler":"simple","denoise":1.0}},
     "12":{"class_type":"VAEDecode","inputs":{"samples":["11",0],"vae":["4",0]}},
     "13":{"class_type":"CreateVideo","inputs":{"images":["12",0],"fps":16.0}},
     "14":{"class_type":"SaveVideo","inputs":{"video":["13",0],"filename_prefix":prefix,"format":"mp4","codec":"auto"}}}

F = "companero_frente_v1.png"; T = "companero_trescuartos_v1.png"
JOBS = [
 ("1.1", F, CH+"Overwhelmed in front of a tall pile of papers and glowing screens, camera slowly pushing in, warm light, papers subtly floating, cinematic smooth motion.", "bloque1/1.1_hook_v1"),
 ("1.2", T, CH+"Repeating the same task in a loop, stamping the same document again and again, a wall clock spinning fast behind it, time-lapse feel, cinematic smooth motion.", "bloque1/1.2_problema_v1"),
 ("1.3", F, CH+"Connecting glowing green nodes of light with its hands, floating task cards sorting themselves into a neat board, synapses of green light, cinematic smooth motion.", "bloque1/1.3_construccion_v1"),
 ("1.4", T, CH+"Celebrating with a small jump next to a completed green dashboard board, a living pyramid of light in the background, green particles rising, cinematic smooth motion.", "bloque1/1.4_resultado_v1"),
 ("1.5", F, CH+"Pointing directly at the camera, friendly welcoming gesture, dark brand background, green accent rim light, cinematic smooth motion.", "bloque1/1.5_cta_v1"),
 ("2.1", F, CH+"Breathing softly, its antenna orb pulsing with green light, gentle idle motion, seamless loop.", "bloque2/2.1_idle_v1"),
 ("2.2", F, CH+"Raising one hand and waving hello at the camera, friendly, seamless loop.", "bloque2/2.2_saludo_v1"),
 ("2.3", F, CH+"A short happy jump, green particles bursting around it, celebrating, seamless loop.", "bloque2/2.3_celebra_v1"),
 ("2.4", F, CH+"Looking up thoughtfully, a small glowing hexagon spinning above its head, seamless loop.", "bloque2/2.4_piensa_v1"),
 ("2.5", F, CH+"Pointing to the side with one hand, presenting something invisible, seamless loop.", "bloque2/2.5_senala_v1"),
 ("2.6", F, CH+"Typing in front of a holographic green dashboard board, focused, seamless loop.", "bloque2/2.6_trabaja_v1"),
]
print("VIDEO_BATCH_START", flush=True)
for tag, seed, prompt, prefix in JOBS:
    t0 = time.time()
    try:
        req = urllib.request.Request("http://127.0.0.1:8188/prompt", data=json.dumps({"prompt": wf(seed, prompt, prefix)}).encode(), headers={"Content-Type":"application/json"})
        pid = json.loads(urllib.request.urlopen(req).read())["prompt_id"]
    except Exception as e:
        print(tag, "SUBMIT_ERROR", str(e)[:200], flush=True); continue
    estado = "TIMEOUT"
    while time.time() - t0 < 1500:
        time.sleep(5)
        h = json.loads(urllib.request.urlopen(f"http://127.0.0.1:8188/history/{pid}").read())
        if pid in h:
            st = h[pid]["status"]; estado = st.get("status_str")
            if estado == "error":
                for m in st.get("messages", []):
                    if m and m[0] == "execution_error": print(tag, "ERR", m[1].get("exception_message","")[:250], flush=True)
            break
    print(tag, "DONE", round(time.time()-t0, 1), "s", estado, flush=True)
print("VIDEO_BATCH_DONE", flush=True)
