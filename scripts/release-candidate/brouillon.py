#!/usr/bin/env python3
"""Prépare un brouillon GitHub chiffré sans publier de release ni déployer."""
import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path
from paquet import crypt_file, verify_archive

REPO = 'la-malice/la-malice.fr'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive', type=Path)
    p.add_argument('--sha256', required=True)
    p.add_argument('--creer', action='store_true', help='Créer le brouillon privé GitHub')
    args = p.parse_args()
    manifest = verify_archive(args.archive, args.sha256)
    key = os.environ.get('LA_MALICE_RC_KEY', '')
    with tempfile.TemporaryDirectory(prefix='malice-brouillon-') as tmp:
        encrypted = Path(tmp)/'paquet-site.zip.enc'
        encrypted_sha = crypt_file(args.archive, encrypted, key)
        decrypted = Path(tmp)/'verification.zip'
        crypt_file(encrypted, decrypted, key, decrypt=True)
        if verify_archive(decrypted, args.sha256) != manifest:
            raise ValueError('Vérification du paquet chiffré échouée')
        if args.creer:
            notes = ('Paquet chiffré ; déploiement en production non autorisé par ce brouillon.\n'
                     f"SHA256 du paquet : {args.sha256}\nSHA256 du fichier chiffré : {encrypted_sha}\n"
                     f"Commit source : {manifest['source_commit']}\n")
            result = subprocess.run(['gh','release','create',manifest['candidate'],str(encrypted),
                '--repo',REPO,'--draft','--prerelease','--target',manifest['source_commit'],
                '--title',manifest['candidate'],'--notes',notes],capture_output=True,text=True)
            if result.returncode:
                raise RuntimeError('Création GitHub échouée : '+result.stderr.strip()[:300])
        print(json.dumps({'candidate':manifest['candidate'],'sha256':args.sha256,
                          'encrypted_sha256':encrypted_sha,'draft_created':args.creer}))

if __name__ == '__main__': main()
