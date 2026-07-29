#!/usr/bin/env python3
"""Generate the two missing vowel-sign recordings with the Nepali voice."""

from __future__ import annotations

import asyncio
from pathlib import Path

import edge_tts


ROOT = Path(__file__).resolve().parents[1] / "alphabet" / "vowels"


async def main() -> None:
    for text, filename in (("अं", "12_am_अं.mp3"), ("अः", "13_ah_अः.mp3")):
        await edge_tts.Communicate(text, "ne-NP-HemkalaNeural", rate="-12%").save(str(ROOT / filename))
        print(filename)


if __name__ == "__main__":
    asyncio.run(main())
