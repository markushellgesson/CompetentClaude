# Research Toolkit

Python-pipeline som hämtar, extraherar och kondenserar webbinnehåll — minimerar token-kostnader genom att Python gör "dumjobbet" och bara det komprimerade underlaget skickas till Claude.

## Installation

```bash
pip install -r requirements.txt
```

## Tre lägen

| Läge | Vad Python gör | LLM-tokens | När |
|---|---|---|---|
| `search-only` | Hämtar källlista + snippets | 0 | Bara orientering |
| `local-summary` | Hämtar + extraherar nyckelmeningar | 0 | Enkel faktafråga |
| `hybrid` | Hämtar + kondenserar → underlag för Claude | Ja, för syntes | Analys, jämförelser |

## Snabbstart

```bash
# Hybrid — rekommenderat för analys
python tools/research_cli.py --query "EU AI Act 2025" --mode hybrid

# Lokal sammanfattning — inga tokens
python tools/research_cli.py --query "vad är WAL mode i SQLite" --mode local-summary --max-results 5

# Bara källlista
python tools/research_cli.py --query "React 19 features" --mode search-only --max-results 10

# Avancerat: fler källor, filtrera topp-6
python tools/research_cli.py --query "LLM context management techniques" \
  --mode hybrid --max-results 15 --top-n 6 --max-chars-per-source 3000
```

## Integration med Claude Code

Lägg toolkit i ditt projekt. Claude Code läser:
- `CLAUDE.md` — när och hur scriptet ska användas
- `.claude/skills/research-pipeline/SKILL.md` — detaljerade instruktioner

Lägg sedan `agents/researcher.md` i `~/.claude/agents/` för global tillgång.

Claude aktiverar automatiskt research-pipelinen när du frågar om aktuella ämnen.

## Söktjänster

**DuckDuckGo** (standard) — ingen API-nyckel, fungerar direkt.

**Brave Search** — bättre kvalitet:
```bash
export BRAVE_API_KEY="ditt-nyckel"
python tools/research_cli.py -q "ÄMNE" -m hybrid --search-provider brave
```

## Output

Sparas i `tmp/research/` (gitignorerat):
- `*_meta.json` — källmetadata och URLs
- `*_report.md` — lokal rapport (local-summary/search-only)
- `*_for_claude.md` — kondenserat underlag (hybrid)

## Cache

Hämtade sidor cachas 24h i `~/.claude/research_cache/`.
Tvinga färsk hämtning: `--no-cache`

## Token-effektivitet

Utan pipeline: 15 webbsidor × ~8,000 tecken = 120,000 tecken i main context.
Med pipeline: 6 källors topp-innehåll × 2,000 tecken = 12,000 tecken.
**10x färre tokens** skickas till Claude, med bibehållen kvalitet.
