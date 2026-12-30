# ScholarStudio — Research Paper Review, PDF Viewer, Open RAG & Multilingual Audio Studio

A clean **monochrome white + pure black (`#09090b`)** engineering studio — sister project to [SwaraSRT Studio Pro](https://github.com/sivamohanbabu/swarasrt-studio-pro) — built for **searching, bookmarking, reading, chunking, simplifying, asking (Open RAG), and listening to research papers** in **English and all 10 Indian languages** with **\$0 API cost**.

## Highlights

- **Multi-Source Live Research Discovery (150+ real results, no fake values)**
  - **arXiv** + **OpenAlex** papers (both `Published` and `Updated` dates when available)
  - **Google News RSS** + **Hacker News** latest stories
  - **GitHub** starred open-source repositories (with OpenGraph preview cards)
  - **YouTube** related lectures & tutorials (real thumbnails, zero API key)
  - Sorted **latest → oldest** with **Year-wise** paper filters, **Month + Year + Source** news filters, and exact per-source counts
- **Auto PDF Viewer & Bookmarks Library**
  - Automatically opens the top PDF paper inside the built-in viewer (`GET /api/pdf-proxy`)
  - Drag-and-drop any local `.pdf` with real **Page-1 PNG thumbnail** (`pypdfium2`)
  - Persistent **Bookmarks** (`.cache/bookmarks.json`) for papers, PDFs, news, repos & videos
- **Smart Chunking, Structured Review & Requirement Search**
  - Splits PDFs into section-tagged reading chunks (`Abstract`, `Introduction`, `Methodology`, `Experiments`, `Results`, `Limitations`, `Conclusion`, `References`) with word & token counts
  - Zero-hallucination extractive review summary
  - **Requirement-Driven Relevance Search** inside **Reference Papers** (`XX% match` badges, matched keywords, quick chips & deep live re-search)
- **Zero-GPU Local Open RAG (`BM25 + TF-IDF`)**
  - Ask any question over your uploaded PDF chunks (`POST /api/rag/ask`)
  - Grounded answers with chunk #, page #, relevance %, optional Telugu/Indic translation, and one-click audio playback
- **Interactive Technical Dictionary**
  - Built-in AI/ML/CS glossary + live `dictionaryapi.dev` lookup with in-paper context snippets
- **Multilingual Free Audio Studio (12 Locales · 25 Free Neural Voices)**
  - All 10 Indian languages (**Telugu, Hindi, Tamil, Kannada, Malayalam, Bengali, Marathi, Gujarati, Urdu, Indian English**) + **US/UK English**
  - **10 Speaking Role Presets**: Research Narrator, Educator, Corporate Trainer, Deep Professor, Beginner Explainer, Documentary Host, Podcast Host, News Reader, Peer Reviewer, Quick Recap / TL;DR
  - **Dynamic Per-Sentence Prosody** (varied pitch/rate/volume + real silence pauses via FFmpeg)
  - **FFmpeg Studio Mastering** (`highpass=80`, `lowpass=11000`, vocal presence EQ, compressor, **`-16 LUFS`** loudness normalization)
  - **Live Audio Progress & Metrics Bar** (`IDLE → TRANSLATING → SYNTHESIZING → READY`, elapsed, duration, size, cache hit, voice, dynamic segments)
- **Single Verification & Plain-Language Agent**
  - **Natural Bilingual Mix** (English AI/tech terms + native script — never overly pure/bookish)
  - **NLP Academic Noise Removal** (strips citations, DOIs, URLs, figure/table numbers, `ART-DAT-*` codes, date stamps, `Part X of Y` series noise, duplicate intros, boilerplate)
  - **Simple Learner Mode** & **Kid-Friendly Easy Native Rephrase** (`POST /api/explain-kid`)
  - **Verified Ready Script** shown after every audio render (`Copy Script` + `Download .TXT` + token QA pass rate)

## Architecture

```mermaid
flowchart LR
    A["Search / Upload PDF"] --> B["pypdfium2 Extract & Thumb"]
    B --> C["Section Chunking & Review"]
    C --> D["Open RAG (BM25 + TF-IDF)"]
    C --> E["arXiv / OpenAlex / News / GitHub / YouTube"]
    D --> F["Verification Agent (Clean + Bilingual + Simple/Kid)"]
    F --> G["Free Translator (GTX / MyMemory)"]
    G --> H["Dynamic edge-tts + FFmpeg -16 LUFS Master"]
```

## Quick Start (Local)

```bash
git clone https://github.com/sivamohanbabu/research-paper-review-studio.git
cd research-paper-review-studio
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8010 --reload
```

Open **http://127.0.0.1:8010** in your browser.

## Docker & Docker Hub

Build and run locally:

```bash
docker build -t veludurthi/scholarstudio:latest .
docker run --rm -p 8010:8010 veludurthi/scholarstudio:latest
```

Push to Docker Hub:

```bash
docker login
docker push veludurthi/scholarstudio:latest
```

Pull and run from Docker Hub:

```bash
docker pull veludurthi/scholarstudio:latest
docker run --rm -p 8010:8010 veludurthi/scholarstudio:latest
```

## API Endpoints

- `GET /api/health` — server status, loaded papers, bookmarks, audio cache
- `GET /api/voices` — 12 locales & 25 free neural voices
- `GET /api/search?q=...` — live arXiv + OpenAlex + Google News + Hacker News + GitHub + YouTube
- `POST /api/upload-pdf` — upload PDF → extract, chunk, review, thumbnail, dictionary & 150+ resources
- `POST /api/analyze-url` — download & analyze a remote open-access PDF
- `GET /api/papers/{paper_id}/pdf` — serve uploaded PDF inline
- `GET /api/papers/{paper_id}/thumbnail` — serve rendered Page-1 PNG thumbnail
- `GET /api/pdf-proxy?url=...` — stream public PDFs into the embedded viewer
- `POST /api/rag/ask` — zero-GPU BM25 + TF-IDF Open RAG over uploaded paper chunks
- `GET /api/dictionary?word=...` — built-in tech dictionary + live `dictionaryapi.dev`
- `GET / POST / DELETE /api/bookmarks` — persistent bookmarks library
- `POST /api/translate` — free multilingual translator w/ AI/tech term protection
- `POST /api/verify-agent` — bilingual mix, academic noise removal & token QA audit
- `POST /api/simplify` — plain-language Simple Learner Mode rewriter
- `POST /api/explain-kid` — kid-friendly short storytelling rephrase
- `POST /api/audio` — dynamic per-sentence `edge-tts` + FFmpeg `-16 LUFS` mastered MP3
- `GET /api/audio-script/{audio_id}` — verified readable + pronounceable script for generated audio

## Project Structure

```text
research-paper-review-studio/
├── app/
│   ├── main.py             # FastAPI routes & orchestration
│   ├── paper_engine.py     # PDF extraction, section chunking, review & dictionary
│   ├── research_search.py  # arXiv, OpenAlex, News, GitHub, YouTube & full-date sorting
│   ├── open_rag.py         # Zero-GPU hybrid BM25 + TF-IDF RAG engine
│   ├── agent_verifier.py   # Bilingual mix, noise removal, token QA, Simple & Kid rephrasers
│   ├── translator.py       # Free Google GTX + MyMemory sentence translator w/ caching
│   └── tts_audio.py        # 25 free neural voices, dynamic prosody & FFmpeg mastering
├── static/
│   ├── index.html          # Monochrome studio layout
│   ├── styles.css          # White + pure black (#09090b) design system
│   └── app.js              # PDF viewer, filters, RAG UI, thumbnails & audio metrics
├── Dockerfile
├── .dockerignore
├── requirements.txt
└── README.md
```

## Sister Project

- **[SwaraSRT Studio Pro](https://github.com/sivamohanbabu/swarasrt-studio-pro)** — 10-language Indian SRT voice studio, pronunciation QA agent, word/token audit, and fast PPT/PDF → 10-SRT & MP4 video pipeline.

## License

MIT
