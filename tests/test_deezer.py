import json
from pathlib import Path

import pytest

from music_mcp import deezer

FIXTURE = json.loads((Path(__file__).parent / "fixtures" / "deezer_search.json").read_text())


def test_result_without_a_preview_is_passed_over():
    payload = json.loads(json.dumps(FIXTURE["found"]))
    payload["data"][0]["preview"] = ""

    match = deezer.pick_match(payload, "The Pogues Fairytale of New York")

    assert match["id"] == 4111682
    assert match["artist"] == "The Pogues"
    assert match["title"] == "Fairytale of New York (feat. Kirsty MacColl)"


def test_preview_outside_deezers_cdn_is_not_fetched():
    with pytest.raises(RuntimeError, match="not on Deezer's CDN"):
        deezer.download("https://localhost:8080/admin.mp3")
    with pytest.raises(RuntimeError, match="not on Deezer's CDN"):
        deezer.download("http://cdnt-preview.dzcdn.net/a.mp3")


def test_track_id_that_is_not_a_number_is_rejected():
    payload = json.loads(json.dumps(FIXTURE["found"]))
    payload["data"][0]["id"] = "../../escape"

    with pytest.raises(ValueError):
        deezer.pick_match(payload, "The Pogues Fairytale of New York")


def test_empty_search_is_no_results():
    with pytest.raises(deezer.NoMatch, match="no results"):
        deezer.pick_match(FIXTURE["empty"], "zzqxv")


def test_results_without_any_preview_are_a_different_reason():
    payload = json.loads(json.dumps(FIXTURE["found"]))
    for result in payload["data"]:
        result["preview"] = ""

    with pytest.raises(deezer.NoMatch, match="no preview"):
        deezer.pick_match(payload, "The Pogues Fairytale of New York")


def results(*titles, artist="LemON"):
    return {
        "data": [
            {"id": number, "title": title, "preview": f"https://cdnt-preview.dzcdn.net/{number}.mp3", "artist": {"name": artist}}
            for number, title in enumerate(titles, 1)
        ]
    }


def test_studio_recording_beats_a_live_one_listed_first():
    payload = results("Ptaki (Live)", "Ptaki", "Ptaki (Live Akustycznie)")

    assert deezer.pick_match(payload, "LemON Ptaki")["title"] == "Ptaki"


def test_live_recording_is_kept_when_the_query_asks_for_it():
    payload = results("Ptaki (Live)", "Ptaki")

    assert deezer.pick_match(payload, "LemON Ptaki (live)")["title"] == "Ptaki (Live)"


def test_live_inside_the_title_does_not_ask_for_the_live_take():
    payload = results("Alive (Live)", "Alive", artist="Pearl Jam")

    assert deezer.pick_match(payload, "Pearl Jam Alive")["title"] == "Alive"


def test_featured_artist_in_brackets_is_not_another_version():
    payload = results("Fairytale of New York (feat. Kirsty MacColl)", "Fairytale of New York", artist="The Pogues")

    assert deezer.pick_match(payload, "The Pogues Fairytale of New York")["id"] == 1


def test_first_result_wins_when_every_result_is_another_version():
    payload = results("Enter Sandman (Live)", "Enter Sandman (Radio Edit)", artist="Metallica")

    assert deezer.pick_match(payload, "Metallica Enter Sandman")["title"] == "Enter Sandman (Live)"


def test_requested_edit_beats_the_ordinary_release_listed_first():
    match = deezer.pick_match(FIXTURE["found"], "The Pogues Fairytale of New York (Edit)")

    assert match["id"] == 1121778792


def test_remastered_original_is_not_replaced_by_another_artists_cover():
    payload = results("Yesterday (Remastered 2015)", artist="The Beatles")
    payload["data"].append(results("The Beatles' Yesterday", artist="Jeffrey Goodman")["data"][0] | {"id": 2})

    match = deezer.pick_match(payload, "The Beatles Yesterday")

    assert (match["artist"], match["title"]) == ("The Beatles", "Yesterday (Remastered 2015)")


def test_remaster_listed_first_beats_a_live_take():
    payload = results("Enter Sandman (Live)", "Enter Sandman (Remastered 2021)", artist="Metallica")

    assert deezer.pick_match(payload, "Metallica Enter Sandman")["title"] == "Enter Sandman (Remastered 2021)"


def test_unknown_artist_falls_back_to_the_title_and_says_so(monkeypatch):
    by_query = {"Deep Force Cello": results("Deep Force Cello", artist="Ted D'souza")}
    monkeypatch.setattr(deezer, "search", lambda query: by_query.get(query, {"data": []}))

    match = deezer.find("DAVID FERREIRA SOUZA – Deep Force Cello")

    assert (match["artist"], match["title"], match["title_only"]) == ("Ted D'souza", "Deep Force Cello", True)
    assert deezer.find("Deep Force Cello")["title_only"] is False


def test_title_unknown_too_is_still_no_results(monkeypatch):
    monkeypatch.setattr(deezer, "search", lambda query: {"data": []})

    with pytest.raises(deezer.NoMatch, match="no results"):
        deezer.find("Nobody - zzqxv bnmkq")
