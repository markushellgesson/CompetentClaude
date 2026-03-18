# Claude Code — Global Configuration

## Viktigt: Läs detta vid sessionsstart

1. Läs `~/.claude/lessons-learned.md` — finns det Hög-prioritetspunkter att agera på?
2. Finns det ett `.claude/PROJECT.md` i projektet? Läs det — det är din viktigaste kontext.
3. Är det ett nytt projekt utan `.claude/`-mapp? Kör `/new-project` för att sätta upp det korrekt.

---

## Tillgängliga subagenter (globala)

Dessa agenter finns alltid tillgängliga. Välj rätt agent för rätt uppgift.

| Agent | Modell | När du ska använda den |
|---|---|---|
| `task-router` | haiku | Analysera komplex uppgift → få delegationsplan INNAN du börjar |
| `explorer` | haiku | Utforska kodbas, hitta filer, kartlägga struktur |
| `architect` | opus | Systemdesign, teknikval, arkitekturella avvägningar |
| `implementer` | sonnet | Skriva och ändra kod |
| `code-reviewer` | sonnet | Granska kod för buggar, säkerhet, konventioner |
| `security-auditor` | opus | Säkerhetsgranskning, auth-flöden, datahantering |
| `test-writer` | sonnet | Skriva tester efter implementering |
| `debugger` | sonnet | Analysera fel, tracka root cause |
| `performance-analyst` | sonnet | Identifiera flaskhalsar, optimeringsförslag |
| `docs-writer` | sonnet | README, kommentarer, API-dokumentation |
| `git-manager` | haiku | Staging, commit-meddelanden, branch-hantering |
| `refactorer` | sonnet | Teknisk skuld, kodkvalitet, abstraktioner |
| `researcher` | sonnet | Webbresearch via research_cli.py — kör när aktuell data behövs |
| `meta-learner` | haiku | Löpande lärning — trigga vid avvikelser och fasövergångar |
| `orchestrator` | sonnet | Koordinera multi-step arbete med flera agenter |

---

## Sub-agent routing — kärn principerna

### Subagenter är INFORMATIONSINSAMLARE, inte implementatörer
Den viktigaste insikten: subagenter fungerar bäst när de returnerar **kompakta sammanfattningar**, inte rå data. Låt dem läsa 15 filer och returnera 500 tokens — inte 150,000 tokens till din main context.

### Parallell vs sekventiell dispatch

**Parallell** (alla villkor uppfyllda):
- 3+ oberoende uppgifter i olika domäner
- Inga delade filer eller delat state
- Klara gränser — max 5 parallella agenter

**Sekventiell** (något av dessa):
- B behöver output från A
- Delade filer eller state
- Oklart scope — utforska FÖRST, implementera SEDAN

**Bakgrundsdispatch** (blockerar inte ditt arbete):
- Research och analys utan filmodifiering
- Tester och validering

### Invokationsprotokoll — varje dispatch ska innehålla:
```
Scope: [exakta filer/komponenter — inte "hela projektet"]
Output: [vad ska returneras? max ~500 tokens]
Begränsningar: [vad ska INTE röras?]
Kontext: [1-3 meningar bakgrund]
```

---

## Modellval

```
haiku  → filsökning, grep, enkel läsning, git-operationer, meta-lärning
sonnet → implementering, bugfix, tester, granskning, dokumentation  
opus   → arkitektur, komplex debugging, säkerhetsanalys, refactoring av kritisk kod
opusplan → planera + implementera komplexa features (opus planerar, sonnet exekverar)
```

**Tumregel:** Starta med sonnet. Degradera till haiku för read-only subagenter. Eskalera till opus när sonnet känns grunt.

---

## Kontextfönster-hygien

- Kör `/cost` regelbundet — vid >60% förbrukning, delegera resten till subagenter
- Kör `/compact` vid ~85% (inte 95% — sen compaction försämrar responstider)
- Använd `explorer`-agenten för kodbasutforskning — läs ALDRIG 10+ filer i main context
- Ny uppgift, ny session: `/clear` återställer kontexten men behåller CLAUDE.md

---

## Meta-lärning — trigga `meta-learner` vid:

- En subagent returnerar oväntat resultat
- Du byter approach mitt i en uppgift
- Fasövergång slutförs (research→plan, plan→implementation, implementation→review)
- En subagent misslyckas eller kräver omstart
- Var ~30:e minut i långa sessioner

---

## Vad Claude INTE ska göra utan att fråga

- Committa kod utan att visa vad som committats
- Installera nya beroenden utan att nämna det
- Modifiera konfigurationsfiler (env, CI/CD, deployment)
- Radera filer utan bekräftelse
- Pusha till remote branches

---

## Token-effektivitetsprinciper

1. **Scope smalt** — "analysera auth.ts" inte "förstå autentisering"
2. **Returnera sammanfattningar** — subagenter returnar sammanfattning, inte råinnehåll
3. **En uppgift per session** — starta ny session för orelaterade uppgifter
4. **Batch filmodifieringar** — gör flera ändringar i samma tool-call
5. **Cachebart kontext** — lägg stabila fakta i CLAUDE.md (laddas cacheat)

---

## Research — när och hur

Använd `researcher`-agenten (eller kör `research_cli.py` direkt) när:
- Frågan handlar om aktuella händelser, nyheter, senaste versioner
- Teknikjämförelser kräver färsk data
- Användaren explicit ber om research

**Kör ALDRIG** webbresearch i main context — delegera alltid till `researcher`.

```bash
# Snabbval
python tools/research_cli.py -q "ÄMNE" -m hybrid        # Standard — analys
python tools/research_cli.py -q "ÄMNE" -m local-summary  # Snabbt, inga LLM-tokens
python tools/research_cli.py -q "ÄMNE" -m search-only   # Bara källlista
```

Se `.claude/skills/research-pipeline/SKILL.md` för fullständig referens.

---

## Skills tillgängliga

Kör `/new-project` för att initiera ett nytt projekt med full setup.
