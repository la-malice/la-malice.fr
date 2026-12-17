#!/usr/bin/env python3
"""Read-only runner probe: no data upload, no deployment, no AI calls."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.request import Request, urlopen

sys.path.insert(0,str(Path(__file__).resolve().parents[1] / 'prototype-sources'))
from linktree import fetch
from instagram_metadata import Publications


def instagram():
    chrome=shutil.which('google-chrome') or shutil.which('chromium') or shutil.which('chromium-browser')
    if not chrome: raise RuntimeError('Chromium indisponible sur le runner')
    for attempt in range(3):
        with tempfile.TemporaryDirectory(prefix='lm-instagram-probe-') as profile:
            proc=subprocess.run([chrome,'--headless','--no-sandbox','--disable-dev-shm-usage',
                '--no-first-run','--disable-background-networking',f'--user-data-dir={profile}',
                '--timeout=20000','--virtual-time-budget=15000','--dump-dom',
                'https://www.instagram.com/lamaliceimprovise/'],capture_output=True,text=True,timeout=60)
        if proc.returncode==0:
            parser=Publications();parser.feed(proc.stdout)
            posts=[v for v in parser.posts.values() if v.get('date_publication')]
            if posts:return posts
        if attempt<2:time.sleep(5*(attempt+1))
    raise RuntimeError('Aucune publication datée accessible sur le runner')


def main():
    failures=[]
    try:
        req=Request('https://graph.facebook.com/v27.0/instagram_oembed?url=https%3A%2F%2Fwww.instagram.com%2Flamaliceimprovise%2F', headers={'User-Agent':'LaMalice-GitHub-Probe/1.0','Accept':'application/json'})
        with urlopen(req, timeout=20) as response: embedded=json.load(response)
        if not isinstance(embedded.get('html'),str) or not embedded['html']: raise ValueError('HTML embed absent')
        print('Instagram oEmbed profil : code intégré obtenu ; affichage et contenu non vérifiés')
    except Exception as error:
        print('Instagram oEmbed profil indisponible :', type(error).__name__,str(error)[:200], file=sys.stderr)
    try:
        posts=instagram();print('Instagram :',len(posts),'publications datées ; plus récente :',max(p['date_publication'] for p in posts))
    except Exception as error:
        print('Instagram indisponible :',type(error).__name__,str(error)[:200],file=sys.stderr);failures.append('Instagram')
    try:
        links=fetch();print('Linktree :',len(links),'liens récupérés')
    except Exception as error:
        print('Linktree indisponible :',type(error).__name__,str(error)[:200],file=sys.stderr);failures.append('Linktree')
    try:
        req=Request('https://hatcast.app/v1/public/troupes/la-malice/agenda',headers={'User-Agent':'LaMalice-Agenda/1.0','Accept':'application/json'})
        with urlopen(req,timeout=20) as response: data=json.load(response)
        if not isinstance(data.get('events'),list): raise ValueError('Réponse HatCast invalide')
        print('HatCast :',len(data['events']),'dates publiques récupérées')
    except Exception as error:
        print('HatCast indisponible :',type(error).__name__,str(error)[:200],file=sys.stderr);failures.append('HatCast')
    try:
        req=Request('https://raw.githubusercontent.com/la-malice/la-malice.fr/data/sources-sociales/sources.json',headers={'User-Agent':'LaMalice-GitHub-Probe/1.0'})
        with urlopen(req,timeout=20) as response: saved=json.load(response)
        if not isinstance(saved.get('instagram'),list) or not isinstance(saved.get('spectacles'),list): raise ValueError('Instantané social invalide')
        print('Instantané GitHub :',len(saved['instagram']),'actualités,',len(saved['spectacles']),'liens spectacles')
    except Exception as error:
        print('Instantané GitHub indisponible :',type(error).__name__,str(error)[:200],file=sys.stderr);failures.append('Instantané')
    if failures:raise SystemExit('Sonde incomplète : '+', '.join(failures))

if __name__=='__main__':main()
