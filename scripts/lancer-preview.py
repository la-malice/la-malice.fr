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
git('fetch', '--quiet', 'origin', 'refs/heads/preview:refs/remotes/origin/preview')
if git('rev-parse', 'HEAD') != git('rev-parse', 'refs/remotes/origin/preview'):
    # Refuse toute divergence ou modification locale ; seule une avance distante
    # peut être appliquée, et Git protège les fichiers locaux non suivis.
    subprocess.run(['git', '-C', str(preview), 'merge-base', '--is-ancestor', 'HEAD',
                    'refs/remotes/origin/preview'], check=True)
    subprocess.run(['git', '-C', str(preview), 'merge', '--ff-only',
                    'refs/remotes/origin/preview'], check=True)
print('Révision preview :', git('rev-parse', '--short', 'HEAD'), flush=True)
python = '/opt/homebrew/bin/python3'
os.execv(python, [python, '-B', str(preview / 'scripts/actualiser-revue.py')])
