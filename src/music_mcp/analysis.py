import functools
import tempfile

import numpy as np

MODEL = "laion/larger_clap_music_and_speech"
CLAP_SAMPLE_RATE = 48000
ESSENTIA_SAMPLE_RATE = 44100
WINDOW = 10 * CLAP_SAMPLE_RATE


@functools.cache
def _essentia():
    import essentia

    essentia.log.infoActive = False
    essentia.log.warningActive = False
    import essentia.standard as es

    return es


@functools.cache
def _clap():
    from transformers import ClapModel, ClapProcessor

    return ClapModel.from_pretrained(MODEL).eval(), ClapProcessor.from_pretrained(MODEL)


def windows(audio: np.ndarray) -> list[np.ndarray]:
    if len(audio) <= WINDOW:
        return [audio]
    starts = list(range(0, len(audio) - WINDOW + 1, WINDOW))
    if starts[-1] + WINDOW < len(audio):
        starts.append(len(audio) - WINDOW)
    return [audio[start : start + WINDOW] for start in starts]


def _audio_embedding(audio: np.ndarray) -> np.ndarray:
    import torch

    model, processor = _clap()
    inputs = processor(audio=windows(audio), sampling_rate=CLAP_SAMPLE_RATE, return_tensors="pt")
    with torch.no_grad():
        mean = model.get_audio_features(**inputs).pooler_output.mean(0)
    return (mean / mean.norm()).numpy()


@functools.cache
def text_embeddings(texts: tuple[str, ...]) -> np.ndarray:
    import torch

    model, processor = _clap()
    inputs = processor(text=list(texts), return_tensors="pt", padding=True)
    with torch.no_grad():
        return model.get_text_features(**inputs).pooler_output.numpy()


def logit_scale() -> float:
    return float(_clap()[0].logit_scale_a.exp().detach())


def analyse(mp3: bytes) -> dict:
    es = _essentia()
    with tempfile.NamedTemporaryFile(suffix=".mp3") as file:
        file.write(mp3)
        file.flush()
        clap_audio = es.MonoLoader(filename=file.name, sampleRate=CLAP_SAMPLE_RATE)()
        essentia_audio = es.MonoLoader(filename=file.name, sampleRate=ESSENTIA_SAMPLE_RATE)()
    bpm, _beats, bpm_confidence, _estimates, _intervals = es.RhythmExtractor2013(method="multifeature")(essentia_audio)
    key, scale, key_strength = es.KeyExtractor()(essentia_audio)
    return {
        "embedding": _audio_embedding(clap_audio).tolist(),
        "seconds": round(len(essentia_audio) / ESSENTIA_SAMPLE_RATE),
        "bpm": float(bpm),
        "bpm_confidence": float(bpm_confidence),
        "key": f"{key} {scale}",
        "key_strength": float(key_strength),
    }
