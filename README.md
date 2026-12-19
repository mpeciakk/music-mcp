# music-mcp

An MCP server that lets an AI assistant work from the actual audio of a track instead of what it remembers about the title: BPM, key, tags, lyrics, similar tracks and a spectrogram the model can look at. It runs locally on CPU and analyses the 30-second preview that Deezer publishes for a track. Built for Claude Code; any MCP client that handles text and image tool results can use it.

The code is AI-assisted (written with Claude Code), supervised and reviewed by a human engineer.

## Tools

A track is a string, `artist – title`. To get one exact recording, put its ISRC in front: `isrc:GB45A1901419 Peter Sandberg – Deep`. The name after the code is optional, and is only used when Deezer does not know the code.

| Tool | Parameters | Returns |
|---|---|---|
| `describe_track` | `track` | BPM, key, and the top three tags in each of three groups: genre, instruments, vocals |
| `find_similar` | `track`, `candidates` (up to 50) | the candidates ranked by how similar they sound to the reference track |
| `match_description` | `description` (English), `candidates` (up to 50) | the candidates ranked by how well they match the description |
| `transcribe_lyrics` | `track` | the language and the words of the preview with their times |
| `render_spectrogram` | `track` | a 1600×600 PNG mel spectrogram of the preview, returned as an image the model sees |

Every answer names the Deezer track that was analysed. A candidate Deezer cannot find, or has no preview for, is listed under `Skipped` with the reason, and the rest are still ranked.

### How a track is matched

- With `isrc:`, the server asks Deezer for that recording and guesses nothing. If Deezer does not know the code, it searches by the name and marks the match `(ISRC not on Deezer, matched by name)`. Without a name there is nothing to search for: a candidate is skipped and a single-track tool returns an error.
- Without an ISRC, the server searches Deezer for `artist title`. The first result with a preview sets the artist. Among that artist's recordings in the first five results, the one whose bracketed notes agree with the query wins: a query without `(Live)` gets the studio recording, a query with `(Edit)` gets the edit. `(feat. …)` and `(Remastered …)` do not count as a different version. If every recording has a note the query lacks, the first one is used.
- If the search returns nothing, the server searches again by title alone and marks the match `(matched by title only)`. The artist can then be a different one.

## What to expect

Everything is computed from about 30 seconds of audio, so each result describes that excerpt.

- **BPM and key** come from Essentia (`RhythmExtractor2013`, `KeyExtractor`).
- **Similarity and description matching** use CLAP embeddings (`laion/larger_clap_music_and_speech`) and are the most dependable part.
- **Tags** are zero-shot guesses. Instrument tags are right when one instrument dominates (piano, strings, saxophone); for a band with vocals they lean towards `electric guitar` whatever is playing. Genre depends on how the labels are worded.
- **Lyrics** come from Whisper `small` on the full mix. Rap and clear vocals are readable with single wrong words. Singing in a dense mix is often misheard or invented, and over instrumental music Whisper can print filler such as `Music`, `You`, `I` or `...`. Each line carries Whisper's mean token probability for its decoding window, and the server drops nothing.
- **The spectrogram** shows 160 mel bands up to 11 kHz with time in seconds, for the model to read beat spacing, sustained harmonics, piano attacks and vocal formants.

The first analysis of a track takes 4 to 12 seconds on a six-core CPU, plus 5 to 10 seconds to load a model on its first use after the server starts. The result (embedding and numbers, no audio) is cached in `~/.cache/music-mcp`. Transcription takes 5 to 20 seconds and is not cached. Previews are downloaded for each analysis and never stored.

## Install and run

Tested on Linux x86_64 only. Essentia publishes no wheel for Linux on aarch64.

1. Install [uv](https://docs.astral.sh/uv/). It fetches Python 3.12 by itself.
2. Clone the repository and install the dependencies:
   ```
   git clone https://github.com/mpeciakk/music-mcp
   cd music-mcp
   uv sync
   ```
3. Add the server to the MCP configuration of your client. For Claude Code, in `.mcp.json`:
   ```json
   {
     "mcpServers": {
       "music": {
         "command": "uv",
         "args": ["run", "--directory", "/path/to/music-mcp", "music-mcp"]
       }
     }
   }
   ```
4. Call a tool. The first call that needs a model downloads it from Hugging Face into `~/.cache/huggingface`: 1.6 GB for CLAP and 0.5 GB for Whisper `small`.

No GPU and no API key are needed. The server talks to the public Deezer API and to Hugging Face.

## Tests

```
uv run pytest                    # logic only, no network, no models
uv run pytest -m live            # Deezer and the models, on known tracks
uv run python scripts/smoke.py   # the server over stdio in a clean environment, all five tools
```

## Project documents

`spec.md` describes the exact behaviour and `decisions.md` records why it is that way. Both are in Polish.

## Licences

The code is licensed under the GNU Affero General Public License v3.0 (see `LICENSE`); it uses Essentia, which is AGPL-3.0. The models keep their own licences: the CLAP checkpoint is Apache-2.0 and the Whisper `small` conversion is MIT, according to their model cards. Previews belong to Deezer and their rights holders.
