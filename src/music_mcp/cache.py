import json
import os
from pathlib import Path

ANALYSIS_VERSION = 1
CACHE_DIR = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "music-mcp"


def _path(track_id: int) -> Path:
    return CACHE_DIR / f"v{ANALYSIS_VERSION}" / f"{track_id}.json"


def load(track_id: int) -> dict | None:
    path = _path(track_id)
    if not path.exists():
        return None
    return json.loads(path.read_text())


def store(record: dict) -> None:
    path = _path(record["id"])
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(".partial")
    partial.write_text(json.dumps(record))
    os.replace(partial, path)
