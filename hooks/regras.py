#!/usr/bin/env python3
"""Hook SessionStart: injeta as regras do PTDD em projetos que usam specs/."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]


def raiz_projeto() -> Path:
    r = subprocess.run(
        ['git', 'rev-parse', '--show-toplevel'],
        capture_output=True, text=True,
    )
    if r.returncode == 0 and r.stdout.strip():
        return Path(r.stdout.strip())
    return Path.cwd()


def main() -> int:
    raiz = raiz_projeto()
    if not (raiz / 'specs').is_dir():
        return 0
    agents = PLUGIN_ROOT / 'AGENTS.md'
    if not agents.exists():
        return 0
    texto = agents.read_text(encoding='utf-8').strip()
    print(json.dumps({
        'hookSpecificOutput': {
            'hookEventName': 'SessionStart',
            'additionalContext': texto,
        },
    }))
    return 0


if __name__ == '__main__':
    sys.exit(main())
