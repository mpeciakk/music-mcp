import re
from urllib.parse import urlsplit

import httpx

SEARCH_URL = "https://api.deezer.com/search"
ISRC_URL = "https://api.deezer.com/track/isrc:{}"
NO_DATA_CODE = 800
NO_RESULTS = "no results on Deezer"
NO_PREVIEW = "no preview on Deezer"
ISRC_UNKNOWN = "ISRC not on Deezer"
BAD_ISRC = "not a valid ISRC"
BY_TITLE = "matched by title only"
BY_NAME = "matched by name"
ISRC_PREFIX = re.compile(r"isrc:(\S*)\s*(.*)", re.IGNORECASE | re.DOTALL)
ISRC = re.compile(r"[A-Z]{2}[A-Z0-9]{3}[0-9]{7}")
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


def _matched(result: dict) -> dict:
    return {
        "id": int(result["id"]),
        "artist": result["artist"]["name"],
        "title": result["title"],
        "preview": result["preview"],
    }


def _error(payload: dict) -> RuntimeError:
    return RuntimeError(f"Deezer error: {payload['error'].get('message', payload['error'])}")


def pick_match(payload: dict, query: str) -> dict:
    if "error" in payload:
        raise _error(payload)
    results = payload.get("data", [])
    if not results:
        raise NoMatch(NO_RESULTS)
    playable = [result for result in results if result.get("preview")]
    if not playable:
        raise NoMatch(NO_PREVIEW)
    artist = playable[0]["artist"]["name"]
    by_first_artist = [result for result in playable if result["artist"]["name"] == artist]
    return _matched(max(by_first_artist, key=lambda result: _version_fit(result, query)))


def search(query: str) -> dict:
    response = httpx.get(SEARCH_URL, params={"q": query, "limit": 5}, timeout=30)
    response.raise_for_status()
    return response.json()


def by_isrc(isrc: str) -> dict:
    response = httpx.get(ISRC_URL.format(isrc), timeout=30)
    response.raise_for_status()
    return response.json()


def _find_by_name(name: str) -> dict:
    parts = ARTIST_TITLE_SEPARATOR.split(name, maxsplit=1)
    query = " ".join(parts)
    try:
        return {**pick_match(search(query), query), "note": ""}
    except NoMatch as reason:
        if str(reason) != NO_RESULTS or len(parts) < 2:
            raise
    title = parts[1]
    return {**pick_match(search(title), title), "note": BY_TITLE}


def _find_by_isrc(code: str, name: str) -> dict:
    isrc = code.replace("-", "").upper()
    if not ISRC.fullmatch(isrc):
        raise NoMatch(f"{BAD_ISRC}: {code}")
    payload = by_isrc(isrc)
    if "error" not in payload:
        if not payload.get("preview"):
            raise NoMatch(NO_PREVIEW)
        return {**_matched(payload), "note": ""}
    if payload["error"].get("code") != NO_DATA_CODE:
        raise _error(payload)
    if not name:
        raise NoMatch(ISRC_UNKNOWN)
    match = _find_by_name(name)
    return {**match, "note": f"{ISRC_UNKNOWN}, {match['note'] or BY_NAME}"}


def find(track: str) -> dict:
    prefixed = ISRC_PREFIX.fullmatch(track.strip())
    if prefixed:
        return _find_by_isrc(prefixed.group(1), prefixed.group(2).strip())
    return _find_by_name(track)


def download(url: str) -> bytes:
    address = urlsplit(url)
    if address.scheme != "https" or not (address.hostname or "").endswith(PREVIEW_HOST_SUFFIX):
        raise RuntimeError(f"preview is not on Deezer's CDN: {address.hostname}")
    response = httpx.get(url, timeout=60)
    response.raise_for_status()
    return response.content
