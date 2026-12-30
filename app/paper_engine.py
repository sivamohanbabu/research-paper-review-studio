"""Research Paper PDF Extractor, Smart Chunker, Review Summarizer & Dictionary Engine."""

from __future__ import annotations

import math
import re
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Tuple

SECTION_HEADERS = [
    ("abstract", re.compile(r"^(?:\d+[\.\)]\s*)?abstract\b", re.IGNORECASE)),
    ("introduction", re.compile(r"^(?:\d+[\.\)]\s*)?(?:introduction|background)\b", re.IGNORECASE)),
    ("related_work", re.compile(r"^(?:\d+[\.\)]\s*)?(?:related\s+work|literature\s+review|prior\s+work)\b", re.IGNORECASE)),
    ("methodology", re.compile(r"^(?:\d+[\.\)]\s*)?(?:method(?:s|ology)?|approach|architecture|model|framework|system\s+design|proposed)\b", re.IGNORECASE)),
    ("experiments", re.compile(r"^(?:\d+[\.\)]\s*)?(?:experiment(?:s|al)?|evaluation|setup|implementation|dataset(?:s)?)\b", re.IGNORECASE)),
    ("results", re.compile(r"^(?:\d+[\.\)]\s*)?(?:results?|discussion|analysis|ablation|findings)\b", re.IGNORECASE)),
    ("conclusion", re.compile(r"^(?:\d+[\.\)]\s*)?(?:conclusion(?:s)?|future\s+work|summary)\b", re.IGNORECASE)),
    ("limitations", re.compile(r"^(?:\d+[\.\)]\s*)?(?:limitations?|broader\s+impact|ethics)\b", re.IGNORECASE)),
    ("references", re.compile(r"^(?:\d+[\.\)]\s*)?(?:references|bibliography)\b", re.IGNORECASE)),
]

STOPWORDS = {
    "the", "and", "for", "that", "this", "with", "from", "are", "was", "were", "have", "has",
    "had", "not", "but", "can", "will", "into", "more", "than", "their", "our", "its", "also",
    "such", "these", "those", "which", "when", "where", "while", "been", "being", "over", "each",
    "both", "using", "used", "use", "between", "through", "about", "other", "all", "may", "only",
    "most", "some", "many", "very", "well", "they", "them", "we", "you", "your", "paper", "figure",
    "table", "section", "results", "show", "shown", "based", "however", "therefore", "thus", "et",
    "al", "http", "https", "www", "com", "org", "pdf", "doi", "arxiv", "preprint", "page", "one",
    "two", "three", "first", "second", "third", "new", "high", "low", "large", "small", "number",
}

TECH_DICTIONARY: Dict[str, str] = {
    "transformer": "A deep learning architecture using self-attention mechanisms to process sequences in parallel without recurrence.",
    "attention": "A mechanism that lets neural networks dynamically weight the importance of different parts of the input.",
    "self-attention": "Attention applied between positions of the same sequence to capture long-range dependencies.",
    "embedding": "A dense numeric vector representation of words, tokens, or objects in continuous semantic space.",
    "embeddings": "Dense numeric vector representations capturing semantic similarity across text or multimodal inputs.",
    "tokenizer": "A component that splits raw text into discrete subword units (tokens) mapped to numeric IDs.",
    "llm": "Large Language Model — a neural model with billions of parameters pretrained on massive text corpora.",
    "rag": "Retrieval-Augmented Generation — grounding model outputs by fetching external relevant documents before generation.",
    "fine-tuning": "Adapting a pretrained model to a narrower task or domain using additional supervised training.",
    "quantization": "Reducing numerical precision (e.g., FP16 to INT4) to shrink memory usage and speed up inference.",
    "lora": "Low-Rank Adaptation — parameter-efficient fine-tuning that trains small low-rank update matrices.",
    "rlhf": "Reinforcement Learning from Human Feedback — aligning model outputs using human preference rankings.",
    "grpo": "Group Relative Policy Optimization — an RL training method comparing groups of sampled responses.",
    "diffusion": "A generative paradigm that learns to reverse gradual noise addition to synthesize images or audio.",
    "inference": "Running a trained model to produce predictions or outputs on new unseen inputs.",
    "latency": "The time delay between submitting a request and receiving the first or complete output.",
    "throughput": "The volume of tokens, items, or requests a system processes per unit of time.",
    "perplexity": "A language-modeling metric measuring how well a probability model predicts a sample (lower is better).",
    "bleu": "Bilingual Evaluation Understudy — an n-gram precision metric for evaluating generated text/translations.",
    "wer": "Word Error Rate — the percentage of substitutions, deletions, and insertions in speech transcription.",
    "mos": "Mean Opinion Score — a 1–5 subjective human rating scale for audio or speech quality.",
    "ablation": "A controlled experiment removing or altering one component to quantify its individual contribution.",
    "benchmark": "A standardized dataset and evaluation protocol used to compare models fairly.",
    "baseline": "A reference model or method used as the comparison point for evaluating a new approach.",
    "zero-shot": "Performing a task without seeing any task-specific training examples beforehand.",
    "few-shot": "Adapting to a task from only a handful of in-context examples.",
    "hallucination": "Confident generation of factually incorrect or unsupported claims by a model.",
    "overfitting": "When a model memorizes training data patterns and generalizes poorly to unseen data.",
    "regularization": "Techniques (e.g., dropout, weight decay) that constrain model complexity to improve generalization.",
    "gradient": "The vector of partial derivatives pointing in the direction of steepest loss increase.",
    "backpropagation": "The algorithm computing gradients across neural layers via the chain rule.",
    "epoch": "One full pass through the entire training dataset during model optimization.",
    "batch": "A subset of training examples processed together in a single optimization step.",
    "hyperparameter": "A configuration value (e.g., learning rate, batch size) set before training begins.",
    "cross-entropy": "A loss function measuring divergence between predicted probabilities and true class labels.",
    "softmax": "A function normalizing raw logits into a probability distribution summing to 1.",
    "multimodal": "Capable of understanding or generating across multiple modalities such as text, image, audio, and video.",
    "distillation": "Compressing a large teacher model into a smaller, faster student model.",
    "prosody": "The rhythm, stress, pitch contour, and intonation patterns of natural human speech.",
    "phoneme": "The smallest distinctive unit of sound in a spoken language.",
    "vocoder": "A neural or signal-processing module converting acoustic representations into audio waveforms.",
    "codec": "An encoder/decoder model compressing audio into discrete or continuous tokens.",
    "moe": "Mixture of Experts — sparse architecture activating only a subset of expert sub-networks per token.",
    "cuda": "NVIDIA's parallel computing platform and API for executing workloads on GPUs.",
    "vram": "Dedicated high-bandwidth video memory on a GPU storing model weights and activations.",
    "api": "Application Programming Interface — a defined contract enabling software components to communicate.",
    "nlp": "Natural Language Processing — computational methods for understanding and generating human language.",
    "asr": "Automatic Speech Recognition — converting spoken audio into written text.",
    "tts": "Text-to-Speech — synthesizing natural spoken audio from written text.",
    "srt": "SubRip Subtitle format storing sequentially numbered text cues with millisecond timestamps.",
    "gpu": "Graphics Processing Unit — massively parallel processor used to train and serve AI models.",
}

DOI_RE = re.compile(r"\b10\.\d{4,9}/[-._;()/:A-Z0-9]+\b", re.IGNORECASE)
ARXIV_ID_RE = re.compile(r"\b(?:arXiv:\s*)?(\d{4}\.\d{4,5}(?:v\d+)?)\b", re.IGNORECASE)


def extract_pdf_pages(pdf_path: Path, max_pages: int = 80) -> List[dict]:
    """Extract clean text page-by-page from a PDF using pypdfium2."""
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(str(pdf_path))
    pages: List[dict] = []
    try:
        total = min(len(doc), max_pages)
        for i in range(total):
            page = doc[i]
            tp = page.get_textpage()
            try:
                raw = tp.get_text_range() or ""
            finally:
                tp.close()
            # Clean soft hyphens & broken line wraps
            txt = raw.replace("\r\n", "\n").replace("\r", "\n").replace("\ufeff", "")
            txt = re.sub(r"-\s*\n\s*", "", txt)
            txt = re.sub(r"[ \t]+", " ", txt)
            txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
            pages.append({
                "page": i + 1,
                "text": txt,
                "words": len(txt.split()),
            })
    finally:
        doc.close()
    return pages


def _detect_section(line: str) -> Optional[str]:
    stripped = line.strip()
    if not stripped or len(stripped) > 65:
        return None
    for name, rx in SECTION_HEADERS:
        if rx.match(stripped):
            return name
    return None


def chunk_paper_pages(pages: List[dict], target_words: int = 240) -> List[dict]:
    """Split extracted PDF pages into semantic, section-tagged reading chunks."""
    chunks: List[dict] = []
    current_section = "overview"
    buf_words: List[str] = []
    buf_page = 1
    buf_heading = "Overview"

    def flush() -> None:
        if not buf_words:
            return
        text = " ".join(buf_words).strip()
        text = re.sub(r"\s+", " ", text)
        if len(text) < 20:
            buf_words.clear()
            return
        wc = len(text.split())
        chunks.append({
            "index": len(chunks) + 1,
            "page": buf_page,
            "section": current_section,
            "heading": buf_heading,
            "text": text,
            "word_count": wc,
            "est_tokens": max(1, int(round(wc * 1.33))),
            "read_sec": max(5, int(round(wc / 2.6))),
        })
        buf_words.clear()

    for pg in pages:
        pno = pg["page"]
        lines = pg["text"].splitlines()
        for ln in lines:
            clean = ln.strip()
            if not clean:
                if len(buf_words) >= target_words * 0.7:
                    flush()
                continue
            sec = _detect_section(clean)
            if sec:
                flush()
                current_section = sec
                buf_heading = clean[:60]
                buf_page = pno
                continue
            if not buf_words:
                buf_page = pno
            buf_words.extend(clean.split())
            if len(buf_words) >= target_words:
                flush()
    flush()
    return chunks


def extract_keywords_and_dictionary(chunks: List[dict], top_k: int = 28) -> Tuple[List[str], List[dict]]:
    """Extract top research keywords and build an interactive glossary/dictionary."""
    full_text = " ".join(c["text"] for c in chunks if c["section"] != "references")
    words = re.findall(r"[A-Za-z][A-Za-z0-9\-]{2,}", full_text)
    counts = Counter(w.lower() for w in words if w.lower() not in STOPWORDS and len(w) >= 3)

    # Top keywords for reference/news search
    keywords = [w for w, _ in counts.most_common(12)]

    # Build dictionary entries: prioritize known technical vocabulary + high-freq domain terms
    dict_items: List[dict] = []
    seen = set()

    for term, definition in TECH_DICTIONARY.items():
        if term in counts or re.search(rf"\b{re.escape(term)}\b", full_text, re.IGNORECASE):
            freq = counts.get(term, 1)
            snippet = _find_context_snippet(full_text, term)
            dict_items.append({
                "term": term.upper() if len(term) <= 4 else term.title(),
                "raw_term": term,
                "count": freq,
                "definition": definition,
                "source": "built-in",
                "context": snippet,
            })
            seen.add(term)

    # Add top remaining academic/technical terms from the paper (lookup live via dictionary API on click)
    for w, freq in counts.most_common(60):
        if len(dict_items) >= top_k:
            break
        if w in seen or freq < 2 or w.isdigit():
            continue
        snippet = _find_context_snippet(full_text, w)
        dict_items.append({
            "term": w.upper() if (w.isupper() and len(w) <= 5) else w.title(),
            "raw_term": w,
            "count": freq,
            "definition": "Click 'Lookup' for live dictionary definition.",
            "source": "paper_term",
            "context": snippet,
        })
        seen.add(w)

    dict_items.sort(key=lambda x: (0 if x["source"] == "built-in" else 1, -x["count"]))
    return keywords, dict_items[:top_k]


def _find_context_snippet(text: str, term: str, radius: int = 75) -> str:
    m = re.search(rf"\b{re.escape(term)}\b", text, re.IGNORECASE)
    if not m:
        return ""
    s = max(0, m.start() - radius)
    e = min(len(text), m.end() + radius)
    prefix = "…" if s > 0 else ""
    suffix = "…" if e < len(text) else ""
    return f"{prefix}{text[s:e].strip()}{suffix}"


def _pick_key_sentences(text: str, keywords: List[str], n: int = 3) -> List[str]:
    sents = [s.strip() for s in re.split(r"(?<=[.?!])\s+", text) if 45 <= len(s.strip()) <= 320]
    if not sents:
        return []
    kw_set = {k.lower() for k in keywords[:10]}
    scored: List[Tuple[float, int, str]] = []
    for idx, s in enumerate(sents):
        words = re.findall(r"[A-Za-z]+", s.lower())
        overlap = sum(1 for w in words if w in kw_set)
        score = overlap / math.sqrt(max(5, len(words)))
        scored.append((score, idx, s))
    top = sorted(scored, key=lambda x: -x[0])[:n]
    top.sort(key=lambda x: x[1])
    return [t[2] for t in top]


def build_paper_review(pages: List[dict], chunks: List[dict], keywords: List[str], title_hint: str = "") -> dict:
    """Create a structured, zero-hallucination extractive Research Paper Review."""
    by_section: Dict[str, List[str]] = {}
    for c in chunks:
        by_section.setdefault(c["section"], []).append(c["text"])

    all_body = " ".join(c["text"] for c in chunks if c["section"] != "references")
    abstract_txt = " ".join(by_section.get("abstract", [])) or (chunks[0]["text"] if chunks else "")
    method_txt = " ".join(by_section.get("methodology", []))
    results_txt = " ".join(by_section.get("results", []) + by_section.get("experiments", []))
    concl_txt = " ".join(by_section.get("conclusion", []))
    lim_txt = " ".join(by_section.get("limitations", []))
    ref_txt = " ".join(by_section.get("references", []))

    # Extract title guess from first non-empty line of page 1
    title = title_hint.strip()
    if not title and pages:
        first_lines = [ln.strip() for ln in pages[0]["text"].splitlines() if 10 <= len(ln.strip()) <= 140]
        if first_lines:
            title = first_lines[0]

    dois = list(dict.fromkeys(DOI_RE.findall(ref_txt or all_body)))[:12]
    arxiv_ids = list(dict.fromkeys(ARXIV_ID_RE.findall(ref_txt or all_body)))[:12]

    total_words = sum(c["word_count"] for c in chunks)
    total_tokens = sum(c["est_tokens"] for c in chunks)

    return {
        "title": title or "Uploaded Research Paper",
        "page_count": len(pages),
        "chunk_count": len(chunks),
        "total_words": total_words,
        "est_tokens": total_tokens,
        "read_minutes": round(total_words / 220.0, 1),
        "sections_detected": list(by_section.keys()),
        "summary": " ".join(_pick_key_sentences(abstract_txt or all_body, keywords, 3)) or abstract_txt[:450],
        "methodology": " ".join(_pick_key_sentences(method_txt or all_body, keywords, 2)) or "No explicit methodology section heading detected; review chunks for architecture details.",
        "key_findings": " ".join(_pick_key_sentences(results_txt or all_body, keywords, 2)) or "Review the Experiments/Results chunks for quantitative metrics.",
        "conclusion": " ".join(_pick_key_sentences(concl_txt or all_body[-2000:], keywords, 2)) or "See final chunks for author conclusions.",
        "limitations": " ".join(_pick_key_sentences(lim_txt, keywords, 2)) if lim_txt else "No dedicated limitations section detected.",
        "extracted_dois": dois,
        "extracted_arxiv_ids": arxiv_ids,
        "keywords": keywords,
    }
