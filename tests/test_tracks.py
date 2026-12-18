import pytest

from music_mcp import analysis, cache, deezer, tracks

MATCH = {"id": 674162, "artist": "The Pogues", "title": "Fairytale of New York", "preview": "https://example.invalid/a.mp3", "title_only": False}
ANALYSED = {"embedding": [1.0, 0.0], "seconds": 30, "bpm": 110.5, "bpm_confidence": 0.8, "key": "D major", "key_strength": 0.96}


@pytest.fixture
def calls(monkeypatch, tmp_path):
    counts = {"download": 0, "analyse": 0}

    def download(url):
        counts["download"] += 1
        return b"mp3"

    def analyse(mp3):
        counts["analyse"] += 1
        return dict(ANALYSED)

    monkeypatch.setattr(cache, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(deezer, "find", lambda track: dict(MATCH))
    monkeypatch.setattr(deezer, "download", download)
    monkeypatch.setattr(analysis, "analyse", analyse)
    return counts


def test_second_lookup_neither_downloads_nor_analyses(calls):
    first = tracks.lookup("The Pogues – Fairytale of New York")
    second = tracks.lookup("The Pogues – Fairytale of New York")

    assert calls == {"download": 1, "analyse": 1}
    assert second == first
    assert second["bpm"] == 110.5


def test_new_analysis_version_ignores_old_entries(calls, monkeypatch):
    tracks.lookup("The Pogues – Fairytale of New York")
    monkeypatch.setattr(cache, "ANALYSIS_VERSION", cache.ANALYSIS_VERSION + 1)

    tracks.lookup("The Pogues – Fairytale of New York")

    assert calls["analyse"] == 2


def test_cache_keeps_no_audio_and_no_preview_url(calls, tmp_path):
    tracks.lookup("The Pogues – Fairytale of New York")

    stored = "".join(path.read_text() for path in tmp_path.rglob("*.json"))
    assert "example.invalid" not in stored
    assert [path.suffix for path in tmp_path.rglob("*") if path.is_file()] == [".json"]
