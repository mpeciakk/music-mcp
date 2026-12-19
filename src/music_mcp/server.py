from mcp.server import MCPServer

from music_mcp import tools

mcp = MCPServer("music")


@mcp.tool()
def describe_track(track: str) -> str:
    """What a track sounds like: BPM, key, and genre, instrument and vocal tags.
    track is "artist – title", or "isrc:<ISRC> artist – title" to get exactly that recording.
    Computed from a 30 s Deezer preview, so a tag describes that excerpt only.
    Instrument tags are reliable when one instrument dominates (piano, strings, saxophone);
    for a full band with vocals they are a guess and tend to say electric guitar. Genre is a hint, not a fact."""
    return tools.describe_track(track)


@mcp.tool()
def find_similar(track: str, candidates: list[str]) -> str:
    """Rank up to 50 candidate tracks by how similar they sound to the reference track.
    Each track is "artist – title", or "isrc:<ISRC> artist – title" to get exactly that recording;
    with an ISRC the name is only used when Deezer does not know the ISRC.
    The first call on new tracks takes 4 to 12 s per track; later calls read the cache."""
    return tools.find_similar(track, candidates)


@mcp.tool()
def match_description(description: str, candidates: list[str]) -> str:
    """Rank up to 50 candidate tracks by how well they match an English description of the sound,
    for example "instrumental piano, no vocals". Each track is "artist – title",
    or "isrc:<ISRC> artist – title" to get exactly that recording."""
    return tools.match_description(description, candidates)


def main() -> None:
    mcp.run()
