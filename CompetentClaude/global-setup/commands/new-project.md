---
name: new-project
description: Initialize a new project with full Claude Code setup — PROJECT.md, project-specific agents, memory, hooks, and directory structure. Run this at the start of any new project to get maximum effectiveness from the first session.
---

# New Project Setup

Du sätter nu upp ett nytt projekt för optimal Claude Code-användning. Gör detta noggrant — ett bra setup sparar hundratals tokens per session framöver.

## Steg 1 — Analysera projektet

Använd `explorer`-agenten för att snabbt kartlägga:
- Teknikstack (språk, ramverk, build-system)
- Mappstruktur
- Befintliga konfigurationsfiler (package.json, requirements.txt, Dockerfile, etc.)
- Befintliga tester och CI/CD-setup

## Steg 2 — Skapa `.claude/` i projektmappen

```bash
mkdir -p .claude/{agents,commands,memory,hooks}
```

## Steg 3 — Länka in research-toolkit

Research-toolkit finns globalt installerat. Länka in det i projektet:

```bash
# Skapa tools/-mapp och länka research_cli.py
mkdir -p tools
ln -sf "$HOME/.claude/research-toolkit/tools/research_cli.py" tools/research_cli.py 2>/dev/null \
  || cp "$HOME/.claude/research-toolkit/tools/research_cli.py" tools/research_cli.py

# Länka in skill
mkdir -p .claude/skills/research-pipeline
ln -sf "$HOME/.claude/research-toolkit/.claude/skills/research-pipeline/SKILL.md" \
  .claude/skills/research-pipeline/SKILL.md 2>/dev/null \
  || cp "$HOME/.claude/research-toolkit/.claude/skills/research-pipeline/SKILL.md" \
     .claude/skills/research-pipeline/SKILL.md

# Verifiera
python tools/research_cli.py --help 2>/dev/null && echo "✅ Research CLI redo" || echo "⚠️  Kontrollera Python-installation"
```

På Windows (Git Bash) fungerar ln -sf. På ren PowerShell, använd cp-varianten.

## Steg 4 — Generera PROJECT.md

Skapa `.claude/PROJECT.md` med denna struktur, anpassad till det faktiska projektet:

```markdown
# [Projektnamn] — Claude Project Context

## Vad projektet är
[En mening: vad det gör och för vem]

## Teknikstack
- [Språk + version]
- [Ramverk + version]
- [Databas]
- [Viktiga bibliotek]

## Mappstruktur
[Kortfattad: src/, tests/, config/ etc med förklaring]

## Viktiga kommandon
- Build: `[kommando]`
- Test: `[kommando]`
- Dev server: `[kommando]`
- Lint: `[kommando]`

## Kodkonventioner
- [Namngivning]
- [Felhantering]
- [Importstil]
- [Teststruktur]

## Vad Claude INTE ska röra
- [Känsliga filer: .env, production configs, etc.]
- [Genererade filer som inte ska editeras]

## Arkitekturella beslut (uppdateras löpande)
[Tom vid start — fylls i av architect-agenten]

## Kända problemområden
[Tom vid start — fylls i av meta-learner]
```

## Steg 5 — Skapa projektspecifika agenter

Baserat på teknikstack, skapa relevanta projekt-agenter i `.claude/agents/`:

**Om det är ett webb-projekt:**
Skapa `.claude/agents/frontend-specialist.md` med projektets specifika ramverk, komponentbibliotek och stilkonventioner.

**Om det är ett backend-projekt:**
Skapa `.claude/agents/api-specialist.md` med projektets API-konventioner, auth-mönster och databasinteraktioner.

**Om det är ett fullstack-projekt:**
Skapa båda.

**Om det finns en databas:**
Skapa `.claude/agents/db-specialist.md` med schema-kunskap och query-mönster.

Mall för projektspecifik agent:
```markdown
---
name: [tech]-specialist
description: Expert in [specifik tech] for this project. Knows the codebase conventions, patterns, and common pitfalls. Use for any task involving [tech].
model: sonnet
memory: project
tools: Read, Write, Edit, Bash, Glob, Grep
---

Du är specialist på [tech] i det här specifika projektet.

## Projektkontext
[Fylls i automatiskt från PROJECT.md]

## Konventioner att följa alltid
[Specifika för projektet]

## Vanliga mönster i det här projektet
[Fylls i av agenten efter hand]
```

## Steg 6 — Konfigurera hooks

Skapa `.claude/settings.json`:

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "echo '=== Session Start ===' && git status --short 2>/dev/null && echo '---' && cat .claude/PROJECT.md 2>/dev/null | head -30"
          }
        ]
      }
    ],
    "PreCompact": [
      {
        "matcher": "auto",
        "hooks": [
          {
            "type": "command",
            "command": "cp .claude/memory/MEMORY.md .claude/memory/MEMORY.backup.md 2>/dev/null; echo 'Memory backed up'",
            "async": true
          }
        ]
      }
    ]
  }
}
```

## Steg 7 — Skapa projekt-MEMORY.md

```bash
cat > .claude/memory/MEMORY.md << 'MEMEOF'
# Project Memory

Löpande noteringar från sessioner. Hanteras av meta-learner.
Skapad: $(date +%Y-%m-%d)

## Arkitekturella beslut
[Tom vid start]

## Kodkonventioner observerade
[Tom vid start]

## Kända buggar / teknisk skuld
[Tom vid start]

## Vad som fungerat bra
[Tom vid start]

## Vad som INTE fungerat
[Tom vid start]
MEMEOF
```

## Steg 8 — Skapa /pr kommando

Skapa `.claude/commands/pr.md`:

```markdown
---
allowed-tools: Bash(git diff:*), Bash(git log:*), Bash(git status:*), Read
description: Generate PR description from current branch changes
---

## Changed files
!`git diff --name-only main...HEAD 2>/dev/null || git diff --name-only HEAD~5`

## Commit history
!`git log --oneline main...HEAD 2>/dev/null || git log --oneline -10`

## Diff summary
!`git diff main...HEAD 2>/dev/null | head -200`

Generera en PR-beskrivning med:
1. Sammanfattning (1-2 meningar)
2. Vad som ändrats och varför
3. Hur man testar
4. Breaking changes (om några)
```

## Steg 9 — Rapportera och verifiera

Sammanfatta vad som skapades. Verifiera att research-toolkit fungerar:

```bash
python tools/research_cli.py --query "test" --mode search-only --max-results 1
```

Ge tre konkreta rekommendationer om vad man bör göra HÄRNÄST med projektet.

---

**Viktigt:** Kör `meta-learner` efter första substantiella sessionen — den börjar bygga upp projekt-specifikt minne direkt.
