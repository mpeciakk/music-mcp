import json
from pathlib import Path

import pytest

from music_mcp import deezer

FIXTURE = json.loads((Path(__file__).parent / "fixtures" / "deezer_search.json").read_text())


def test_first_result_with_a_preview_wins():
    payload = json.loads(json.dumps(FIXTURE["found"]))
    payload["data"][0]["preview"] = ""

    match = deezer.pick_match(payload)

    assert match["id"] == 1121778792
    assert match["artist"] == "The Pogues"
    assert match["title"] == "Fairytale of New York (feat. Kirsty MacColl) (Edit)"


def test_preview_outside_deezers_cdn_is_not_fetched():
    with pytest.raises(RuntimeError, match="not on Deezer's CDN"):
        deezer.download("https://localhost:8080/admin.mp3")
    with pytest.raises(RuntimeError, match="not on Deezer's CDN"):
        deezer.download("http://cdnt-preview.dzcdn.net/a.mp3")


def test_track_id_that_is_not_a_number_is_rejected():
    payload = json.loads(json.dumps(FIXTURE["found"]))
    payload["data"][0]["id"] = "../../escape"

    with pytest.raises(ValueError):
        deezer.pick_match(payload)


def test_empty_search_is_no_results():
    with pytest.raises(deezer.NoMatch, match="no results"):
        deezer.pick_match(FIXTURE["empty"])


def test_results_without_any_preview_are_a_different_reason():
    payload = json.loads(json.dumps(FIXTURE["found"]))
    for result in payload["data"]:
        result["preview"] = ""

    with pytest.raises(deezer.NoMatch, match="no preview"):
        deezer.pick_match(payload)
