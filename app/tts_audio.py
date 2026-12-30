"""Optional audio reader powered by edge-tts with SHA-256 disk caching."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Dict, List

import edge_tts

READER_VOICES: List[dict] = [
    {"id": "en-IN-NeerjaExpressiveNeural", "name": "Neerja Expressive", "gender": "Female", "locale": "en-IN"},
    {"id": "en-IN-PrabhatNeural", "name": "Prabhat", "gender": "Male", "locale": "en-IN"},
    {"id": "en-US-AriaNeural", "name": "Aria", "gender": "Female", "locale": "en-US"},
    {"id": "en-US-GuyNeural", "name": "Guy", "gender": "Male", "locale": "en-US"},
    {"id": "te-IN-ShrutiNeural", "name": "Shruti (Telugu)", "gender": "Female", "locale": "te-IN"},
    {"id": "te-IN-MohanNeural", "name": "Mohan (Telugu)", "gender": "Male", "locale": "te-IN"},
    {"id": "hi-IN-SwaraNeural", "name": "Swara (Hindi)", "gender": "Female", "locale": "hi-IN"},
    {"id": "hi-IN-MadhurNeural", "name": "Madhur (Hindi)", "gender": "Male", "locale": "hi-IN"},
]
VOICE_IDS = {v["id"] for v in READER_VOICES}


def _rate_str(val: int) -> str:
    return f"{max(-40, min(60, int(val))):+d}%"


def _pitch_str(val: int) -> str:
    return f"{max(-30, min(30, int(val))):+d}Hz"


class AudioReader:
    def __init__(self, cache_dir: Path) -> None:
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    async def synthesize(
        self,
        text: str,
        voice: str = "en-IN-NeerjaExpressiveNeural",
        *,
        rate_percent: int = -10,
        pitch_hz: int = -2,
    ) -> tuple[Path, bool]:
        vid = voice if voice in VOICE_IDS else READER_VOICES[0]["id"]
        clean = (text or "").strip()[:3500]
        if not clean:
            raise ValueError("Empty text for audio synthesis.")
        rate = _rate_str(rate_percent)
        pitch = _pitch_str(pitch_hz)
        key = hashlib.sha256(f"{vid}|{rate}|{pitch}|{clean}".encode("utf-8")).hexdigest()[:24]
        out_path = self.cache_dir / f"{key}.mp3"
        if out_path.exists() and out_path.stat().st_size > 256:
            return out_path, True

        tmp = out_path.with_suffix(".part")
        comm = edge_tts.Communicate(clean, voice=vid, rate=rate, pitch=pitch)
        await comm.save(str(tmp))
        os.replace(tmp, out_path)
        return out_path, False

    def cache_stats(self) -> Dict[str, float]:
        files = list(self.cache_dir.glob("*.mp3"))
        total_b = sum(f.stat().st_size for f in files if f.exists())
        return {"files": len(files), "size_mb": round(total_b / (1024 * 1024), 2)}
