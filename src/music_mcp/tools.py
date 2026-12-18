import httpx
import numpy as np
from mcp.server.mcpserver.exceptions import ToolError

from music_mcp import analysis, deezer, tracks

MAX_TRACKS = 50
TAG_GROUPS = {
    "Genre": ("This is {} music", ["classical", "jazz", "blues", "rock", "metal", "pop", "rap", "electronic", "folk", "country", "reggae", "ambient", "film soundtrack"]),
    "Instruments": ("This music features {}", ["piano", "acoustic guitar", "electric guitar", "drums", "synthesizer", "strings", "brass", "saxophone"]),
    "Vocals": ("This is {} music", ["vocal", "instrumental"]),
}
TAGS_SHOWN = 3
TITLE_ONLY_NOTE = " (matched by title only)"
IS_REFERENCE = "is the reference track"
PREVIEW_NOTE = "Measured on the Deezer preview ({} s), not the whole track."


def name(record: dict) -> str:
    matched = f"{record['artist']} – {record['title']}"
    return matched + TITLE_ONLY_NOTE if record["title_only"] else matched


def tag_probabilities(audio: np.ndarray, labels: np.ndarray, scale: float) -> np.ndarray:
    logits = labels @ audio * scale
    weights = np.exp(logits - logits.max())
    return weights / weights.sum()


def rank(query: np.ndarray, found: list[tuple[str, dict]]) -> list[tuple[float, str, dict]]:
    scored = [(float(np.asarray(record["embedding"]) @ query), candidate, record) for candidate, record in found]
    return sorted(scored, key=lambda row: row[0], reverse=True)


def _lookup_all(candidates: list[str]) -> tuple[list[tuple[str, dict]], list[tuple[str, str]]]:
    if len(candidates) > MAX_TRACKS:
        raise ToolError(f"Too many candidates: {len(candidates)}. The limit is {MAX_TRACKS} per call.")
    found, skipped = [], []
    for candidate in candidates:
        try:
            found.append((candidate, tracks.lookup(candidate)))
        except (deezer.NoMatch, httpx.HTTPError, RuntimeError) as reason:
            skipped.append((candidate, str(reason)))
    return found, skipped


def _ranking(query: np.ndarray, found: list[tuple[str, dict]], skipped: list[tuple[str, str]]) -> str:
    lines = [
        f'{place}. {score:.3f} {name(record)} (asked: "{candidate}")'
        for place, (score, candidate, record) in enumerate(rank(query, found), 1)
    ]
    if skipped:
        lines += ["", "Skipped:"] + [f'- "{candidate}": {reason}' for candidate, reason in skipped]
    return "\n".join(lines)


def describe_track(track: str) -> str:
    try:
        record = tracks.lookup(track)
    except deezer.NoMatch as reason:
        raise ToolError(f'Cannot describe "{track}": {reason}.')
    audio = np.asarray(record["embedding"])
    scale = analysis.logit_scale()
    lines = [
        f'Matched: {name(record)} (Deezer {record["id"]}) for "{track}".',
        PREVIEW_NOTE.format(record["seconds"]),
        f'BPM: {record["bpm"]:.1f} (confidence {record["bpm_confidence"]:.2f} on Essentia\'s 0–5.32 scale)',
        f'Key: {record["key"]} (strength {record["key_strength"]:.2f})',
    ]
    for group, (template, labels) in TAG_GROUPS.items():
        texts = analysis.text_embeddings(tuple(template.format(label) for label in labels))
        shares = sorted(zip(tag_probabilities(audio, texts, scale), labels), reverse=True)[:TAGS_SHOWN]
        lines.append(f"{group}: " + ", ".join(f"{label} {share:.0%}" for share, label in shares))
    return "\n".join(lines)


def find_similar(track: str, candidates: list[str]) -> str:
    try:
        seed = tracks.lookup(track)
    except deezer.NoMatch as reason:
        raise ToolError(f'Cannot use "{track}" as the reference: {reason}.')
    found, skipped = _lookup_all(candidates)
    others = [(candidate, record) for candidate, record in found if record["id"] != seed["id"]]
    skipped += [(candidate, IS_REFERENCE) for candidate, record in found if record["id"] == seed["id"]]
    header = f'Similar to {name(seed)} (Deezer {seed["id"]}), cosine similarity of CLAP audio embeddings:'
    return header + "\n" + _ranking(np.asarray(seed["embedding"]), others, skipped)


def match_description(description: str, candidates: list[str]) -> str:
    found, skipped = _lookup_all(candidates)
    query = analysis.text_embeddings((description,))[0]
    header = f'Match to "{description}", cosine similarity of CLAP text and audio embeddings:'
    return header + "\n" + _ranking(query, found, skipped)
