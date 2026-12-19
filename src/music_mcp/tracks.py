from music_mcp import analysis, cache, deezer


def lookup(track: str) -> dict:
    match = deezer.find(track)
    record = cache.load(match["id"])
    if record is None:
        record = {
            "id": match["id"],
            "artist": match["artist"],
            "title": match["title"],
            **analysis.analyse(deezer.download(match["preview"])),
        }
        cache.store(record)
    return {**record, "note": match["note"]}


def preview(track: str) -> tuple[dict, bytes]:
    match = deezer.find(track)
    return match, deezer.download(match["preview"])
