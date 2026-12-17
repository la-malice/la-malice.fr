#!/usr/bin/env python3
"""Lance l'actualisation installée depuis la branche preview locale publiée."""
import os
import subprocess
from pathlib import Path

preview = Path.home() / 'GitHub/la-malice.fr-preview'
def git(*args):
    return subprocess.check_output(['git', '-C', str(preview), *args], text=True).strip()
if git('branch', '--show-current') != 'preview':
    raise SystemExit('Preview non active : arrêt')
if git('status', '--porcelain', '--untracked-files=no'):
    raise SystemExit('Preview modifiée localement : arrêt')
if git('rev-parse', 'HEAD') != git('rev-parse', 'refs/remotes/origin/preview'):
    raise SystemExit('Preview locale différente de la branche distante : arrêt')
python = '/opt/homebrew/bin/python3'
os.execv(python, [python, '-B', str(preview / 'scripts/actualiser-revue.py')])
