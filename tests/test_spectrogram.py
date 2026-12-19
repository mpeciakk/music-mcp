import struct

import numpy as np
import pytest

from music_mcp import analysis, spectrogram


def tone(hz: float, seconds: float = 30.0) -> np.ndarray:
    time = np.arange(int(seconds * spectrogram.SAMPLE_RATE)) / spectrogram.SAMPLE_RATE
    return np.sin(2 * np.pi * hz * time).astype(np.float32)


@pytest.mark.parametrize("hz", [200, 1600, 6400])
def test_a_pure_tone_is_brightest_in_the_band_labelled_with_its_frequency(hz):
    levels = spectrogram.mel_db(tone(hz, seconds=2))

    brightest = int(levels.mean(axis=1).argmax())

    assert spectrogram.band_centres()[brightest] == pytest.approx(hz, rel=0.05)


def test_levels_are_relative_to_the_loudest_point():
    assert spectrogram.mel_db(tone(440, seconds=2)).max() == 0


def test_picture_is_a_1600_by_600_png_and_reports_the_clip_length(monkeypatch):
    monkeypatch.setattr(analysis, "decode", lambda mp3, rate: [tone(440)])

    png, seconds = spectrogram.render(b"mp3", "Artist – Title")

    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    assert struct.unpack(">II", png[16:24]) == (1600, 600)
    assert seconds == 30
