#!/usr/bin/env python3
"""Prépare un verrou de revue ; ne déploie ni ne modifie Cloudflare.

La garde correspondante doit déjà être installée dans preview. Activer et lever
le verrou sous le même fichier flock que le service d'actualisation.
"""
import argparse
import fcntl
import importlib.util
import json
from pathlib import Path
import paquet

SCRIPT = Path(__file__).resolve().parents[1] / 'actualiser-revue.py'
spec = importlib.util.spec_from_file_location('updater', SCRIPT)
updater = importlib.util.module_from_spec(spec); spec.loader.exec_module(updater)
RUNTIME = Path.home() / 'GitHub/la-malice.fr-preview/scripts/actualiser-revue.py'


def verify_runtime():
    if not RUNTIME.is_file() or RUNTIME.read_bytes() != SCRIPT.read_bytes():
        raise ValueError('Garde non installée dans la preview active : arrêt')
    if b'if CANDIDATE_HOLD.exists() or CANDIDATE_HOLD.is_symlink()' not in RUNTIME.read_bytes():
        raise ValueError('Garde de revue absente : arrêt')


def change(action, sha, candidate=None):
    verify_runtime()
    local = updater.LOCAL
    with (local/'actualisation.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        state = json.loads(updater.STATE.read_text())
        if updater.PENDING.exists() or updater.PENDING.is_symlink():
            raise ValueError('Actualisation en attente : arrêt')
        token = updater.keychain('la-malice-preview-cloudflare', 'la-malice-preview')
        active = updater.active(token)
        if active != state['version']:
            raise ValueError('Version active différente de l’état : arrêt')
        hold = updater.CANDIDATE_HOLD
        if action == 'activer':
            if hold.exists() or hold.is_symlink(): raise ValueError('Verrou déjà présent')
            updater.atomic_json(hold, {'archive_sha256':sha, 'candidate':candidate, 'previous_version':active})
        elif action == 'lever':
            if hold.is_symlink() or not hold.is_file(): raise ValueError('Verrou absent ou non sûr')
            data = json.loads(hold.read_text())
            if data.get('archive_sha256') != sha or data.get('previous_version') != active:
                raise ValueError('Candidat ou version antérieure différent : arrêt')
            hold.unlink()
        else:
            raise ValueError('Action invalide')
    return active


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['activer','lever']); parser.add_argument('archive',type=Path); parser.add_argument('--sha256',required=True)
    args=parser.parse_args(); manifest=paquet.verify_archive(args.archive,args.sha256)
    version=change(args.action,args.sha256,manifest['candidate'])
    print(json.dumps({'action':args.action,'candidate':manifest['candidate'],'previous_version':version}))

if __name__=='__main__': main()
