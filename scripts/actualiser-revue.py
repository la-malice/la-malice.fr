#!/usr/bin/env python3
"""Met à jour la revue privée Cloudflare à partir des données locales et de HatCast.

Le site public n'est pas touché. Arrêt sans déploiement si la version active a
changé hors de ce circuit. Nécessite les clés Cloudflare et OpenAI du trousseau.
"""
import base64
import fcntl
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from email.parser import BytesParser
from email.policy import default
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCAL = Path.home() / 'Library/Application Support/La Malice Preview/.local/revue-privee-20261217'
STATE = LOCAL / 'actualisation-state.json'
PENDING = LOCAL / 'actualisation-pending.json'
CANDIDATE_HOLD = LOCAL / 'candidate-hold.json'
CACHE = LOCAL / 'actualisation-cache.json'
SOURCES = Path.home() / 'Library/Application Support/La Malice Sources/sources.json'
ACCOUNT = '89ab5d527928b2c3785876af281db045'
WORKER = 'la-malice-preview'
ORIGIN = 'https://la-malice-preview.la-malice.workers.dev'
REFERENCE_HASH = '9743ae092729740ddca94d78ea63c4ff390c7ac7428c317ae647e8851fbb0ffa'


def atomic_json(path, value):
    fd, filename = tempfile.mkstemp(prefix='.' + path.name + '-', dir=path.parent)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, 'w', encoding='utf-8') as out:
            json.dump(value, out, ensure_ascii=False, sort_keys=True)
            out.write('\n'); out.flush(); os.fsync(out.fileno())
        os.replace(filename, path)
    finally:
        if os.path.exists(filename): os.unlink(filename)


def keychain(service, account):
    result = subprocess.run(['security', 'find-generic-password', '-a', account, '-s', service, '-w'],
                            capture_output=True, text=True, check=True)
    if not result.stdout.strip(): raise ValueError('Clé du trousseau vide')
    return result.stdout.strip()


def request(path, token, *, method='GET', data=None, bearer=None, content_type=None, raw=False):
    headers = {'Authorization': 'Bearer ' + (bearer or token), 'User-Agent': 'LaMalice-Preview/1.0'}
    if content_type: headers['Content-Type'] = content_type
    if isinstance(data, dict): data = json.dumps(data).encode(); headers['Content-Type'] = 'application/json'
    req = urllib.request.Request('https://api.cloudflare.com/client/v4/accounts/' + ACCOUNT + path,
                                 data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=40) as response:
        body = response.read()
        return (body, response.headers.get('Content-Type', '')) if raw else json.loads(body)['result']


def multipart(parts):
    boundary = 'lm' + uuid.uuid4().hex; out = []
    for name, filename, mime, data in parts:
        out.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"' +
                   (f'; filename="{filename}"' if filename else '') + '\r\n' + f'Content-Type: {mime}\r\n\r\n')
        out.extend((data, '\r\n'))
    out.append(f'--{boundary}--\r\n')
    return b''.join(item.encode() if isinstance(item, str) else item for item in out), 'multipart/form-data; boundary=' + boundary


def active(token):
    versions = request('/workers/scripts/' + WORKER + '/deployments', token)['deployments'][0]['versions']
    if len(versions) != 1 or versions[0]['percentage'] != 100:
        raise ValueError('Déploiement multi-version : intervention nécessaire')
    return versions[0]['version_id']


def verify_public_boundary():
    def get(path):
        req = urllib.request.Request(ORIGIN + path, headers={'User-Agent':'Mozilla/5.0'})
        try:
            with urllib.request.urlopen(req, timeout=20) as res: return res.status, res.headers
        except urllib.error.HTTPError as error: return error.code, error.headers
    status, headers = get('/')
    if status != 200 or headers.get('X-Robots-Tag') != 'noindex, nofollow':
        raise ValueError('La page publique de la preview ou son noindex ne répond pas')
    for path in ('/__revue/index.html','/assets/img/formats-revue/cabaret.webp'):
        if get(path)[0] != 404: raise ValueError('Protection de la revue non vérifiée')


def prepare(html, state, token):
    prefix = '/workers/scripts/' + WORKER
    if active(token) != state['version']: raise ValueError('Preview modifiée hors du circuit : arrêt')
    source = (LOCAL / 'worker-reference.mjs').read_bytes()
    if hashlib.sha256(source).hexdigest() != REFERENCE_HASH: raise ValueError('Code Worker de référence modifié')
    if b'formats-revue/cabaret.webp' not in html or b'avis-retrouvailles' not in html:
        raise ValueError('Revue privée incomplète')
    manifest = json.loads(json.dumps(state['manifest']))
    digest = hashlib.sha256(html).hexdigest()[:32]
    if digest == manifest['/__revue/index.html']['hash']:
        print('Aucun changement publiable ; preview conservée', flush=True); return None
    manifest['/__revue/index.html'] = {'hash': digest, 'size': len(html)}
    session = request(prefix + '/assets-upload-session',token,method='POST',data={'manifest':manifest})
    buckets = session.get('buckets', []); jwt = session.get('jwt'); completion = jwt if not buckets else None
    if set(item for bucket in buckets for item in bucket) not in ({digest},set()):
        raise ValueError('Fichiers manquants inattendus : arrêt')
    for bucket in buckets:
        body, ctype = multipart([(item,item,'text/html',base64.b64encode(html)) for item in bucket])
        result=request('/workers/assets/upload?base64=true',token,method='POST',data=body,bearer=jwt,content_type=ctype)
        completion = result.get('jwt') or completion
    if not completion: raise ValueError('Session de fichiers incomplète')
    metadata={'main_module':'review.mjs','compatibility_date':'2026-12-06',
              'bindings':[{'type':'assets','name':'ASSETS'},{'type':'inherit','name':'REVIEW_KEY'},
                          {'type':'inherit','name':'REVIEW_SHARE_KEY'}],
              'assets':{'jwt':completion,'config':{'html_handling':'none','run_worker_first':True}},
              'annotations':{'workers/message':'Actualisation privée des dates et actualités'}}
    body,ctype=multipart([('metadata',None,'application/json',json.dumps(metadata).encode()),
                          ('review.mjs','review.mjs','application/javascript+module',source)])
    version=request(prefix+'/versions',token,method='POST',data=body,content_type=ctype)
    resources=version['resources']
    if not resources['script_runtime']['assets'].get('raw_run_worker_first'):
        raise ValueError('Worker non prioritaire : arrêt')
    bindings={(item['name'],item['type']) for item in resources['bindings']}
    if not {('ASSETS','assets'),('REVIEW_KEY','secret_text'),('REVIEW_SHARE_KEY','secret_text')} <= bindings:
        raise ValueError('Protections manquantes : arrêt')
    return {'version':version['id'],'manifest':manifest}


def update(state, candidate, token):
    if active(token) != state['version']: raise ValueError('Preview modifiée avant déploiement : arrêt')
    atomic_json(PENDING, {'previous':state['version'], **candidate})
    prefix='/workers/scripts/'+WORKER
    request(prefix+'/deployments',token,method='POST',data={'strategy':'percentage',
            'versions':[{'version_id':candidate['version'],'percentage':100}],
            'annotations':{'workers/message':'Actualisation privée des dates et actualités'}})
    if active(token) != candidate['version']: raise ValueError('Déploiement non confirmé ; contrôle manuel nécessaire')
    try:
        verify_public_boundary()
    except ValueError:
        if active(token) == candidate['version']:
            request(prefix+'/deployments',token,method='POST',data={'strategy':'percentage',
                    'versions':[{'version_id':state['version'],'percentage':100}],
                    'annotations':{'workers/message':'Restauration après échec des protections'}})
            if active(token)==state['version']: PENDING.unlink()
        raise
    atomic_json(STATE,candidate)
    PENDING.unlink()
    print('Preview actualisée et protection vérifiée :',candidate['version'],flush=True)


def recover(state,token):
    if not PENDING.exists(): return state
    pending=json.loads(PENDING.read_text()); live=active(token)
    if live==pending['version']:
        verify_public_boundary(); state={'version':pending['version'],'manifest':pending['manifest']}
        atomic_json(STATE,state);PENDING.unlink();print('Déploiement précédent vérifié et repris',flush=True)
    elif live==pending['previous']:
        PENDING.unlink();print('Déploiement précédent non appliqué ; reprise',flush=True)
    else: raise ValueError('État Cloudflare concurrent : contrôle manuel nécessaire')
    return state


def generate():
    sys.path.insert(0,str(ROOT/'prototype-sources'))
    import apercu_sources as generator
    from agenda_hatcast import lire_agenda
    import importlib.util
    spec = importlib.util.spec_from_file_location('decor_malice', ROOT / 'scripts/design/apercu.py')
    decor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(decor)
    baseline = LOCAL / 'avant-bulles-7e31a9ff-dcf9-4aeb-903f-d4525893b37c.html'
    template = decor.render(baseline.read_text(encoding='utf-8'))
    data=json.loads(SOURCES.read_text(encoding='utf-8'))
    try: hatcast=lire_agenda('https://hatcast.app')
    except (OSError,ValueError,OverflowError) as error:
        print('HatCast indisponible :',type(error).__name__,flush=True);hatcast=None
    cache=json.loads(CACHE.read_text()) if CACHE.exists() else {}
    original=generator.synthesize
    def cached(text, fields, instructions, image=None):
        key=hashlib.sha256(json.dumps([text,fields,instructions,image],ensure_ascii=False).encode()).hexdigest()
        if key not in cache:
            if not os.environ.get('OPENAI_API_KEY'):
                os.environ['OPENAI_API_KEY']=keychain('la-malice-preview-openai','la-malice-preview')
            os.environ.setdefault('OPENAI_MODEL','gpt-6-luna')
            cache[key]=original(text,fields,instructions,image)
            atomic_json(CACHE,cache)
        return cache[key]
    generator.synthesize=cached
    try:
        with tempfile.TemporaryDirectory(prefix='actualiser-revue-',dir=LOCAL) as directory:
            output=Path(directory)/'index.html'
            generator.render(data,template,output,now=datetime.now(timezone.utc),hatcast=hatcast)
            return output.read_bytes()
    finally:
        generator.synthesize=original


def main():
    os.umask(0o077)
    if not STATE.exists(): raise ValueError('État initial absent ; configuration nécessaire')
    with open(LOCAL/'actualisation.lock','a') as lock:
        try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: print('Une actualisation est déjà en cours',flush=True);return
        # Ce marqueur ne sera posé qu'après installation de cette garde.
        # Le verrou est partagé avec la préparation et la levée de la revue.
        if CANDIDATE_HOLD.exists() or CANDIDATE_HOLD.is_symlink():
            print('Candidat en revue : actualisation suspendue', flush=True); return
        token=keychain('la-malice-preview-cloudflare','la-malice-preview')
        state=recover(json.loads(STATE.read_text()),token)
        if active(token)!=state['version']: raise ValueError('Preview modifiée hors du circuit : arrêt')
        verify_public_boundary()
        html=generate()
        candidate=prepare(html,state,token)
        if candidate:update(state,candidate,token)

if __name__=='__main__':
    try: main()
    except Exception as error:
        print('Actualisation interrompue :', type(error).__name__, str(error)[:200], file=sys.stderr, flush=True)
        sys.exit(1)
