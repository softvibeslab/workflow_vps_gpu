import json, time, urllib.request

WF = {
 "1": {"class_type":"CheckpointLoaderSimple","inputs":{"ckpt_name":"flux1-schnell-fp8.safetensors"}},
 "4": {"class_type":"CLIPTextEncode","inputs":{"clip":["1",1],"text":"Podcast cover background without text, dark charcoal background, a sunrise made of ascending green data streams over a calm desk silhouette, sense of order and a fresh start, premium editorial illustration, deep blacks, one glowing green accent color, no text, no letters"}},
 "5": {"class_type":"CLIPTextEncode","inputs":{"clip":["1",1],"text":""}},
 "6": {"class_type":"EmptyLatentImage","inputs":{"width":1024,"height":1024,"batch_size":1}},
 "7": {"class_type":"ModelSamplingFlux","inputs":{"model":["1",0],"max_shift":1.15,"base_shift":0.5,"width":1024,"height":1024}},
 "8": {"class_type":"KSampler","inputs":{"model":["7",0],"positive":["4",0],"negative":["5",0],"latent_image":["6",0],"seed":42,"steps":4,"cfg":1.0,"sampler_name":"euler","scheduler":"simple","denoise":1.0}},
 "9": {"class_type":"VAEDecode","inputs":{"samples":["8",0],"vae":["1",2]}},
 "10":{"class_type":"SaveImage","inputs":{"images":["9",0],"filename_prefix":"bloque3/3.9_momentum_resumen_v1"}}
}
t0=time.time()
req=urllib.request.Request("http://127.0.0.1:8188/prompt", data=json.dumps({"prompt":WF}).encode(), headers={"Content-Type":"application/json"})
pid=json.loads(urllib.request.urlopen(req).read())["prompt_id"]
print("PROMPT_ID", pid, flush=True)
while time.time()-t0 < 280:
    time.sleep(3)
    h=json.loads(urllib.request.urlopen(f"http://127.0.0.1:8188/history/{pid}").read())
    if pid in h:
        st=h[pid]["status"]
        outs=[o["filename"] for v in h[pid]["outputs"].values() for o in v.get("images",[])]
        print("DONE", round(time.time()-t0,1), "s", st.get("status_str"), outs, flush=True)
        if st.get("status_str")=="error":
            for m in st.get("messages",[]):
                if m and m[0]=="execution_error": print("ERR", m[1].get("exception_message","")[:300], flush=True)
        break
else:
    print("TIMEOUT", round(time.time()-t0,1), flush=True)
