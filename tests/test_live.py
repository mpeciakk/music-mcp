import pytest

from music_mcp import cache, deezer, lyrics, tracks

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

    assert (match["title"], match["note"]) == ("Deep Force Cello", "matched by title only")


def test_isrc_finds_exactly_that_recording():
    match = deezer.find("isrc:GB45A1901419")

    assert (match["artist"], match["title"], match["note"]) == ("Peter Sandberg", "Deep", "")


def test_live_take_is_reachable_by_its_isrc_even_with_a_studio_name():
    assert deezer.find("isrc:PLC592500078 LemON – Ptaki")["title"] == "Ptaki (Live)"


def test_isrc_deezer_does_not_know_falls_back_to_the_name():
    match = deezer.find("isrc:ZZZZZ0000000 Peter Sandberg – Deep")

    assert (match["title"], match["note"]) == ("Deep", "ISRC not on Deezer, matched by name")


def test_polish_rap_is_heard_as_polish_with_words():
    _, mp3 = tracks.preview("Taco Hemingway – FRASCATI")

    heard = lyrics.transcribe(mp3)

    assert heard["language"] == "pl"
    assert len(heard["segments"]) >= 3
    assert all(0 < probability <= 1 for _, _, _, probability in heard["segments"])


def test_frascati_is_134_to_136_bpm():
    record = tracks.lookup("Taco Hemingway – FRASCATI")

    assert 134 <= record["bpm"] <= 136
