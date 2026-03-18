#!/usr/bin/env python3
"""
research_cli.py — Claude Code Research Toolkit

Tre lägen:
  search-only    Hämtar och sparar källor, inget LLM
  local-summary  Python gör heuristisk sammanfattning, inget LLM
  hybrid         Python scrapar+kondenserar, Claude gör syntesen

Exempel:
  python tools/research_cli.py --query "EU AI Act 2025" --mode hybrid --max-results 8
  python tools/research_cli.py --query "SQLite WAL mode" --mode local-summary
  python tools/research_cli.py --query "React 19 features" --mode search-only --output-dir tmp/react19
"""

import argparse
import json
import os
import re
import sys
import time
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Optional
from urllib.parse import urlencode, urlparse

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("Saknar beroenden. Kör: pip install requests beautifulsoup4 lxml")
    sys.exit(1)


# ── Konfiguration ────────────────────────────────────────────────────────────

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "sv-SE,sv;q=0.9,en;q=0.8",
}

CACHE_DIR = Path.home() / ".claude" / "research_cache"
CACHE_TTL_HOURS = 24

NOISE_TAGS = ["nav", "header", "footer", "aside", "script", "style",
              "noscript", "iframe", "form", "button", "cookie"]

SENTENCE_SPLIT = re.compile(r'(?<=[.!?])\s+')


# ── Cache ────────────────────────────────────────────────────────────────────

def cache_key(url: str) -> str:
    return hashlib.md5(url.encode()).hexdigest()


def cache_get(url: str) -> Optional[str]:
    if not CACHE_DIR.exists():
        return None
    path = CACHE_DIR / f"{cache_key(url)}.json"
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    age_hours = (time.time() - data["ts"]) / 3600
    if age_hours > CACHE_TTL_HOURS:
        return None
    return data["content"]


def cache_set(url: str, content: str):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = CACHE_DIR / f"{cache_key(url)}.json"
    path.write_text(json.dumps({"ts": time.time(), "url": url, "content": content}))


# ── Sökning ──────────────────────────────────────────────────────────────────

def search_duckduckgo(query: str, max_results: int = 10) -> list[dict]:
    """Söker via DuckDuckGo HTML-endpoint (ingen API-nyckel krävs)."""
    url = "https://html.duckduckgo.com/html/"
    params = {"q": query, "kl": "se-sv"}
    try:
        resp = requests.post(url, data=params, headers=DEFAULT_HEADERS, timeout=10)
        resp.raise_for_status()
    except Exception as e:
        print(f"[sök] Fel: {e}", file=sys.stderr)
        return []

    soup = BeautifulSoup(resp.text, "lxml")
    results = []
    for r in soup.select(".result"):
        title_el = r.select_one(".result__title a")
        snippet_el = r.select_one(".result__snippet")
        if not title_el:
            continue
        href = title_el.get("href", "")
        # DuckDuckGo linkar ibland via redirect — extrahera riktig URL
        if "uddg=" in href:
            from urllib.parse import parse_qs
            qs = parse_qs(urlparse(href).query)
            href = qs.get("uddg", [href])[0]
        results.append({
            "title": title_el.get_text(strip=True),
            "url": href,
            "snippet": snippet_el.get_text(strip=True) if snippet_el else "",
        })
        if len(results) >= max_results:
            break
    return results


def search_brave(query: str, max_results: int = 10, api_key: str = "") -> list[dict]:
    """Brave Search API (kräver BRAVE_API_KEY i miljön)."""
    key = api_key or os.environ.get("BRAVE_API_KEY", "")
    if not key:
        return []
    url = "https://api.search.brave.com/res/v1/web/search"
    headers = {**DEFAULT_HEADERS, "Accept": "application/json", "X-Subscription-Token": key}
    try:
        resp = requests.get(url, params={"q": query, "count": max_results},
                            headers=headers, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        return [
            {"title": r["title"], "url": r["url"], "snippet": r.get("description", "")}
            for r in data.get("web", {}).get("results", [])
        ]
    except Exception as e:
        print(f"[brave] Fel: {e}", file=sys.stderr)
        return []


def get_search_results(query: str, max_results: int, provider: str) -> list[dict]:
    if provider == "brave":
        results = search_brave(query, max_results)
        if not results:
            print("[sök] Brave misslyckades, faller tillbaka på DuckDuckGo", file=sys.stderr)
            results = search_duckduckgo(query, max_results)
    else:
        results = search_duckduckgo(query, max_results)
    print(f"[sök] Hittade {len(results)} resultat", file=sys.stderr)
    return results


# ── Hämtning & extraktion ────────────────────────────────────────────────────

def fetch_page(url: str, use_cache: bool = True) -> Optional[str]:
    cached = cache_get(url) if use_cache else None
    if cached:
        return cached
    try:
        resp = requests.get(url, headers=DEFAULT_HEADERS, timeout=12)
        resp.raise_for_status()
        content = resp.text
        if use_cache:
            cache_set(url, content)
        return content
    except Exception as e:
        print(f"[hämta] {url[:60]}... — {e}", file=sys.stderr)
        return None


def extract_text(html: str, url: str = "") -> str:
    soup = BeautifulSoup(html, "lxml")
    # Ta bort brus
    for tag in soup(NOISE_TAGS):
        tag.decompose()
    # Prioritera article/main om det finns
    main = soup.find("article") or soup.find("main") or soup.find("body")
    if not main:
        return ""
    text = main.get_text(separator="\n", strip=True)
    # Rensa tomrader
    lines = [l.strip() for l in text.splitlines() if len(l.strip()) > 40]
    return "\n".join(lines)


def score_relevance(text: str, query: str) -> float:
    """Enkel relevansscore baserat på nyckelord."""
    words = set(query.lower().split())
    text_lower = text.lower()
    hits = sum(1 for w in words if w in text_lower)
    return hits / max(len(words), 1)


# ── Lokal sammanfattning (inget LLM) ─────────────────────────────────────────

def local_summarize(text: str, query: str, max_sentences: int = 8) -> str:
    """
    Heuristisk extraktiv sammanfattning:
    1. Dela upp i meningar
    2. Poängsätt efter nyckelordsträffar + position
    3. Returnera topp-N meningar i originalordning
    """
    sentences = SENTENCE_SPLIT.split(text)
    if not sentences:
        return text[:1000]

    words = set(query.lower().split())
    scored = []
    for i, sent in enumerate(sentences):
        if len(sent) < 30:
            continue
        sent_lower = sent.lower()
        kw_score = sum(1 for w in words if w in sent_lower)
        position_bonus = 1.5 if i < 5 else 1.0  # Första meningarna väger mer
        scored.append((kw_score * position_bonus, i, sent))

    scored.sort(key=lambda x: (-x[0], x[1]))
    top = sorted(scored[:max_sentences], key=lambda x: x[1])  # Behåll originalordning
    return " ".join(s[2] for s in top)


def build_local_report(sources: list[dict], query: str) -> str:
    """Bygger en komplett textrapport utan LLM."""
    lines = [f"# Research: {query}", f"*{datetime.now().strftime('%Y-%m-%d %H:%M')}*", ""]
    lines.append("## Källor\n")
    for i, s in enumerate(sources, 1):
        lines.append(f"{i}. [{s['title']}]({s['url']})")
    lines.append("\n## Extraktiv sammanfattning per källa\n")
    for s in sources:
        if s.get("extracted_text"):
            summary = local_summarize(s["extracted_text"], query)
            lines.append(f"### {s['title']}")
            lines.append(f"*{s['url']}*\n")
            lines.append(summary)
            lines.append("")
    return "\n".join(lines)


# ── Hybrid: kondensering för LLM ─────────────────────────────────────────────

def build_condensed_prompt(sources: list[dict], query: str, max_chars_per_source: int = 2000) -> str:
    """
    Bygger ett komprimerat underlag för Claude att syntetisera.
    Varje källa kondenseras till max_chars_per_source tecken.
    """
    parts = [
        f"Du är en research-assistent. Nedan finns material från {len(sources)} källori "
        f"om: **{query}**\n\n"
        f"Syntetisera till en välstrukturerad research brief på svenska med:\n"
        f"- Sammanfattning (3–5 meningar)\n"
        f"- Viktigaste insikter (punktlista)\n"
        f"- Motstridigheter eller osäkerheter om sådana finns\n"
        f"- Rekommenderade nästa steg för djupare research\n\n"
        f"--- KÄLLMATERIAL ---\n"
    ]
    for i, s in enumerate(sources, 1):
        text = s.get("extracted_text", s.get("snippet", ""))[:max_chars_per_source]
        parts.append(f"\n[Källa {i}] {s['title']}\nURL: {s['url']}\n{text}\n")
    parts.append("\n--- SLUT PÅ KÄLLMATERIAL ---\n\nSkriv research briefen nu:")
    return "".join(parts)


# ── Output ───────────────────────────────────────────────────────────────────

def save_results(output_dir: Path, query: str, sources: list[dict],
                 mode: str, condensed_prompt: str = ""):
    output_dir.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r'[^\w\s-]', '', query.lower())[:40].strip().replace(' ', '-')
    ts = datetime.now().strftime("%Y%m%d_%H%M")
    base = output_dir / f"{ts}_{slug}"

    # Alltid: spara rådata
    meta_path = Path(f"{base}_meta.json")
    meta_path.write_text(json.dumps({
        "query": query, "mode": mode, "timestamp": ts,
        "sources": [{"title": s["title"], "url": s["url"], "snippet": s["snippet"]}
                    for s in sources]
    }, ensure_ascii=False, indent=2))

    # Lokal rapport (search-only + local-summary)
    if mode in ("search-only", "local-summary"):
        report = build_local_report(sources, query)
        report_path = Path(f"{base}_report.md")
        report_path.write_text(report, encoding="utf-8")
        print(f"\n📄 Rapport: {report_path}")

    # Hybrid: spara kondenserat prompt-underlag
    if mode == "hybrid" and condensed_prompt:
        prompt_path = Path(f"{base}_for_claude.md")
        prompt_path.write_text(condensed_prompt, encoding="utf-8")
        print(f"\n📋 Underlag för Claude: {prompt_path}")
        print("\n" + "="*60)
        print("NÄSTA STEG: Be Claude analysera underlaget:")
        print(f'  "Analysera {prompt_path} och skriv en research brief om: {query}"')
        print("="*60)

    print(f"📁 Metadata: {meta_path}")
    return base


# ── Huvudflöde ────────────────────────────────────────────────────────────────

def run(args):
    print(f"\n🔍 Research: '{args.query}' | Läge: {args.mode} | Källor: {args.max_results}\n")

    # 1. Sök
    sources = get_search_results(args.query, args.max_results, args.search_provider)
    if not sources:
        print("Inga sökresultat. Kontrollera nätverksåtkomst.", file=sys.stderr)
        sys.exit(1)

    # 2. Hämta sidor (hoppa över för search-only)
    if args.mode != "search-only":
        for i, source in enumerate(sources):
            print(f"[{i+1}/{len(sources)}] Hämtar: {source['url'][:70]}...", file=sys.stderr)
            html = fetch_page(source["url"], use_cache=not args.no_cache)
            if html:
                text = extract_text(html, source["url"])
                source["extracted_text"] = text
                source["relevance"] = score_relevance(text, args.query)
            else:
                source["extracted_text"] = source.get("snippet", "")
                source["relevance"] = 0.0
            time.sleep(args.delay)

        # Sortera efter relevans
        sources.sort(key=lambda x: -x.get("relevance", 0))
        if args.top_n:
            sources = sources[:args.top_n]
            print(f"[filter] Behåller topp {args.top_n} mest relevanta källor", file=sys.stderr)

    # 3. Bygg output
    condensed = ""
    if args.mode == "hybrid":
        condensed = build_condensed_prompt(sources, args.query, args.max_chars_per_source)
        # Skriv ut kondenserat underlag direkt till stdout om --print-prompt
        if args.print_prompt:
            print("\n" + condensed)
            return

    output_dir = Path(args.output_dir)
    save_results(output_dir, args.query, sources, args.mode, condensed)

    # Statistik
    total_chars = sum(len(s.get("extracted_text", "")) for s in sources)
    condensed_chars = len(condensed)
    print(f"\n📊 Statistik:")
    print(f"   Råtext hämtad:   {total_chars:,} tecken")
    if condensed_chars:
        ratio = total_chars / max(condensed_chars, 1)
        print(f"   Underlag Claude: {condensed_chars:,} tecken ({ratio:.1f}x komprimering)")
    print(f"   Antal källor:    {len(sources)}")


# ── CLI-definition ────────────────────────────────────────────────────────────

def main():
    p = argparse.ArgumentParser(
        description="Research CLI — hämtar och kondenserar information för Claude",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Lägen:
  search-only    Hämtar enbart källlista + snippets, inget LLM-underlag
  local-summary  Python extraherar nyckelmeningar utan LLM
  hybrid         Python kondenserar, Claude gör syntesen (rekommenderat)

Exempel:
  python tools/research_cli.py --query "EU AI Act 2025" --mode hybrid
  python tools/research_cli.py --query "Python asyncio patterns" --mode local-summary --max-results 5
  python tools/research_cli.py --query "React 19" --mode search-only --output-dir tmp/react
  python tools/research_cli.py --query "LLM context window techniques" --mode hybrid --max-results 12 --top-n 6
        """,
    )
    p.add_argument("--query", "-q", required=True, help="Sökfråga / ämne")
    p.add_argument("--mode", "-m", choices=["search-only", "local-summary", "hybrid"],
                   default="hybrid", help="Körläge (default: hybrid)")
    p.add_argument("--max-results", "-n", type=int, default=8,
                   help="Max antal sökresultat att hämta (default: 8)")
    p.add_argument("--top-n", type=int, default=0,
                   help="Behåll bara topp-N mest relevanta efter hämtning (0 = alla)")
    p.add_argument("--output-dir", "-o", default="tmp/research",
                   help="Mapp för output (default: tmp/research)")
    p.add_argument("--search-provider", choices=["duckduckgo", "brave"], default="duckduckgo",
                   help="Söktjänst (default: duckduckgo, brave kräver BRAVE_API_KEY)")
    p.add_argument("--max-chars-per-source", type=int, default=2000,
                   help="Max tecken per källa i hybrid-underlaget (default: 2000)")
    p.add_argument("--delay", type=float, default=0.5,
                   help="Sekunder mellan hämtningar (default: 0.5)")
    p.add_argument("--no-cache", action="store_true",
                   help="Ignorera cache, hämta alltid färskt")
    p.add_argument("--print-prompt", action="store_true",
                   help="Skriv ut hybrid-underlaget till stdout (för pipe till Claude)")
    p.add_argument("--language", default="sv",
                   help="Språk för sammanfattning (default: sv)")

    args = p.parse_args()
    run(args)


if __name__ == "__main__":
    main()
