# ScholarStudio — Research Paper Review & Reading Studio

A clean, monochrome **white + pure black (`#09090b`)** sister studio to SwaraSRT, designed specifically for **searching, bookmarking, reading, reviewing, chunking, and listening to research papers**.

## Features

- **Search Papers & Auto PDF Viewer**: Searches **arXiv** + **OpenAlex** concurrently and automatically opens the top PDF paper inside the built-in viewer.
- **Upload Any PDF → Smart Chunks**: Drag-and-drop any `.pdf`; extracts pages via `pypdfium2`, splits into section-tagged reading chunks (`Abstract`, `Introduction`, `Methodology`, `Experiments`, `Results`, `Conclusion`, `Limitations`, `References`) with word & token counts.
- **Structured Research Paper Review**: Zero-hallucination extractive review summarizing executive summary, methodology, findings, conclusion, and limitations.
- **Relevant Reference Papers + Latest News (10+ Live Resources)**: After search or PDF preprocessing, automatically displays **≥10 live resources** combining relevant papers (`arXiv`, `OpenAlex`) and fresh news (`Google News RSS`, `Hacker News`).
- **Interactive Technical Dictionary**: Built-in AI/ML/CS glossary + live `dictionaryapi.dev` lookup for any academic term with in-paper context snippets.
- **Bookmarks Library**: Save and reopen papers, PDFs, or news items (persisted to `.cache/bookmarks.json`).
- **Optional Audio Reader (`edge-tts`)**: Click **Listen** on any chunk, review summary, or paper card (supports Indian English, US English, Telugu, and Hindi voices with rate/pitch controls and MP3 download).

## Quick Start

```bash
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8010 --reload
```

Open `http://127.0.0.1:8010` in your browser.
