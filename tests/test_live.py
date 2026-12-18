import pytest

from music_mcp import cache, tracks

pytestmark = pytest.mark.live


@pytest.fixture(autouse=True)
def empty_cache(monkeypatch, tmp_path):
    monkeypatch.setattr(cache, "CACHE_DIR", tmp_path)


def test_fairytale_of_new_york_is_d_major_at_110_to_117_bpm():
    record = tracks.lookup("The Pogues – Fairytale of New York")

    assert record["key"] == "D major"
    assert 110 <= record["bpm"] <= 117


def test_frascati_is_134_to_136_bpm():
    record = tracks.lookup("Taco Hemingway – FRASCATI")

    assert 134 <= record["bpm"] <= 136
