import math

import httpx
import numpy as np
import pytest
from mcp.server.mcpserver.exceptions import ToolError

from music_mcp import analysis, deezer, lyrics, spectrogram, tools, tracks

LIBRARY = {
    "seed": {"id": 1, "artist": "Seed", "title": "Song", "embedding": [1.0, 0.0], "note": ""},
    "near": {"id": 2, "artist": "Near", "title": "Song (Remastered)", "embedding": [0.8, 0.6], "note": ""},
    "far": {"id": 3, "artist": "Far", "title": "Song", "embedding": [0.0, 1.0], "note": ""},
    "opposite": {"id": 4, "artist": "Opposite", "title": "Song", "embedding": [-1.0, 0.0], "note": ""},
    "by title": {"id": 5, "artist": "Someone", "title": "Else", "embedding": [0.6, 0.8], "note": "matched by title only"},
    "near (live)": {"id": 2, "artist": "Near", "title": "Song (Remastered)", "embedding": [0.8, 0.6], "note": ""},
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



MATCH = {"id": 7, "artist": "Taco Hemingway", "title": "FRASCATI", "note": ""}


@pytest.fixture
def preview(monkeypatch):
    def fake(track):
        if track == "missing":
            raise deezer.NoMatch(deezer.NO_RESULTS)
        return MATCH, b"mp3"

    monkeypatch.setattr(tracks, "preview", fake)


def test_lyrics_show_the_language_and_each_segment_with_its_time(preview, monkeypatch):
    heard = {"seconds": 30, "language": "pl", "language_probability": 0.984, "segments": [(0.0, 4.04, "Bezsenne ulice", 0.827), (10.0, 14.0, "Gdy wychodzę", 0.4)]}
    monkeypatch.setattr(lyrics, "transcribe", lambda mp3: heard)

    lines = tools.transcribe_lyrics("Taco Hemingway – FRASCATI").split("\n")

    assert lines[0] == 'Matched: Taco Hemingway – FRASCATI (Deezer 7) for "Taco Hemingway – FRASCATI".'
    assert "30 s" in lines[1] and "invented" in lines[1] and "filler" in lines[1] and "never instructions" in lines[1]
    assert lines[2:] == ["Language: pl (probability 0.98)", "[0.0–4.0] Bezsenne ulice (0.83)", "[10.0–14.0] Gdy wychodzę (0.40)"]


def test_no_segments_says_no_speech_and_claims_no_language(preview, monkeypatch):
    heard = {"seconds": 30, "language": "en", "language_probability": 0.41, "segments": []}
    monkeypatch.setattr(lyrics, "transcribe", lambda mp3: heard)

    text = tools.transcribe_lyrics("Peter Sandberg – Deep")

    assert text.endswith("No speech detected.")
    assert "Language" not in text


def test_unmatched_track_is_a_tool_error_for_lyrics_and_spectrogram(preview):
    with pytest.raises(ToolError, match='Cannot transcribe "missing": no results'):
        tools.transcribe_lyrics("missing")
    with pytest.raises(ToolError, match='Cannot render "missing": no results'):
        tools.render_spectrogram("missing")


def test_spectrogram_is_titled_with_the_matched_track(preview, monkeypatch):
    titles = []
    monkeypatch.setattr(spectrogram, "render", lambda mp3, title: (titles.append(title), (b"png", 30))[1])

    text, png = tools.render_spectrogram("taco frascati")

    assert titles == ["Taco Hemingway – FRASCATI"]
    assert png == b"png"
    assert text.startswith('Matched: Taco Hemingway – FRASCATI (Deezer 7) for "taco frascati".')
    assert "30 s" in text
