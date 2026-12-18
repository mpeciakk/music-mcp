import json, sys, time, tempfile
import httpx
import numpy as np

T0 = time.time()
MODEL = "laion/larger_clap_music_and_speech"
LIST_A = ["The Pogues – Fairytale of New York", "Peter Sandberg – Deep", "Taco Hemingway – FRASCATI",
          "Dropkick Murphys – Rose Tattoo", "Ludovico Einaudi – Nuvole Bianche", "Kendrick Lamar – HUMBLE.",
          "Daft Punk – Around the World", "Metallica – Enter Sandman", "Miles Davis – So What",
          "Dua Lipa – Levitating", "zzqxv bnmkq wpfjh"]
out = {}

def get(url):
    r = httpx.get(url, timeout=30, follow_redirects=True)
    r.raise_for_status()
    return r.content

def search(q):
    q = q.replace(" – ", " ")
    return json.loads(get("https://api.deezer.com/search?limit=5&q=" + httpx.QueryParams({"q": q})["q"].replace(" ", "%20").replace("&", "%26")))

matches = {}
for q in LIST_A:
    d = search(q)
    hit = next((t for t in d.get("data", []) if t.get("preview")), None)
    matches[q] = hit and {"id": hit["id"], "artist": hit["artist"]["name"], "title": hit["title"], "preview": hit["preview"]}
out["deezer_matches"] = {q: (m and f'{m["artist"]} – {m["title"]} ({m["id"]})') for q, m in matches.items()}

chart = json.loads(get("https://api.deezer.com/chart/0/tracks?limit=50"))["data"]
t = time.time(); errs = 0; fifty = []
for c in chart:
    d = search(f'{c["artist"]["name"]} {c["title"]}')
    if "error" in d: errs += 1; continue
    hit = next((x for x in d.get("data", []) if x.get("preview")), None)
    if hit: fifty.append(hit)
out["deezer_50_searches"] = {"seconds": round(time.time() - t, 1), "errors": errs, "matched": len(fifty)}

import essentia
essentia.log.infoActive = False
essentia.log.warningActive = False
import essentia.standard as es

def decode(url):
    with tempfile.NamedTemporaryFile(suffix=".mp3") as f:
        f.write(get(url)); f.flush()
        return es.MonoLoader(filename=f.name, sampleRate=48000)(), es.MonoLoader(filename=f.name, sampleRate=44100)()

a48, a44 = decode(matches[LIST_A[0]]["preview"])
out["decode"] = {"len48_s": round(len(a48) / 48000, 2), "len44_s": round(len(a44) / 44100, 2), "dtype": str(a48.dtype)}

t = time.time()
import torch
from transformers import ClapModel, ClapProcessor
model = ClapModel.from_pretrained(MODEL).eval()
proc = ClapProcessor.from_pretrained(MODEL)
out["clap_load_s"] = round(time.time() - t, 1)
fe = proc.feature_extractor
out["feature_extractor"] = {"truncation": fe.truncation, "padding": fe.padding, "max_length_s": fe.max_length_s, "sampling_rate": fe.sampling_rate}

WIN = 10 * 48000
def windows(a):
    return [a[i:i + WIN] for i in range(0, len(a) - WIN + 1, WIN)] or [a]

def audio_embed(a):
    w = windows(a)
    inp = proc(audio=w, sampling_rate=48000, return_tensors="pt")
    with torch.no_grad():
        e = model.get_audio_features(**inp).pooler_output
    m = e.mean(0)
    return (m / m.norm()).numpy()

def text_embed(texts):
    inp = proc(text=texts, return_tensors="pt", padding=True)
    with torch.no_grad():
        return model.get_text_features(**inp).pooler_output.numpy()

rhythm = es.RhythmExtractor2013(method="multifeature")
keyx = es.KeyExtractor()

labels = [f"This is {x} music" for x in ["instrumental", "vocal"]]
genres = [f"This is {x} music" for x in ["classical", "rap", "pop", "rock", "jazz", "electronic", "folk"]]
scale = float(model.logit_scale_a.exp())
out["logit_scale_a_exp"] = round(scale, 4)

w0 = windows(a48)[0]
with torch.no_grad():
    joint = model(**proc(text=genres, audio=[w0], sampling_rate=48000, return_tensors="pt", padding=True))
p_joint = torch.softmax(joint.logits_per_audio[0], -1).numpy()
with torch.no_grad():
    e0 = model.get_audio_features(**proc(audio=[w0], sampling_rate=48000, return_tensors="pt")).pooler_output[0].numpy()
tg = text_embed(genres)
def softmax(x):
    x = np.exp(x - x.max()); return x / x.sum()
p_split = softmax(e0 @ tg.T * scale)
out["split_vs_joint"] = {"joint": [round(float(x), 4) for x in p_joint], "split": [round(float(x), 4) for x in p_split],
                         "max_abs_diff": float(np.abs(p_joint - p_split).max()),
                         "unscaled": [round(float(x), 4) for x in softmax(e0 @ tg.T)]}
e1, e2 = audio_embed(a48), audio_embed(a48)
out["deterministic_max_diff"] = float(np.abs(e1 - e2).max())
out["n_windows"] = len(windows(a48))
with torch.no_grad():
    full = [model.get_audio_features(**proc(audio=[a48], sampling_rate=48000, return_tensors="pt")).pooler_output[0].numpy() for _ in range(2)]
out["processor_full_30s_twice_max_diff"] = float(np.abs(full[0] - full[1]).max())

tl = text_embed(labels)
tdesc = text_embed(["instrumental piano, no vocals"])[0]
tracks = {}
embs = {}
t = time.time()
for q in LIST_A:
    m = matches[q]
    if not m: continue
    x48, x44 = decode(m["preview"])
    e = audio_embed(x48); embs[q] = e
    bpm, _, conf, _, _ = rhythm(x44)
    key, sc, strength = keyx(x44)
    tracks[q] = {"bpm": round(float(bpm), 1), "bpm_conf": round(float(conf), 2), "key": f"{key} {sc}", "key_strength": round(float(strength), 2),
                 "vocal_p": round(float(softmax(e @ tl.T * scale)[1]), 3),
                 "genre": genres[int(np.argmax(e @ tg.T))][8:-6], "genre_p": round(float(softmax(e @ tg.T * scale).max()), 3),
                 "desc_cos": round(float(e @ tdesc), 3)}
out["list_a_seconds"] = round(time.time() - t, 1)
out["tracks"] = tracks
seed = embs[LIST_A[0]]
out["similar_to_pogues"] = sorted(((round(float(seed @ e), 3), q) for q, e in embs.items() if q != LIST_A[0]), reverse=True)
out["match_desc"] = sorted(((v["desc_cos"], q) for q, v in tracks.items()), reverse=True)

t = time.time()
for h in fifty:
    x48, x44 = decode(h["preview"]); audio_embed(x48); rhythm(x44); keyx(x44)
out["analyse_50_seconds"] = round(time.time() - t, 1)
out["total_s"] = round(time.time() - T0, 1)
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
