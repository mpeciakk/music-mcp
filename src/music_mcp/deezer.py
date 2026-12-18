import re
from urllib.parse import urlsplit

import httpx

SEARCH_URL = "https://api.deezer.com/search"
NO_RESULTS = "no results on Deezer"
NO_PREVIEW = "no preview on Deezer"
PREVIEW_HOST_SUFFIX = ".dzcdn.net"
ARTIST_TITLE_SEPARATOR = re.compile(r" [–-] ")
BRACKETED = re.compile(r"[(\[]([^)\]]*)[)\]]")
CREDIT_PREFIXES = ("feat", "with ")
SAME_RECORDING = "remaster"


class NoMatch(Exception):
    pass


def _version_fit(result: dict, query: str) -> tuple[bool, int]:
    notes = [note.lower() for note in BRACKETED.findall(result["title"])]
    versions = [note for note in notes if not note.startswith(CREDIT_PREFIXES) and SAME_RECORDING not in note]
    asked = {note.lower() for note in BRACKETED.findall(query)}
    asked_for = [note for note in versions if note in asked]
    return len(asked_for) == len(versions), len(asked_for)


def pick_match(payload: dict, query: str) -> dict:
    if "error" in payload:
        raise RuntimeError(f"Deezer error: {payload['error'].get('message', payload['error'])}")
    results = payload.get("data", [])
    if not results:
        raise NoMatch(NO_RESULTS)
    playable = [result for result in results if result.get("preview")]
    if not playable:
        raise NoMatch(NO_PREVIEW)
    artist = playable[0]["artist"]["name"]
    by_first_artist = [result for result in playable if result["artist"]["name"] == artist]
    result = max(by_first_artist, key=lambda result: _version_fit(result, query))
    return {
        "id": int(result["id"]),
        "artist": result["artist"]["name"],
        "title": result["title"],
        "preview": result["preview"],
    }


def search(query: str) -> dict:
    response = httpx.get(SEARCH_URL, params={"q": query, "limit": 5}, timeout=30)
    response.raise_for_status()
    return response.json()


def find(track: str) -> dict:
    parts = ARTIST_TITLE_SEPARATOR.split(track, maxsplit=1)
    query = " ".join(parts)
    try:
        return {**pick_match(search(query), query), "title_only": False}
    except NoMatch as reason:
        if str(reason) != NO_RESULTS or len(parts) < 2:
            raise
    title = parts[1]
    return {**pick_match(search(title), title), "title_only": True}


def download(url: str) -> bytes:
    address = urlsplit(url)
    if address.scheme != "https" or not (address.hostname or "").endswith(PREVIEW_HOST_SUFFIX):
        raise RuntimeError(f"preview is not on Deezer's CDN: {address.hostname}")
    response = httpx.get(url, timeout=60)
    response.raise_for_status()
    return response.content
