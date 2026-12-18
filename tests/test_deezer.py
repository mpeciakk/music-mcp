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


def test_empty_search_is_no_results():
    with pytest.raises(deezer.NoMatch, match="no results"):
        deezer.pick_match(FIXTURE["empty"])


def test_results_without_any_preview_are_a_different_reason():
    payload = json.loads(json.dumps(FIXTURE["found"]))
    for result in payload["data"]:
        result["preview"] = ""

    with pytest.raises(deezer.NoMatch, match="no preview"):
        deezer.pick_match(payload)
