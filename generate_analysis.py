"""Generate full analysis JSON for the music analyzer app (CLAP + librosa)."""
import warnings, os, json
warnings.filterwarnings("ignore")
import torch; torch.set_num_threads(2)
import librosa, numpy as np
from transformers import ClapProcessor, ClapModel, ClapTextModelWithProjection, ClapAudioModelWithProjection
import torch.nn.functional as F
AUDIO = os.environ["AUDIO_PATH"]
OUT = os.environ.get("ANALYSIS_OUTPUT", "analysis.json")
SR = 48000

import scipy.signal as ss

wav, sr = librosa.load(AUDIO, sr=SR, mono=True, dtype=np.float32)
dur = len(wav)/sr

# ---------- sections from loudness novelty ----------
hop = 512
rms = librosa.feature.rms(y=wav, hop_length=hop)[0]
db = librosa.amplitude_to_db(rms, ref=np.max)
t_rms = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop)
db_s = np.convolve(db, np.ones(43)/43, mode="same")
nov = np.abs(np.diff(db_s))
pk, _ = ss.find_peaks(nov, height=np.percentile(nov, 97), distance=43*5)
bounds = [0.0] + [round(float(librosa.frames_to_time(p, sr=sr, hop_length=hop)), 1) for p in pk] + [round(dur,1)]
bounds = sorted(set(b for b in bounds if 0 < b < dur - 3))
sections = []
starts = [0.0] + bounds
for i, st in enumerate(starts):
    en = bounds[i] if i < len(bounds) else dur
    if en - st >= 3:
        sections.append({"start": round(st,1), "end": round(en,1)})

# ---------- dynamics per section ----------
for sec in sections:
    m = (t_rms >= sec["start"]) & (t_rms < sec["end"])
    seg_db = db[m]
    mean_db = float(seg_db.mean())
    # map to dynamics marking
    if mean_db < -30: mk = "pp"
    elif mean_db < -22: mk = "p"
    elif mean_db < -17: mk = "mp"
    elif mean_db < -12: mk = "mf"
    elif mean_db < -8: mk = "f"
    else: mk = "ff"
    sec["dynamics"] = {"mean_db": round(mean_db,1), "marking": mk,
                       "min_db": round(float(seg_db.min()),1), "max_db": round(float(seg_db.max()),1)}

# global dynamics curve (downsampled for the frontend)
step = max(1, len(db)//300)
curve = [{"t": round(float(t),1), "db": round(float(d),1)} for t, d in zip(t_rms[::step], db[::step])]

# ---------- key / scale ----------
wav22, sr22 = librosa.load(AUDIO, sr=22050, mono=True, dtype=np.float32)
chroma = librosa.feature.chroma_cqt(y=wav22, sr=sr22)
chr_mean = chroma.mean(axis=1)
majp = np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88])
minp = np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
def corr(a,b):
    a=a-a.mean(); b=b-b.mean()
    return float((a@b)/(np.linalg.norm(a)*np.linalg.norm(b)+1e-9))
names = ["C","C#","D","D#","E","F","F#","G","G#","A","A#","B"]
kscores = []
for rot in range(12):
    kscores.append({"key": f"{names[rot]} major", "score": round(corr(chr_mean, np.roll(majp,rot)),3)})
    kscores.append({"key": f"{names[rot]} minor", "score": round(corr(chr_mean, np.roll(minp,rot)),3)})
kscores.sort(key=lambda x: -x["score"])
key = kscores[0]

# ---------- chords ----------
templates = {}
for r_i, name in enumerate(names):
    for suf, third, fifth in [("maj",4,7),("min",3,7)]:
        v = np.zeros(12)
        v[r_i]=1; v[(r_i+third)%12]=1; v[(r_i+fifth)%12]=1
        templates[f"{name}{suf}"] = v
hopc = 8192
chw = librosa.feature.chroma_cqt(y=wav22, sr=sr22, hop_length=hopc)
chords = []
for i in range(chw.shape[1]):
    v = chw[:,i]; v = v/(np.linalg.norm(v)+1e-9)
    best = max(templates.items(), key=lambda kv: float(v @ (kv[1]/np.linalg.norm(kv[1]))))
    chords.append(best[0])
runs = []
for i, c in enumerate(chords):
    ts = i*hopc/sr22
    if runs and runs[-1]["chord"] == c:
        runs[-1]["dur"] += hopc/sr22
    else:
        runs.append({"chord": c, "start": round(ts,1), "dur": round(hopc/sr22,1)})
runs = [r for r in runs if r["dur"] >= 1.5]
# merge consecutive same chords
merged = []
for r in runs:
    if merged and merged[-1]["chord"] == r["chord"]:
        merged[-1]["dur"] = round(merged[-1]["dur"] + r["dur"],1)
    else:
        merged.append(r)
from collections import Counter
chord_counts = Counter(r["chord"] for r in merged)
progression = [{"chord": r["chord"], "start": r["start"], "dur": r["dur"]} for r in merged]

# ---------- techniques ----------
on = librosa.onset.onset_detect(y=wav22, sr=sr22, hop_length=256, units="time")
iois = np.diff(on)
Hc, Pc = librosa.decompose.hpss(librosa.stft(wav22))
p_h_ratio = float(np.abs(Pc).mean()/(np.abs(Hc).mean()+1e-9))
fl = librosa.feature.spectral_flatness(y=wav22)
tempo = float(librosa.beat.tempo(y=wav22, sr=sr22)[0])
techniques = {
    "onset_rate": round(float(len(on)/dur),2),
    "median_ioi_s": round(float(np.median(iois)),3),
    "percussive_harmonic_ratio": round(p_h_ratio,3),
    "spectral_flatness": round(float(fl.mean()),4),
    "tempo_bpm": round(tempo,1),
    "interpretation": ("pizzicato / detached plucking dominates — short median IOI, high percussive transient ratio, "
                       "sharp spectral flatness spikes at onsets; sustained legato passages are rare")
        if p_h_ratio > 0.2 and float(np.median(iois)) < 0.5
        else "mixed articulation — mixture of sustained (legato) and detached notes"
}

# ---------- CLAP instruments: global + per section ----------
proc = ClapProcessor.from_pretrained("laion/clap-htsat-unfused")
tmodel = ClapTextModelWithProjection.from_pretrained("laion/clap-htsat-unfused")
amodel = ClapAudioModelWithProjection.from_pretrained("laion/clap-htsat-unfused")
tmodel.eval(); amodel.eval()
labels = [
 "a recording of a mandolin", "a recording of a harp", "a recording of a banjo",
 "a recording of a ukulele", "a recording of a guitar", "a recording of a violin",
 "a recording of a flute", "a recording of a harmonica", "a recording of an accordion",
 "a recording of a pan flute", "a recording of a piano", "a recording of a cello",
 "a recording of a tin whistle", "a recording of an ocarina", "a recording of a saxophone",
 "a recording of a trumpet", "a recording of a synthesizer", "a recording of vocals singing",
 "a recording of a drum kit", "a recording of a bass guitar", "a recording of a bagpipe",
 "a recording of a guzheng", "a recording of an erhu", "a recording of a zither",
]
ti = proc(text=labels, return_tensors="pt", padding="max_length", truncation=True)
with torch.no_grad():
    te = F.normalize(tmodel(**ti).text_embeds, dim=-1)

def clap_scores(seg):
    ai = proc(audio=[seg], return_tensors="pt", sampling_rate=SR)
    with torch.no_grad():
        ae = F.normalize(amodel(**ai).audio_embeds, dim=-1)
    sim = (te @ ae.T).squeeze(1).tolist()
    rows = [{"instrument": lab.replace("a recording of a ","").replace("a recording of an ","").replace("a recording of ",""),
             "score": round(s,3)} for s, lab in sorted(zip(sim, labels), reverse=True)]
    return rows

global_instr = clap_scores(wav)
for sec in sections:
    seg = wav[int(sec["start"]*SR):int(sec["end"]*SR)]
    sec["instruments"] = clap_scores(seg)[:6]

result = {
    "file": os.path.basename(AUDIO),
    "duration_s": round(dur,1),
    "key": key,
    "key_candidates": kscores[:5],
    "tempo_bpm": round(tempo,1),
    "dynamics_curve": curve,
    "global_dynamics": {"mean_db": round(float(db.mean()),1), "range_db": round(float(db.max()-db.min()),1)},
    "sections": sections,
    "chords": progression,
    "chord_summary": [{"chord": c, "count": n} for c, n in chord_counts.most_common()],
    "techniques": techniques,
    "global_instruments": global_instr[:10],
    "models_used": {
        "instruments": "LAION CLAP (clap-htsat-unfused, zero-shot audio tagging)",
        "dynamics/techniques/key/chords/sections": "librosa DSP (RMS, chroma-CQT+Krumhansl, HPSS, onset novelty)"
    }
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(result, open(OUT,"w"), indent=1)
print("WROTE", OUT, os.path.getsize(OUT), "bytes,", len(sections), "sections")
