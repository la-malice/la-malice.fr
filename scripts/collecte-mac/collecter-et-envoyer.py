"""Collecte locale puis envoi Git avec un jeton d’installation éphémère."""
import base64
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from envoyer import send

BASE = Path(__file__).resolve().parent
REPO = 'la-malice/la-malice.fr'
APP_ID = '5761802'

def encode(value):
    return base64.urlsafe_b64encode(value).rstrip(b'=').decode()

def api(path, jwt, body=None):
    request = urllib.request.Request(
        'https://api.github.com' + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={'Authorization': 'Bearer ' + jwt, 'Accept': 'application/vnd.github+json',
                 'Content-Type': 'application/json', 'User-Agent': 'LaMaliceDataScrap'},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response) if response.status != 204 else None

def upload(*, force=False):
    now = int(time.time())
    message = encode(b'{"alg":"RS256","typ":"JWT"}') + '.' + encode(
        json.dumps({'iat': now - 60, 'exp': now + 480, 'iss': APP_ID}).encode()
    )
    signature = subprocess.check_output(
        ['/usr/bin/openssl', 'dgst', '-sha256', '-sign', str(BASE / 'github-app.pem')],
        input=message.encode(),
    )
    jwt = message + '.' + encode(signature)
    installation = api('/repos/' + REPO + '/installation', jwt)
    token = api(f"/app/installations/{int(installation['id'])}/access_tokens", jwt,
                {'repositories': ['la-malice.fr'], 'permissions': {'contents': 'write'}})
    credential = base64.b64encode(('x-access-token:' + token['token']).encode()).decode()
    os.environ.update({
        'GIT_CONFIG_COUNT': '2',
        'GIT_CONFIG_KEY_0': 'http.https://github.com/.extraheader',
        'GIT_CONFIG_VALUE_0': 'Authorization: Basic ' + credential,
        'GIT_CONFIG_KEY_1': 'http.followRedirects',
        'GIT_CONFIG_VALUE_1': 'false',
    })
    remote = 'https://github.com/' + REPO + '.git'
    result = send(BASE / 'sources.json', remote)
    print('GitHub :', result, flush=True)
    head = api('/repos/' + REPO + '/git/ref/heads/data/sources-sociales',
               token['token'])['object']['sha']
    marker = BASE / 'derniere-publication-demandee'
    if not force and marker.exists() and marker.read_text().strip() == head:
        return
    api('/repos/' + REPO + '/dispatches', token['token'],
        {'event_type': 'social-sources-changed', 'client_payload': {'sources_sha': head}})
    pending = marker.with_suffix('.tmp')
    pending.write_text(head + '\n')
    pending.replace(marker)
    print('Publication demandée :', head, flush=True)

def execute(arguments, *, collect=None, publish=upload, snapshot=None):
    if arguments not in ([], ['--envoi-seul'], ['--periodique']):
        raise ValueError('Usage : collecter-et-envoyer.py [--envoi-seul|--periodique]')
    periodic = arguments == ['--periodique']
    if collect is None:
        collect = lambda: subprocess.run([sys.executable, '-B', str(BASE / 'collecter.py'), str(BASE)], check=True)
    if snapshot is None:
        snapshot = BASE / 'sources.json'
    failure = None
    if arguments != ['--envoi-seul']:
        try:
            collect()
        except subprocess.CalledProcessError as error:
            if not periodic or not snapshot.is_file():
                raise
            failure = error
            print('Collecte en échec : dernier instantané conservé pour actualiser HatCast.', file=sys.stderr, flush=True)
    publish(force=periodic)
    if failure is not None:
        raise failure


if __name__ == '__main__':
    try:
        execute(sys.argv[1:])
    except urllib.error.HTTPError as error:
        sys.exit(f'API GitHub : HTTP {error.code}')
    except subprocess.CalledProcessError as error:
        sys.exit(f'Échec du sous-processus (code {error.returncode})')
    except ValueError as error:
        sys.exit(str(error))
