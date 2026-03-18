---
name: research-pipeline
description: Use this skill whenever the user wants to research a topic, gather information from the web, look up recent developments, compare sources, or build a knowledge brief. Triggers on: "research", "look up", "find out about", "what's the latest on", "investigate", "gather info", "search for", "ta reda på", "researcha", "hitta info om", "undersök". Always use this skill before answering questions about current events, recent changes, or topics where fresh data matters.
---

# Research Pipeline Skill

## Verktyget

Projektet innehåller `tools/research_cli.py` — ett Python-script som hämtar, extraherar och kondenserar webbmaterial.

**Kontrollera att det finns:**
```bash
ls tools/research_cli.py
```

**Kontrollera beroenden:**
```bash
pip install -r requirements.txt --break-system-packages -q
```

## Välj rätt läge

### `search-only` — Bara källlista, inget LLM
Använd när: användaren bara vill ha en lista av relevanta sources, eller när du redan vet vad du letar efter.
```bash
python tools/research_cli.py --query "ÄMNE" --mode search-only --max-results 10
```

### `local-summary` — Python sammanfattar, inget LLM
Använd när: enkel faktainsamling, inga tokens ska användas för syntes, snabbt svar räcker.
```bash
python tools/research_cli.py --query "ÄMNE" --mode local-summary --max-results 6
```

### `hybrid` — Python kondenserar, Claude syntetiserar *(rekommenderat)*
Använd när: ämnet kräver analys, jämförelse av källor, eller strukturerad brief.
```bash
python tools/research_cli.py --query "ÄMNE" --mode hybrid --max-results 10 --top-n 6
```

Scriptet sparar ett kondenserat underlag i `tmp/research/`. Läs sedan filen och syntetisera:
```bash
# Kör research
python tools/research_cli.py --query "ÄMNE" --mode hybrid --output-dir tmp/research

# Hitta den genererade filen
ls tmp/research/*_for_claude.md

# Läs och analysera
# (Claude läser filen och skriver research brief)
```

## Argument-referens

| Argument | Beskrivning | Default |
|---|---|---|
| `--query` / `-q` | Sökfråga | *krävs* |
| `--mode` / `-m` | search-only / local-summary / hybrid | hybrid |
| `--max-results` / `-n` | Antal sökresultat | 8 |
| `--top-n` | Behåll topp-N mest relevanta | 0 (alla) |
| `--output-dir` / `-o` | Output-mapp | tmp/research |
| `--search-provider` | duckduckgo / brave | duckduckgo |
| `--max-chars-per-source` | Tecken per källa i hybrid-underlag | 2000 |
| `--delay` | Sekunder mellan sidanrop | 0.5 |
| `--no-cache` | Ignorera cache | false |
| `--print-prompt` | Skriv underlag till stdout | false |

## Beslutsstöd

```
Behövs färsk data? ──────────────────────────────── Ja → använd research_cli.py
                                                     Nej → svara direkt

Hur komplex analys?
  Enkel faktafråga → local-summary (--max-results 5)
  Aktuell händelse → hybrid (--max-results 8)
  Djup analys → hybrid (--max-results 12 --top-n 6)
  Bara sources → search-only

Vilken söktjänst?
  Standard → duckduckgo (ingen nyckel)
  Bättre kvalitet → brave (kräver BRAVE_API_KEY i miljön)
```

## Cache

Hämtade sidor cachas i `~/.claude/research_cache/` i 24 timmar.
Använd `--no-cache` för att tvinga färsk hämtning.

## Typiska kommandon Claude ska använda

```bash
# Snabb fakta
python tools/research_cli.py -q "vad är X" -m local-summary -n 5

# Aktuell händelse
python tools/research_cli.py -q "senaste nytt om X" -m hybrid -n 10

# Djup analys med filtrering
python tools/research_cli.py -q "X vs Y comparison 2025" -m hybrid -n 15 --top-n 7 --max-chars-per-source 3000

# Spara på specifik plats
python tools/research_cli.py -q "X" -m hybrid -o tmp/min-research
```
