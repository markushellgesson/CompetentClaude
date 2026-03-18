# Research Toolkit — Project Context

## Vad det här projektet är

Python-baserat research-pipeline för att hämta, extrahera och kondensera webbinnehåll till LLM-underlag. Minimerar token-kostnader genom att låta Python göra "dumjobbet" och bara skicka komprimerat underlag till Claude.

## Snabbreferens

```bash
# Hybrid (rekommenderat) — Python kondenserar, Claude syntetiserar
python tools/research_cli.py --query "ÄMNE" --mode hybrid --max-results 10

# Lokal sammanfattning — inga LLM-tokens
python tools/research_cli.py --query "ÄMNE" --mode local-summary --max-results 6

# Bara källlista
python tools/research_cli.py --query "ÄMNE" --mode search-only
```

## Viktiga filer

```
tools/research_cli.py          ← Huvud-script
.claude/skills/research-pipeline/SKILL.md  ← Skill-instruktioner för Claude
requirements.txt               ← pip-beroenden
tmp/research/                  ← Output hamnar här (gitignorerat)
~/.claude/research_cache/      ← Cache 24h
```

## När Claude ska använda research_cli.py

Använd scriptet (via `researcher`-agenten eller direkt) när:
- Användaren frågar om aktuella händelser, nyheter eller "senaste nytt"
- Frågan handlar om teknik/verktyg som kan ha uppdaterats nyligen
- Jämförelse av alternativ kräver aktuella fakta
- Användaren explicit ber om research

**Använd INTE** scriptet för:
- Frågor om välkänd, stabil fakta som inte ändras
- Frågor Claude redan kan besvara välkänt
- Enkel kodhjälp utan research-behov

## Lägesbeslut

```
Komplex analys / aktuell händelse  →  hybrid (--max-results 8–12, --top-n 5–7)
Enkel faktafråga                   →  local-summary (--max-results 5)
Bara orientering                   →  search-only (--max-results 10)
```

## Installera beroenden

```bash
pip install -r requirements.txt --break-system-packages
```

## Söktjänster

- DuckDuckGo: inget API-nyckel, standard
- Brave Search: bättre kvalitet, kräver `BRAVE_API_KEY` i miljön

## Output-filer

Scriptet genererar i `tmp/research/`:
- `*_meta.json` — källmetadata
- `*_report.md` — lokal rapport (search-only/local-summary)
- `*_for_claude.md` — kondenserat underlag för Claude (hybrid)
