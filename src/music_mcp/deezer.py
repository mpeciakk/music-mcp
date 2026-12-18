from urllib.parse import urlsplit

import httpx

SEARCH_URL = "https://api.deezer.com/search"
NO_RESULTS = "no results on Deezer"
NO_PREVIEW = "no preview on Deezer"
PREVIEW_HOST_SUFFIX = ".dzcdn.net"


class NoMatch(Exception):
    pass


def pick_match(payload: dict) -> dict:
    if "error" in payload:
        raise RuntimeError(f"Deezer error: {payload['error'].get('message', payload['error'])}")
    results = payload.get("data", [])
    if not results:
        raise NoMatch(NO_RESULTS)
    for result in results:
        if result.get("preview"):
            return {
                "id": int(result["id"]),
                "artist": result["artist"]["name"],
                "title": result["title"],
                "preview": result["preview"],
            }
    raise NoMatch(NO_PREVIEW)


def find(track: str) -> dict:
    query = track.replace(" – ", " ").replace(" - ", " ")
    response = httpx.get(SEARCH_URL, params={"q": query, "limit": 5}, timeout=30)
    response.raise_for_status()
    return pick_match(response.json())


def download(url: str) -> bytes:
    address = urlsplit(url)
    if address.scheme != "https" or not (address.hostname or "").endswith(PREVIEW_HOST_SUFFIX):
        raise RuntimeError(f"preview is not on Deezer's CDN: {address.hostname}")
    response = httpx.get(url, timeout=60)
    response.raise_for_status()
    return response.content
