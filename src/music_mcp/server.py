from mcp.server import MCPServer

mcp = MCPServer("music")


@mcp.tool()
def describe_track(track: str) -> str:
    """What a track sounds like: BPM, key, and genre, instrument and vocal tags.
    track is "artist – title". Computed from a 30 s Deezer preview."""
    from music_mcp import tools

    return tools.describe_track(track)


@mcp.tool()
def find_similar(track: str, candidates: list[str]) -> str:
    """Rank up to 50 candidate tracks by how similar they sound to the reference track.
    Each track is "artist – title". The first call on new tracks takes 4 to 12 s per track; later calls read the cache."""
    from music_mcp import tools

    return tools.find_similar(track, candidates)


@mcp.tool()
def match_description(description: str, candidates: list[str]) -> str:
    """Rank up to 50 candidate tracks by how well they match an English description of the sound,
    for example "instrumental piano, no vocals". Each track is "artist – title"."""
    from music_mcp import tools

    return tools.match_description(description, candidates)


def main() -> None:
    mcp.run()
