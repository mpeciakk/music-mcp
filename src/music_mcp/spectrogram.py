import io

import numpy as np

from music_mcp import analysis

SAMPLE_RATE = 22050
FFT_SIZE = 2048
HOP = 256
MEL_BANDS = 160
MAX_HZ = 11000
FLOOR_DB = -70
SIZE_INCHES = (16, 6)
DPI = 100
HZ_TICKS = [100, 200, 400, 800, 1600, 3200, 6400]
SECONDS_PER_TICK = 2


def band_centres() -> np.ndarray:
    from transformers.audio_utils import hertz_to_mel, mel_to_hertz

    edges = np.linspace(hertz_to_mel(0, "slaney"), hertz_to_mel(MAX_HZ, "slaney"), MEL_BANDS + 2)
    return mel_to_hertz(edges, "slaney")[1:-1]


def mel_db(audio: np.ndarray) -> np.ndarray:
    from transformers.audio_utils import mel_filter_bank, spectrogram, window_function

    filters = mel_filter_bank(
        num_frequency_bins=FFT_SIZE // 2 + 1,
        num_mel_filters=MEL_BANDS,
        min_frequency=0,
        max_frequency=MAX_HZ,
        sampling_rate=SAMPLE_RATE,
        norm="slaney",
        mel_scale="slaney",
    )
    levels = spectrogram(
        audio,
        window_function(FFT_SIZE, "hann"),
        frame_length=FFT_SIZE,
        hop_length=HOP,
        power=2.0,
        mel_filters=filters,
        log_mel="dB",
        min_value=1e-10,
    )
    return levels - levels.max()


def render(mp3: bytes, title: str) -> tuple[bytes, int]:
    from matplotlib.figure import Figure

    (audio,) = analysis.decode(mp3, SAMPLE_RATE)
    seconds = len(audio) / SAMPLE_RATE
    figure = Figure(figsize=SIZE_INCHES, dpi=DPI)
    axes = figure.subplots()
    axes.imshow(mel_db(audio), origin="lower", aspect="auto", cmap="magma", vmin=FLOOR_DB, vmax=0, extent=[0, seconds, 0, MEL_BANDS])
    axes.set_yticks(np.interp(HZ_TICKS, band_centres(), np.arange(MEL_BANDS) + 0.5))
    axes.set_yticklabels([str(hz) for hz in HZ_TICKS])
    axes.set_xticks(range(0, int(seconds) + 1, SECONDS_PER_TICK))
    axes.set_xlabel("s")
    axes.set_ylabel("Hz")
    axes.set_title(title, parse_math=False)
    figure.tight_layout()
    png = io.BytesIO()
    figure.savefig(png, format="png")
    return png.getvalue(), round(seconds)
