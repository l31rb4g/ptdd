# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

PTDD (Plain Text Driven Development) is a **method kit**, not an application. There is no build, package manifest, or test suite. The deliverables are:

- `README.md` — the method manual (the spec for the kit's own behavior)
- `AGENTS.md` — the short rule block installed into target projects (forbids editing `specs/`, except structural edits by `organizar-specs`)
- `skills/` — three Claude Code skills copied into target projects' `.claude/skills/`

## Key rules for working here

- `AGENTS.md` is the canonical rule to copy verbatim into projects; projects may append rules but never rewrite the block.
- Specs are the source of truth in target projects: when spec and code diverge, the code changes. Here, `README.md` documents intended behavior; if code disagrees, note the discrepancy instead of silently rewriting the README's contract (or ask).
- `organizar-specs` is the only skill allowed to edit `specs/`, and only structure — never bullet text. `implementar-specs` never edits `specs/`.
- Skills are written in Portuguese (pt-BR); keep that language when editing them.

## Commands

```bash
# Verify a spec reorganization kept bullet text frozen (run from a project containing specs/)
python3 skills/organizar-specs/verificar.py
python3 skills/organizar-specs/verificar.py --base HEAD~1
python3 skills/organizar-specs/verificar.py --so-conteudo specs/componentes/Pagina.pt

# Browser control skill: one-time setup (creates env/ venv + downloads Chromium)
bash skills/controlar-navegador/setup.sh
skills/controlar-navegador/env/bin/python skills/controlar-navegador/navegador.py status
skills/controlar-navegador/env/bin/python skills/controlar-navegador/navegador.py tabs
skills/controlar-navegador/env/bin/python skills/controlar-navegador/navegador.py stop
```

## Architecture

- `skills/implementar-specs/SKILL.md` — reads `git diff`/`git status --short specs` (uncommitted edits included), reads full changed specs, locates code by artifact name, implements only the diff, verifies, reports.
- `skills/organizar-specs/SKILL.md` + `verificar.py` — normalizes spec structure. `verificar.py` parses `- ` bullets (including continuation lines, ignoring fenced blocks), canonical `##` sections and their order (`CANONICAS`/`CABECALHO`/`CAUDA`), compares against a git baseline, and exits 0/1/2 (OK / violation / cannot verify). The moving unit is a bullet plus its whole indented subtree.
- `skills/controlar-navegador/` — `navegador.py` (CLI, one command per call) talks over a Unix socket to `controle.py` (persistent headless Playwright Chromium daemon). Profile/state lives outside the skill directory under `${XDG_STATE_HOME:-~/.local/state}/controlar-navegador` (override with `NAVEGADOR_ESTADO`), never in git. Linux/macOS only.

## Gotchas

- `verificar.py` resolves the project root as `Path(__file__).resolve().parents[3]`, so it **must** live at `<project>/.claude/skills/organizar-specs/verificar.py`; elsewhere it checks the wrong directory.
- Spec files use the `.pt` extension (`EXTENSAO = '.pt'` in `verificar.py`); the folder is still `specs/`.
- `env/`, `__pycache__/`, `perfil/` are gitignored; the browser skill's `env/` is fully populated locally, so avoid searching inside it.
