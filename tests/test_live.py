import pytest

from music_mcp import cache, deezer, tracks

pytestmark = pytest.mark.live


@pytest.fixture(autouse=True)
def empty_cache(monkeypatch, tmp_path):
    monkeypatch.setattr(cache, "CACHE_DIR", tmp_path)


def test_fairytale_of_new_york_is_d_major_at_110_to_117_bpm():
    record = tracks.lookup("The Pogues – Fairytale of New York")

    assert record["key"] == "D major"
    assert 110 <= record["bpm"] <= 117


def test_studio_ptaki_is_matched_not_the_live_one():
    assert deezer.find("LemON – Ptaki")["title"] == "Ptaki"


def test_pearl_jam_alive_is_the_studio_take():
    assert deezer.find("Pearl Jam – Alive")["title"] == "Alive"


def test_beatles_yesterday_stays_with_the_beatles():
    assert deezer.find("The Beatles – Yesterday")["artist"] == "The Beatles"


def test_track_credited_to_several_artists_is_found_by_title():
    match = deezer.find("DAVID FERREIRA SOUZA – Deep Force Cello")

    assert (match["title"], match["title_only"]) == ("Deep Force Cello", True)


def test_frascati_is_134_to_136_bpm():
    record = tracks.lookup("Taco Hemingway – FRASCATI")

    assert 134 <= record["bpm"] <= 136
