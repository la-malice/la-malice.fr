#!/usr/bin/env python3
"""Simulation locale uniquement : promotion atomique d'un paquet déjà figé."""
import argparse, fcntl, json, os, tempfile
from pathlib import Path
import paquet


def atomic_json(path, data):
    fd, name = tempfile.mkstemp(dir=path.parent, prefix='.transaction-')
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, 'w') as f:
            json.dump(data, f, sort_keys=True); f.flush(); os.fsync(f.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name): os.unlink(name)


def promote(root, archive, sha, fail=None, expected=None):
    # The simulator only operates in a dedicated directory with an explicit marker.
    root = root.resolve()
    if not (root/'.simulation-la-malice').is_file(): raise ValueError('Destination non initialisée pour simulation')
    with (root/'lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        journal = root/'pending.json'; current = root/'current.json'; releases = root/'releases'
        releases.mkdir(mode=0o700, exist_ok=True)
        if journal.exists():
            pending = json.loads(journal.read_text())
            # Never replace a newer reference during recovery.
            now = json.loads(current.read_text()) if current.exists() else None
            if now == pending['new']:
                journal.unlink()
            elif now == pending['old']:
                journal.unlink()
            else: raise ValueError('Référence concurrente : intervention nécessaire')
        manifest = paquet.verify_archive(archive, sha)
        new = {'sha256': sha, 'candidate': manifest['candidate']}
        old = json.loads(current.read_text()) if current.exists() else None
        if expected is not None and (old['sha256'] if old else 'absent') != expected:
            raise ValueError('Référence attendue modifiée : arrêt')
        dest = releases/sha
        if dest.is_symlink(): raise ValueError('Destination non sûre')
        if dest.exists():
            if any(path.is_symlink() for path in dest.rglob('*')): raise ValueError('Destination non sûre')
            # Recheck the previously extracted site, including absence of extra files.
            existing = {p.relative_to(dest).as_posix() for p in dest.rglob('*') if p.is_file()}
            if existing != set(manifest['files']): raise ValueError('Destination modifiée')
            for name, info in manifest['files'].items():
                path = dest/name
                if path.is_symlink() or paquet.digest(path.read_bytes()) != info['sha256']: raise ValueError('Destination modifiée')
        else:
            paquet.extract_archive(archive, sha, dest)
        if fail == 'extraction': raise RuntimeError('Échec simulé après extraction')
        atomic_json(journal, {'old': old, 'new': new})
        if fail == 'journal': raise RuntimeError('Échec simulé avant promotion')
        atomic_json(current, new)
        if fail == 'reference': raise RuntimeError('Échec simulé après promotion')
        journal.unlink()
        return new


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path); parser.add_argument('archive', type=Path); parser.add_argument('--sha256', required=True)
    parser.add_argument('--attendu', required=True, help='SHA-256 de la référence courante ou absent')
    args = parser.parse_args(); print(json.dumps(promote(args.destination, args.archive, args.sha256, expected=args.attendu)))

if __name__ == '__main__': main()
