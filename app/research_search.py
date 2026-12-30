"""Live Research Paper Search (arXiv + OpenAlex), Related News (Google News RSS + HN), & Dictionary."""

from __future__ import annotations

import asyncio
import html
import re
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Dict, List, Tuple
from urllib.parse import quote_plus
from xml.etree import ElementTree as ET

import httpx


def _format_full_date(raw_date: str) -> Tuple[str, str]:
    """Return (iso_sort_key 'YYYY-MM-DD', display_date). NEVER invents a fake day/month."""
    s = (raw_date or "").strip()
    if not s:
        return "", ""
    # Exact ISO date: 2026-12-28 or 2026-12-28T10:15:00Z
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        try:
            dt = datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            return dt.strftime("%Y-%m-%d"), dt.strftime("%d %b %Y")
        except ValueError:
            pass
    # Year-month only: 2026-12
    ym2 = re.match(r"^(\d{4})-(\d{2})$", s)
    if ym2:
        try:
            dt = datetime(int(ym2.group(1)), int(ym2.group(2)), 1)
            return dt.strftime("%Y-%m-00"), dt.strftime("%b %Y")
        except ValueError:
            pass
    # RFC-2822 (Google News RSS pubDate)
    try:
        dt = parsedate_to_datetime(s)
        return dt.strftime("%Y-%m-%d"), dt.strftime("%d %b %Y")
    except Exception:
        pass
    # Year only — keep ONLY the real year, NEVER invent "01 Jan"
    ym = re.fullmatch(r"(19|20)\d{2}", s)
    if ym:
        return f"{s}-00-00", s
    return "", s[:20]


def _clean_text(s: str) -> str:
    txt = html.unescape(s or "")
    txt = re.sub(r"<[^>]+>", " ", txt)
    return re.sub(r"\s+", " ", txt).strip()


async def search_arxiv(query: str, max_results: int = 8) -> List[dict]:
    url = (
        f"https://export.arxiv.org/api/query?search_query=all:{quote_plus(query)}"
        f"&start=0&max_results={max_results}&sortBy=relevance&sortOrder=descending"
    )
    items: List[dict] = []
    try:
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            resp = await client.get(url, headers={"User-Agent": "ScholarStudio/1.0"})
            if resp.status_code != 200:
                return []
            root = ET.fromstring(resp.text)
            ns = {"a": "http://www.w3.org/2005/Atom"}
            for entry in root.findall("a:entry", ns):
                eid = (entry.findtext("a:id", "", ns) or "").strip()
                title = _clean_text(entry.findtext("a:title", "", ns) or "")
                summary = _clean_text(entry.findtext("a:summary", "", ns) or "")
                published = (entry.findtext("a:published", "", ns) or "")[:10]
                updated = (entry.findtext("a:updated", "", ns) or "")[:10]
                sort_date, display_date = _format_full_date(published)
                upd_sort, upd_display = _format_full_date(updated)
                if upd_display and upd_display == display_date:
                    upd_display = ""
                effective_sort = upd_sort or sort_date
                authors = [
                    _clean_text(a.findtext("a:name", "", ns) or "")
                    for a in entry.findall("a:author", ns)
                ][:6]
                pdf_url = ""
                for ln in entry.findall("a:link", ns):
                    if ln.attrib.get("title") == "pdf" or ln.attrib.get("type") == "application/pdf":
                        pdf_url = ln.attrib.get("href", "")
                        break
                if not pdf_url and "/abs/" in eid:
                    pdf_url = eid.replace("/abs/", "/pdf/") + ".pdf"
                if pdf_url.startswith("http://"):
                    pdf_url = "https://" + pdf_url[7:]
                if not title:
                    continue
                items.append({
                    "id": eid.split("/")[-1] or title[:24],
                    "title": title,
                    "authors": ", ".join(authors),
                    "year": sort_date[:4] if sort_date else "",
                    "published": display_date,
                    "updated": upd_display,
                    "sort_date": effective_sort,
                    "venue": "arXiv Preprint",
                    "citations": None,
                    "abstract": summary[:420],
                    "url": eid,
                    "pdf_url": pdf_url,
                    "source": "arXiv",
                    "kind": "paper",
                })
    except Exception:
        return []
    return items


async def search_openalex(query: str, max_results: int = 8) -> List[dict]:
    url = (
        f"https://api.openalex.org/works?search={quote_plus(query)}"
        f"&per-page={max_results}&sort=relevance_score:desc"
    )
    items: List[dict] = []
    try:
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            resp = await client.get(url, headers={"User-Agent": "ScholarStudio/1.0 (mailto:research@example.com)"})
            if resp.status_code != 200:
                return []
            data = resp.json()
            for w in data.get("results", []):
                title = _clean_text(w.get("title") or "")
                if not title:
                    continue
                authors = [
                    _clean_text((a.get("author") or {}).get("display_name") or "")
                    for a in (w.get("authorships") or [])[:5]
                ]
                oa = w.get("open_access") or {}
                best = w.get("best_oa_location") or {}
                pdf_url = best.get("pdf_url") or oa.get("oa_url") or ""
                landing = w.get("doi") or best.get("landing_page_url") or w.get("id") or ""
                # Reconstruct short abstract from OpenAlex inverted index
                inv = w.get("abstract_inverted_index") or {}
                abstract = ""
                if isinstance(inv, dict) and inv:
                    pos_words: Dict[int, str] = {}
                    for word, positions in inv.items():
                        for p in positions:
                            pos_words[p] = word
                    abstract = " ".join(pos_words[k] for k in sorted(pos_words.keys())[:70])
                venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "OpenAlex"
                raw_pub = str(w.get("publication_date") or w.get("publication_year") or "")
                sort_date, display_date = _format_full_date(raw_pub)
                items.append({
                    "id": (w.get("id") or title)[:48].split("/")[-1],
                    "title": title,
                    "authors": ", ".join(a for a in authors if a),
                    "year": str(w.get("publication_year") or ""),
                    "published": display_date,
                    "sort_date": sort_date,
                    "venue": venue[:48],
                    "citations": int(w.get("cited_by_count") or 0),
                    "abstract": abstract[:420],
                    "url": landing,
                    "pdf_url": pdf_url if pdf_url.lower().endswith(".pdf") or "arxiv.org/pdf" in pdf_url.lower() else "",
                    "source": "OpenAlex",
                    "kind": "paper",
                })
    except Exception:
        return []
    return items


async def search_latest_news(query: str, max_results: int = 8) -> List[dict]:
    """Fetch fresh related research/tech news from Google News RSS + Hacker News Algolia."""
    gn_url = f"https://news.google.com/rss/search?q={quote_plus(query)}&hl=en-US&gl=US&ceid=US:en"
    hn_url = f"https://hn.algolia.com/api/v1/search_by_date?query={quote_plus(query)}&tags=story&hitsPerPage={max_results}"

    async def _fetch_gn() -> List[dict]:
        out: List[dict] = []
        try:
            async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
                r = await client.get(gn_url, headers={"User-Agent": "ScholarStudio/1.0"})
                if r.status_code != 200:
                    return []
                root = ET.fromstring(r.text)
                for item in root.findall(".//item")[:max_results]:
                    title = _clean_text(item.findtext("title", "") or "")
                    link = (item.findtext("link", "") or "").strip()
                    pub = _clean_text(item.findtext("pubDate", "") or "")
                    src = _clean_text(item.findtext("source", "") or "Google News")
                    if title and link:
                        sort_date, display_date = _format_full_date(pub)
                        out.append({
                            "id": f"gn_{hash(link) & 0xfffffff}",
                            "title": title,
                            "authors": src,
                            "year": sort_date[:4] if sort_date != "0000-00-00" else "",
                            "published": display_date,
                            "sort_date": sort_date,
                            "venue": src,
                            "citations": None,
                            "abstract": f"Latest news via {src}",
                            "url": link,
                            "pdf_url": "",
                            "source": "Google News",
                            "kind": "news",
                        })
        except Exception:
            return []
        return out

    async def _fetch_hn() -> List[dict]:
        out: List[dict] = []
        try:
            async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
                r = await client.get(hn_url)
                if r.status_code != 200:
                    return []
                for h in (r.json().get("hits") or [])[:max_results]:
                    title = _clean_text(h.get("title") or "")
                    url = h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}"
                    if not title:
                        continue
                    sort_date, display_date = _format_full_date(h.get("created_at") or "")
                    out.append({
                        "id": f"hn_{h.get('objectID')}",
                        "title": title,
                        "authors": h.get("author") or "",
                        "year": sort_date[:4] if sort_date else "",
                        "published": display_date,
                        "sort_date": sort_date,
                        "venue": "Hacker News",
                        "citations": int(h.get("points") or 0),
                        "abstract": f"{h.get('num_comments') or 0} comments · {h.get('points') or 0} points",
                        "url": url,
                        "pdf_url": "",
                        "source": "Hacker News",
                        "kind": "news",
                    })
        except Exception:
            return []
        return out

    gn, hn = await asyncio.gather(_fetch_gn(), _fetch_hn())
    # Deduplicate by lowercase title and sort latest -> oldest (only real dates)
    seen = set()
    merged: List[dict] = []
    for it in gn + hn:
        key = it["title"].lower()[:70]
        if key in seen:
            continue
        seen.add(key)
        merged.append(it)
    merged.sort(key=lambda x: x.get("sort_date") or "", reverse=True)
    return merged


async def search_github_repos(query: str, max_results: int = 15) -> List[dict]:
    """Fetch real top GitHub repositories related to the research topic (free public API)."""
    url = f"https://api.github.com/search/repositories?q={quote_plus(query)}&sort=stars&order=desc&per_page={max_results}"
    out: List[dict] = []
    try:
        async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
            r = await client.get(
                url,
                headers={"User-Agent": "ScholarStudio/2.0", "Accept": "application/vnd.github+json"},
            )
            if r.status_code != 200:
                return []
            for repo in (r.json().get("items") or [])[:max_results]:
                name = repo.get("full_name") or repo.get("name") or ""
                link = repo.get("html_url") or ""
                if not name or not link:
                    continue
                pub_iso, pub_disp = _format_full_date(repo.get("created_at") or "")
                upd_iso, upd_disp = _format_full_date(repo.get("pushed_at") or repo.get("updated_at") or "")
                if upd_disp and upd_disp == pub_disp:
                    upd_disp = ""
                lang = repo.get("language") or "Code"
                stars = int(repo.get("stargazers_count") or 0)
                desc = _clean_text(repo.get("description") or "")
                out.append({
                    "id": f"gh_{repo.get('id')}",
                    "title": name,
                    "authors": lang,
                    "year": (upd_iso or pub_iso)[:4] if (upd_iso or pub_iso) else "",
                    "published": pub_disp,
                    "updated": upd_disp,
                    "sort_date": upd_iso or pub_iso,
                    "venue": f"GitHub · {lang}",
                    "citations": stars,
                    "abstract": desc[:380] or f"Open-source {lang} repository with {stars:,} stars.",
                    "url": link,
                    "pdf_url": "",
                    "thumbnail_url": f"https://opengraph.githubassets.com/1/{name}",
                    "source": "GitHub",
                    "kind": "github",
                })
    except Exception:
        return []
    return out


async def search_youtube_videos(query: str, max_results: int = 12) -> List[dict]:
    """Fetch real related YouTube video links via public search page (no API key required).
    Falls back to direct YouTube search URL card if markup is unavailable — never fabricates videos.
    """
    search_url = f"https://www.youtube.com/results?search_query={quote_plus(query)}"
    out: List[dict] = []
    try:
        async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
            r = await client.get(
                search_url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
                    "Accept-Language": "en-US,en;q=0.9",
                },
            )
            if r.status_code == 200:
                m = re.search(r"var ytInitialData\s*=\s*(\{.*?\});</script>", r.text)
                if m:
                    import json as _json
                    data = _json.loads(m.group(1))
                    contents = (
                        data.get("contents", {})
                        .get("twoColumnSearchResultsRenderer", {})
                        .get("primaryContents", {})
                        .get("sectionListRenderer", {})
                        .get("contents", [])
                    )
                    seen_ids = set()
                    for sec in contents:
                        items = sec.get("itemSectionRenderer", {}).get("contents", [])
                        for it in items:
                            vr = it.get("videoRenderer")
                            if not vr:
                                continue
                            vid = vr.get("videoId") or ""
                            if not vid or vid in seen_ids:
                                continue
                            seen_ids.add(vid)
                            title_runs = (vr.get("title") or {}).get("runs") or []
                            title = "".join(x.get("text", "") for x in title_runs).strip()
                            if not title:
                                continue
                            owner_runs = (vr.get("ownerText") or {}).get("runs") or []
                            channel = "".join(x.get("text", "") for x in owner_runs).strip()
                            pub_text = (vr.get("publishedTimeText") or {}).get("simpleText") or ""
                            dur_text = (vr.get("lengthText") or {}).get("simpleText") or ""
                            view_text = (vr.get("viewCountText") or {}).get("simpleText") or ""
                            snip_runs = ((vr.get("detailedMetadataSnippets") or [{}])[0].get("snippetText") or {}).get("runs") or []
                            snip = "".join(x.get("text", "") for x in snip_runs).strip()
                            out.append({
                                "id": f"yt_{vid}",
                                "title": title,
                                "authors": channel,
                                "year": "",
                                "published": pub_text,
                                "updated": "",
                                "sort_date": "",
                                "venue": f"YouTube{f' · {dur_text}' if dur_text else ''}",
                                "citations": None,
                                "abstract": " · ".join(x for x in (view_text, snip) if x)[:360] or "Watch video on YouTube.",
                                "url": f"https://www.youtube.com/watch?v={vid}",
                                "pdf_url": "",
                                "thumbnail_url": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                                "source": "YouTube",
                                "kind": "youtube",
                            })
                            if len(out) >= max_results:
                                break
                        if len(out) >= max_results:
                            break
    except Exception:
        pass

    # Always guarantee at least a direct real YouTube search link (never fake video IDs)
    if not out:
        out.append({
            "id": f"yt_search_{abs(hash(query)) & 0xfffffff}",
            "title": f"YouTube Search: {query}",
            "authors": "YouTube",
            "year": "",
            "published": "",
            "updated": "",
            "sort_date": "",
            "venue": "YouTube Search",
            "citations": None,
            "abstract": f"Open real YouTube lectures, demos & tutorials for '{query}'.",
            "url": search_url,
            "pdf_url": "",
            "source": "YouTube",
            "kind": "youtube",
        })
    return out


async def gather_resources(query: str, min_total: int = 20) -> dict:
    """Pull real papers (arXiv + OpenAlex), latest news, GitHub repos & YouTube links concurrently."""
    clean_q = (query or "").strip() or "large language models"
    arxiv_res, oa_res, news_res, github_res, youtube_res = await asyncio.gather(
        search_arxiv(clean_q, max_results=45),
        search_openalex(clean_q, max_results=45),
        search_latest_news(clean_q, max_results=30),
        search_github_repos(clean_q, max_results=15),
        search_youtube_videos(clean_q, max_results=12),
    )

    seen_titles = set()
    papers: List[dict] = []
    for p in arxiv_res + oa_res:
        key = re.sub(r"[^a-z0-9]", "", p["title"].lower())[:55]
        if not key or key in seen_titles:
            continue
        seen_titles.add(key)
        papers.append(p)

    papers.sort(key=lambda x: x.get("sort_date") or "", reverse=True)
    news_res.sort(key=lambda x: x.get("sort_date") or "", reverse=True)
    github_res.sort(key=lambda x: x.get("citations") or 0, reverse=True)

    # Combine dated papers/news newest-first, followed by GitHub repos & YouTube videos
    dated_items = sorted(papers + news_res, key=lambda x: x.get("sort_date") or "", reverse=True)
    combined = dated_items + github_res + youtube_res

    source_counts: Dict[str, int] = {}
    for item in combined:
        src = item.get("source") or "Other"
        source_counts[src] = source_counts.get(src, 0) + 1

    return {
        "query": clean_q,
        "papers": papers,
        "news": news_res,
        "github": github_res,
        "youtube": youtube_res,
        "source_counts": source_counts,
        "total_resources": len(combined),
        "featured_resources": combined,
    }


async def lookup_dictionary_word(word: str) -> dict:
    clean = re.sub(r"[^A-Za-z\-]", "", (word or "").strip()).lower()
    if not clean:
        return {"word": word, "definition": "Invalid word.", "source": "none"}
    url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{quote_plus(clean)}"
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            r = await client.get(url)
            if r.status_code != 200:
                return {"word": clean, "definition": "No standard English dictionary entry found (likely a domain acronym or proper noun).", "source": "dictionaryapi"}
            entries = r.json()
            if isinstance(entries, list) and entries:
                meanings = entries[0].get("meanings") or []
                phonetic = entries[0].get("phonetic") or ""
                defs = []
                for m in meanings[:2]:
                    pos = m.get("partOfSpeech") or ""
                    for d in (m.get("definitions") or [])[:1]:
                        if d.get("definition"):
                            defs.append(f"({pos}) {d['definition']}" if pos else d["definition"])
                return {
                    "word": clean,
                    "phonetic": phonetic,
                    "definition": " | ".join(defs) or "Definition unavailable.",
                    "source": "dictionaryapi.dev",
                }
    except Exception:
        pass
    return {"word": clean, "definition": "Dictionary service temporarily unreachable.", "source": "error"}
