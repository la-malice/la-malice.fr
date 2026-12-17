#!/usr/bin/env python3
"""One-off guarded deployment and rollback of the protected preview."""
import base64, io, os, pathlib, sys, tarfile, tempfile, importlib.util, urllib.request

os.umask(0o077)
root = pathlib.Path(tempfile.mkdtemp(prefix='lm-preview-'))
data = base64.b64decode(''.join(os.environ.pop('LM_BUNDLE_%d' % i) for i in range(1,7)), validate=True)
with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as archive:
    for member in archive.getmembers():
        if not member.isfile() or member.name.startswith('/') or '..' in pathlib.PurePosixPath(member.name).parts:
            raise ValueError('Invalid private bundle')
    archive.extractall(root, filter='data')
script = root / 'scripts/actualiser-revue.py'
spec = importlib.util.spec_from_file_location('review_deploy', script)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
mod.SOURCES = root / 'sources.json'
request = urllib.request.Request('https://raw.githubusercontent.com/la-malice/la-malice.fr/data/sources-sociales/sources.json', headers={'User-Agent':'LaMalice-GitHub-Preview/1.0'})
with urllib.request.urlopen(request, timeout=30) as response:
    mod.SOURCES.write_bytes(response.read())
token = os.environ.pop('LM_CF_TOKEN')
mod.keychain = lambda service, account: token if service == 'la-malice-preview-cloudflare' else os.environ['OPENAI_API_KEY']
state = mod.recover(__import__('json').loads(mod.STATE.read_text()), token)
if mod.active(token) != state['version']: raise ValueError('Version active différente de la référence; arrêt')
mod.verify_public_boundary()
html = mod.generate() + b'\n<!-- temporary hosted deployment verification -->\n'
candidate = mod.prepare(html, state, token)
if candidate is None: raise ValueError('Aucune nouvelle version créée')
try:
    mod.update(state, candidate, token)
    print('Version hébergée déployée; frontières publiques vérifiées', flush=True)
finally:
    current = mod.active(token)
    if current == candidate['version']:
        prefix = '/workers/scripts/' + mod.WORKER
        mod.request(prefix + '/deployments', token, method='POST', data={'strategy':'percentage', 'versions':[{'version_id':state['version'], 'percentage':100}], 'annotations':{'workers/message':'Restauration après essai GitHub'}})
        if mod.active(token) != state['version']: raise ValueError('Restauration non confirmée')
        mod.verify_public_boundary()
        print('Version initiale restaurée; frontières publiques vérifiées', flush=True)
    elif current != state['version']:
        raise ValueError('Version concurrente détectée ; restauration manuelle nécessaire')
