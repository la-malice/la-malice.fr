#!/usr/bin/env python3
"""Prépare un plan de revue privé, sans réseau ni déploiement."""
import argparse
import json
import os
import re
import shutil
from pathlib import Path
import paquet


def prepare(archive, sha, base_manifest, target):
    manifest = paquet.verify_archive(archive, sha)
    files = set(manifest['files'])
    required = {'index.html', 'festival-impro-malice-2026.html', 'favicon.png', 'CNAME', '.nojekyll'}
    allowed = re.compile(r'^assets/img/(?:[a-z0-9-]+\.(?:png|webp|avif)|formats-revue/[a-z0-9-]+\.webp|hatcast/[a-f0-9-]+\.jpg)$')
    if not required <= files or any(not allowed.fullmatch(n) for n in files - required):
        raise ValueError('Inventaire non compatible avec le Worker de revue')
    if not isinstance(base_manifest, dict) or any(not k.startswith('/') for k in base_manifest):
        raise ValueError('Manifeste Cloudflare de référence invalide')
    if target.exists() or target.is_symlink():
        raise ValueError('Destination déjà existante')
    # The extraction verifies the same trusted digest before writing any file.
    paquet.extract_archive(archive, sha, target)
    try:
        merged = {k: v for k, v in base_manifest.items() if not k.startswith('/__candidat/')}
        uploads = {}
        for name, info in manifest['files'].items():
            if name in ('.nojekyll', 'CNAME'):
                continue
            cloud_path = '/__candidat/' + name
            entry = {'hash': info['sha256'][:32], 'size': info['size']}
            merged[cloud_path] = entry
            uploads[cloud_path] = {'sha256': info['sha256'], **entry}
        metadata = {'candidate': manifest['candidate'], 'archive_sha256': sha,
                    'source_commit': manifest['source_commit'], 'assets': uploads,
                    'cloudflare_manifest': merged}
        result = target.parent / (target.name + '.plan.json')
        fd = os.open(result, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(fd, 'w') as stream:
            json.dump(metadata, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')
    except BaseException:
        shutil.rmtree(target)
        raise
    return metadata


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive', type=Path); p.add_argument('base_manifest', type=Path)
    p.add_argument('destination', type=Path); p.add_argument('--sha256', required=True)
    args = p.parse_args()
    plan = prepare(args.archive, args.sha256, json.loads(args.base_manifest.read_text()), args.destination)
    print(json.dumps({'candidate': plan['candidate'], 'archive_sha256': plan['archive_sha256'],
                      'assets': len(plan['assets'])}))

if __name__ == '__main__': main()
