import math

import httpx
import numpy as np
import pytest
from mcp.server.mcpserver.exceptions import ToolError

from music_mcp import analysis, deezer, tools, tracks

LIBRARY = {
    "seed": {"id": 1, "artist": "Seed", "title": "Song", "embedding": [1.0, 0.0], "title_only": False},
    "near": {"id": 2, "artist": "Near", "title": "Song (Remastered)", "embedding": [0.8, 0.6], "title_only": False},
    "far": {"id": 3, "artist": "Far", "title": "Song", "embedding": [0.0, 1.0], "title_only": False},
    "opposite": {"id": 4, "artist": "Opposite", "title": "Song", "embedding": [-1.0, 0.0], "title_only": False},
    "by title": {"id": 5, "artist": "Someone", "title": "Else", "embedding": [0.6, 0.8], "title_only": True},
    "near (live)": {"id": 2, "artist": "Near", "title": "Song (Remastered)", "embedding": [0.8, 0.6], "title_only": False},
}


@pytest.fixture(autouse=True)
def library(monkeypatch):
    def lookup(track):
        if track == "cdn down":
            raise httpx.ConnectError("connection refused")
        if track == "no preview":
            raise deezer.NoMatch(deezer.NO_PREVIEW)
        if track not in LIBRARY:
            raise deezer.NoMatch(deezer.NO_RESULTS)
        return LIBRARY[track]

    monkeypatch.setattr(tracks, "lookup", lookup)
    monkeypatch.setattr(analysis, "text_embeddings", lambda texts: np.array([[0.0, 1.0]] * len(texts)))


def ranked_names(text):
    return [line.split(" ", 2)[2].split(" (asked")[0] for line in text.split("\n") if line[:1].isdigit()]


def test_tag_shares_follow_the_scaled_softmax():
    audio = np.array([1.0, 0.0])
    labels = np.array([[1.0, 0.0], [0.0, 1.0]])

    shares = tools.tag_probabilities(audio, labels, scale=math.log(3))

    assert shares == pytest.approx([0.75, 0.25])


def test_similar_tracks_are_ordered_by_cosine_and_exclude_the_reference():
    text = tools.find_similar("seed", ["far", "opposite", "seed", "near"])

    assert ranked_names(text) == ["Near – Song (Remastered)", "Far – Song", "Opposite – Song"]
    assert "1. 0.800 Near" in text
    assert '"seed": is the reference track' in text.split("Skipped:")[1]


def test_two_strings_matching_one_deezer_track_each_keep_their_own_row():
    text = tools.find_similar("seed", ["near", "near (live)"])

    assert '(asked: "near")' in text
    assert '(asked: "near (live)")' in text


def test_a_failed_preview_download_skips_that_candidate_only():
    text = tools.find_similar("seed", ["near", "cdn down", "far"])

    assert ranked_names(text) == ["Near – Song (Remastered)", "Far – Song"]
    assert '"cdn down": connection refused' in text.split("Skipped:")[1]


def test_each_position_shows_the_deezer_match_beside_the_asked_string():
    text = tools.find_similar("seed", ["near"])

    assert '1. 0.800 Near – Song (Remastered) (asked: "near")' in text


def test_unmatched_candidates_are_skipped_with_their_reason_and_the_rest_ranked():
    text = tools.find_similar("seed", ["near", "missing", "no preview", "far"])

    assert ranked_names(text) == ["Near – Song (Remastered)", "Far – Song"]
    skipped = text.split("Skipped:")[1]
    assert '"missing": no results on Deezer' in skipped
    assert '"no preview": no preview on Deezer' in skipped


def test_unmatched_reference_is_a_tool_error():
    with pytest.raises(ToolError, match="missing.*no results"):
        tools.find_similar("missing", ["near"])


def test_more_than_fifty_candidates_is_a_tool_error():
    with pytest.raises(ToolError, match="51.*50"):
        tools.match_description("piano", ["near"] * 51)


def test_description_ranks_by_text_embedding():
    text = tools.match_description("anything", ["seed", "near", "far"])

    assert ranked_names(text) == ["Far – Song", "Near – Song (Remastered)", "Seed – Song"]


def test_match_found_by_title_only_is_marked():
    text = tools.find_similar("seed", ["by title", "near"])

    assert '2. 0.600 Someone – Else (matched by title only) (asked: "by title")' in text
    assert "matched by title only" not in text.split("\n")[1]
