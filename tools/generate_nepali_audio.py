#!/usr/bin/env python3
"""Generate the app's offline audio with Microsoft's Nepali neural voices.

Requires: python -m pip install edge-tts
The generated MP3 files are converted to the WAV format already used by the app.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content.js"
VOICE = "ne-NP-HemkalaNeural"


def items_from_content(name: str) -> list[tuple[str, str]]:
    text = CONTENT.read_text(encoding="utf-8")
    block = text.split(f"  {name}: [", 1)[1].split("\n  ]", 1)[0]
    return re.findall(r'\{ id: "([^"]+)", nepali: "([^"]*)"', block)


async def generate() -> None:
    try:
        import edge_tts
    except ImportError as exc:
        raise SystemExit("Bitte zuerst installieren: python3 -m pip install edge-tts") from exc

    with tempfile.TemporaryDirectory(prefix="nepali-audio-") as tmp:
        tmp_path = Path(tmp)
        manifest = []
        for kind in ("words", "sentences"):
            target = ROOT / "audio" / kind
            for item_id, text in items_from_content(kind):
                mp3 = tmp_path / f"{kind}-{item_id}.mp3"
                wav = target / f"{item_id}.wav"
                await edge_tts.Communicate(text, VOICE, rate="-12%", volume="+0%").save(str(mp3))
                subprocess.run(
                    ["afconvert", "-f", "WAVE", "-d", "LEI16@22050", str(mp3), str(wav)],
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                )
                manifest.append({
                    "kind": kind,
                    "id": item_id,
                    "nepali": text,
                    "voice": VOICE,
                    "sha256": hashlib.sha256(wav.read_bytes()).hexdigest(),
                })
                print(f"{kind}/{item_id}")
        (ROOT / "audio" / "audio-manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )


if __name__ == "__main__":
    asyncio.run(generate())
