"""Versionne un instantané public dans une branche Git réservée aux données."""
import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path

BRANCH = 'refs/heads/data/sources-sociales'

def send(source, remote):
    data = json.loads(source.read_text(encoding='utf-8'))
    if not isinstance(data.get('instagram'), list) or not isinstance(data.get('spectacles'), list):
        raise ValueError('Instantané de collecte invalide')
    payload = json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + '\n'
    with tempfile.TemporaryDirectory(prefix='malice-git-') as directory:
        def git(*args, check=True):
            return subprocess.run(
                ['/usr/bin/git', *args], cwd=directory,
                env={**os.environ, 'GIT_TERMINAL_PROMPT': '0'},
                capture_output=True, text=True, check=check,
            )

        git('init', '-q')
        git('remote', 'add', 'origin', remote)
        probe = git('ls-remote', '--exit-code', 'origin', BRANCH, check=False)
        if probe.returncode == 0:
            git('fetch', '--no-tags', 'origin', BRANCH)
            git('checkout', '--detach', 'FETCH_HEAD')
            if git('ls-tree', '--name-only', 'HEAD').stdout.splitlines() != ['sources.json']:
                raise ValueError('Branche de données inattendue')
        elif probe.returncode != 2:
            raise RuntimeError('Git ne peut pas lire la branche de données')

        path = Path(directory) / 'sources.json'
        if path.exists() and path.read_text(encoding='utf-8') == payload:
            return 'Données identiques'
        path.write_text(payload, encoding='utf-8')
        git('add', '--', 'sources.json')
        git('-c', 'user.name=La Malice Collecte', '-c',
            'user.email=collecte@la-malice.fr', 'commit', '-m', 'chore: update social sources')
        git('push', 'origin', 'HEAD:' + BRANCH)
        return git('rev-parse', 'HEAD').stdout.strip()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('remote')
    args = parser.parse_args()
    try:
        print(send(args.source, args.remote))
    except subprocess.CalledProcessError as error:
        raise SystemExit(f'Échec Git ({error.cmd[1]}, code {error.returncode})')
