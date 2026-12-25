# Hermes Dojo

![demo](https://img.shields.io/badge/demo_run-28_sessions%2C_7_skills_created-c9a227)
![storage](https://img.shields.io/badge/storage_layout-checked_on_Hermes_v1.1.1-121212)
[![tests](https://github.com/Yonkoo11/hermes-dojo/actions/workflows/tests.yml/badge.svg)](https://github.com/Yonkoo11/hermes-dojo/actions/workflows/tests.yml)
![license](https://img.shields.io/badge/license-MIT-121212)

**Your agent, getting better while you sleep.**

<img src="assets/readme/hero.png" width="100%" alt="The Hermes Dojo landing page: headline, and a terminal showing the bundled demo run">

| The loop: monitor, analyze, fix, evolve, report | The bundled demo's curve. Scripted, not a live agent |
|---|---|
| <img src="assets/readme/loop.png" width="100%" alt="Five steps of the feedback loop and a without/with comparison"> | <img src="assets/readme/results.png" width="100%" alt="Bars from 34.2% on day 1 to 57.1% on day 5, labelled scripted 5-day demo"> |

Hermes Dojo is a self-improvement system for [Hermes Agent](https://github.com/NousResearch/hermes-agent) that watches how your agent performs, finds its weakest skills, fixes them with self-evolution, and shows you the results.

## The Problem

Your AI agent makes the same mistakes every day. You correct it, it forgets next session. Skills exist but nobody knows which ones work well and which ones silently fail. Self-evolution exists but nobody uses it because there's no signal about WHAT to evolve.

## The Solution

Dojo closes the feedback loop:

```
measure → identify weakness → evolve → measure again → report
```

It turns "the agent that grows with you" from a tagline into reality.

## How It Works

### 1. Performance Monitor
Reads your agent's session logs from `state.db`. Identifies failures: tool errors, retry loops, user corrections ("no, I meant..."), explicit complaints. Tracks per-skill success rates.

### 2. Weakness Analyzer
Categorizes root causes and ranks improvement opportunities:
- "web_extract fails 100% of the time. Root cause: no retry logic for timeouts"
- "No skill exists for CSV parsing, but user asked for it 5 times"

### 3. Auto-Fixer
For each weakness:
- Skill exists but fails → patch it with targeted error handling
- No skill exists → create one based on session patterns
- Run self-evolution (GEPA) on weak skills for measurable improvement

### 4. Reports
Generates reports for CLI or Telegram delivery with deltas, sparklines, and actionable summaries.

### 5. Learning Curve
Stores daily metrics. Shows improvement over days/weeks. Proof that the agent is actually growing.

## Quick Start

```bash
# Install as a Hermes skill
git clone https://github.com/Yonkoo11/hermes-dojo.git
cd hermes-dojo
./install.sh

# Seed demo data (optional, for testing)
cd ~/.hermes/skills/hermes-dojo/scripts
python3 seed_demo_data.py --days 7

# Run the full pipeline
python3 demo.py --reset
```

> **Heads up:** the seed and demo scripts write to whatever `HERMES_HOME` points at
> (default `~/.hermes`). Seeding adds 28 fake sessions to `state.db`, and the demo writes
> 7 new skill folders into `skills/`. `--reset` removes the fake sessions, not the skills.
> To try it without touching your real agent, use the throwaway run below.

## Verify it yourself in 10 seconds

No Hermes install, no API key, no network. Python 3.10+ standard library only. Every line
below was run before it was written here; the expected results are in the comments.

```bash
git clone https://github.com/Yonkoo11/hermes-dojo.git && cd hermes-dojo
export HERMES_HOME="$(mktemp -d)"            # throwaway folder, your real agent is untouched
python3 scripts/seed_demo_data.py --days 7   # → Seeded 28 sessions with 223 messages over 7 days.
python3 scripts/monitor.py                   # → Sessions analyzed: 28, Total tool calls: 70, Overall success: 57.1%
python3 scripts/demo.py                      # → 7 new skills to create ... Dojo cycle complete. 7 improvements applied.
ls "$HERMES_HOME/skills"                     # → the 7 new skills, plus hermes-dojo (its own metrics folder)
```

This proves the pipeline runs end to end (read sessions, rank failures, write skills, report)
on generated data. It does not prove the created skills make a real agent better; see the
table further down.

## Commands (via Hermes Agent)

| Command | What it does |
|---------|-------------|
| `/hermes-dojo analyze` | Analyze recent sessions for failures |
| `/hermes-dojo improve` | Fix weakest skills + run self-evolution |
| `/hermes-dojo report` | Generate improvement report |
| `/hermes-dojo history` | Show learning curve over time |
| `/hermes-dojo auto` | Set up overnight cron (analyze + improve + report) |

## Project layout

```
hermes-dojo/
├── SKILL.md              # Main orchestrator (Hermes skill format)
├── scripts/
│   ├── monitor.py        # Reads session SQLite, computes metrics
│   ├── analyzer.py       # Categorizes failures, ranks weaknesses
│   ├── fixer.py          # Patches skills, creates new ones, runs evolution
│   ├── reporter.py       # Generates CLI/Telegram reports
│   ├── tracker.py        # Stores/retrieves learning curve data
│   ├── seed_demo_data.py # Demo data generator
│   └── demo.py           # Full pipeline demo runner
├── tests/                # 5 checks, standard library only
├── tools/
│   └── readme-images.cjs # Rebuilds the README pictures from the landing page
├── references/
│   └── failure_patterns.md
└── data/
    └── metrics.json      # Historical performance data (created on first run, not in the repo)
```

## Hermes Features Used

| Feature | How Dojo Uses It |
|---------|-----------------|
| Skills system | Dojo IS a skill; it creates/patches other skills |
| Self-evolution (GEPA) | Evolves weak skills via DSPy optimization |
| Session search | Reads past sessions to identify failure patterns |
| Cron scheduler | Runs overnight improvement cycle |
| Multi-platform | Morning report on Telegram |
| skill_manage | Creates and patches skills programmatically |

## Requirements

- [Hermes Agent](https://github.com/NousResearch/hermes-agent) v0.2.0+ (built on v0.2; session tables re-checked against v1.1.1 in December 2026)
- Python 3.10+
- [hermes-agent-self-evolution](https://github.com/NousResearch/hermes-agent-self-evolution) (for GEPA)

## Built for

Nous Research Hermes Agent Hackathon (March 2026)

## Tests

```bash
python3 -m unittest discover -s tests   # → Ran 5 tests ... OK
```

Each test runs the real scripts in a throwaway folder. One of them builds the `sessions` and
`messages` tables exactly as Hermes v1.1.1 creates them and checks Dojo still reads them.

## What's real, and what we deliberately did not claim

| Capability | Status |
|---|---|
| **Pipeline on generated data** | Real. The run above: 28 sessions, 70 tool calls, 7 skills written, about 3 seconds. |
| **Reads today's Hermes session storage** | Checked. Same run against the `sessions` and `messages` tables from Hermes v1.1.1 (67 and 30 columns) with generated rows: passes. |
| **`/hermes-dojo` command** | Real. Hermes names the command after the skill. The shorter form the docs used to show never existed (fixed, issue #6). |
| The 34.2% → 57.1% curve | Scripted. Days 1 to 4 are fixed numbers the demo writes; day 5 is the analysis of generated sessions. It is not a measurement of a real agent improving. |
| Accuracy on real sessions | Not measured. One class of false-positive recommendation was fixed in #3; others may remain. |
| Self-evolution (GEPA) step | Not exercised by the demo (it runs with evolution off). Needs the separate self-evolution repo and an OpenRouter key. Not re-run since March 2026. |
| Telegram report, overnight cron | The report is formatted for Telegram; sending and scheduling are done by Hermes. Not re-tested since March 2026. |
| Automated tests | 5, run by GitHub on Python 3.10 and 3.13. They cover the pipeline on generated data, the storage layout, the command name and demo-data cleanup. They do not judge skill quality. |

## Contributing

Issues and pull requests welcome. The analyzer in particular benefits from
real-world failure patterns — if you see a false-positive recommendation or a
weak-skill misclassification, please open an issue with the offending tool
name and top error string.

Thanks to external contributors:

- [@eggressive](https://github.com/eggressive) — root-cause classification and
  description-based gap detection in the weakness analyzer (#3)

## License

MIT — see [LICENSE](LICENSE).

---

Built on [Hermes Agent](https://github.com/NousResearch/hermes-agent) by [Nous Research](https://nousresearch.com)
