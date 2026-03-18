# CompetentClaude

**A complete agent system for Claude Code** — subagents, persistent memory, continuous learning, and web research. Install once, benefit in every project.

[🇸🇪 Svenska](#svenska) · [🇩🇪 Deutsch](#deutsch) · [🇪🇸 Español](#español) · [🇫🇷 Français](#français) · [🇯🇵 日本語](#日本語)

---

## What it does

Claude Code is powerful out of the box. CompetentClaude makes it exceptional:

- **15 specialized agents** — each with the right model (Haiku/Sonnet/Opus), the right tools, and a focused purpose
- **Persistent memory** — agents learn from every session and carry knowledge forward
- **Continuous self-improvement** — a meta-learner runs during sessions, identifies what works, and writes lessons for both Claude and you
- **Web research pipeline** — Python scrapes and condenses the web; Claude synthesizes — at a fraction of the token cost
- **Project initialization** — `/new-project` sets up any codebase in seconds with context, agents, hooks, and memory

## Agents included

| Agent | Model | Purpose |
|---|---|---|
| `orchestrator` | Sonnet | Coordinates multi-step work across agents |
| `meta-learner` | Haiku | Learns during sessions, writes lessons |
| `task-router` | Haiku | Analyzes task, picks right agent + model |
| `explorer` | Haiku | Fast codebase mapping, no context pollution |
| `architect` | Opus | System design, tech choices, trade-offs |
| `implementer` | Sonnet | Writes and modifies code |
| `code-reviewer` | Sonnet | Reviews code, learns project patterns |
| `security-auditor` | Opus | Deep security analysis |
| `debugger` | Sonnet | Root cause analysis |
| `performance-analyst` | Sonnet | Bottleneck identification |
| `refactorer` | Sonnet | Technical debt, code quality |
| `test-writer` | Sonnet | Writes tests after implementation |
| `docs-writer` | Sonnet | README, comments, API docs |
| `git-manager` | Haiku | Commits, branch management |
| `researcher` | Sonnet | Web research via Python pipeline |

## Installation

### macOS / Linux / Git Bash (Windows)

```bash
git clone https://github.com/YOUR_USERNAME/CompetentClaude.git
cd CompetentClaude
chmod +x install.sh && ./install.sh
```

### Windows (PowerShell)

```powershell
git clone https://github.com/YOUR_USERNAME/CompetentClaude.git
cd CompetentClaude
.\install.ps1
```

If you get an execution policy error:
```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

The installer:
- Copies all agents, commands, and hooks to `~/.claude/`
- Installs the research toolkit globally
- Installs Python dependencies (`requests`, `beautifulsoup4`, `lxml`)
- Never overwrites your existing `lessons-learned.md` or `MEMORY.md`
- Backs up existing `CLAUDE.md` and `settings.json`

## First use

```bash
cd /your/project
claude
/new-project
```

`/new-project` will:
1. Map your codebase using the `explorer` agent
2. Generate a `PROJECT.md` with stack, conventions, and structure
3. Create project-specific specialist agents
4. Link the research toolkit into `tools/`
5. Set up session hooks and project memory

## Research pipeline

Three modes — choose based on how much you need:

```bash
# No LLM tokens — Python extracts key sentences
python tools/research_cli.py --query "your topic" --mode local-summary

# Python condenses, Claude synthesizes (recommended)
python tools/research_cli.py --query "your topic" --mode hybrid --max-results 10

# Just a source list
python tools/research_cli.py --query "your topic" --mode search-only
```

Token efficiency: 15 pages × 8,000 chars = 120,000 chars in context.  
With pipeline: condensed to ~12,000 chars. **10x fewer tokens sent to Claude.**

## How learning works

The `meta-learner` agent runs automatically during sessions at key moments:
- After unexpected results from a subagent
- When you switch approach mid-task
- At phase transitions (research → plan → implementation)
- Every ~30 minutes in long sessions

It writes to two places:
- `~/.claude/memory/MEMORY.md` — technical notes for Claude (auto-managed)
- `~/.claude/lessons-learned.md` — important findings for **you** to read and act on

## Requirements

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview) installed and authenticated
- Python 3.8+ (for research pipeline)
- Git Bash (Windows users, for hooks)

## Structure

```
CompetentClaude/
├── install.sh                     # macOS/Linux/Git Bash installer
├── install.ps1                    # Windows PowerShell installer
├── global-setup/                  # Installed to ~/.claude/
│   ├── CLAUDE.md                  # Global rules, routing, model selection
│   ├── settings.json              # Hooks: SessionStart + PreCompact
│   ├── lessons-learned.md         # Template — for you to read
│   ├── memory/MEMORY.md           # Template — Claude's running notes
│   ├── hooks/
│   │   ├── session-start.sh       # Git status + project context on start
│   │   └── pre-compact.sh         # Memory backup before compaction
│   ├── commands/
│   │   └── new-project.md         # /new-project command
│   └── agents/                    # 15 specialized agents
└── research-toolkit/              # Installed to ~/.claude/research-toolkit/
    ├── tools/research_cli.py      # Main research script
    ├── requirements.txt
    └── .claude/skills/
        └── research-pipeline/
            └── SKILL.md           # Auto-triggered by Claude
```

## License

MIT

---

## Svenska

**Ett komplett agentsystem för Claude Code** — subagenter, persistent minne, kontinuerligt lärande och webbresearch. Installera en gång, dra nytta av det i varje projekt.

### Vad det gör

- **15 specialiserade agenter** med rätt modell och rätt verktyg för varje uppgift
- **Persistent minne** — agenter lär sig mellan sessioner
- **Kontinuerlig självförbättring** — meta-learner identifierar vad som fungerar och skriver lärdomar för både Claude och dig
- **Webbresearch-pipeline** — Python skrapar och kondenserar, Claude syntetiserar — till en bråkdel av tokenkostnaden
- **Projektinitiering** — `/new-project` sätter upp vilken kodbas som helst på sekunder

### Installation

```bash
git clone https://github.com/YOUR_USERNAME/CompetentClaude.git
cd CompetentClaude
chmod +x install.sh && ./install.sh
```

Windows (Git Bash fungerar): kör `./install.sh` i Git Bash, eller `.\install.ps1` i PowerShell.

### Första användning

```bash
cd /ditt/projekt
claude
/new-project
```

---

## Deutsch

**Ein vollständiges Agentensystem für Claude Code** — Subagenten, persistentes Gedächtnis, kontinuierliches Lernen und Web-Recherche. Einmal installieren, in jedem Projekt profitieren.

### Was es macht

- **15 spezialisierte Agenten** mit dem richtigen Modell und den richtigen Werkzeugen
- **Persistentes Gedächtnis** — Agenten lernen zwischen Sitzungen
- **Kontinuierliche Selbstverbesserung** — der Meta-Learner identifiziert was funktioniert
- **Web-Recherche-Pipeline** — Python scrapt und verdichtet, Claude synthetisiert
- **Projektinitialisierung** — `/new-project` richtet jede Codebasis in Sekunden ein

### Installation

```bash
git clone https://github.com/YOUR_USERNAME/CompetentClaude.git
cd CompetentClaude
chmod +x install.sh && ./install.sh
```

### Erste Verwendung

```bash
cd /ihr/projekt
claude
/new-project
```

---

## Español

**Un sistema completo de agentes para Claude Code** — subagentes, memoria persistente, aprendizaje continuo e investigación web. Instala una vez, benefíciate en cada proyecto.

### Qué hace

- **15 agentes especializados** con el modelo correcto y las herramientas adecuadas
- **Memoria persistente** — los agentes aprenden entre sesiones
- **Mejora continua** — el meta-learner identifica qué funciona y escribe lecciones
- **Pipeline de investigación web** — Python extrae y condensa, Claude sintetiza
- **Inicialización de proyectos** — `/new-project` configura cualquier base de código en segundos

### Instalación

```bash
git clone https://github.com/YOUR_USERNAME/CompetentClaude.git
cd CompetentClaude
chmod +x install.sh && ./install.sh
```

### Primer uso

```bash
cd /tu/proyecto
claude
/new-project
```

---

## Français

**Un système d'agents complet pour Claude Code** — sous-agents, mémoire persistante, apprentissage continu et recherche web. Installez une fois, profitez-en dans chaque projet.

### Ce que ça fait

- **15 agents spécialisés** avec le bon modèle et les bons outils
- **Mémoire persistante** — les agents apprennent entre les sessions
- **Amélioration continue** — le meta-learner identifie ce qui fonctionne
- **Pipeline de recherche web** — Python extrait et condense, Claude synthétise
- **Initialisation de projet** — `/new-project` configure n'importe quelle base de code en secondes

### Installation

```bash
git clone https://github.com/YOUR_USERNAME/CompetentClaude.git
cd CompetentClaude
chmod +x install.sh && ./install.sh
```

### Première utilisation

```bash
cd /votre/projet
claude
/new-project
```

---

## 日本語

**Claude Code のための完全なエージェントシステム** — サブエージェント、永続的なメモリ、継続的な学習、ウェブリサーチ。一度インストールすれば、すべてのプロジェクトで活用できます。

### 機能

- **15の専門エージェント** — タスクに応じた適切なモデルとツール
- **永続的なメモリ** — エージェントはセッション間で学習
- **継続的な自己改善** — meta-learnerが効果的な手法を記録
- **ウェブリサーチパイプライン** — PythonがスクレイプしてClaude が統合
- **プロジェクト初期化** — `/new-project`で数秒でセットアップ完了

### インストール

```bash
git clone https://github.com/YOUR_USERNAME/CompetentClaude.git
cd CompetentClaude
chmod +x install.sh && ./install.sh
```

### 初回使用

```bash
cd /your/project
claude
/new-project
```
