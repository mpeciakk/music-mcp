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
    return {**record, "title_only": match["title_only"]}
