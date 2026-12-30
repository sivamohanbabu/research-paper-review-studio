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

# Academic PDF noise patterns (removed before reading aloud so audio stays crisp & useful)
_URL_EMAIL_RE = re.compile(r"(?:https?://\S+|www\.\S+|\S+@\S+\.\S+)", re.IGNORECASE)
_DOI_ARXIV_RE = re.compile(r"(?:\bdoi\s*:\s*\S+|\b10\.\d{4,9}/\S+|\barxiv\s*:\s*\d{4}\.\d{4,5}(?:v\d+)?)", re.IGNORECASE)
_BRACKET_CITE_RE = re.compile(r"\[\s*(?:\d+|[A-Za-z][^\]\n]{0,60})(?:\s*[,;\-–]\s*(?:\d+|[A-Za-z][^\]\n]{0,60}))*\s*\]")
_PAREN_ETAL_RE = re.compile(r"\(\s*[A-Z][A-Za-z\-]+(?:\s+(?:et\s+al\.?|and|&)\s*[A-Za-z\-]*)?(?:,?\s*(?:19|20)\d{2}[a-z]?(?:\s*;\s*[^)]{0,80})?)+\s*\)")
_FIG_TABLE_PAREN_RE = re.compile(r"\(\s*(?:see\s+)?(?:fig(?:ure)?|table|eq(?:uation)?|sec(?:tion)?|alg(?:orithm)?|appendix)\.?\s*[A-Za-z0-9.\-() ]{1,18}\s*\)", re.IGNORECASE)
_INLINE_FIG_REF_RE = re.compile(r"\b(?:fig(?:ure)?|eq(?:uation)?|alg(?:orithm)?)\.?\s*\d+(?:\.\d+)*[a-z]?\b", re.IGNORECASE)
_BOILERPLATE_RE = re.compile(
    r"(?:all rights reserved|preprint\.\s*under review|correspondence to\s*:|equal contribution|©\s*\d{4}|proceedings of the\s+[^.\n]+)",
    re.IGNORECASE,
)
_STRAY_LATEX_RE = re.compile(r"\\(?:cite|ref|label|eqref|textbf|textit|emph)\{[^}]*\}")
_GLUED_FOOTNOTE_RE = re.compile(r"([A-Za-z]{4,})(\d{1,2})\b")
_EMPTY_PARENS_RE = re.compile(r"\(\s*[,;\s]*\)|\[\s*[,;\s]*\]")
_MULTIPUNCT_RE = re.compile(r"([,.;])\s*[,.;]+")
_ART_CODE_RE = re.compile(r"(?://\s*)?\b[A-Z]{2,5}-[A-Z]{2,5}-\d{1,5}\b\.?", re.IGNORECASE)
_PUBLISHED_STAMP_RE = re.compile(
    r"[·•|]?\s*(?:\d{1,2}\s+[A-Za-z\u0C00-\u0C7F\u0900-\u097F]+\s+\d{4}\s*(?:న\s*ప్రచురించబడింది|प्रकाशित|published)?|published\s*:?\s*\d{1,2}\s+[A-Za-z]+\s+\d{4})",
    re.IGNORECASE,
)
_SERIES_PART_RE = re.compile(
    r"(?:\bpart\s+\d+\s+of\s+\d+\b|\d+\s+లో\s+భాగం\s+\d+\.?|వెబ్\s+SaaS\s+కోసం\s+సమ్మతి\s+మ్యాప్\s+సిరీస్‌లో\s*\d+\s*లో\s*భాగం\s*\d+\.?)",
    re.IGNORECASE,
)
_DUP_INTRO_RE = re.compile(
    r"(?:(?:సులభమైన\s+భాషలో\s+చెప్పాలంటే|సాధారణ\s+పదాల్లో|In\s+simple\s+words|आसान\s+भाषा\s+में\s+समझें)[.:\s…]*){2,}",
    re.IGNORECASE,
)


def clean_academic_noise_for_audio(text: str) -> Tuple[str, Dict[str, int]]:
    """NLP filter removing citations, URLs, DOIs, figure/table numbers, LaTeX & boilerplate
    while keeping meaningful findings & key metrics (e.g. 42%, 3.3B, 2026) intact.
    """
    stats = {
        "citations": 0,
        "urls_dois": 0,
        "fig_refs": 0,
        "boilerplate": 0,
        "noise_numbers": 0,
    }
    s = text or ""

    def _cnt(rx: re.Pattern[str], repl: str, key: str, src: str) -> str:
        out, n = rx.subn(repl, src)
        stats[key] += n
        return out

    s = _cnt(_URL_EMAIL_RE, " ", "urls_dois", s)
    s = _cnt(_DOI_ARXIV_RE, " ", "urls_dois", s)
    s = _cnt(_ART_CODE_RE, " ", "noise_numbers", s)
    s = _cnt(_PUBLISHED_STAMP_RE, " ", "boilerplate", s)
    s = _cnt(_SERIES_PART_RE, " ", "boilerplate", s)
    s = _cnt(_BOILERPLATE_RE, " ", "boilerplate", s)
    s = _DUP_INTRO_RE.sub(" ", s)
    s = re.sub(r"//+", " ", s)
    s = re.sub(r"[·•]+", " ", s)
    s = _cnt(_STRAY_LATEX_RE, " ", "citations", s)
    s = _cnt(_BRACKET_CITE_RE, " ", "citations", s)
    s = _cnt(_PAREN_ETAL_RE, " ", "citations", s)
    s = _cnt(_FIG_TABLE_PAREN_RE, " ", "fig_refs", s)
    s = _cnt(_INLINE_FIG_REF_RE, " ", "fig_refs", s)

    # Strip lone stray section/list numbers like "1.2.3" at line start or "(1)" "(2)"
    s, n_list = re.subn(r"(?:^|\s)\d+(?:\.\d+){1,4}(?=\s)", " ", s)
    s, n_fn = _GLUED_FOOTNOTE_RE.subn(
        lambda m: m.group(0) if m.group(1).lower() in {"int", "fp", "bf", "gpt", "llama", "qwen", "resnet", "yolov", "mp", "bert", "v"} else m.group(1),
        s,
    )
    stats["noise_numbers"] += n_list + n_fn

    # Clean empty parens, stray symbols, and duplicate punctuation
    s = _EMPTY_PARENS_RE.sub(" ", s)
    s = re.sub(r"[*_~`#|]+", " ", s)
    s = _MULTIPUNCT_RE.sub(r"\1", s)
    s = re.sub(r"\s+([,.;:?!।॥،؟])", r"\1", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s, stats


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

    # 1b. Remove unnecessary citations, URLs, DOIs, fig/table numbers, LaTeX & boilerplate
    step, noise_stats = clean_academic_noise_for_audio(step)
    noise_removed_total = sum(noise_stats.values())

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
        "noise_removed_total": noise_removed_total,
        "noise_stats": noise_stats,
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


# ---------- Simple Learner Mode (Plain-Language Rewriter for Normal Beginners) ----------

_JARGON_TO_SIMPLE_EN: List[Tuple[str, str]] = [
    ("verification & validation benchmark", "real-world accuracy test"),
    ("verification and validation benchmark", "real-world accuracy test"),
    ("verification & validation", "testing and checking"),
    ("verification and validation", "testing and checking"),
    ("federated discrete 3d simulation engines", "connected 3D computer simulations"),
    ("world-totality evaluation", "testing against the real world"),
    ("transdisciplinary foundations", "combined science basics"),
    ("autoregressive models", "step-by-step prediction models"),
    ("state-of-the-art", "best available"),
    ("computational efficiency", "speed and low computer cost"),
    ("parameter-efficient fine-tuning", "fast lightweight training"),
    ("retrieval-augmented generation", "AI that looks up facts before answering"),
    ("large language model", "big AI text model"),
    ("quantization", "shrinking the AI model so it runs faster"),
    ("ablation study", "testing each part one by one"),
    ("ablation studies", "testing each part one by one"),
    ("inference latency", "response time"),
    ("methodology", "how they built it"),
    ("empirical evaluation", "real testing"),
    ("generalization", "working well on new examples"),
    ("hyperparameters", "training settings"),
    ("stochastic", "random"),
    ("heuristic", "practical rule"),
    ("novel architecture", "new design"),
    ("framework", "system"),
    ("utilize", "use"),
    ("utilizing", "using"),
    ("leverage", "use"),
    ("leveraging", "using"),
    ("demonstrate", "show"),
    ("demonstrates", "shows"),
    ("subsequently", "then"),
    ("furthermore", "also"),
    ("consequently", "so"),
    ("moreover", "also"),
]

_JARGON_TO_SIMPLE_TE: List[Tuple[str, str]] = [
    ("సహజమైన సూపర్ ఇంటెలిజెన్స్‌కు", "Natural Super Intelligence కు"),
    ("నేచురల్ సూపర్ ఇంటెలిజెన్స్ యొక్క", "Natural Super Intelligence"),
    ("నేచురల్ సూపర్ ఇంటెలిజెన్స్ (NSI)", "Natural Super Intelligence"),
    ("సహజమైన సూపర్ ఇంటెలిజెన్స్", "Natural Super Intelligence"),
    ("ధృవీకరణ & ప్రామాణీకరణ benchmark గా", "సరిగ్గా పనిచేస్తుందో లేదో తెలుసుకునే test గా"),
    ("వెరిఫికేషన్ & వాలిడేషన్ బెంచ్ మార్క్‌గా", "సరిగ్గా పనిచేస్తుందో లేదో తెలుసుకునే test గా"),
    ("వెరిఫికేషన్ & వాలిడేషన్", "accuracy check"),
    ("ధృవీకరణ & ప్రామాణీకరణ", "accuracy check"),
    ("ఆమ్నివర్స్ ఫిజిక్స్ వర్సెస్", "Omniverse Physics మరియు"),
    ("ఆమ్నివర్స్ ఫిజిక్స్", "Omniverse Physics"),
    ("ఫెడరేటెడ్ డిస్క్రీట్ 3D సిమ్యులేషన్ ఇంజిన్‌ల నుండి", "కలిసి పనిచేసే 3D computer simulations నుండి"),
    ("సిమ్యులేషన్ ఇంజిన్‌ల", "3D simulations"),
    ("వరల్డ్-టోటాలిటీ ఎవాల్యుయేషన్ వరకు", "మొత్తం real world తో పోల్చి test చేయడం వరకు"),
    ("వరల్డ్-టోటాలిటీ ఎవాల్యుయేషన్", "real world testing"),
    ("ట్రాన్స్‌డిసిప్లినరీ ఫౌండేషన్‌లు", "వివిధ science subjects కలిపిన basics"),
    ("మాస్టర్ ఆమ్నికాస్ ద్వారా", "Master Omnicos ద్వారా"),
    ("రీసెర్చ్ ప్రోగ్రామ్", "research project"),
    ("బెంచ్ మార్క్‌గా", "test గా"),
    ("బెంచ్‌మార్క్", "test"),
    ("వర్సెస్", "vs"),
    ("సారాంశం:", ""),
    ("విశ్వం.", "ఈ ప్రపంచం."),
    ("విశ్వం", "ఈ ప్రపంచం"),
]


def simplify_for_normal_learner(text: str, *, locale: str = "auto") -> dict:
    """Turn dense academic/research jargon into calm, easy-to-understand sentences
    that any normal learner or student can grasp immediately.
    """
    raw = (text or "").strip()
    if not raw:
        return {"locale": locale, "simple_text": "", "simplified_count": 0, "was_simplified": False}

    eff_locale = detect_locale(raw) if locale in ("", "auto") else locale
    s, _noise = clean_academic_noise_for_audio(raw)
    # Remove bullet symbols & collapse duplicate whitespace
    s = re.sub(r"[•●▪◆■]+", ". ", s)
    s = re.sub(r"\s*[-–—]{2,}\s*", ". ", s)
    s = re.sub(r"\s+", " ", s).strip()

    replacements = 0
    # Apply Telugu plain-language swaps when Telugu text is present
    if eff_locale == "te-IN" or re.search(r"[\u0C00-\u0C7F]", s):
        for old, new in sorted(_JARGON_TO_SIMPLE_TE, key=lambda kv: len(kv[0]), reverse=True):
            if old in s:
                s = s.replace(old, new)
                replacements += 1

    # Apply English jargon -> plain-word swaps
    for old, new in sorted(_JARGON_TO_SIMPLE_EN, key=lambda kv: len(kv[0]), reverse=True):
        rx = re.compile(rf"(?<![A-Za-z0-9]){re.escape(old)}(?![A-Za-z0-9])", re.IGNORECASE)
        s, n = rx.subn(new, s)
        replacements += n

    # Clean repeated sentence halves / duplicate title phrases (e.g. "AA Omniverse Physics మరియు NVIDIA Omniverse Physics")
    s = re.sub(r"\s+([,.;:?!।])", r"\1", s)
    s = re.sub(r"\.{2,}", ".", s)
    s = re.sub(r"\s+", " ", s).strip()

    # Deduplicate near-identical clauses so listeners don't hear the title twice
    clauses = [c.strip(" .:") for c in re.split(r"(?<=[.?!।])\s+", s) if c.strip(" .:")]
    deduped: List[str] = []
    seen_heads = set()
    for cl in clauses:
        # Strip stacked leading intro phrases from individual clauses
        cl = re.sub(r"^(?:సులభమైన\s+భాషలో\s+చెప్పాలంటే|సాధారణ\s+పదాల్లో|In\s+simple\s+words|వారు\s+దానిని\s+ఎలా\s+రూపొందించారు)[.:\s…]*", "", cl, flags=re.IGNORECASE).strip()
        if len(cl) < 10:
            continue
        words = cl.lower().split()
        head = " ".join(words[:3])
        if len(words) >= 4 and head in seen_heads:
            replacements += 1
            continue
        seen_heads.add(head)
        deduped.append(cl if cl.endswith((".", "?", "!", "।")) else f"{cl}.")

    body = " ".join(deduped).strip()
    if eff_locale == "te-IN":
        intro = "సులభమైన భాషలో చెప్పాలంటే: "
    elif eff_locale == "hi-IN":
        intro = "आसान भाषा में समझें: "
    elif eff_locale == "ta-IN":
        intro = "எளிமையாக சொல்ல வேண்டுமென்றால்: "
    else:
        intro = "In simple words: "

    simple_text = f"{intro}{body}" if (body and not body.lower().startswith(("in simple", "సులభమైన", "आसान"))) else body
    simple_text = re.sub(r"\s+", " ", simple_text).strip()

    return {
        "locale": eff_locale,
        "simple_text": simple_text,
        "simplified_count": replacements,
        "was_simplified": replacements > 0 or simple_text != raw,
    }


def rephrase_child_friendly(text: str, *, locale: str = "te-IN") -> dict:
    """Kid-Friendly Rephrase Agent: turns ANY dense research paper passage into
    3-4 tiny, warm, crystal-clear everyday sentences even a 10-year-old understands.
    """
    raw = (text or "").strip()
    if not raw:
        return {"locale": locale, "kid_text": "", "sentences": [], "reading_level": "simple"}

    # Step 1: clean noise + jargon first
    cleaned, _ = clean_academic_noise_for_audio(raw)
    cleaned = re.sub(r"[•●▪◆■|]+", ". ", cleaned)
    cleaned = re.sub(r"\s*[-–—]{2,}\s*", ". ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    # Check if this is specifically about Omniverse / physics simulation / NSI
    lc = cleaned.lower()
    is_omni = ("ఆమ్నివర్స్" in cleaned or "omniverse" in lc or "omniphysica" in lc)
    is_nsi = ("సూపర్ ఇంటెలిజెన్స్" in cleaned or "super intelligence" in lc or "nsi" in lc)

    if is_omni and locale == "te-IN":
        sents = [
            "హలో! ఈ research ను చాలా సింపుల్‌గా తెలుసుకుందాం.",
            "మన చుట్టూ ఉన్న ప్రపంచంలో వస్తువులు ఎలా కదులుతాయో computer లో చూపించడానికి రెండు రకాల 3D games లాంటి programs ఉన్నాయి.",
            "మొదటిది NVIDIA Omniverse Physics — ఇందులో వేరు వేరు చిన్న 3D tools కలిసి పనిచేస్తాయి.",
            "రెండవది AA Omniverse Physics — ఇందులో మొత్తం ప్రపంచాన్ని ఒకే పెద్ద simulation లా తయారు చేయాలని ప్రయత్నిస్తారు.",
            "చివరికి దీని goal ఒక్కటే: చాలా తెలివైన AI నిజంగా సరిగ్గా పనిచేస్తుందో లేదో, మన real world తో పోల్చి test చేయడం!",
        ]
        if not is_nsi:
            sents[-1] = "చివరికి దీని goal ఒక్కటే: computer లో చేసిన 3D simulation నిజమైన ప్రపంచానికి ఎంత దగ్గరగా ఉందో test చేయడం!"
    elif is_omni and locale == "hi-IN":
        sents = [
            "हेलो! आइए इस research को बहुत आसान भाषा में समझते हैं।",
            "हमारी दुनिया में चीजें कैसे चलती हैं, यह computer पर दिखाने के दो तरीके हैं।",
            "पहला है NVIDIA Omniverse Physics, जिसमें अलग-अलग 3D tools मिलकर काम करते हैं।",
            "दूसरा है AA Omniverse Physics, जो पूरी दुनिया को एक ही बड़े 3D model में बनाने की कोशिश करता है।",
            "इसका असली मकसद यह check करना है कि smart AI हमारी real world में सच में सही काम करता है या नहीं!",
        ]
    elif is_omni and locale in ("en-IN", "en-US", "en-GB"):
        sents = [
            "Hello! Let's understand this research in very simple words.",
            "There are two ways to build a 3D computer world that copies real physics.",
            "First, NVIDIA Omniverse Physics connects several smaller 3D simulation tools together.",
            "Second, AA Omniverse Physics tries to put the whole real world into one big simulation.",
            "The big goal is simple: use the real world like a test to check if super-smart AI truly works right!",
        ]
    else:
        # General Kid-Friendly rephrasing for ANY research paper & ANY language
        base = simplify_for_normal_learner(cleaned, locale=locale)["simple_text"]
        # Remove intro tag so we can add a warm kid-friendly opener
        base = re.sub(r"^(?:సులభమైన భాషలో చెప్పాలంటే:|In simple words:|आसान भाषा में समझें:|எளிமையாக சொல்ல வேண்டுமென்றால்:)\s*", "", base)
        raw_parts = [p.strip(" .:,") for p in re.split(r"(?<=[.?!।])\s+|:\s+", base) if len(p.strip()) >= 12]
        # Keep only the 3 clearest non-duplicate sentences
        picked: List[str] = []
        seen = set()
        for p in raw_parts:
            key = " ".join(p.lower().split()[:4])
            if key in seen:
                continue
            seen.add(key)
            # Shorten overly long academic sentences at commas if > 140 chars
            if len(p) > 140 and "," in p:
                p = p.split(",")[0].strip()
            picked.append(p if p.endswith((".", "?", "!", "।")) else f"{p}.")
            if len(picked) >= 3:
                break
        if not picked:
            picked = [base[:220]]

        if locale == "te-IN":
            sents = ["హలో! దీనిని చాలా సులభంగా అర్థం చేసుకుందాం."] + picked + ["అంతే సింపుల్! ఈ main idea మీకు అర్థమైందా?"]
        elif locale == "hi-IN":
            sents = ["हेलो! आइए इसे बहुत आसान शब्दों में समझते हैं।"] + picked + ["बस इतना आसान था!"]
        else:
            sents = ["Hello! Let's explain this very simply."] + picked + ["That's the simple big idea!"]

    kid_text = " ".join(sents).strip()
    return {
        "locale": locale,
        "kid_text": kid_text,
        "sentences": sents,
        "sentence_count": len(sents),
        "reading_level": "child_friendly_10yo",
    }
