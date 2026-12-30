"""Free multilingual translator for ScholarStudio (Google GTX + MyMemory fallback)
with SHA-256 disk caching and AI/Research term protection.
"""

from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path
from typing import Dict, List, Tuple

import httpx

from .agent_verifier import ALL_ENGLISH_TERMS

GTX_URL = "https://translate.googleapis.com/translate_a/single"
MYMEMORY_URL = "https://api.mymemory.translated.net/get"

LOCALE_TO_CODE: Dict[str, str] = {
    "auto": "auto",
    "en-IN": "en",
    "en-US": "en",
    "en-GB": "en",
    "te-IN": "te",
    "hi-IN": "hi",
    "ta-IN": "ta",
    "kn-IN": "kn",
    "ml-IN": "ml",
    "bn-IN": "bn",
    "mr-IN": "mr",
    "gu-IN": "gu",
    "ur-IN": "ur",
}


def _protect(text: str, terms: List[str]) -> Tuple[str, List[Tuple[str, str]]]:
    protected = text
    mapping: List[Tuple[str, str]] = []
    for term in sorted({t.strip() for t in terms if t.strip()}, key=len, reverse=True):
        rx = re.compile(rf"(?<![A-Za-z0-9]){re.escape(term)}(?![A-Za-z0-9])")
        if rx.search(protected):
            tok = f"ZXQ{len(mapping)}QXZ"
            protected = rx.sub(tok, protected)
            mapping.append((tok, term))
    return protected, mapping


def _restore(text: str, mapping: List[Tuple[str, str]]) -> str:
    out = text
    for tok, term in mapping:
        m = re.search(r"\d+", tok)
        if m:
            out = re.sub(rf"Z\s*X\s*Q\s*{m.group(0)}\s*Q\s*X\s*Z", term, out, flags=re.IGNORECASE)
        else:
            out = out.replace(tok, term)
    # Clean ZWNJ glued to Latin words
    out = re.sub(r"([A-Za-z0-9])[\u200c\u200d]+([\u0600-\u06FF\u0900-\u0DFF])", r"\1 \2", out)
    out = re.sub(r"([A-Za-z0-9.])([\u0600-\u06FF\u0900-\u0DFF])", r"\1 \2", out)
    out = re.sub(r"\s+([,.;:?!।॥،؟])", r"\1", out)
    return re.sub(r"\s+", " ", out).strip()


class FreeTranslator:
    def __init__(self, cache_dir: Path) -> None:
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _cache_path(self, text: str, src: str, tgt: str) -> Path:
        k = hashlib.sha256(f"sch_tr1|{src}|{tgt}|{text.strip()}".encode("utf-8")).hexdigest()[:24]
        return self.cache_dir / f"{k}.txt"

    async def translate(self, text: str, target_locale: str, source_locale: str = "auto") -> Tuple[str, bool]:
        clean = (text or "").strip()[:3000]
        tgt = LOCALE_TO_CODE.get(target_locale, "en")
        src = LOCALE_TO_CODE.get(source_locale, "auto")
        if not clean or (tgt == "en" and src == "en"):
            return clean, True

        cp = self._cache_path(clean, src, tgt)
        if cp.exists():
            return cp.read_text(encoding="utf-8"), True

        prot, mp = _protect(clean, ALL_ENGLISH_TERMS)
        raw_tr = ""
        async with httpx.AsyncClient(timeout=18.0) as client:
            try:
                r = await client.get(
                    GTX_URL,
                    params={"client": "gtx", "sl": src, "tl": tgt, "dt": "t", "q": prot},
                    headers={"User-Agent": "ScholarStudio/1.0"},
                )
                if r.status_code == 200:
                    data = r.json()
                    raw_tr = "".join(seg[0] for seg in (data[0] or []) if seg and seg[0])
            except Exception:
                pass

            if not raw_tr:
                try:
                    mm_src = "en" if src == "auto" else src
                    r2 = await client.get(MYMEMORY_URL, params={"q": prot[:480], "langpair": f"{mm_src}|{tgt}"})
                    if r2.status_code == 200:
                        raw_tr = (r2.json().get("responseData") or {}).get("translatedText") or ""
                except Exception:
                    pass

        if not raw_tr:
            return clean, False

        final = _restore(raw_tr, mp)
        tmp = cp.with_suffix(".part")
        tmp.write_text(final, encoding="utf-8")
        os.replace(tmp, cp)
        return final, False
