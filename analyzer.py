"""Audio analysis pipeline: BEATs + EfficientAT ensemble for instruments,
CLAP zero-shot as open-vocab second opinion, Consonance-ACE chords and librosa DSP.
analyze(path) -> dict for the frontend."""
import warnings, os, json, sys
from copy import deepcopy
from decimal import Decimal
warnings.filterwarnings("ignore")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")
import torch
torch.set_num_threads(2)
import librosa, numpy as np
import scipy.signal as ss
from model_assets import ASSETS, checkpoint, clap_snapshot
from chord_model import predict_chords
from tempo_model import predict_tempo

APP_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(APP_DIR, "beats"))
_EFF_DIR = os.path.join(APP_DIR, "efficientat_repo")

SR = 48000  # CLAP sr; BEATs uses 16k, EfficientAT 32k — resample per model

# ---------- AudioSet instrument classification ----------
# tags that are genre/scene, not instruments — demoted
_NON_INSTRUMENT = {"Music", "Musical instrument", "Background music", "Soundtrack music",
                   "Theme music", "Video game music", "Classical music", "Orchestra",
                   "New-age music", "Lullaby", "Music for children", "Tender music", "Speech",
                   # family-level generics — not useful in a ranking
                   "Plucked string instrument", "Wind instrument, woodwind instrument",
                   "Brass instrument", "Keyboard (musical)", "Bowed string instrument",
                   "String section", "Percussion",
                   # not an instrument in any sense — AudioSet edge tags
                   "Silence", "Noise", "Clicking", "Sine wave", "Sound effect",
                   "Sonar", "Zing", "Ding", "Jingle, tinkle", "Boing", "Twang",
                   "Rustle", "Throbbing", "Hum", "Puff", "Sizzle", "Crunch",
                   "Ping", "Caw", "Crow", "Vehicle", "Whoosh, swoosh, swish",
                   "Spray", "White noise", "Harmonic", "Echo", "Animal",
                   "Song", "Ringtone", "Male singing", "Female singing",
                   "Child singing", "Chant", "Choir", "Whistle", "Crowd",
                   "Chatter", "Babble", "Clatter", "Rattle (noise)",
                   "vocals singing", "Yodeling", "Rapping",
                   "Beatboxing", "Speech synthesizer", "Cry, babbling",
                   "Musical ensemble", "Bass (instrument role)"}
# Vocal subtypes above are aliases, not separate instrument rows.
_GENRE_KEYWORDS = ("music", "genre", "traditional", "sad", "happy", "tender", "classical",
                   "folk", "jazz", "rock", "pop", "blues", "country", "electronic", "dance",
                   "soundtrack", "theme", "lullaby", "ballad", "opera", "worship", "opening",
                   "ending", "background", "new-age", "soul", "funk", "disco", "punk", "reggae",
                   "metal", "house", "techno", "ambient", "choir music", "vocal music",
                   "bluegrass", "grunge", "flamenco", "ringtone", "song", "sing-along")
# AudioSet tags describing PLAYING TECHNIQUES, not instruments — never shown as instruments;
# surfaced in the articulation/technique category instead.
_TECHNIQUE_NAMES = {"Pizzicato", "Strum", "Tapping (guitar technique)", "Fret slide", "Ding-dong",
                    "Drum roll", "Rimshot", "Scratching (performance technique)",
                    "Change ringing (campanology)"}
# family tag → set of specific children; if any child is detected in the same list, drop the family
_FAMILY_OF = {
    "Guitar": {"Acoustic guitar", "Electric guitar", "Bass guitar"},
    "Drum kit": {"Snare drum", "Bass drum", "Cymbal", "Hi-hat", "Timpani"},
    "Mallet percussion": {"marimba", "xylophone", "Glockenspiel", "Vibraphone"},
    "Cello": set(),  # specific already
}
_TECH_DISPLAY = {"Pizzicato": "pizzicato", "Strum": "strumming",
                 "Tapping (guitar technique)": "guitar tapping",
                 "Fret slide": "fret slide", "Ding-dong": "bell/ding-dong",
                 "Drum roll": "drum roll", "Rimshot": "rimshot",
                 "Scratching (performance technique)": "scratching",
                 "Change ringing (campanology)": "change ringing"}

# ---- ontology-backed tid mapping (auto, complete) ----
def _load_ontology():
    global _ONTOLOGY_MAP
    if _ONTOLOGY_MAP is None:
        path = os.path.join(APP_DIR, "audioset_ontology.json")
        with open(path) as source:
            onto = json.load(source)
        _ONTOLOGY_MAP = {e["id"]: e["name"] for e in onto}
    return _ONTOLOGY_MAP

_ONTOLOGY_MAP = None

_VOCAL_ALIASES = None

def _vocal_aliases():
    """Collapse musical voice labels to Vocal, preserving the separate Choir label."""
    global _VOCAL_ALIASES
    if _VOCAL_ALIASES is None:
        with open(os.path.join(APP_DIR, "audioset_ontology.json")) as source:
            nodes = {node["id"]: node for node in json.load(source)}
        aliases = {"vocals singing": "Vocal", "vocal": "Vocal"}
        def walk(nid):
            if nid == "/m/0l14jd":  # Choir retains its own instrument and family.
                return
            node = nodes[nid]
            aliases[node["name"].lower()] = "Vocal"
            for child in node["child_ids"]:
                walk(child)
        walk("/m/015lz1")  # Singing and its ontology-defined subtypes.
        walk("/m/02fxyj")  # Humming is a musical voice, outside the Singing subtree.
        _VOCAL_ALIASES = aliases
    return _VOCAL_ALIASES

def _instrument_whitelist():
    """Every AudioSet ontology name under the 'Musical instrument' node (/m/04szw),
    lowercased. Hard whitelist: anything not here is not displayed as an instrument,
    no matter what the taggers emit. Plus canonical Vocal aliases and a few
    CLAP-wording variants that have no AudioSet node but are real instruments."""
    global _INSTRUMENT_WHITELIST
    if _INSTRUMENT_WHITELIST is None:
        with open(os.path.join(APP_DIR, "audioset_ontology.json")) as source:
            by_id = {e["id"]: e for e in json.load(source)}
        names = set()
        def walk(nid):
            n = by_id.get(nid)
            if not n: return
            names.add(n["name"].lower())
            for c in n["child_ids"]:
                walk(c)
        walk("/m/04szw")
        names.update({"pan flute",
                      "violin, fiddle",
                      # CLAP-core label wordings that differ from AudioSet's names
                      "violin", "recorder", "fife", "marimba", "xylophone",
                      "bagpipe"})
        # world/traditional instruments from the world_instruments.json vocabulary —
        # no AudioSet node, so CLAP is the only tagger that can name them
        for _w in _load_world_instruments():
            names.add(_w["name"].lower())
            if _w.get("desc_prompt"):
                names.add(_w["desc_prompt"].lower())
        # AudioSet's combined class is source evidence; CLAP names each instrument.
        names -= {"marimba, xylophone", "beatboxing", "a capella",
                  "bass (instrument role)", "musical ensemble"}
        names.update(_vocal_aliases())
        _INSTRUMENT_WHITELIST = names
    return _INSTRUMENT_WHITELIST

_INSTRUMENT_WHITELIST = None

def _load_world_instruments():
    """Traditional instrument shortlist for electronic production, loaded from JSON."""
    global _WORLD_INSTRUMENTS
    if _WORLD_INSTRUMENTS is None:
        path = os.path.join(APP_DIR, "world_instruments.json")
        with open(path) as source:
            data = json.load(source)
        _WORLD_INSTRUMENTS = data["instruments"]
    return _WORLD_INSTRUMENTS

_WORLD_INSTRUMENTS = None

_BEATS = None
_EFF = None
_CLAP = None

def _device():
    """Shared compute device: Apple Silicon GPU when available, else CPU."""
    global _DEVICE
    if _DEVICE is None:
        _DEVICE = "mps" if torch.backends.mps.is_available() else "cpu"
    return _DEVICE

_DEVICE = None

import torch.nn.functional as _Fn

def _load_beats():
    global _BEATS
    if _BEATS is None:
        from BEATs import BEATs, BEATsConfig
        ckpt = torch.load(checkpoint("beats"),
                          map_location="cpu", weights_only=False)
        cfg = BEATsConfig(ckpt["cfg"])
        model = BEATs(cfg); model.load_state_dict(ckpt["model"]); model.eval()
        model.to(_device())
        _BEATS = (model, ckpt["label_dict"], {v: k for k, v in ckpt["label_dict"].items()})
    return _BEATS

def _load_efficientat():
    global _EFF
    if _EFF is None:
        if _EFF_DIR not in sys.path:
            sys.path.insert(0, _EFF_DIR)
        weights = checkpoint("efficientat")
        previous_directory = os.getcwd()
        try:
            os.chdir(_EFF_DIR)  # helpers.utils reads relative metadata path
            from models.mn.model import get_model as get_mobilenet
            from models.preprocess import AugmentMelSTFT
            from helpers.utils import NAME_TO_WIDTH, labels
            model = get_mobilenet(width_mult=NAME_TO_WIDTH("mn40_as_ext"),
                                  strides=[2, 2, 2, 2], head_type="mlp")
        finally:
            os.chdir(previous_directory)
        model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
        model.eval()
        mel = AugmentMelSTFT(n_mels=128, sr=32000, win_length=800, hopsize=320)
        mel.eval()
        model.to(_device()); mel.to(_device())
        _EFF = (model, mel, labels)
    return _EFF

def _load_clap(*, load_text=True):
    global _CLAP
    if _CLAP is None or (load_text and _CLAP[1] is None):
        from transformers import ClapProcessor, ClapTextModelWithProjection, ClapAudioModelWithProjection
        import transformers
        snapshot = str(clap_snapshot())
        _prev = transformers.logging.get_verbosity()
        transformers.logging.set_verbosity_error()
        try:
            if _CLAP is None:
                proc = ClapProcessor.from_pretrained(snapshot, local_files_only=True)
                tm = None
                if load_text:
                    tm = ClapTextModelWithProjection.from_pretrained(
                        snapshot, local_files_only=True, use_safetensors=False)
                    tm.eval()
                am = ClapAudioModelWithProjection.from_pretrained(
                    snapshot, local_files_only=True, use_safetensors=False)
                am.eval()
                if tm is not None:
                    tm.to(_device())
                am.to(_device())
            else:
                proc, _, am = _CLAP
                tm = ClapTextModelWithProjection.from_pretrained(
                    snapshot, local_files_only=True, use_safetensors=False)
                tm.eval()
                tm.to(_device())
        finally:
            transformers.logging.set_verbosity(_prev)
        _CLAP = (proc, tm, am)
    return _CLAP

# core AudioSet-covered instruments (CLAP as cross-check on the AudioSet taggers)
_CLAP_CORE_LABELS = [
    "a recording of an oboe", "a recording of a clarinet", "a recording of a bassoon",
    "a recording of a recorder", "a recording of a fife",
    "a recording of a mandolin", "a recording of a harp", "a recording of a banjo",
    "a recording of a ukulele", "a recording of a guitar", "a recording of a violin",
    "a recording of a flute", "a recording of a harmonica", "a recording of an accordion",
    "a recording of a pan flute", "a recording of a piano", "a recording of a cello",
    "a recording of a saxophone",
    "a recording of a trumpet", "a recording of a synthesizer", "a recording of vocals singing",
    "a recording of a drum kit", "a recording of a bass guitar", "a recording of a zither",
    "a recording of a glockenspiel", "a recording of a vibraphone",
    "a recording of a marimba", "a recording of a xylophone", "a recording of a gong",
]

def _core_clap_descriptions():
    """Keep the original query and add a canonical description from musical families."""
    families = _family_map()
    descriptions = []
    for label in _CLAP_CORE_LABELS:
        name = label.removeprefix("a recording of ").removeprefix("an ").removeprefix("a ")
        family = families.get(name.lower())
        if family and name.lower() not in _vocal_aliases():
            descriptions.append((f"{label}, a musical instrument in the {family.lower()} family", name))
    return descriptions

def _build_clap_labels():
    """Original core/world prompts plus canonical family descriptions for core instruments."""
    labels = list(_CLAP_CORE_LABELS)
    for w in _load_world_instruments():
        labels.append(f"a recording of {w['name']}")
        if w.get("desc_prompt"):
            labels.append(f"a recording of {w['desc_prompt']}")
    labels.extend(label for label, _ in _core_clap_descriptions())
    return labels

_CLAP_LABELS = None  # built lazily after models load (needs world vocab on disk)

def _clap_labels():
    global _CLAP_LABELS
    if _CLAP_LABELS is None:
        _CLAP_LABELS = _build_clap_labels()
    return _CLAP_LABELS

# Score all three taggers in 10 s windows, including the recording's final samples.
_WIN = 10.0
_HOP = 2.5

def _windows(n_samples, sr, win_s=_WIN, hop_s=_HOP):
    win = int(win_s * sr); hop = int(hop_s * sr)
    if n_samples <= win:
        return [(0, n_samples)]
    out = []
    for st in range(0, max(1, n_samples - win + 1), hop):
        out.append((st, min(n_samples, st + win)))
    if out[-1][1] < n_samples:
        out.append((n_samples - win, n_samples))
    return out

_PRESENCE_T = 0.10  # window-level presence threshold (AudioSet noise floor)
_DISPLAY_THRESHOLD = 0.20  # inclusive report cutoff for global and section instruments

def _beats_scores(model_pack, wav16, *, window_scores=None, offset=0):
    """Dense 10 s windows. Returns (scores, coverage_fraction_per_tag).
    score = 0.75*max + 0.25*mean over windows (peak detection confidence).
    coverage = fraction of windows where the tag is present (prob > threshold)."""
    # Pinned BEATs needs 16 filterbank frames: 400 samples + 15 hops of 160.
    if len(wav16) < 2800:
        raise AudioTooShortError("Audio is too short for analysis. Use a recording of at least 0.175 seconds.")
    model, label_dict, _ = model_pack
    dev = _device()
    wins = _windows(len(wav16), 16000)
    per_win = []
    cache = {} if window_scores is None else window_scores
    for a, b in wins:
        key = (16000, offset + a, offset + b)
        if key not in cache:
            inp = torch.from_numpy(np.ascontiguousarray(wav16[a:b])).unsqueeze(0).to(dev)
            with torch.no_grad():
                probs = model.extract_features(inp)[0][0].cpu()
            cache[key] = probs
        per_win.append(cache[key])
    stacked = torch.stack(per_win)  # (n_win, 527)
    mx = torch.max(stacked, dim=0)[0]
    mn = torch.mean(stacked, dim=0)
    cov = (stacked > _PRESENCE_T).float().mean(dim=0)
    n = int(mx.shape[0])
    out = []
    for i in range(n):
        # calibration: AudioSet max-over-windows under-reports true presence
        # (weak labels + domain gap). Power transform: 0.30→0.52, 0.45→0.65, 0.15→0.36
        p = float(mx[i]) ** 0.55
        out.append((round(p, 4), label_dict[i]))
    coverage = {label_dict[i]: round(float(cov[i]), 2) for i in range(n)}
    return out, coverage

def _eff_scores(eff_pack, wav32, *, window_scores=None, offset=0):
    model, mel, labels = eff_pack
    dev = _device()
    wins = _windows(len(wav32), 32000)
    per_win = []
    cache = {} if window_scores is None else window_scores
    for a, b in wins:
        key = (32000, offset + a, offset + b)
        if key not in cache:
            with torch.no_grad():
                spec = mel(torch.from_numpy(np.ascontiguousarray(wav32[a:b])).to(dev)[None, :])
                preds, _ = model(spec.unsqueeze(0))
            cache[key] = torch.sigmoid(preds.float()).squeeze().cpu()
        per_win.append(cache[key])
    stacked = torch.stack(per_win)
    mx = torch.max(stacked, dim=0)[0]
    mn = torch.mean(stacked, dim=0)
    cov = (stacked > _PRESENCE_T).float().mean(dim=0)
    out = []
    for i in range(len(labels)):
        p = float(mx[i]) ** 0.55
        out.append((round(p, 4), labels[i]))
    coverage = {labels[i]: round(float(cov[i]), 2) for i in range(len(labels))}
    return out, coverage

# display aliases for descriptive CLAP prompts (they name a sound scenario, not an instrument)
_CLAP_DESC_ALIAS = {
    "water being poured into bowls and struck": "jalatarang (struck water bowls)",
    "struck porcelain bowls filled with water": "jalatarang (struck water bowls)",
    "bamboo flute with breathy air sound": "shakuhachi (breathy bamboo flute)",
}

_CLAP_TEXT_CACHE = os.path.join(APP_DIR, "clap_text_cache.pt")

def _clap_text_embeddings(proc, tm, labels):
    """Text embeddings are identical for every analysis (labels are static) —
    encode once and cache to disk. Saves ~half of CLAP's runtime per request."""
    dev = _device()
    from importlib.metadata import version
    key = dict(labels=labels, model=ASSETS["clap"], transformers=version("transformers"))
    if os.path.exists(_CLAP_TEXT_CACHE):
        blob = torch.load(_CLAP_TEXT_CACHE, map_location="cpu", weights_only=True)
        if blob.get("key") == key:
            return blob["embeddings"].to(dev)
    if tm is None:
        tm = _load_clap()[1]
    ti = proc(text=labels, return_tensors="pt", padding="max_length", truncation=True)
    with torch.no_grad():
        te = _Fn.normalize(tm(**{k: v.to(dev) for k, v in ti.items()}).text_embeds, dim=-1).cpu()
    tmp = _CLAP_TEXT_CACHE + ".tmp"
    torch.save({"key": key, "embeddings": te}, tmp)
    os.replace(tmp, _CLAP_TEXT_CACHE)
    return te.to(dev)

def _clap_audio_embeddings(proc, am, wav48, *, window_scores=None, offset=0):
    cache = {} if window_scores is None else window_scores
    embeddings = []
    for a, b in _windows(len(wav48), 48000):
        key = (48000, offset + a, offset + b)
        if key not in cache:
            inputs = proc(audio=[wav48[a:b]], return_tensors="pt", sampling_rate=48000)
            with torch.no_grad():
                value = _Fn.normalize(am(**{k: v.to(_device()) for k, v in inputs.items()}).audio_embeds, dim=-1)
            cache[key] = value.squeeze(0) if value.dim() > 1 else value
        embeddings.append(cache[key])
    return torch.stack(embeddings)


_LEAD_THRESHOLD = Decimal("0.35")
_LEAD_GAP = Decimal("0.02")


def _select_leads(rows):
    scores = [(row, Decimal(str(row["similarity"]))) for row in rows]
    if any(not value.is_finite() for _, value in scores):
        raise ValueError("CLAP lead-role similarity must be finite")
    scores.sort(key=lambda pair: -pair[1])
    if not scores:
        return []
    return [row["instrument"] for row, value in scores[:2]
            if value >= _LEAD_THRESHOLD and scores[0][1] - value < _LEAD_GAP]


def _lead_scores(wav48, instruments, *, window_scores=None, offset=0, text_embeddings=None):
    """Raw melody/solo cosine scores; presence only supplies candidate identities."""
    names = list(dict.fromkeys(row["instrument"][:1].upper() + row["instrument"][1:]
                               for row in instruments))
    if not names:
        return []
    proc, tm, am = _load_clap()
    texts = {} if text_embeddings is None else text_embeddings
    missing = [name for name in names if name not in texts]
    with torch.no_grad():
        if missing:
            sources = ["a singer" if name == "Vocal" else "a choir" if name == "Choir"
                       else "the " + name.lower() for name in missing]
            prompts = [f"The main melody or solo in this music is performed by {source}." for source in sources]
            inputs = proc(text=prompts, return_tensors="pt", padding="max_length", truncation=True)
            embeddings = _Fn.normalize(tm(**{k: v.to(_device()) for k, v in inputs.items()}).text_embeds, dim=-1)
            texts.update(zip(missing, embeddings))
        audio = _clap_audio_embeddings(proc, am, wav48, window_scores=window_scores, offset=offset)
        similarities = (audio @ torch.stack([texts[name] for name in names]).T).max(dim=0).values.cpu().tolist()
    if not np.isfinite(similarities).all():
        raise ValueError("CLAP lead-role similarity must be finite")
    return sorted([{"instrument": name, "similarity": value} for name, value in zip(names, similarities)],
                  key=lambda row: -row["similarity"])


def _clap_scores(clap_pack, wav48, *, window_scores=None, offset=0):
    """Max-pool windows and canonical descriptions; return relative scores, cosines, coverage."""
    proc, tm, am = clap_pack
    dev = _device()
    labels = _clap_labels()
    te = _clap_text_embeddings(proc, tm, labels)  # (n_labels, d) on dev
    # label → canonical display name (desc_prompts of the same instrument share a name)
    _lab2name = dict(_core_clap_descriptions())
    for w in _load_world_instruments():
        _lab2name[f"a recording of {w['name']}"] = w["name"]
        if w.get("desc_prompt"):
            _lab2name[f"a recording of {w['desc_prompt']}"] = w["name"]
    names = []
    for lab in labels:
        name = _lab2name.get(lab)
        if name is None:
            name = lab.replace("a recording of a ", "").replace("a recording of an ", "").replace("a recording of ", "")
            for art in ("a ", "an ", "the "):
                if name.startswith(art):
                    name = name[len(art):]
                    break
        names.append(name)
    stacked = _clap_audio_embeddings(proc, am, wav48, window_scores=window_scores, offset=offset)
    # one matmul for all windows × labels, then back to cpu
    sims_all = stacked @ te.T  # (n_win, n_labels)
    sims_all = sims_all.cpu()
    mx = sims_all.max(dim=0)[0]
    sims = [(float(mx[i]), names[i]) for i in range(len(names))]
    raw = [{"instrument": names[i], "score": round(float(mx[i]), 3)} for i in range(len(names))]
    # Relative logistic scores use the full prompt set; they are not probabilities.
    import math
    vals = [s for s, _ in sims]
    mu = sum(vals) / len(vals)
    spread = max(1e-6, (max(vals) - min(vals)))
    rows = [{"instrument": name, "score": round(1 / (1 + math.exp(-(s - mu) / (spread * 0.35))), 3)}
            for s, name in sims]
    # CLAP coverage: fraction of windows whose sim within 0.05 of that window's max
    # (relative presence — CLAP sims aren't calibrated to absolute thresholds)
    cov = {}
    wmax = sims_all.max(dim=1)[0]  # per-window best sim
    for i, name in enumerate(names):
        cov[name] = max(cov.get(name, 0),
                        round(float((sims_all[:, i] > wmax - 0.05).float().mean()), 2))
    # A weaker description must not overwrite its instrument's strongest evidence.
    for result in (rows, raw):
        result.sort(key=lambda x: -x["score"])
        best = {}
        for row in result:
            best.setdefault(row["instrument"], row)
        result[:] = best.values()
    return rows, raw, cov

_UNMAPPED = "__UNMAPPED__"

# ---------- family classification (broad, widely-accepted terms) ----------
_FAMILY_DISPLAY = {
    "struck-resonant": "Percussion", "plucked-shimmer": "Plucked strings",
    "bowed-string": "Bowed strings", "breathy-wind": "Woodwinds",
    "free-reed": "Free reeds", "embouchure-brass": "Brass",
    "membranophone": "Percussion", "friction-string": "Bowed strings",
    "plucked-idiophone": "Plucked idiophones", "struck-string": "Struck strings",
    "unpitched-idiophone": "Percussion", "double-reed": "Woodwinds",
    "friction-idiophone": "Friction idiophones",
}

# AudioSet instrument names → family (world-vocab instruments get theirs from JSON).
# Report families use playing mechanism, with conventional keyboard instruments
# grouped by their interface; see docs/classification_conventions.md.
_AUDIOSET_FAMILY = {
    # percussion (struck/shaken/scraped idiophones + membrane drums)
    "glockenspiel": "Percussion", "marimba, xylophone": "Percussion",
    "vibraphone": "Percussion", "gong": "Percussion", "bell": "Percussion",
    "chime": "Percussion", "tubular bells": "Percussion",
    "singing bowl": "Percussion", "cowbell": "Percussion",
    "church bell": "Percussion", "wind chime": "Percussion",
    "jingle bell": "Percussion", "wood block": "Percussion",
    "mallet percussion": "Percussion", "steelpan": "Percussion",
    "steel drum": "Percussion", "tuning fork": "Percussion",
    "maraca": "Percussion", "tambourine": "Percussion",
    "rattle (instrument)": "Percussion", "bicycle bell": "Percussion",
    "drum kit": "Percussion", "drum": "Percussion", "snare drum": "Percussion",
    "bass drum": "Percussion", "cymbal": "Percussion", "hi-hat": "Percussion",
    "timpani": "Percussion", "crash cymbal": "Percussion",
    "marimba": "Percussion", "xylophone": "Percussion",
    "crotales": "Percussion", "bianzhong bell": "Percussion", "chime bell": "Percussion",
    "gamelan metallophone": "Percussion", "jalatarang": "Percussion",
    "jalatarang (struck water bowls)": "Percussion", "handpan": "Percussion",
    "hang drum": "Percussion", "taiko": "Percussion", "bodhran": "Percussion",
    # keyboards
    "piano": "Keyboards", "electric piano": "Keyboards", "organ": "Keyboards",
    "hammond organ": "Keyboards", "harpsichord": "Keyboards", "clavinet": "Keyboards",
    "rhodes piano": "Keyboards", "mellotron": "Keyboards", "toy piano": "Keyboards",
    "celesta": "Keyboards", "electronic organ": "Keyboards",
    "keyboard (musical)": "Keyboards",
    # electronic sound generators need not have a keyboard
    "synthesizer": "Electronic instruments", "sampler": "Electronic instruments",
    "theremin": "Electronic instruments", "drum machine": "Electronic instruments",
    # woodwinds (flutes + single/double reeds)
    "flute": "Woodwinds", "pan flute": "Woodwinds", "recorder": "Woodwinds",
    "fife": "Woodwinds", "tin whistle": "Woodwinds", "ocarina": "Woodwinds",
    "whistle": "Woodwinds", "oboe": "Woodwinds", "clarinet": "Woodwinds",
    "bassoon": "Woodwinds", "saxophone": "Woodwinds",
    "bagpipe": "Woodwinds", "bagpipes": "Woodwinds", "suona": "Woodwinds",
    "alto saxophone": "Woodwinds", "soprano saxophone": "Woodwinds",
    "dizi": "Woodwinds", "shakuhachi": "Woodwinds",
    "shakuhachi (breathy bamboo flute)": "Woodwinds",
    "zurna": "Woodwinds", "shehnai": "Woodwinds", "duduk": "Woodwinds",
    "wind instrument, woodwind instrument": "Woodwinds",
    # free reeds (air-driven tongues, distinct from beating reeds)
    "harmonica": "Free reeds", "accordion": "Free reeds",
    "harmonium": "Free reeds", "sheng": "Free reeds", "khene": "Free reeds",
    "hulusi": "Free reeds", "bawu": "Free reeds",
    # brass / lip-vibrated winds, regardless of construction material
    "trumpet": "Brass", "french horn": "Brass", "trombone": "Brass", "bugle": "Brass",
    "cornet": "Brass", "didgeridoo": "Brass", "shofar": "Brass",
    "alphorn": "Brass",
    "brass instrument": "Brass",
    # plucked strings
    "guitar": "Plucked strings", "acoustic guitar": "Plucked strings",
    "electric guitar": "Plucked strings", "bass guitar": "Plucked strings",
    "mandolin": "Plucked strings", "banjo": "Plucked strings", "ukulele": "Plucked strings",
    "harp": "Plucked strings", "zither": "Plucked strings", "guzheng": "Plucked strings",
    "sitar": "Plucked strings", "pipa": "Plucked strings", "oud": "Plucked strings",
    "koto": "Plucked strings", "shamisen": "Plucked strings",
    "steel guitar, slide guitar": "Plucked strings",
    "plucked string instrument": "Plucked strings",
    "kalimba": "Plucked idiophones", "mbira": "Plucked idiophones",
    "music box": "Plucked idiophones",
    "yangqin": "Struck strings",
    # bowed strings
    "violin": "Bowed strings", "violin, fiddle": "Bowed strings", "cello": "Bowed strings",
    "erhu": "Bowed strings", "sarangi": "Bowed strings",
    "double bass": "Bowed strings", "bowed string instrument": "Bowed strings",
    "string section": "Bowed strings",
    "hurdy-gurdy": "Bowed strings",
    "glass harmonica": "Friction idiophones", "musical saw": "Friction idiophones",
    # Owner decision 2026-10-21: Vocal is its own instrument and family.
    "vocal": "Vocal",
    "choir": "Choir",
}

# Acoustic uncertainty groups are separate from report families (e.g. celesta rings
# like mallet percussion but is played through a keyboard).
_FAMILY_GROUP = {
    "struck-resonant": {"glockenspiel", "marimba", "xylophone",
                        "vibraphone", "gong", "bell", "chime", "tubular bells",
                        "singing bowl", "celesta", "crotales", "yangqin",
                        "bianzhong bell", "chime bell",
                        "gamelan metallophone", "jalatarang",
                        "jalatarang (struck water bowls)", "steel drum",
                        "handpan", "hang drum", "cowbell", "church bell"},
    "breathy-wind": {"flute", "pan flute", "shakuhachi",
                     "shakuhachi (breathy bamboo flute)", "dizi",
                     "recorder", "fife", "tin whistle",
                     "ocarina", "whistle"},
    "plucked-shimmer": {"zither", "guzheng", "sitar", "koto", "pipa", "oud",
                        "shamisen", "mandolin", "banjo", "ukulele", "harp"},
    "bowed-string": {"violin", "cello", "erhu", "sarangi"},
    "membranophone": {"drum kit", "tabla", "djembe", "conga", "darbuka",
                      "taiko", "bodhran", "timpani", "snare drum", "bass drum"},
    "free-reed": {"accordion", "harmonica", "harmonium", "sheng", "khene", "hulusi", "bawu"},
    "embouchure-brass": {"trumpet", "french horn", "trombone", "cornet", "bugle",
                         "didgeridoo", "alphorn", "shofar"},
    "double-reed": {"oboe", "bassoon", "suona", "zurna", "shehnai", "duduk"},
    "plucked-idiophone": {"kalimba", "mbira", "music box"},
    "unpitched-idiophone": {"guiro", "maracas", "maraca", "rattle (instrument)"},
    "friction-string": {"hurdy-gurdy"},
    "friction-idiophone": {"glass harmonica", "musical saw"},
}

def _family_of(name):
    """Report family for a supported instrument name, or None if unclassified."""
    return _family_map().get(name.lower())

_FAMILY_OF_NAME = None

def _family_map():
    """Explicit instrument families plus the curated world vocabulary."""
    global _FAMILY_OF_NAME
    if _FAMILY_OF_NAME is None:
        _FAMILY_OF_NAME = dict(_AUDIOSET_FAMILY)
        _FAMILY_OF_NAME.update({name: "Vocal" for name in _vocal_aliases()})
        for w in _load_world_instruments():
            f = _FAMILY_DISPLAY[w["family"]]
            _FAMILY_OF_NAME[w["name"].lower()] = f
            if w.get("desc_prompt"):
                _FAMILY_OF_NAME[w["desc_prompt"].lower()] = f
    return _FAMILY_OF_NAME

def _report_family_map():
    """Families with fewer than three supported instruments display as solo headings."""
    families = _family_map()
    aliases = {"violin, fiddle": "violin", "bagpipe": "bagpipes"}
    aliases.update({name: "vocal" for name in _vocal_aliases()})
    for instrument in _load_world_instruments():
        if instrument.get("desc_prompt"):
            aliases[instrument["desc_prompt"].lower()] = instrument["name"].lower()
    excluded = {name.lower() for name in _NON_INSTRUMENT | _TECHNIQUE_NAMES}
    members = {}
    for name in _instrument_whitelist() - excluded:
        family = families[name]
        members.setdefault(family, set()).add(aliases.get(name, name))
    return {name: family if len(members.get(family, ())) >= 3
            else (aliases.get(name, name)[0].upper() + aliases.get(name, name)[1:])
            for name, family in families.items()}

def _tid_name(tid):
    if not tid.startswith("/"):
        return tid  # plain label name (EfficientAT), not an ontology tid
    name = _load_ontology().get(tid)
    return name if name else _UNMAPPED + tid

def _ensemble_instruments(wav16, wav32, wav48, *, diagnostics=None, window_scores=None, start=0):
    """Fuse AudioSet maximum scores with the existing CLAP complement tiers.
    Returns (fused_instruments, tech_tags, clap, family_uncertainty).
    Technique tags (pizzicato, strum…) are separated out into tech_tags, never
    shown as instruments.
    window_scores belongs to one recording; start locates its original samples."""
    beats, cov_b = _beats_scores(_load_beats(), wav16, window_scores=window_scores, offset=int(start * 16000))
    eff, cov_e = _eff_scores(_load_efficientat(), wav32, window_scores=window_scores, offset=int(start * 32000))
    clap_rows, clap_raw, cov_c = _clap_scores(_load_clap(load_text=False), wav48, window_scores=window_scores, offset=int(start * 48000))
    if diagnostics is not None:
        # Evaluation keeps each source before fusion; none of these scores are probabilities.
        diagnostics.update(
            beats=[{"instrument": _tid_name(name), "score": score, "tid": name} for score, name in beats],
            efficientat=[{"instrument": _tid_name(name), "score": score} for score, name in eff],
            clap=[dict(row) for row in clap_raw])
    # clamp ensembling dilution: display score = max of the two taggers (both are
    # transformed AudioSet scores; the stronger evidence should not be halved)
    _max_map = {}
    _cov_map = {}
    for p, n in beats:
        k = _tid_name(n)
        if p > _max_map.get(k, 0):
            _max_map[k] = p; _cov_map[k] = cov_b.get(n, 0)
    for p, n in eff:
        k = _tid_name(n)
        if p > _max_map.get(k, 0):
            _max_map[k] = p; _cov_map[k] = cov_e.get(n, 0)
        else:
            _cov_map[k] = max(_cov_map.get(k, 0), cov_e.get(n, 0))
    # CLAP relative scores for its vocab (folk/minority complement)
    # CLAP already-rankable instruments fold INTO the main fused ranking as a
    # second-opinion rank (user rule: one unified instrument list, CLAP not separate)
    clap_probs = {r["instrument"]: r["score"] for r in clap_rows}
    # CLAP-only scores follow the existing rank tier, coverage and family support rules.
    # strongest specific AudioSet instrument (excluding techniques/generics)
    _spec = [v for k, v in _max_map.items() if k not in _NON_INSTRUMENT and k not in _TECHNIQUE_NAMES]
    audioset_top = max(_spec) if _spec else 0.0
    # if AudioSet found nothing meaningful (solo minority-instrument clips), trust CLAP more
    tier_max, tier_scale = (0.28, 0.18) if audioset_top >= 0.15 else (0.70, 0.60)
    clap_only_names = [r_["instrument"] for r_ in clap_raw if r_["instrument"] not in _max_map]
    n_c = max(1, len(clap_only_names))
    clap_only = {}
    # family corroboration: AudioSet's family generic fired strongly → specific
    # CLAP-only members of that family get a higher tier (AudioSet can't see them
    # specifically, but the family evidence supports their presence)
    fam_supported = {
        "wind": _max_map.get("Wind instrument, woodwind instrument", 0) > 0.25,
        "brass": _max_map.get("Brass instrument", 0) > 0.25,
        "struck": (_max_map.get("Mallet percussion", 0) > 0.25
                   or _max_map.get("Glockenspiel", 0) > 0.25
                   or _max_map.get("Marimba, xylophone", 0) > 0.25
                   or _max_map.get("Gong", 0) > 0.25
                   or _max_map.get("Bell", 0) > 0.25),
        "plucked": (_max_map.get("Plucked string instrument", 0) > 0.25
                    or _max_map.get("Guitar", 0) > 0.25
                    or _max_map.get("Banjo", 0) > 0.25
                    or _max_map.get("Mandolin", 0) > 0.25
                    or _max_map.get("Harp", 0) > 0.25),
    }
    _FAM_MEMBERSHIP = {
        "oboe": "wind", "clarinet": "wind", "bassoon": "wind", "recorder": "wind",
        "fife": "wind", "flute": "wind", "pan flute": "wind", "tin whistle": "wind",
        "trumpet": "brass", "french horn": "brass", "saxophone": "wind",
        "mandolin": "plucked", "banjo": "plucked", "ukulele": "plucked",
        "guzheng": "plucked", "zither": "plucked", "harp": "plucked",
        "violin": "bowed", "cello": "bowed", "erhu": "bowed",
        "marimba": "struck", "xylophone": "struck",
    }
    # world-vocab families map onto the corroboration families (their family names
    # differ slightly: struck-resonant→struck, breathy-wind→wind, etc.)
    _FAM_MAP = {"struck-resonant": "struck", "breathy-wind": "wind",
                "plucked-shimmer": "plucked", "embouchure-brass": "brass",
                "bowed-string": "bowed"}
    for _w in _load_world_instruments():
        _FAM_MEMBERSHIP[_w["name"]] = _FAM_MAP.get(_w["family"], _w["family"])
        if _w.get("desc_prompt"):
            _FAM_MEMBERSHIP[_w["desc_prompt"]] = _FAM_MAP.get(_w["family"], _w["family"])
    for idx, raw_name in enumerate(clap_only_names):
        name = raw_name  # names already canonicalized in _clap_scores
        rel = 1.0 - idx / n_c  # 1.0 = CLAP's best own-tag
        p = (tier_max - tier_scale) + tier_scale * (rel ** 2)
        fam = _FAM_MEMBERSHIP.get(raw_name) or _FAM_MEMBERSHIP.get(name)
        if fam and fam_supported.get(fam) and idx < 3:
            p = min(0.55, p + 0.25)  # corroborated + CLAP's own top-3
        clap_only[name] = p
    # reconciliation note: if AudioSet fired a family generic and CLAP fires a specific
    # member of that family, both survive — the specific one is the useful signal.

    # rank-average: lower rank = better
    def _norm_beats(rows):
        return [(p, _tid_name(n)) for p, n in rows]
    def _norm_eff(rows):
        return [(p, _tid_name(n)) for p, n in rows]
    beats = _norm_beats(beats)
    eff = _norm_eff(eff)
    def _ranks(rows):
        order = sorted(range(len(rows)), key=lambda i: -rows[i][0])
        out = {}
        for r, i in enumerate(order):
            out[_tid_name(rows[i][1])] = r
        return out
    br = _ranks(beats)
    er = _ranks(eff)
    all_names = set(br) | set(er) | set(clap_only)
    fused = []
    tech_tags = []
    _non_inst_lower = {x.lower() for x in _NON_INSTRUMENT}
    def _is_genre_or_scene(name):
        nl = name.lower()
        return any(k in nl for k in _GENRE_KEYWORDS) or nl in _non_inst_lower
    for name in all_names:
        if name.startswith(_UNMAPPED):
            continue  # unknown tag, no display name → never shown
        # HARD WHITELIST (ontology-backed): only actual AudioSet musical-instrument
        # names (+ Vocal aliases per user decision) may appear as instruments. This is
        # authoritative over every tagger's output; everything else is junk.
        if name.lower() not in _instrument_whitelist():
            continue
        if name in _TECHNIQUE_NAMES:
            sc = float(_max_map.get(name, 0)) or clap_probs.get(name, 0)
            if sc >= 0.05:
                tech_tags.append({"technique": _TECH_DISPLAY.get(name, name.lower()), "score": round(sc, 3)})
            continue
        if name in _max_map:
            row = {"instrument": name, "score": round(float(_max_map[name]), 3),
                   "coverage": _cov_map.get(name, 0.0), "rank": br.get(name, 527)}
            fused.append(row)
        elif name in clap_only:
            cc = cov_c.get(name, 0.0)
            if cc < 0.10:
                continue  # CLAP long-tail tag, effectively absent — skip
            # CLAP-only minority instrument (mandolin, tin whistle, banjo...)
            fused.append({"instrument": name, "score": round(clap_only[name], 3),
                          "coverage": cc, "rank": 500 + br.get(name, 527)})
        # else: raw AudioSet tid with no display name and no CLAP entry → not an
        # instrument we can present; skip
    # merge case-duplicates (CLAP lowercase vs AudioSet capitalized): keep max score,
    # prefer the AudioSet-capitalized name as canonical
    # family suppression: if a specific child was detected, drop the family-level row
    present = {f["instrument"] for f in fused}
    fused = [f for f in fused if not (f["instrument"] in _FAMILY_OF
                                      and _FAMILY_OF[f["instrument"]] & present)]
    # alias merge: AudioSet compound labels whose canonical name differs
    # ("Violin, fiddle" = AudioSet's single label; CLAP emits "violin")
    _ALIAS = {"violin, fiddle": "violin", **_vocal_aliases()}
    for f in fused:
        k = f["instrument"].lower()
        if k in _ALIAS:
            f["instrument"] = _ALIAS[k]
    by_key = {}
    for f in fused:
        k = f["instrument"].lower()
        if k in by_key:
            if f["score"] > by_key[k]["score"]:
                by_key[k]["score"] = f["score"]
                by_key[k]["coverage"] = f["coverage"]
            if f["instrument"][0].isupper():
                by_key[k]["instrument"] = f["instrument"]
        else:
            by_key[k] = dict(f)
    fused = sorted(by_key.values(), key=lambda x: -x["score"])
    tech_tags.sort(key=lambda x: -x["score"])
    fused = [{"instrument": f["instrument"], "score": f["score"], "coverage": f.get("coverage", 0)} for f in fused]
    # family uncertainty: when the three taggers disagree about WHICH instrument in a
    # sonic family is present, the top scorer is one guess among plausible siblings.
    # Report the family + candidate spread instead of a fake-confident single label.
    family_group = {family: set(members) for family, members in _FAMILY_GROUP.items()}
    # extend from the world vocab (data-driven — new vocab entries automatically
    # join their sonic family's uncertainty group)
    for _w in _load_world_instruments():
        family_group.setdefault(_w["family"], set()).add(_w["name"])
        if _w.get("desc_prompt"):
            family_group[_w["family"]].add(_w["desc_prompt"])
    _NAME2FAM = {}
    for fam_, members_ in family_group.items():
        for m_ in members_:
            _NAME2FAM[m_] = fam_
    fam_candidates = {}
    for src in (beats, eff):
        for p, n in src:
            fam_ = _NAME2FAM.get(_tid_name(n).lower())
            if fam_ and p > 0.10:
                d = fam_candidates.setdefault(fam_, {})
                k = _tid_name(n).lower()
                if p > d.get(k, 0):
                    d[k] = p
    for r_ in clap_raw:
        nm = r_["instrument"].lower()
        fam_ = _NAME2FAM.get(nm)
        if fam_ and r_["score"] > 0.10:
            d = fam_candidates.setdefault(fam_, {})
            if r_["score"] > d.get(nm, 0):
                d[nm] = r_["score"]
    # keep only families with genuine disagreement (≥2 plausible members)
    family_uncertainty = [
        {"family": fam_,
         "candidates": sorted([{"instrument": k, "score": round(v, 3)} for k, v in d.items()],
                              key=lambda x: -x["score"])[:5]}
        for fam_, d in fam_candidates.items() if len(d) >= 2]
    family_uncertainty.sort(key=lambda x: -max(c["score"] for c in x["candidates"]))
    return fused, tech_tags, clap_raw, family_uncertainty

def _estimate_time_signature(y, sr, *, onsets=None, rms=None):
    """Estimate common meters by matching beat accents to repeating bar patterns."""
    hop = 512
    if onsets is None:
        _, beat_frames = librosa.beat.beat_track(y=y, sr=sr, hop_length=hop)
    else:
        _, beat_frames = librosa.beat.beat_track(onset_envelope=onsets[1], sr=sr, hop_length=hop)
    beats = librosa.frames_to_time(beat_frames, sr=sr, hop_length=hop)
    if len(beats) < 8:
        return None

    grid_times = np.sort(np.concatenate((beats, (beats[:-1] + beats[1:]) / 2)))
    onset = (librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
             if onsets is None else onsets[0])
    energy = librosa.feature.rms(y=y, hop_length=hop)[0] if rms is None else rms
    accents = []
    for time in grid_times:
        frame = int(round(time * sr / hop))
        accents.append(max(onset[max(0, frame - 2):frame + 3].max(initial=0),
                           energy[max(0, frame - 2):frame + 3].max(initial=0)))
    accents = np.asarray(accents)
    accents = (accents - accents.mean()) / (accents.std() + 1e-9)

    # shortcut: supports common meters only; add patterns when broader repertoire needs them.
    meters = {
        '2/4': [1, .25, .7, .25],
        '3/4': [1, .25, .6, .25, .6, .25],
        '4/4': [1, .25, .6, .25, .85, .25, .6, .25],
        '5/4': [1, .25, .6, .25, .7, .25, .6, .25, .6, .25],
        '6/8': [1, .25, .25, .75, .25, .25],
        '7/8': [1, .25, .6, .25, .6, .25, .85],
        '9/8': [1, .25, .6, .25, .6, .25, .6, .25, .85],
        '12/8': [1, .25, .25, .6, .25, .25, .75, .25, .25, .6, .25, .25],
    }
    ranked = []
    for signature, pattern in meters.items():
        if len(accents) < len(pattern) * 2:
            continue
        pattern = np.asarray(pattern)
        pattern = (pattern - pattern.mean()) / pattern.std()
        scores = []
        for phase in range(len(pattern)):
            expected = np.resize(np.roll(pattern, phase), len(accents))
            scores.append(float(accents @ expected / (np.linalg.norm(accents) * np.linalg.norm(expected) + 1e-9)))
        ranked.append((max(scores), signature))
    return max(ranked)[1] if ranked else None

def _relative_rms_db(rms):
    """Apply the existing dB floor relative to a positive RMS peak."""
    peak = np.max(rms)
    return librosa.amplitude_to_db(rms / peak if peak > 0 else rms, ref=np.max)


# shortcut: mirrors pinned librosa defaults; recheck component tests on upgrades.
def _hpss_components(spectrum):
    if spectrum.shape[-1] < 31:
        return librosa.decompose.hpss(spectrum)
    magnitude, phase = librosa.magphase(spectrum)
    harmonic = np.empty_like(magnitude)
    percussive = np.empty_like(magnitude)
    harmonic[:] = ss.medfilt2d(np.pad(magnitude, ((0, 0), (15, 15)), mode='symmetric'), (1, 31))[:, 15:-15]
    percussive[:] = ss.medfilt2d(np.pad(magnitude, ((15, 15), (0, 0)), mode='symmetric'), (31, 1))[15:-15, :]
    harmonic_mask = librosa.util.softmask(harmonic, percussive, power=2, split_zeros=True)
    percussive_mask = librosa.util.softmask(percussive, harmonic, power=2, split_zeros=True)
    return (magnitude*harmonic_mask)*phase, (magnitude*percussive_mask)*phase

# ---------- per-section articulation analysis (instrument-linked) ----------
def _section_articulation(wav22, sr22, start, end, instruments, *, onsets=None, rms=None):
    """Derive articulation terms per section, linked to the instruments present.
    Uses HPSS percussive/harmonic ratio, onset stats, and sustain ratio computed
    on the section only, then maps to musical terms per instrument family."""
    seg = wav22[int(start * sr22):int(end * sr22)]
    if len(seg) < sr22:
        seg = np.pad(seg, (0, sr22 - len(seg)))
    if not np.any(seg):
        return {"metrics": {"p_h_ratio": None, "onset_rate": 0.0,
                            "median_ioi_s": None, "sustain_frac": None, "flatness": None},
                "terms": [], "verdict": "Articulation unavailable: digital silence."}
    spectrum = librosa.stft(seg)
    Hc, Pc = _hpss_components(spectrum)
    p_h = float(np.abs(Pc).mean() / (np.abs(Hc).mean() + 1e-9))
    on = (librosa.onset.onset_detect(y=seg, sr=sr22, hop_length=256, units="time")
          if onsets is None else onsets)
    iois = np.diff(on)
    med_ioi = float(np.median(iois)) if len(iois) else None
    onset_rate = len(on) / max(0.1, (end - start))
    # sustain: fraction of frames where RMS stays within 3dB of local max
    rms_values = librosa.feature.rms(y=seg, hop_length=512)[0] if rms is None else rms
    db = _relative_rms_db(rms_values)
    db_s = np.convolve(db, np.ones(21) / 21, mode="same")
    sustain_frac = float((db_s > (db_s.max() - 3)).mean())
    # spectral flatness → breath/air
    fl = float(librosa.feature.spectral_flatness(S=np.abs(spectrum)).mean())

    # Vocal has no instrumental articulation rule; preserve the first six instrumental inputs.
    names = [i["instrument"] for i in instruments if i["instrument"] != "Vocal"][:6]
    fam = set()
    for n in names:
        nl = n.lower()
        family = _family_of(n)
        if any(w in nl for w in ["marimba", "xylophone", "glockenspiel", "vibraphone", "mallet"]):
            fam.add("mallet")
        if family == "Percussion":
            fam.add("percussion")
        if family in {"Woodwinds", "Free reeds", "Brass"}:
            fam.add("wind")
        if family == "Keyboards":
            fam.add("keys")
        if family in {"Plucked strings", "Plucked idiophones"}:
            fam.add("plucked")
        if family == "Bowed strings":
            fam.add("bowed")

    terms = []
    if "mallet" in fam and p_h > 0.15:
        terms.append(("mallet percussion — struck resonant bars (marimba/glockenspiel style)",
                      "rapid articulated strokes" if onset_rate > 2 else "spaced struck notes"))
    if "plucked" in fam and med_ioi is not None and med_ioi < 0.5:
        terms.append(("pizzicato / detached plucking", "short median note gap %.2fs" % med_ioi))
    if "plucked" in fam and med_ioi is not None and med_ioi >= 0.5:
        terms.append(("sparse plucked arpeggiation", "note gap %.2fs" % med_ioi))
    if "keys" in fam:
        terms.append(("detached keyboard articulation" if onset_rate > 2.2 else "sustained keyboard chords",
                      "onset rate %.1f/s" % onset_rate))
    if "wind" in fam and sustain_frac > 0.25 and onset_rate < 2.5:
        terms.append(("legato wind phrasing", "sustained tone over %.0f%% of frames" % (sustain_frac * 100)))
    if "wind" in fam and onset_rate >= 2.5:
        terms.append(("staccato / tongued wind runs", "onset rate %.1f/s" % onset_rate))
    if "bowed" in fam and sustain_frac > 0.3:
        terms.append(("bowed legato", "sustained frames %.0f%%" % (sustain_frac * 100)))
    if "bowed" in fam and onset_rate > 3 and med_ioi is not None and med_ioi < 0.35:
        terms.append(("bowed staccato / detaché", "fast note events %.1f/s" % onset_rate))
    if "percussion" in fam:
        terms.append(("timpani rolls / percussive accents" if "timpani" in " ".join(names).lower()
                      else "percussive accent layer", "P/H ratio %.2f" % p_h))
    if not terms:
        if p_h > 0.25 and onset_rate > 2.5:
            terms.append(("detached / staccato texture", "high percussive ratio + dense onsets"))
        elif sustain_frac > 0.3:
            terms.append(("legato / sustained texture", "sustained frames %.0f%%" % (sustain_frac * 100)))
        else:
            terms.append(("mixed articulation", "P/H %.2f, onsets %.1f/s" % (p_h, onset_rate)))
    # verdict sentence
    verdict = ("; ".join(t[0] for t in terms[:3]))
    return {"metrics": {"p_h_ratio": round(p_h, 3), "onset_rate": round(onset_rate, 2),
                        "median_ioi_s": round(med_ioi, 3) if med_ioi is not None else None, "sustain_frac": round(sustain_frac, 3),
                        "flatness": round(fl, 4)},
            "terms": [{"term": t[0], "detail": t[1]} for t in terms],
            "verdict": verdict}

def _main_chord_progression(runs, duration):
    """Select the repeated ordered phrase covering the most detected song time."""
    labels = tuple(r['chord'] for r in runs)
    duration_prefix = np.concatenate(([0.0], np.cumsum([run["dur"] for run in runs])))
    best = None
    for length in range(2, len(runs) // 2 + 1):
        occurrences = {}
        for start in range(len(runs) - length + 1):
            phrase = labels[start:start + length]
            if 'N' in phrase or 'X' in phrase:
                continue
            positions = occurrences.setdefault(phrase, [])
            positions.append(start)
        repeated = False
        for phrase, positions in occurrences.items():
            if len(positions) < 2:
                continue
            # Earlier overlapping matches can cover less time than later ones.
            single = [(0.0, ())]
            multiple = [(0.0, ())]
            compatible = 0
            for start in positions:
                while positions[compatible] + length <= start:
                    compatible += 1
                weight = float(duration_prefix[start + length] - duration_prefix[start])
                previous = max(single[compatible], multiple[compatible], key=lambda row: row[0])
                extension = ((previous[0] + weight, previous[1] + (start,))
                             if previous[1] else (0.0, ()))
                single.append(max(single[-1], (weight, (start,)), key=lambda row: row[0]))
                multiple.append(max(multiple[-1], extension, key=lambda row: row[0]))
            _, positions = multiple[-1]
            if len(positions) < 2:
                continue
            repeated = True
            covered = sum(runs[i + j]['dur'] for i in positions for j in range(length))
            rank = (round(covered, 6), -length)
            if best is None or rank > best[0]:
                best = (rank, phrase, positions, covered)
        if not repeated:
            break
    if best is None:
        tonal = [r for r in runs if r['chord'] not in ('N', 'X')]
        if tonal and len({r['chord'] for r in tonal}) == 1:
            covered = sum(r['dur'] for r in tonal)
            return {'chords': [{'chord': tonal[0]['chord'], 'dur': covered}],
                    'repetitions': 1, 'coverage': covered / duration, 'status': 'sustained'}
        return {'chords': [], 'repetitions': 0, 'coverage': 0.0, 'status': 'no_repeat'}
    _, phrase, positions, covered = best
    return {'chords': [{'chord': chord,
                        'dur': float(np.mean([runs[i + j]['dur'] for i in positions]))}
                       for j, chord in enumerate(phrase)],
            'repetitions': len(positions), 'coverage': min(1.0, covered / duration),
            'status': 'repeated'}


_PITCH_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']


def _key_profile_scores(chroma):
    mean = chroma.mean(axis=1)
    centered = mean - mean.mean()
    # A flat profile has no pitch-class preference; numerical noise must not select C major.
    if np.ptp(mean) <= np.finfo(mean.dtype).eps * max(float(np.max(np.abs(mean))), 1e-30) * len(mean):
        return []
    profiles = {'major': [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88],
                'minor': [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]}
    scores = []
    for i, name in enumerate(_PITCH_NAMES):
        for mode, profile in profiles.items():
            shifted = np.roll(profile, i) - np.mean(profile)
            score = float(centered @ shifted / (np.linalg.norm(centered) * np.linalg.norm(shifted) + 1e-9))
            scores.append({'key': f'{name} {mode}', 'score': round(score, 3)})
    return sorted(scores, key=lambda row: -row['score'])


def _estimate_key(y, sr, *, raw_chroma=None):
    if not np.any(np.diff(y)):
        scores, weighted = [], []
    else:
        raw = (librosa.feature.chroma_cqt(y=y, sr=sr, norm=None)
               if raw_chroma is None else raw_chroma)
        scores = _key_profile_scores(librosa.util.normalize(raw, norm=np.inf, axis=0))
        weighted = _key_profile_scores(raw)
    disagree = bool(scores and weighted and scores[0]['key'] != weighted[0]['key'])
    return {
        'key': scores[0] if scores else {'key': 'Unclear', 'score': 0.0},
        'key_candidates': scores[:5],
        'key_status': 'ambiguous' if disagree else 'estimated' if scores else 'unclear',
        'key_reason': ('Frame-normalized and energy-weighted chroma favor different keys.' if disagree else
                       'Global pitch-profile similarity; related or changing keys remain possible.' if scores else
                       'No usable pitch-class preference.'),
        'key_score_margin': round(scores[0]['score'] - scores[1]['score'], 3) if scores else None,
        'key_alternative': dict(weighted[0], method='energy_weighted_cqt') if weighted else None,
    }


def _estimate_tempo(y, sr, *, onset=None):
    """Legacy DSP baseline retained for explicit comparison/rollback, not the default."""
    if not np.any(np.diff(y)):
        onset = np.zeros(1)
        events = []
    else:
        if onset is None:
            onset = librosa.onset.onset_strength(y=y, sr=sr)
        events = librosa.onset.onset_detect(onset_envelope=onset, sr=sr)
    # At least two inter-onset intervals are needed to offer a recurring pulse estimate.
    if len(events) < 3:
        return {'tempo_bpm': None, 'tempo_candidates': [], 'tempo_status': 'unclear',
                'tempo_reason': 'Fewer than three detectable onsets; a recurring pulse is unclear.'}
    window = int(librosa.time_to_frames(8.0, sr=sr))
    tg = librosa.feature.tempogram(onset_envelope=onset, sr=sr, win_length=window)
    tempo = float(librosa.feature.tempo(tg=tg, sr=sr)[0])
    strength = tg.mean(axis=-1)
    bpms = librosa.tempo_frequencies(len(strength), sr=sr)
    peaks = ss.find_peaks(strength)[0]
    # Match librosa's existing upper search bound; these are measured peaks, not multiplied guesses.
    peaks = [int(i) for i in peaks if bpms[i] < 320 and strength[i] > 0]
    peaks.sort(key=lambda i: -strength[i])
    candidates = [{'bpm': round(float(bpms[i]), 1),
                   'strength': round(float(strength[i]), 3)} for i in peaks[:5]]
    return {'tempo_bpm': round(tempo, 1), 'tempo_candidates': candidates,
            'tempo_status': 'estimated',
            'tempo_reason': 'Onset autocorrelation with a 120 BPM prior; pulse-level alternatives may differ.'}


class AudioValidationError(ValueError):
    """Audio cannot be decoded safely within the requested limits."""


class AudioTooShortError(AudioValidationError):
    """Too few decoded samples for the pinned instrument model."""


def analyze(path, *, max_duration_s=None, instrument_diagnostics=None):
    # resample once per sr
    try:
        # One extra second survives integer-frame rounding at any native sample rate.
        audio, native_sr = librosa.load(path, sr=None, mono=True, dtype=np.float32,
                                        duration=None if max_duration_s is None else max_duration_s + 1)
        wav16 = librosa.resample(audio, orig_sr=native_sr, target_sr=16000)
    except Exception as exc:
        raise AudioValidationError("Audio could not be decoded. Try a valid MP3 or WAV file.") from exc
    if max_duration_s is not None and len(wav16) > max_duration_s * 16000:
        raise AudioValidationError(f"Audio exceeds the {max_duration_s:g}-second duration limit.")
    if not len(wav16) or not np.isfinite(wav16).all():
        raise AudioValidationError("Audio is empty or contains invalid samples.")
    if len(wav16) < 2800:
        raise AudioTooShortError("Audio is too short for analysis. Use a recording of at least 0.175 seconds.")
    if max_duration_s is not None:
        audio = audio[:int(max_duration_s * native_sr)]
    sr22 = 22050
    wav22 = librosa.resample(audio, orig_sr=native_sr, target_sr=sr22)
    wav32 = librosa.resample(audio, orig_sr=native_sr, target_sr=32000)
    wav48 = librosa.resample(audio, orig_sr=native_sr, target_sr=48000)
    chord_audio = audio
    # The pinned direct backbone receives the original decoded mono waveform,
    # not resampled DSP features, filenames, reference BPM or a DSP fallback.
    tempo_estimate = predict_tempo(audio, native_sr)
    del audio
    dur = len(wav22) / sr22
    digital_silence = not np.any(wav22)
    instrument_silence = digital_silence and not any(np.any(w) for w in (wav16, wav32, wav48))

    # sections from loudness novelty
    hop = 512
    rms = librosa.feature.rms(y=wav22, hop_length=hop)[0]
    db = _relative_rms_db(rms)
    t_rms = librosa.frames_to_time(np.arange(len(rms)), sr=sr22, hop_length=hop)
    db_s = np.convolve(db, np.ones(43) / 43, mode="same")
    nov = np.abs(np.diff(db_s))
    pk, _ = ss.find_peaks(nov, height=np.percentile(nov, 97), distance=43 * 5)
    bounds = [0.0] + [round(float(librosa.frames_to_time(p, sr=sr22, hop_length=hop)), 1) for p in pk] + [round(dur, 1)]
    bounds = sorted(set(b for b in bounds if 3 <= b < dur - 3))
    starts = [0.0] + bounds
    sections = []
    for i, st in enumerate(starts):
        en = bounds[i] if i < len(bounds) else dur
        if en - st >= 3:
            sections.append({"start": round(st, 1), "end": round(en, 1)})
    for sec in sections:
        if digital_silence:
            sec["dynamics"] = {"mean_db": None, "marking": None, "min_db": None, "max_db": None,
                               "status": "unavailable", "reason": "digital_silence"}
            continue
        m = (t_rms >= sec["start"]) & (t_rms < sec["end"])
        seg_db = db[m]
        mean_db = float(seg_db.mean())
        mk = "pp" if mean_db < -30 else "p" if mean_db < -22 else "mp" if mean_db < -17 else "mf" if mean_db < -12 else "f" if mean_db < -8 else "ff"
        sec["dynamics"] = {"mean_db": round(mean_db, 1), "marking": mk,
                           "min_db": round(float(seg_db.min()), 1), "max_db": round(float(seg_db.max()), 1)}
    step = max(1, len(db) // 300)
    curve = [{"t": round(float(t), 1), "db": None if digital_silence else round(float(d), 1)}
             for t, d in zip(t_rms[::step], db[::step])]

    raw_chroma = librosa.feature.chroma_cqt(y=wav22, sr=sr22, norm=None)
    key_estimate = _estimate_key(wav22, sr22, raw_chroma=raw_chroma)
    if not digital_silence and native_sr != sr22:
        from torchaudio.transforms import Resample
        # Match the pretrained model's resampler without changing the shared DSP input.
        chord_audio = Resample(native_sr, sr22, dtype=torch.float32)(torch.from_numpy(chord_audio)).numpy()
    runs = predict_chords(wav22 if digital_silence else chord_audio)
    del chord_audio
    main_progression = _main_chord_progression(runs, dur)
    merged = runs
    chord_counts = {}
    for r in merged:
        chord_counts[r["chord"]] = chord_counts.get(r["chord"], 0) + 1

    # tempo
    logmel = librosa.power_to_db(np.abs(librosa.feature.melspectrogram(
        y=wav22, sr=sr22, n_fft=2048, hop_length=512, fmax=.5 * sr22)))
    onsets = tuple(librosa.onset.onset_strength(S=logmel, sr=sr22, hop_length=512, aggregate=reduce)
                   for reduce in (np.mean, np.median))
    # Mean/median onsets remain meter evidence; they no longer select scalar BPM.
    time_signature = _estimate_time_signature(wav22, sr22, onsets=onsets, rms=rms)

    # instruments: BEATs + EfficientAT ensemble globally and per section
    window_scores = {}
    if instrument_diagnostics is not None:
        instrument_diagnostics.pop("inference", None)
    if instrument_silence:
        fused_global, tech_global, fam_unc = [], [], []
        if instrument_diagnostics is not None:
            for source in ("beats", "efficientat", "clap"):
                instrument_diagnostics.pop(source, None)
            instrument_diagnostics["inference"] = {"status": "skipped", "reason": "digital_silence"}
    else:
        fused_global, tech_global, _, fam_unc = _ensemble_instruments(
            wav16, wav32, wav48, diagnostics=instrument_diagnostics, window_scores=window_scores)
    for sec in sections:
        a, b = sec["start"], sec["end"]
        s16 = np.ascontiguousarray(wav16[int(a * 16000):int(b * 16000)])
        s32 = np.ascontiguousarray(wav32[int(a * 32000):int(b * 32000)])
        s48 = np.ascontiguousarray(wav48[int(a * 48000):int(b * 48000)])
        if instrument_silence or (a == 0 and (len(s16), len(s32), len(s48)) == (len(wav16), len(wav32), len(wav48))):
            f_sec, t_sec, fam_sec = deepcopy((fused_global, tech_global, fam_unc))
        else:
            f_sec, t_sec, _, fam_sec = _ensemble_instruments(
                s16, s32, s48, window_scores=window_scores, start=a)
        sec["instruments"] = f_sec
        sec["instrument_techniques"] = t_sec
        sec["family_uncertainty"] = fam_sec

    # per-section articulation terms (instrument-linked)
    on = librosa.onset.onset_detect(y=wav22, sr=sr22, hop_length=256, units="time")
    for sec in sections:
        full_input = sec["start"] == 0 and int(sec["end"] * sr22) >= len(wav22) and len(wav22) >= sr22
        sec["articulation"] = _section_articulation(
            wav22, sr22, sec["start"], sec["end"], sec["instruments"],
            onsets=on if full_input else None, rms=rms if full_input else None)

    # global techniques summary (kept, but re-framed as articulation overview)
    # A full-length section already measured this ratio at the report's precision.
    p_h_ratio = next(
        (sec["articulation"]["metrics"]["p_h_ratio"] for sec in sections
         if sec["start"] == 0 and int(sec["end"] * sr22) >= len(wav22)), None)
    if p_h_ratio is None:
        Hc, Pc = _hpss_components(librosa.stft(wav22))
        p_h_ratio = float(np.abs(Pc).mean() / (np.abs(Hc).mean() + 1e-9))
    techniques = {
        "onset_rate": round(float(len(on) / dur), 2),
        "percussive_harmonic_ratio": round(p_h_ratio, 3),
        "tempo_bpm": tempo_estimate["tempo_bpm"],
    }

    global_candidates = fused_global
    # Report instruments at or above the display threshold.
    merged_global = [g for g in fused_global if g["score"] >= _DISPLAY_THRESHOLD]
    # drop family generics FIRST (before grouping): "Musical instrument",
    # "Plucked string instrument", "Wind instrument…" etc. are taxonomy nodes,
    # not instruments — they must never appear as rows in any family block
    _GENERIC_ONLY = {"Musical instrument", "Percussion", "Orchestra", "Musical ensemble",
                     "Keyboard (musical)", "Plucked string instrument",
                     "Bowed string instrument", "Wind instrument, woodwind instrument",
                     "Brass instrument", "Mallet percussion", "String section",
                     # Raw vocal subtypes are merged to Vocal before report filtering.
                     "Singing", "Male singing", "Female singing", "Child singing",
                     "Chant", "Vocals", "vocals singing", "Humming",
                     "Yodeling", "Rapping", "Beatboxing", "A capella"}
    merged_global = [g for g in merged_global
                     if g["instrument"] not in _GENERIC_ONLY]
    if instrument_diagnostics is not None:
        instrument_diagnostics["combined"] = [dict(row) for row in global_candidates
                                               if row["instrument"] not in _GENERIC_ONLY]
        instrument_diagnostics["displayed"] = [dict(row) for row in merged_global]
    # family grouping: broader family → specific instruments nested beneath.
    # Family score = max of member scores; groups sorted by that score (user rule).
    fmap = _report_family_map()
    fam_groups = {}
    for g in merged_global:
        f = fmap.get(g["instrument"].lower(), "Other")
        fam_groups.setdefault(f, []).append(g)
    family_groups = [
        {"family": f,
         "score": max(m["score"] for m in members),
         "instruments": sorted(members, key=lambda x: -x["score"])}
        for f, members in fam_groups.items()]
    family_groups.sort(key=lambda x: -x["score"])
    # per-section rule: sections only show instruments already in the Section-1
    # main list, with the section's own score also at or above the display threshold.
    global_set = {g["instrument"].lower() for g in merged_global}
    for sec in sections:
        sec["instruments"] = [i for i in sec["instruments"]
                              if i["instrument"].lower() in global_set and i["score"] >= _DISPLAY_THRESHOLD]
    lead_candidates = [row for sec in sections for row in sec["instruments"]] if sections else merged_global
    lead_texts = {}
    lead_scores = _lead_scores(wav48, lead_candidates, window_scores=window_scores, text_embeddings=lead_texts)
    for sec in sections:
        start, end = int(sec["start"] * 48000), int(sec["end"] * 48000)
        sec["lead_scores"] = _lead_scores(wav48[start:end], sec["instruments"],
            window_scores=window_scores, offset=start, text_embeddings=lead_texts)
        sec["lead_instruments"] = _select_leads(sec["lead_scores"])
    return {
        "file": os.path.basename(path),
        "duration_s": round(dur, 1),
        **key_estimate,
        **tempo_estimate,
        "time_signature": time_signature,
        "dynamics_curve": curve,
        "global_dynamics": ({"mean_db": None, "range_db": None,
                             "status": "unavailable", "reason": "digital_silence"}
                            if digital_silence else
                            {"mean_db": round(float(db.mean()), 1),
                             "range_db": round(float(db.max() - db.min()), 1)}),
        "sections": sections,
        "chords": merged,
        "main_chord_progression": main_progression,
        "chord_summary": [{"chord": c, "count": n} for c, n in sorted(chord_counts.items(), key=lambda kv: -kv[1])],
        "techniques": techniques,

        "global_instruments": merged_global,
        "family_groups": family_groups,
        "lead_instruments": _select_leads(lead_scores),
        "lead_scores": lead_scores,
        "lead_analysis": {"method": "CLAP melody/solo role", "score_type": "cosine_similarity",
                          "threshold": float(_LEAD_THRESHOLD), "gap": float(_LEAD_GAP), "max_leads": 2},
        **({"instrument_analysis": {"status": "unavailable", "reason": "digital_silence"}}
           if instrument_silence else {}),
        "models_used": {
            "instruments": ("Not run: digital silence" if instrument_silence else
                            "BEATs iter3+ AS2M (cpt2) + EfficientAT mn40 (ensemble, AudioSet 527-tag)"),
            "instruments_open_vocab": ("Not run: digital silence" if instrument_silence else
                                      "LAION CLAP (clap-htsat-unfused, zero-shot)"),
            "lead_instruments": ("Not run: digital silence" if instrument_silence else
                                 "LAION CLAP (clap-htsat-unfused, melody/solo role prompts)"),
            "chords": ("Not run: digital silence" if digital_silence else
                       getattr(runs, "backend_description",
                               "Consonance-ACE pretrained decomposed Conformer (major/minor reduction; X=unclear, N=no chord)")),
            "dynamics/techniques/key/sections/meter": "librosa DSP (RMS, chroma-CQT+Krumhansl, HPSS, onset novelty and beat accents)"
        }
    }
