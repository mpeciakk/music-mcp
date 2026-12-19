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

    assert (match["artist"], match["title"], match["note"]) == ("Ted D'souza", "Deep Force Cello", "matched by title only")
    assert deezer.find("Deep Force Cello")["note"] == ""


def test_title_unknown_too_is_still_no_results(monkeypatch):
    monkeypatch.setattr(deezer, "search", lambda query: {"data": []})

    with pytest.raises(deezer.NoMatch, match="no results"):
        deezer.find("Nobody - zzqxv bnmkq")


NO_DATA = {"error": {"type": "DataException", "message": "no data", "code": 800}}
DEEP = {"id": 621217102, "title": "Deep", "preview": "https://cdnt-preview.dzcdn.net/deep.mp3", "artist": {"name": "Peter Sandberg"}}


@pytest.fixture
def deezer_api(monkeypatch):
    calls = {"isrc": [], "search": []}
    answers = {"isrc": {}, "search": {}}

    def by_isrc(isrc):
        calls["isrc"].append(isrc)
        return answers["isrc"].get(isrc, NO_DATA)

    def search(query):
        calls["search"].append(query)
        return answers["search"].get(query, {"data": []})

    monkeypatch.setattr(deezer, "by_isrc", by_isrc)
    monkeypatch.setattr(deezer, "search", search)
    return calls, answers


def test_isrc_prefix_takes_that_recording_without_searching_by_name(deezer_api):
    calls, answers = deezer_api
    answers["isrc"]["GB45A1901419"] = DEEP
    answers["search"]["Peter Sandberg Deep"] = results("Deep (Live)", artist="Peter Sandberg")

    match = deezer.find("isrc:GB45A1901419 Peter Sandberg – Deep")

    assert (match["id"], match["artist"], match["title"], match["note"]) == (621217102, "Peter Sandberg", "Deep", "")
    assert calls["search"] == []


def test_isrc_alone_is_enough(deezer_api):
    deezer_api[1]["isrc"]["GB45A1901419"] = DEEP

    assert deezer.find("isrc:GB45A1901419")["title"] == "Deep"


def test_isrc_in_lower_case_or_with_hyphens_is_the_same_code(deezer_api):
    calls, answers = deezer_api
    answers["isrc"]["GB45A1901419"] = DEEP

    deezer.find("ISRC:gb-45a-19-01419 Peter Sandberg – Deep")

    assert calls["isrc"] == ["GB45A1901419"]


def test_unknown_isrc_with_a_name_is_matched_by_name_and_says_so(deezer_api):
    deezer_api[1]["search"]["Peter Sandberg Deep"] = results("Deep", artist="Peter Sandberg")

    match = deezer.find("isrc:ZZZZZ0000000 Peter Sandberg – Deep")

    assert (match["title"], match["note"]) == ("Deep", "ISRC not on Deezer, matched by name")


def test_unknown_isrc_found_by_title_only_carries_both_notes(deezer_api):
    deezer_api[1]["search"]["Deep Force Cello"] = results("Deep Force Cello", artist="Ted D'souza")

    match = deezer.find("isrc:ZZZZZ0000000 DAVID FERREIRA SOUZA – Deep Force Cello")

    assert match["note"] == "ISRC not on Deezer, matched by title only"


def test_unknown_isrc_without_a_name_is_skipped_with_that_reason(deezer_api):
    with pytest.raises(deezer.NoMatch, match="^ISRC not on Deezer$"):
        deezer.find("isrc:ZZZZZ0000000")


def test_malformed_isrc_is_never_sent_to_deezer(deezer_api):
    calls, _ = deezer_api

    for track in ["isrc:../../search?q=x Peter Sandberg – Deep", "isrc:GB45A19014 Peter Sandberg – Deep", "isrc: Peter Sandberg – Deep"]:
        with pytest.raises(deezer.NoMatch, match="not a valid ISRC"):
            deezer.find(track)

    assert calls == {"isrc": [], "search": []}


def test_isrc_known_to_deezer_but_without_a_preview_is_no_preview(deezer_api):
    deezer_api[1]["isrc"]["GB45A1901419"] = DEEP | {"preview": ""}

    with pytest.raises(deezer.NoMatch, match="no preview"):
        deezer.find("isrc:GB45A1901419 Peter Sandberg – Deep")


def test_deezer_error_other_than_no_data_is_not_treated_as_unknown_isrc(deezer_api):
    deezer_api[1]["isrc"]["GB45A1901419"] = {"error": {"type": "Exception", "message": "Quota limit exceeded", "code": 4}}

    with pytest.raises(RuntimeError, match="Quota limit exceeded"):
        deezer.find("isrc:GB45A1901419 Peter Sandberg – Deep")
