"""All 10 Indian languages (21 free neural voices) + US/UK English (25 total) with accurate
pronunciation normalization, acronym spacing, ZWNJ repair & educator pacing.
"""

from __future__ import annotations

import asyncio
import hashlib
import os
import re
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import edge_tts
import imageio_ffmpeg

LANGUAGES: List[dict] = [
    {"locale": "en-IN", "name": "English (India)", "native": "Indian English", "code": "en"},
    {"locale": "te-IN", "name": "Telugu", "native": "తెలుగు", "code": "te"},
    {"locale": "hi-IN", "name": "Hindi", "native": "हिन्दी", "code": "hi"},
    {"locale": "ta-IN", "name": "Tamil", "native": "தமிழ்", "code": "ta"},
    {"locale": "kn-IN", "name": "Kannada", "native": "ಕನ್ನಡ", "code": "kn"},
    {"locale": "ml-IN", "name": "Malayalam", "native": "മലയാളം", "code": "ml"},
    {"locale": "bn-IN", "name": "Bengali", "native": "বাংলা", "code": "bn"},
    {"locale": "mr-IN", "name": "Marathi", "native": "मराठी", "code": "mr"},
    {"locale": "gu-IN", "name": "Gujarati", "native": "ગુજરાતી", "code": "gu"},
    {"locale": "ur-IN", "name": "Urdu", "native": "اردو", "code": "ur"},
    {"locale": "en-US", "name": "English (US)", "native": "US English", "code": "en"},
    {"locale": "en-GB", "name": "English (UK)", "native": "UK English", "code": "en"},
]

READER_VOICES: List[dict] = [
    # English (India)
    {"id": "en-IN-NeerjaExpressiveNeural", "name": "Neerja Expressive", "gender": "Female", "locale": "en-IN"},
    {"id": "en-IN-NeerjaNeural", "name": "Neerja", "gender": "Female", "locale": "en-IN"},
    {"id": "en-IN-PrabhatNeural", "name": "Prabhat", "gender": "Male", "locale": "en-IN"},
    # Telugu
    {"id": "te-IN-ShrutiNeural", "name": "Shruti", "gender": "Female", "locale": "te-IN"},
    {"id": "te-IN-MohanNeural", "name": "Mohan", "gender": "Male", "locale": "te-IN"},
    # Hindi
    {"id": "hi-IN-SwaraNeural", "name": "Swara", "gender": "Female", "locale": "hi-IN"},
    {"id": "hi-IN-MadhurNeural", "name": "Madhur", "gender": "Male", "locale": "hi-IN"},
    # Tamil
    {"id": "ta-IN-PallaviNeural", "name": "Pallavi", "gender": "Female", "locale": "ta-IN"},
    {"id": "ta-IN-ValluvarNeural", "name": "Valluvar", "gender": "Male", "locale": "ta-IN"},
    # Kannada
    {"id": "kn-IN-SapnaNeural", "name": "Sapna", "gender": "Female", "locale": "kn-IN"},
    {"id": "kn-IN-GaganNeural", "name": "Gagan", "gender": "Male", "locale": "kn-IN"},
    # Malayalam
    {"id": "ml-IN-SobhanaNeural", "name": "Sobhana", "gender": "Female", "locale": "ml-IN"},
    {"id": "ml-IN-MidhunNeural", "name": "Midhun", "gender": "Male", "locale": "ml-IN"},
    # Bengali
    {"id": "bn-IN-TanishaaNeural", "name": "Tanishaa", "gender": "Female", "locale": "bn-IN"},
    {"id": "bn-IN-BashkarNeural", "name": "Bashkar", "gender": "Male", "locale": "bn-IN"},
    # Marathi
    {"id": "mr-IN-AarohiNeural", "name": "Aarohi", "gender": "Female", "locale": "mr-IN"},
    {"id": "mr-IN-ManoharNeural", "name": "Manohar", "gender": "Male", "locale": "mr-IN"},
    # Gujarati
    {"id": "gu-IN-DhwaniNeural", "name": "Dhwani", "gender": "Female", "locale": "gu-IN"},
    {"id": "gu-IN-NiranjanNeural", "name": "Niranjan", "gender": "Male", "locale": "gu-IN"},
    # Urdu (India)
    {"id": "ur-IN-GulNeural", "name": "Gul", "gender": "Female", "locale": "ur-IN"},
    {"id": "ur-IN-SalmanNeural", "name": "Salman", "gender": "Male", "locale": "ur-IN"},
    # English US / UK
    {"id": "en-US-AriaNeural", "name": "Aria", "gender": "Female", "locale": "en-US"},
    {"id": "en-US-GuyNeural", "name": "Guy", "gender": "Male", "locale": "en-US"},
    {"id": "en-GB-SoniaNeural", "name": "Sonia", "gender": "Female", "locale": "en-GB"},
    {"id": "en-GB-RyanNeural", "name": "Ryan", "gender": "Male", "locale": "en-GB"},
]

VOICE_MAP: Dict[str, dict] = {v["id"]: v for v in READER_VOICES}
VOICE_IDS = set(VOICE_MAP.keys())

# Per-locale calibrated speaking rate offset so slow-native voices (e.g. Gujarati) match natural pacing
NATIVE_RATE_OFFSET: Dict[str, int] = {
    "gu-IN": 18,
}

# Protected AI / Research / Tech terms preserved in crisp English during free translation
PRESERVE_TERMS: List[str] = [
    "Artificial Intelligence", "Generative AI", "Agentic AI", "Machine Learning",
    "Deep Learning", "Prompt Engineering", "Vector Database", "Digital Twin",
    "Fine-Tuning", "Fine-Tune", "Open-Source", "Operating System",
    "AI", "GenAI", "AGI", "LLM", "LLMs", "SLM", "VLM", "ML", "NLP", "RAG",
    "MCP", "RLHF", "GRPO", "LoRA", "QLoRA", "TTS", "ASR", "STT", "SRT", "WER", "MOS", "BLEU",
    "Transformer", "Transformers", "Attention", "Diffusion", "Tokenizer", "Embeddings",
    "Embedding", "Inference", "Quantization", "NVIDIA", "DGX Spark", "DGX", "CUDA",
    "GPU", "GPUs", "CPU", "CPUs", "NPU", "TPU", "VRAM", "RAM", "H100", "B200",
    "Linux", "UNIX", "Ubuntu", "Docker", "Kubernetes", "DevOps", "MLOps", "CI/CD",
    "GitHub", "Python", "PyTorch", "TensorFlow", "FastAPI", "SQL", "NoSQL", "API",
    "REST", "JSON", "YAML", "HTML", "CSS", "HTTP", "HTTPS", "SDK", "UI", "UX", "URL",
    "Cloud", "AWS", "Azure", "GCP", "IoT", "arXiv", "OpenAlex", "DOI", "PDF",
]

# Acronym & CamelCase pronunciation normalizer for crystal-clear human speech
_ACRONYM_MAP: Dict[str, str] = {
    "CI/CD": "C.I. and C.D.",
    "AT&T": "A.T. and T.",
    "DGX": "D.G.X.",
    "IoT": "I.o.T.",
    "LLM": "L.L.M.",
    "LLMs": "L.L.M.s",
    "SLM": "S.L.M.",
    "VLM": "V.L.M.",
    "NLP": "N.L.P.",
    "RAG": "R.A.G.",
    "RLHF": "R.L.H.F.",
    "GRPO": "G.R.P.O.",
    "TTS": "T.T.S.",
    "ASR": "A.S.R.",
    "STT": "S.T.T.",
    "SRT": "S.R.T.",
    "WER": "W.E.R.",
    "MOS": "M.O.S.",
    "SQL": "S.Q.L.",
    "NoSQL": "No S.Q.L.",
    "API": "A.P.I.",
    "APIs": "A.P.I.s",
    "GPU": "G.P.U.",
    "GPUs": "G.P.U.s",
    "CPU": "C.P.U.",
    "CPUs": "C.P.U.s",
    "NPU": "N.P.U.",
    "TPU": "T.P.U.",
    "VRAM": "V-RAM",
    "MCP": "M.C.P.",
    "DOI": "D.O.I.",
    "PDF": "P.D.F.",
    "CLI": "C.L.I.",
    "GUI": "G.U.I.",
    "SDK": "S.D.K.",
    "HTML": "H.T.M.L.",
    "CSS": "C.S.S.",
    "HTTP": "H.T.T.P.",
    "HTTPS": "H.T.T.P.S.",
    "SSH": "S.S.H.",
    "JWT": "J.W.T.",
    "URL": "U.R.L.",
    "UI": "U.I.",
    "UX": "U.X.",
    "AI": "A.I.",
    "ML": "M.L.",
    "AGI": "A.G.I.",
    "AWS": "A.W.S.",
    "GCP": "G.C.P.",
    "OS": "O.S.",
    "PyTorch": "Py Torch",
    "FastAPI": "Fast A.P.I.",
    "TensorFlow": "Tensor Flow",
    "JavaScript": "Java Script",
    "TypeScript": "Type Script",
    "GitHub": "Git Hub",
    "DevOps": "Dev Ops",
    "MLOps": "M.L. Ops",
    "OpenAlex": "Open Alex",
    "arXiv": "archive",
    "INT4": "int 4",
    "FP16": "F.P. 16",
    "BF16": "B.F. 16",
}

_UNIT_MAP = {
    "B": " billion", "M": " million", "K": " thousand",
    "GB": " G.B.", "MB": " M.B.", "TB": " T.B.", "KB": " K.B.",
    "ms": " milliseconds", "Hz": " Hertz", "fps": " F.P.S.",
}

_SORTED_ACRO_KEYS = sorted(_ACRONYM_MAP.keys(), key=len, reverse=True)
_VERSION_RE = re.compile(r"\bv(\d+(?:\.\d+)+)\b", re.IGNORECASE)
_NUM_UNIT_RE = re.compile(r"\b(\d+(?:\.\d+)?)\s*(GB|MB|TB|KB|ms|Hz|fps|B|M|K)\b")
_SENT_END_RE = re.compile(r"(?<!\d)([.?!।])\s+(?=\S)")
_ACRONYM_DOT_END_RE = re.compile(r"(?<![A-Za-z])(?:[A-Za-z]\.){1,6}$")


def detect_locale(text: str) -> str:
    """Detect script locale (all 10 Indian languages + English)."""
    counts = {
        "te-IN": 0, "gu-IN": 0, "kn-IN": 0, "ta-IN": 0,
        "ml-IN": 0, "bn-IN": 0, "ur-IN": 0,
    }
    dev = 0
    latin = 0
    for ch in (text or "")[:3000]:
        cp = ord(ch)
        if 0x0C00 <= cp <= 0x0C7F: counts["te-IN"] += 1
        elif 0x0A80 <= cp <= 0x0AFF: counts["gu-IN"] += 1
        elif 0x0C80 <= cp <= 0x0CFF: counts["kn-IN"] += 1
        elif 0x0B80 <= cp <= 0x0BFF: counts["ta-IN"] += 1
        elif 0x0D00 <= cp <= 0x0D7F: counts["ml-IN"] += 1
        elif 0x0980 <= cp <= 0x09FF: counts["bn-IN"] += 1
        elif 0x0600 <= cp <= 0x06FF: counts["ur-IN"] += 1
        elif 0x0900 <= cp <= 0x097F: dev += 1
        elif (65 <= cp <= 90) or (97 <= cp <= 122): latin += 1
    best_loc, best_n = max(counts.items(), key=lambda kv: kv[1])
    if best_n >= dev and best_n >= 4:
        return best_loc
    if dev >= 4:
        mr = re.search(r"(आहे|आहेत|नाही|तुम्ही|आम्ही|आणि|किंवा|मध्ये)", text or "")
        return "mr-IN" if mr else "hi-IN"
    return "en-IN"


def normalize_for_speech(text: str, *, add_pauses: bool = True) -> str:
    """Clean ZWNJ joins, space acronyms & CamelCase, expand units, and add gentle educator pauses."""
    s = (text or "").replace("\ufeff", "").replace("\r\n", " ").replace("\n", " ")
    # Fix ZWNJ/ZWJ glued between Latin/digits and Indic scripts
    s = re.sub(r"([A-Za-z0-9])\s*[\u200c\u200d]+\s*([\u0600-\u06FF\u0900-\u0DFF])", r"\1 \2", s)
    s = re.sub(r"([\u0600-\u06FF\u0900-\u0DFF])\s*[\u200c\u200d]+\s*([A-Za-z0-9])", r"\1 \2", s)
    # Clean glued English <-> Indic boundaries
    s = re.sub(r"([A-Za-z0-9.])([\u0600-\u06FF\u0900-\u0DFF])", r"\1 \2", s)
    s = re.sub(r"([\u0600-\u06FF\u0900-\u0DFF])([A-Za-z])", r"\1 \2", s)
    # Version tags & acronyms
    s = _VERSION_RE.sub(r"version \1", s)
    for k in _SORTED_ACRO_KEYS:
        pat = re.compile(rf"(?<![A-Za-z0-9]){re.escape(k)}(?![A-Za-z0-9])")
        s = pat.sub(_ACRONYM_MAP[k], s)
    # Units (e.g. 3.3B -> 3.3 billion, 128GB -> 128 G.B.)
    s = _NUM_UNIT_RE.sub(lambda m: f"{m.group(1)}{_UNIT_MAP.get(m.group(2), m.group(2))}", s)
    s = re.sub(r"\s+([,.;:?!।॥،؟])", r"\1", s)
    s = re.sub(r"\s+", " ", s).strip()

    if add_pauses:
        s = re.sub(r"(?<!\d):\s+(?=\S)", "... ", s)
        def _repl(m: re.Match[str]) -> str:
            p = m.group(1)
            if p == ".":
                prefix = s[max(0, m.start() - 12) : m.end()].rstrip()
                if _ACRONYM_DOT_END_RE.search(prefix):
                    return m.group(0)
            return f"{p}... "
        s = _SENT_END_RE.sub(_repl, s)
        s = re.sub(r"\.{4,}", "...", s)
        s = re.sub(r"\s+", " ", s).strip()
    return s


def _rate_str(val: int) -> str:
    return f"{max(-40, min(60, int(val))):+d}%"


def _pitch_str(val: int) -> str:
    return f"{max(-30, min(30, int(val))):+d}Hz"


def default_voice_for_locale(locale: str) -> str:
    for v in READER_VOICES:
        if v["locale"] == locale:
            return v["id"]
    return READER_VOICES[0]["id"]


def _volume_str(val: int) -> str:
    return f"{max(-30, min(30, int(val))):+d}%"


def _split_sentences_safe(text: str) -> List[str]:
    """Split text into sentences without breaking decimals (3.3) or dotted acronyms (L.L.M.)."""
    s = (text or "").strip()
    if not s:
        return []
    # Split on . ? ! । followed by whitespace, skipping single-letter dotted acronyms
    out: List[str] = []
    start = 0
    for m in re.finditer(r"([.?!।])\s+", s):
        punct = m.group(1)
        if punct == ".":
            prefix = s[max(0, m.start() - 12) : m.end()].rstrip()
            # Skip decimals (3.3) or dotted acronyms (L.L.M., D.G.X., A.P.I.)
            if re.search(r"\d\.$", prefix) or _ACRONYM_DOT_END_RE.search(prefix):
                continue
        piece = s[start : m.start() + 1].strip()
        if piece:
            out.append(piece)
        start = m.end()
    tail = s[start:].strip()
    if tail:
        out.append(tail)
    # Merge ultra-short fragments (<18 chars) with neighbor so rhythm stays smooth
    merged: List[str] = []
    for seg in out:
        if merged and len(seg) < 18:
            merged[-1] = f"{merged[-1]} {seg}"
        else:
            merged.append(seg)
    return merged or [s]


def _dynamic_sentence_prosody(
    sent: str, idx: int, total: int, base_rate: int, base_pitch: int
) -> Tuple[int, int, int, int]:
    """Compute natural human (rate%, pitchHz, volume%, pause_after_ms) for each sentence."""
    r_off, p_off, v_off, pause_ms = 0, 0, 0, 260
    if sent.endswith("?"):
        r_off, p_off, v_off, pause_ms = -2, 6, 3, 360
    elif sent.endswith("!"):
        r_off, p_off, v_off, pause_ms = 2, 5, 6, 340
    elif idx == 0 and total > 1:
        r_off, p_off, v_off, pause_ms = -3, 2, 4, 300
    elif idx == total - 1 and total > 1:
        r_off, p_off, v_off, pause_ms = -5, -4, 0, 120
    elif re.search(r"\d|%|\bbillion\b|\bmillion\b|\baccuracy\b|\blatency\b", sent, re.IGNORECASE):
        # Deliberate clarity on metrics & key findings
        r_off, p_off, v_off, pause_ms = -5, -1, 4, 320
    else:
        # Gentle organic wave so consecutive sentences never sound identically flat
        wave = [(-2, -1, 0), (3, 2, 2), (0, -2, 1), (-3, 1, 0)]
        r_off, p_off, v_off = wave[idx % len(wave)]
        pause_ms = 250
    return (
        max(-35, min(45, base_rate + r_off)),
        max(-20, min(20, base_pitch + p_off)),
        max(-15, min(15, v_off)),
        pause_ms,
    )


_STUDIO_MASTER_CHAIN = (
    "highpass=f=80,"
    "lowpass=f=11000,"
    "equalizer=f=3200:t=q:w=1.2:g=2.5,"
    "acompressor=threshold=-20dB:ratio=2.5:attack=10:release=120,"
    "loudnorm=I=-16:TP=-1.5:LRA=9"
)


def _concat_mp3_with_pauses(segments: List[Tuple[Path, int]], out_path: Path) -> None:
    """Merge sentence MP3s with real silence pauses + studio mastering chain via ffmpeg."""
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error"]
    if len(segments) == 1:
        cmd.extend([
            "-i", str(segments[0][0]),
            "-af", f"aformat=sample_rates=24000:channel_layouts=mono,{_STUDIO_MASTER_CHAIN}",
            "-c:a", "libmp3lame", "-b:a", "96k",
            str(out_path),
        ])
    else:
        filter_parts: List[str] = []
        stream_refs: List[str] = []
        for i, (mp3_p, pause_ms) in enumerate(segments):
            cmd.extend(["-i", str(mp3_p)])
            pad_s = max(0.05, pause_ms / 1000.0)
            filter_parts.append(
                f"[{i}:a]aformat=sample_rates=24000:channel_layouts=mono,apad=pad_dur={pad_s:.3f}[a{i}]"
            )
            stream_refs.append(f"[a{i}]")
        filter_complex = (
            ";".join(filter_parts) + ";"
            + "".join(stream_refs) + f"concat=n={len(segments)}:v=0:a=1[cat];"
            + f"[cat]{_STUDIO_MASTER_CHAIN}[out]"
        )
        cmd.extend([
            "-filter_complex", filter_complex,
            "-map", "[out]",
            "-c:a", "libmp3lame",
            "-b:a", "96k",
            str(out_path),
        ])
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        # Safe fallback without mastering if ffmpeg filter errors
        out_path.write_bytes(b"".join(p.read_bytes() for p, _ in segments))


class AudioReader:
    def __init__(self, cache_dir: Path) -> None:
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    async def _synth_segment(
        self, text: str, vid: str, rate: str, pitch: str, volume: str
    ) -> Tuple[Path, bool]:
        key = hashlib.sha256(f"v3|{vid}|{rate}|{pitch}|{volume}|{text}".encode("utf-8")).hexdigest()[:24]
        out_path = self.cache_dir / f"{key}.mp3"
        if out_path.exists() and out_path.stat().st_size > 200:
            return out_path, True
        tmp = out_path.with_suffix(".part")
        comm = edge_tts.Communicate(text, voice=vid, rate=rate, pitch=pitch, volume=volume)
        await comm.save(str(tmp))
        os.replace(tmp, out_path)
        return out_path, False

    async def synthesize(
        self,
        text: str,
        voice: str = "en-IN-NeerjaExpressiveNeural",
        *,
        rate_percent: int = -10,
        pitch_hz: int = -2,
        pronunciation_fix: bool = True,
        auto_match_language: bool = True,
        dynamic_prosody: bool = True,
    ) -> Tuple[Path, bool, str, str, int]:
        clean = (text or "").strip()[:3500]
        if not clean:
            raise ValueError("Empty text for audio synthesis.")

        vid = voice if voice in VOICE_IDS else READER_VOICES[0]["id"]
        if auto_match_language:
            detected = detect_locale(clean)
            if detected != "en-IN" and VOICE_MAP[vid]["locale"] != detected:
                vid = default_voice_for_locale(detected)

        spoken = normalize_for_speech(clean, add_pauses=True) if pronunciation_fix else clean
        v_locale = VOICE_MAP[vid]["locale"]
        eff_base_rate = rate_percent + NATIVE_RATE_OFFSET.get(v_locale, 0)

        # Single-sentence fast path with studio mastering (highpass + EQ + compressor + -16 LUFS loudnorm)
        sentences = _split_sentences_safe(spoken) if dynamic_prosody else [spoken]
        if len(sentences) <= 1:
            rate = _rate_str(eff_base_rate)
            pitch = _pitch_str(pitch_hz)
            seg_path, hit = await self._synth_segment(spoken, vid, rate, pitch, "+0%")
            master_path = self.cache_dir / f"m_{seg_path.name}"
            if not master_path.exists():
                await asyncio.to_thread(_concat_mp3_with_pauses, [(seg_path, 0)], master_path)
            return master_path, hit, vid, spoken, 1

        # Multi-sentence DYNAMIC prosody synthesis (parallel + real silence pauses + studio mastering!)
        merged_key = hashlib.sha256(
            f"dyn4_m|{vid}|{eff_base_rate}|{pitch_hz}|{spoken}".encode("utf-8")
        ).hexdigest()[:24]
        merged_path = self.cache_dir / f"dyn_{merged_key}.mp3"
        if merged_path.exists() and merged_path.stat().st_size > 256:
            return merged_path, True, vid, spoken, len(sentences)

        sem = asyncio.Semaphore(4)
        total_n = len(sentences)

        async def _worker(idx: int, sent: str) -> Tuple[int, Path, bool, int]:
            async with sem:
                r_val, p_val, v_val, pause_ms = _dynamic_sentence_prosody(
                    sent, idx, total_n, eff_base_rate, pitch_hz
                )
                p, hit = await self._synth_segment(
                    sent, vid, _rate_str(r_val), _pitch_str(p_val), _volume_str(v_val)
                )
                return idx, p, hit, pause_ms

        results = await asyncio.gather(*(_worker(i, s) for i, s in enumerate(sentences)))
        results.sort(key=lambda x: x[0])
        all_hits = all(x[2] for x in results)
        seg_list = [(x[1], x[3]) for x in results]
        await asyncio.to_thread(_concat_mp3_with_pauses, seg_list, merged_path)
        return merged_path, all_hits, vid, spoken, len(sentences)

    def cache_stats(self) -> Dict[str, float]:
        files = list(self.cache_dir.glob("*.mp3"))
        total_b = sum(f.stat().st_size for f in files if f.exists())
        return {"files": len(files), "size_mb": round(total_b / (1024 * 1024), 2)}
