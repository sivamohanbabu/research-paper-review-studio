"""ScholarStudio — Research Paper Review, PDF Viewer, Bookmarks, News & Audio Studio."""

from __future__ import annotations

import asyncio
import json
import re
import time
import uuid
from pathlib import Path
from typing import Dict, List, Optional
from urllib.parse import urlparse

import httpx
from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .paper_engine import (
    TECH_DICTIONARY,
    build_paper_review,
    chunk_paper_pages,
    extract_keywords_and_dictionary,
    extract_pdf_pages,
)
from .research_search import gather_resources, lookup_dictionary_word
from .tts_audio import AudioReader, LANGUAGES, READER_VOICES
from .translator import FreeTranslator
from .open_rag import build_grounded_answer, retrieve_top_chunks
from .agent_verifier import (
    ALL_ENGLISH_TERMS,
    rephrase_child_friendly,
    run_verification_agent,
    simplify_for_normal_learner,
)

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
CACHE_DIR = BASE_DIR / ".cache"
PAPERS_DIR = CACHE_DIR / "papers"
AUDIO_DIR = CACHE_DIR / "audio"
TRANS_DIR = CACHE_DIR / "translations"
BOOKMARKS_FILE = CACHE_DIR / "bookmarks.json"
for d in (PAPERS_DIR, AUDIO_DIR, TRANS_DIR):
    d.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="ScholarStudio — Research Paper Review & Reading Studio",
    description="Search papers, auto PDF viewer, bookmarks, chunking, reference discovery, dictionary, latest news & optional audio.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

audio_reader = AudioReader(AUDIO_DIR)
translator = FreeTranslator(TRANS_DIR)
PAPERS: Dict[str, dict] = {}
AUDIO_SCRIPTS: Dict[str, dict] = {}


# ---------- Bookmarks persistence ----------

def _load_bookmarks() -> List[dict]:
    if not BOOKMARKS_FILE.exists():
        return []
    try:
        data = json.loads(BOOKMARKS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _save_bookmarks(items: List[dict]) -> None:
    BOOKMARKS_FILE.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")


# ---------- Request Models ----------

class BookmarkCreateRequest(BaseModel):
    id: str
    title: str
    url: str = ""
    pdf_url: str = ""
    source: str = ""
    kind: str = "paper"
    note: str = ""


class AnalyzeRemotePdfRequest(BaseModel):
    pdf_url: str
    title: str = ""


class AudioRequest(BaseModel):
    text: str
    voice: str = "en-IN-NeerjaExpressiveNeural"
    target_locale: str = "en-IN"
    auto_translate: bool = False
    pronunciation_fix: bool = True
    dynamic_prosody: bool = True
    simple_mode: bool = False
    rate_percent: int = Field(default=-10, ge=-40, le=60)
    pitch_hz: int = Field(default=-2, ge=-30, le=30)


class TranslateRequest(BaseModel):
    text: str
    target_locale: str = "te-IN"
    source_locale: str = "auto"


class VerifyAgentRequest(BaseModel):
    text: str
    locale: str = "auto"
    pronunciation_fix: bool = True


class RagAskRequest(BaseModel):
    paper_id: str
    question: str
    target_locale: str = "te-IN"
    simple_mode: bool = True
    top_k: int = Field(default=4, ge=1, le=8)


# ---------- Core Endpoints ----------

@app.get("/api/health")
async def health() -> dict:
    return {
        "status": "ok",
        "papers_loaded": len(PAPERS),
        "bookmarks": len(_load_bookmarks()),
        "audio_cache": audio_reader.cache_stats(),
        "voices": len(READER_VOICES),
    }


@app.get("/api/voices")
async def list_voices() -> dict:
    return {"languages": LANGUAGES, "voices": READER_VOICES}


@app.post("/api/translate")
async def api_translate(req: TranslateRequest) -> dict:
    translated, hit = await translator.translate(req.text, req.target_locale, req.source_locale)
    report = run_verification_agent(translated, locale=req.target_locale, pronunciation_fix=True)
    return {
        "target_locale": req.target_locale,
        "cache_hit": hit,
        "translated_text": report["display_text"],
        "spoken_text": report["spoken_text"],
        "agent_report": report,
    }


@app.post("/api/verify-agent")
async def api_verify_agent(req: VerifyAgentRequest) -> dict:
    return run_verification_agent(req.text, locale=req.locale, pronunciation_fix=req.pronunciation_fix)


@app.post("/api/simplify")
async def api_simplify(req: VerifyAgentRequest) -> dict:
    simp = simplify_for_normal_learner(req.text, locale=req.locale)
    report = run_verification_agent(simp["simple_text"], locale=simp["locale"], pronunciation_fix=req.pronunciation_fix)
    return {**simp, "agent_report": report}


@app.post("/api/explain-kid")
async def api_explain_kid(req: VerifyAgentRequest) -> dict:
    kid = rephrase_child_friendly(req.text, locale=req.locale)
    report = run_verification_agent(kid["kid_text"], locale=kid["locale"], pronunciation_fix=req.pronunciation_fix)
    return {**kid, "agent_report": report}


@app.post("/api/rag/ask")
async def api_rag_ask(req: RagAskRequest) -> dict:
    """Zero-GPU Open RAG (BM25 + TF-IDF) over uploaded paper chunks with clean Telugu/Indic translation."""
    rec = PAPERS.get(req.paper_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Upload or analyze a PDF paper first to use Open RAG.")
    chunks = (rec.get("data") or {}).get("chunks") or []
    retrieved = retrieve_top_chunks(chunks, req.question, top_k=req.top_k)
    en_answer = build_grounded_answer(req.question, retrieved, max_sentences=4)
    if req.simple_mode:
        en_answer = simplify_for_normal_learner(en_answer, locale="en-IN")["simple_text"]
        en_answer = re.sub(r"^In simple words:\s*", "", en_answer).strip()

    final_answer = en_answer
    if req.target_locale and req.target_locale not in ("en-IN", "en-US", "en-GB"):
        final_answer, _ = await translator.translate(en_answer, req.target_locale, "en-IN")
        if req.simple_mode:
            final_answer = simplify_for_normal_learner(final_answer, locale=req.target_locale)["simple_text"]

    report = run_verification_agent(final_answer, locale=req.target_locale, pronunciation_fix=True)
    return {
        "paper_id": req.paper_id,
        "question": req.question,
        "target_locale": req.target_locale,
        "answer": report["display_text"],
        "spoken_answer": report["spoken_text"],
        "source_chunks": retrieved,
        "agent_report": report,
    }


@app.get("/api/search")
async def api_search(q: str = Query(..., min_length=2)) -> dict:
    t0 = time.perf_counter()
    res = await gather_resources(q, min_total=10)
    res["elapsed_ms"] = round((time.perf_counter() - t0) * 1000.0, 1)
    return res


@app.get("/api/dictionary")
async def api_dictionary(word: str = Query(..., min_length=1)) -> dict:
    key = word.strip().lower()
    if key in TECH_DICTIONARY:
        return {
            "word": word,
            "definition": TECH_DICTIONARY[key],
            "source": "built-in-tech-dictionary",
        }
    return await lookup_dictionary_word(word)


@app.get("/api/pdf-proxy")
async def pdf_proxy(url: str = Query(...)) -> Response:
    """Safely stream public research PDFs (arXiv / open-access) into the embedded PDF viewer."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise HTTPException(status_code=400, detail="Invalid PDF URL.")
    host = parsed.netloc.lower()
    if host in ("localhost", "127.0.0.1", "::1") or host.startswith("10.") or host.startswith("192.168."):
        raise HTTPException(status_code=400, detail="Private/local URLs are not permitted.")
    try:
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            r = await client.get(url, headers={"User-Agent": "ScholarStudio/1.0"})
            if r.status_code != 200:
                raise HTTPException(status_code=502, detail=f"Upstream PDF returned HTTP {r.status_code}")
            content = r.content
            if not content[:5].startswith(b"%PDF"):
                raise HTTPException(status_code=415, detail="Remote URL did not return a valid PDF.")
            return Response(
                content=content,
                media_type="application/pdf",
                headers={"Content-Disposition": "inline", "Cache-Control": "public, max-age=3600"},
            )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Unable to fetch PDF: {exc}")


async def _process_and_index_pdf(pdf_path: Path, filename: str, title_hint: str = "") -> dict:
    t0 = time.perf_counter()
    pages = await asyncio.to_thread(extract_pdf_pages, pdf_path, 80)
    chunks = await asyncio.to_thread(chunk_paper_pages, pages, 220)
    if not chunks:
        raise HTTPException(status_code=400, detail="No readable text found in this PDF (it may be scanned images).")
    keywords, dictionary = await asyncio.to_thread(extract_keywords_and_dictionary, chunks, 28)
    review = await asyncio.to_thread(build_paper_review, pages, chunks, keywords, title_hint)

    # Fetch >= 10 live related reference papers & latest news concurrently
    search_q = " ".join(keywords[:4]) or review["title"][:60]
    resources = await gather_resources(search_q, min_total=10)

    paper_id = pdf_path.parent.name
    # Render crisp page-1 thumbnail PNG for uploaded PDF document
    thumb_path = pdf_path.parent / "thumb.png"
    def _render_pdf_thumb() -> bool:
        try:
            import pypdfium2 as pdfium
            doc = pdfium.PdfDocument(str(pdf_path))
            try:
                page = doc[0]
                pw, _ph = page.get_size()
                scale = max(0.3, min(1.5, 420.0 / max(1.0, pw)))
                img = page.render(scale=scale).to_pil().convert("RGB")
                img.save(thumb_path, "PNG")
                return True
            finally:
                doc.close()
        except Exception:
            return False

    has_thumb = await asyncio.to_thread(_render_pdf_thumb)
    payload = {
        "paper_id": paper_id,
        "filename": filename,
        "pdf_url": f"/api/papers/{paper_id}/pdf",
        "thumbnail_url": f"/api/papers/{paper_id}/thumbnail" if has_thumb else "",
        "review": review,
        "chunks": chunks,
        "dictionary": dictionary,
        "references": resources["papers"],
        "news": resources["news"],
        "github": resources["github"],
        "youtube": resources["youtube"],
        "source_counts": resources["source_counts"],
        "featured_resources": resources["featured_resources"],
        "total_resources": resources["total_resources"],
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 1),
    }
    PAPERS[paper_id] = {"pdf_path": pdf_path, "filename": filename, "data": payload}
    return payload


@app.post("/api/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)) -> dict:
    orig_name = file.filename or "research_paper.pdf"
    if not orig_name.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only .pdf files are supported.")
    data = await file.read()
    if len(data) < 256 or not data[:5].startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="Uploaded file is not a valid PDF.")

    paper_id = uuid.uuid4().hex[:12]
    pdir = PAPERS_DIR / paper_id
    pdir.mkdir(parents=True, exist_ok=True)
    pdf_path = pdir / "paper.pdf"
    pdf_path.write_bytes(data)

    return await _process_and_index_pdf(pdf_path, orig_name, Path(orig_name).stem.replace("_", " "))


@app.post("/api/analyze-url")
async def analyze_remote_pdf(req: AnalyzeRemotePdfRequest) -> dict:
    parsed = urlparse(req.pdf_url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise HTTPException(status_code=400, detail="Invalid PDF URL.")
    try:
        async with httpx.AsyncClient(timeout=35.0, follow_redirects=True) as client:
            r = await client.get(req.pdf_url, headers={"User-Agent": "ScholarStudio/1.0"})
            if r.status_code != 200 or not r.content[:5].startswith(b"%PDF"):
                raise HTTPException(status_code=400, detail="Remote URL did not return a readable PDF.")
            data = r.content
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Failed to download PDF: {exc}")

    paper_id = uuid.uuid4().hex[:12]
    pdir = PAPERS_DIR / paper_id
    pdir.mkdir(parents=True, exist_ok=True)
    pdf_path = pdir / "paper.pdf"
    pdf_path.write_bytes(data)
    fname = f"{(req.title or paper_id)[:48].replace(' ', '_')}.pdf"
    return await _process_and_index_pdf(pdf_path, fname, req.title)


@app.get("/api/papers/{paper_id}/pdf")
async def get_paper_pdf(paper_id: str) -> FileResponse:
    rec = PAPERS.get(paper_id)
    if not rec or not rec["pdf_path"].exists():
        raise HTTPException(status_code=404, detail="Paper PDF not found.")
    return FileResponse(rec["pdf_path"], media_type="application/pdf", headers={"Content-Disposition": "inline"})


@app.get("/api/papers/{paper_id}/thumbnail")
async def get_paper_thumbnail(paper_id: str) -> FileResponse:
    rec = PAPERS.get(paper_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Paper not found.")
    thumb = rec["pdf_path"].parent / "thumb.png"
    if not thumb.exists():
        raise HTTPException(status_code=404, detail="Thumbnail not found.")
    return FileResponse(thumb, media_type="image/png", headers={"Cache-Control": "public, max-age=3600"})


@app.get("/api/bookmarks")
async def list_bookmarks() -> dict:
    return {"items": _load_bookmarks()}


@app.post("/api/bookmarks")
async def add_bookmark(req: BookmarkCreateRequest) -> dict:
    items = _load_bookmarks()
    items = [it for it in items if it.get("id") != req.id]
    entry = {**req.model_dump(), "saved_at": time.strftime("%Y-%m-%d %H:%M")}
    items.insert(0, entry)
    _save_bookmarks(items[:100])
    return {"items": items[:100]}


@app.delete("/api/bookmarks/{bookmark_id}")
async def delete_bookmark(bookmark_id: str) -> dict:
    items = [it for it in _load_bookmarks() if it.get("id") != bookmark_id]
    _save_bookmarks(items)
    return {"items": items}


@app.post("/api/audio")
async def generate_audio(req: AudioRequest) -> FileResponse:
    try:
        text_to_speak = req.text
        if req.auto_translate and req.target_locale and req.target_locale not in ("en-IN", "en-US", "en-GB"):
            # Translate FIRST, then simplify ONCE (never stack double intros!)
            text_to_speak, _ = await translator.translate(text_to_speak, req.target_locale, "auto")
            if req.simple_mode:
                text_to_speak = simplify_for_normal_learner(text_to_speak, locale=req.target_locale)["simple_text"]
        elif req.simple_mode:
            text_to_speak = simplify_for_normal_learner(text_to_speak, locale="auto")["simple_text"]
        # Single governing Verification Agent checks natural bilingual mix, tokens & pronunciation
        agent = run_verification_agent(
            text_to_speak,
            locale=req.target_locale if req.auto_translate else "auto",
            pronunciation_fix=req.pronunciation_fix,
        )
        mp3_path, hit, used_voice, _spoken, dyn_segs = await audio_reader.synthesize(
            agent["spoken_text"],
            voice=req.voice,
            rate_percent=req.rate_percent,
            pitch_hz=req.pitch_hz,
            pronunciation_fix=False,  # already verified & normalized by agent
            auto_match_language=True,
            dynamic_prosody=req.dynamic_prosody,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Audio synthesis failed: {exc}")
    audio_id = uuid.uuid4().hex[:12]
    AUDIO_SCRIPTS[audio_id] = {
        "audio_id": audio_id,
        "voice": used_voice,
        "cache_hit": hit,
        "dynamic_segments": dyn_segs,
        "target_locale": req.target_locale,
        "display_script": agent["display_script"] if "display_script" in agent else agent["display_text"],
        "spoken_script": agent["spoken_text"],
        "agent_report": agent,
    }
    # Keep bounded memory
    if len(AUDIO_SCRIPTS) > 100:
        oldest = next(iter(AUDIO_SCRIPTS))
        AUDIO_SCRIPTS.pop(oldest, None)
    c = agent["counts"]
    return FileResponse(
        mp3_path,
        media_type="audio/mpeg",
        headers={
            "X-Audio-Id": audio_id,
            "X-Cache-Hit": "true" if hit else "false",
            "X-Voice-Used": used_voice,
            "X-Dynamic-Segments": str(dyn_segs),
            "X-Agent-Passed": "true" if agent["passed"] else "false",
            "X-Agent-Pass-Rate": str(agent["pass_rate"]),
            "X-Agent-Tokens": str(c["total_tokens"]),
            "X-Agent-Tech-Terms": str(c["english_tech_words"]),
            "X-Agent-Native-Words": str(c["native_words"]),
            "X-Agent-Issues": str(c["issue_tokens"]),
            "X-Agent-Mix-Restored": str(agent["mix_restored_count"]),
            "X-Agent-Noise-Removed": str(agent.get("noise_removed_total", 0)),
            "X-Audio-Mastered": "LUFS-16_EQ_COMP",
            "Cache-Control": "no-store",
        },
    )


@app.get("/api/audio-script/{audio_id}")
async def get_audio_script(audio_id: str) -> dict:
    rec = AUDIO_SCRIPTS.get(audio_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Verified audio script not found.")
    return rec


@app.middleware("http")
async def no_static_cache(request, call_next):
    response = await call_next(request)
    if request.url.path == "/" or request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return response


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")
