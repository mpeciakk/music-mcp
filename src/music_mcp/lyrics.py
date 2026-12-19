import functools
import math

from music_mcp import analysis

MODEL = "small"
SAMPLE_RATE = 16000
BEAM_SIZE = 5


@functools.cache
def _whisper():
    from faster_whisper import WhisperModel

    return WhisperModel(MODEL, device="cpu", compute_type="int8")


def transcribe(mp3: bytes) -> dict:
    (audio,) = analysis.decode(mp3, SAMPLE_RATE)
    segments, info = _whisper().transcribe(audio, beam_size=BEAM_SIZE)
    return {
        "seconds": round(len(audio) / SAMPLE_RATE),
        "language": info.language,
        "language_probability": float(info.language_probability),
        "segments": [
            (float(segment.start), float(segment.end), segment.text.strip(), math.exp(segment.avg_logprob))
            for segment in segments
        ],
    }
