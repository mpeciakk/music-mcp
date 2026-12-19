import asyncio
import base64
import os
import re
import shutil
import time
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

REPO = str(Path(__file__).resolve().parent.parent)
SEED = "The Pogues – Fairytale of New York"
NONSENSE = "zzqxv bnmkq wpfjh"
LIST_A = [
    "Peter Sandberg – Deep",
    "Taco Hemingway – FRASCATI",
    "Dropkick Murphys – Rose Tattoo",
    "Ludovico Einaudi – Nuvole Bianche",
    "Kendrick Lamar – HUMBLE.",
    "Daft Punk – Around the World",
    "Metallica – Enter Sandman",
    "Miles Davis – So What",
    "Dua Lipa – Levitating",
    NONSENSE,
]


def ranked(text: str) -> list[str]:
    return [line for line in text.split("\n") if re.match(r"\d+\. ", line)]


def place(lines: list[str], asked: str) -> int:
    return next(index for index, line in enumerate(lines) if f'(asked: "{asked}")' in line)


async def call(session: ClientSession, tool: str, arguments: dict) -> str:
    started = time.time()
    result = await session.call_tool(tool, arguments)
    text = result.content[0].text
    print(f"--- {tool} ({time.time() - started:.1f} s)\n{text}\n")
    assert not result.is_error, text
    return text


async def main() -> None:
    uv = shutil.which("uv")
    server = StdioServerParameters(
        command=uv,
        args=["run", "--directory", REPO, "music-mcp"],
        env={"HOME": os.environ["HOME"], "PATH": os.path.dirname(uv)},
    )
    started = time.time()
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print(f"initialize: {time.time() - started:.1f} s")
            names = sorted(tool.name for tool in (await session.list_tools()).tools)
            assert names == ["describe_track", "find_similar", "match_description", "render_spectrogram", "transcribe_lyrics"], names

            described = await call(session, "describe_track", {"track": SEED})
            assert "Key: D major" in described
            assert 110 <= float(re.search(r"BPM: ([\d.]+)", described).group(1)) <= 117
            assert "Vocals: vocal" in described

            similar = await call(session, "find_similar", {"track": SEED, "candidates": LIST_A})
            assert len(ranked(similar)) == 9
            assert f'"{NONSENSE}": no results on Deezer' in similar.split("Skipped:")[1]

            matched = ranked(await call(session, "match_description", {"description": "instrumental piano, no vocals", "candidates": LIST_A}))
            assert place(matched, "Peter Sandberg – Deep") < place(matched, "Taco Hemingway – FRASCATI")
            assert place(matched, "Peter Sandberg – Deep") < place(matched, "Kendrick Lamar – HUMBLE.")

            by_isrc = await call(session, "describe_track", {"track": "isrc:GB45A1901419"})
            assert by_isrc.startswith("Matched: Peter Sandberg – Deep"), by_isrc

            rapped = await call(session, "transcribe_lyrics", {"track": "Taco Hemingway – FRASCATI"})
            assert "Language: pl" in rapped, rapped

            picture = await session.call_tool("render_spectrogram", {"track": "isrc:GB45A1901419"})
            text, image = picture.content
            print(f"--- render_spectrogram\n{text.text}\n{image.mime_type}, {len(image.data)} base64 characters\n")
            assert text.text.startswith("Matched: Peter Sandberg – Deep")
            assert image.mime_type == "image/png"
            assert base64.b64decode(image.data)[:8] == b"\x89PNG\r\n\x1a\n"
    print("smoke: ok")


asyncio.run(main())
