"""Dedicated Bilingual Mix, Token & Pronunciation Verification Agent for ScholarStudio.

Ensures every Indian-language translation and audio read:
1. Uses a natural, audience-friendly mix of native language + English tech/research terms
   (NOT overly pure/bookish translations like 'అనుమితి' instead of 'inference').
2. Zero blank/extra/double spaces, zero ZWNJ glued to English, zero placeholder leaks.
3. Inspects and counts EVERY single token (native, English/tech, acronyms, numbers, subwords).
4. Verifies pronunciation readiness before sending text to edge-tts.
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Dict, List, Tuple

from .tts_audio import PRESERVE_TERMS, detect_locale, normalize_for_speech

# Extra everyday research & academic words kept in crisp English (natural Tenglish / Hinglish style)
NATURAL_ENGLISH_MIX_TERMS: List[str] = [
    "paper", "papers", "model", "models", "dataset", "datasets", "training",
    "inference", "latency", "throughput", "benchmark", "benchmarks", "baseline",
    "accuracy", "performance", "system", "systems", "server", "servers", "cloud",
    "software", "hardware", "kernel", "network", "security", "database", "data",
    "algorithm", "algorithms", "architecture", "framework", "parameter", "parameters",
    "token", "tokens", "tokenizer", "attention", "transformer", "transformers",
    "embedding", "embeddings", "quantization", "fine-tuning", "fine-tune",
    "ablation", "methodology", "experiment", "experiments", "evaluation",
    "results", "conclusion", "limitations", "research", "code", "script",
    "pipeline", "workflow", "deployment", "prompt", "agent", "agents",
    "operating system", "open-source", "open source", "zero-shot", "few-shot",
    "computer", "file", "files", "memory", "storage", "speed", "error rate",
]

ALL_ENGLISH_TERMS: List[str] = list(dict.fromkeys(PRESERVE_TERMS + NATURAL_ENGLISH_MIX_TERMS))

# Reverse-restore overly pure/bookish native words back to natural English tech terms
BOOKISH_TO_ENGLISH_TE: Dict[str, str] = {
    "ఆపరేటింగ్ సిస్టమ్": "operating system",
    "పారామితులతో": "parameters తో",
    "పారామితులు": "parameters",
    "పారామీటర్లు": "parameters",
    "అనుమితి": "inference",
    "జాప్యం": "latency",
    "నిర్గమాంశం": "throughput",
    "బెంచ్‌మార్క్": "benchmark",
    "ఖచ్చితత్వం": "accuracy",
    "పనితీరు": "performance",
    "అల్గోరిథం": "algorithm",
    "అల్గారిథమ్": "algorithm",
    "నిర్మాణం": "architecture",
    "ఫ్రేమ్‌వర్క్": "framework",
    "డేటాసెట్": "dataset",
    "డేటాబేస్": "database",
    "సర్వర్‌లలో": "servers లో",
    "సర్వర్లు": "servers",
    "సర్వర్‌లు": "servers",
    "సర్వర్": "server",
    "హార్డ్‌వేర్": "hardware",
    "సాఫ్ట్‌వేర్": "software",
    "సెక్యూరిటీ": "security",
    "నెట్‌వర్క్": "network",
    "సిస్టమ్‌": "system",
    "సిస్టమ్": "system",
    "కంప్యూటర్": "computer",
    "నమూనాలు": "models",
    "నమూనా": "model",
    "మోడల్స్": "models",
    "మోడల్": "model",
    "ప్రయోగం": "experiment",
    "ప్రయోగాలు": "experiments",
    "పేపర్": "paper",
    "మెమరీ": "memory",
    "స్టోరేజ్": "storage",
    "క్లౌడ్": "cloud",
    "పైప్‌లైన్": "pipeline",
    "వర్క్‌ఫ్లో": "workflow",
}

BOOKISH_TO_ENGLISH_HI: Dict[str, str] = {
    "ऑपरेटिंग सिस्टम": "operating system",
    "पैरामीटर": "parameters",
    "मापदंडों": "parameters",
    "अनुमान": "inference",
    "विलंबता": "latency",
    "सटीकता": "accuracy",
    "एल्गोरिदम": "algorithm",
    "प्रदर्शन": "performance",
    "डेटासेट": "dataset",
    "डेटाबेस": "database",
    "सर्वरों": "servers",
    "सर्वर": "server",
    "हार्डवेयर": "hardware",
    "सॉफ्टवेयर": "software",
    "नेटवर्क": "network",
    "सिस्टम": "system",
    "मॉडल": "model",
    "प्रयोग": "experiment",
    "पेपर": "paper",
}

_INDIC_RE = re.compile(r"[\u0600-\u06FF\u0900-\u0DFF]")
_TOKEN_RE = re.compile(
    r"(?:[A-Za-z]\.){2,6}|[A-Za-z][A-Za-z0-9&./\-+]*|\d+(?:[.,:]\d+)*%?|[ఀ-౿]+|[\u0600-\u06FF\u0900-\u0DFF]+|[^\s\w]"
)
_LEAK_RE = re.compile(r"(?:Z\s*X\s*Q\s*\d+\s*Q\s*X\s*Z|\[\[\[?\s*SWT_SEP\s*\]?\]\])", re.IGNORECASE)
_TECH_SET = {t.lower() for t in ALL_ENGLISH_TERMS}
_RAW_ACRO_RE = re.compile(
    r"^(?:AI|ML|AGI|LLM|LLMs|SLM|VLM|NLP|RAG|MCP|RLHF|GRPO|TTS|ASR|STT|SRT|WER|MOS|BLEU|SQL|NoSQL|API|APIs|GPU|GPUs|CPU|CPUs|NPU|TPU|VRAM|DOI|PDF|CLI|GUI|SDK|HTML|CSS|HTTP|HTTPS|SSH|JWT|URL|UI|UX|AWS|GCP|OS|DGX)$"
)


def _restore_natural_english_mix(text: str, locale: str) -> Tuple[str, int]:
    """Replace overly pure/bookish native words with natural English tech terms."""
    out = text
    hits = 0
    mapping = (
        BOOKISH_TO_ENGLISH_TE if locale == "te-IN"
        else BOOKISH_TO_ENGLISH_HI if locale == "hi-IN"
        else {}
    )
    for native_word in sorted(mapping.keys(), key=len, reverse=True):
        if native_word in out:
            out = out.replace(native_word, mapping[native_word])
            hits += 1
    return out, hits


def _estimate_subword_tokens(text: str) -> int:
    latin = len(re.findall(r"[A-Za-z0-9]", text))
    indic = len(_INDIC_RE.findall(text))
    other = len(re.findall(r"[^\sA-Za-z0-9\u0600-\u06FF\u0900-\u0DFF]", text))
    return max(1, int(round(latin / 3.8 + indic / 1.8 + other * 0.5))) if text else 0


def run_verification_agent(
    text: str,
    *,
    locale: str = "auto",
    pronunciation_fix: bool = True,
) -> dict:
    """Single Agent: enforces natural English+Native mix, cleans spaces/ZWNJ/leaks,
    normalizes pronunciation, and checks EVERY single token.
    """
    raw = text or ""
    eff_locale = detect_locale(raw) if locale in ("", "auto") else locale

    # 1. Strip leaks & control chars
    step = _LEAK_RE.sub("", raw)
    leaks_removed = 1 if step != raw else 0

    # 2. Restore overly pure bookish terms back to natural English tech words
    step, mix_fixes = _restore_natural_english_mix(step, eff_locale)

    # 3. Clean ZWNJ/ZWJ glued to English & normalize spacing
    step = re.sub(r"([A-Za-z0-9])[\u200c\u200d]+([\u0600-\u06FF\u0900-\u0DFF])", r"\1 \2", step)
    step = re.sub(r"([\u0600-\u06FF\u0900-\u0DFF])[\u200c\u200d]+([A-Za-z0-9])", r"\1 \2", step)
    step = re.sub(r"([A-Za-z0-9.])([\u0600-\u06FF\u0900-\u0DFF])", r"\1 \2", step)
    step = re.sub(r"([\u0600-\u06FF\u0900-\u0DFF])([A-Za-z])", r"\1 \2", step)
    step = re.sub(r"\s+([,.;:?!।॥،؟])", r"\1", step)
    display_text = re.sub(r"\s+", " ", step).strip()

    # 4. Generate speech-ready pronunciation text
    spoken_text = normalize_for_speech(display_text, add_pauses=True) if pronunciation_fix else display_text

    # 5. Token-by-token audit of the final spoken text
    counts = {
        "total_tokens": 0,
        "word_tokens": 0,
        "native_words": 0,
        "english_tech_words": 0,
        "english_other": 0,
        "acronyms": 0,
        "numbers": 0,
        "punctuation": 0,
        "passed_tokens": 0,
        "issue_tokens": 0,
        "est_subword_tokens": _estimate_subword_tokens(spoken_text),
        "chars": len(spoken_text),
    }
    tech_chips: Counter[str] = Counter()
    native_chips: Counter[str] = Counter()
    issues: List[dict] = []

    for tok in _TOKEN_RE.findall(spoken_text):
        counts["total_tokens"] += 1
        issue = None

        if re.fullmatch(r"[^\s\w]", tok):
            counts["punctuation"] += 1
        elif re.fullmatch(r"(?:[A-Za-z]\.){2,6}", tok):
            counts["word_tokens"] += 1
            counts["acronyms"] += 1
            counts["english_tech_words"] += 1
            tech_chips[tok] += 1
        elif re.fullmatch(r"\d+(?:[.,:]\d+)*%?", tok):
            counts["word_tokens"] += 1
            counts["numbers"] += 1
        elif _INDIC_RE.search(tok):
            counts["word_tokens"] += 1
            counts["native_words"] += 1
            native_chips[tok] += 1
            if re.search(r"[A-Za-z]", tok):
                issue = "glued_en_native"
            elif "\u200c" in tok or "\u200d" in tok:
                issue = "zwnj_present"
        else:
            counts["word_tokens"] += 1
            if _RAW_ACRO_RE.match(tok):
                counts["acronyms"] += 1
                counts["english_tech_words"] += 1
                tech_chips[tok] += 1
                if pronunciation_fix:
                    issue = "unspaced_acronym"
            elif tok.lower().strip(".,;:!?") in _TECH_SET or re.search(r"[a-z][A-Z]|[&/\-+]", tok):
                counts["english_tech_words"] += 1
                tech_chips[tok] += 1
            else:
                counts["english_other"] += 1

        if issue:
            counts["issue_tokens"] += 1
            issues.append({"token": tok, "issue": issue})
        else:
            counts["passed_tokens"] += 1

    has_double_space = "  " in display_text or "  " in spoken_text
    if has_double_space:
        issues.append({"token": "<space>", "issue": "double_space"})

    total = max(1, counts["total_tokens"])
    pass_rate = round((counts["passed_tokens"] / total) * 100.0, 2)
    is_bilingual = (eff_locale not in ("en-IN", "en-US", "en-GB")) and (counts["native_words"] > 0) and (
        counts["english_tech_words"] + counts["english_other"] > 0
    )
    qa_score = max(0, 100 - counts["issue_tokens"] * 10 - (15 if has_double_space else 0))

    return {
        "locale": eff_locale,
        "display_text": display_text,
        "spoken_text": spoken_text,
        "mix_restored_count": mix_fixes,
        "leaks_removed": leaks_removed,
        "is_bilingual_mix": is_bilingual,
        "has_double_space": has_double_space,
        "pass_rate": pass_rate,
        "qa_score": qa_score,
        "passed": (counts["issue_tokens"] == 0) and (not has_double_space) and (leaks_removed == 0),
        "counts": counts,
        "tech_terms": [{"term": k, "count": v} for k, v in tech_chips.most_common(24)],
        "native_words": [{"term": k, "count": v} for k, v in native_chips.most_common(20)],
        "issues": issues[:20],
    }
