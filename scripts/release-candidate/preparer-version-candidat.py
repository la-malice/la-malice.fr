#!/usr/bin/env python3
"""Téléverse une version privée non déployée du paquet, sans toucher au routage."""
import argparse
import base64
import fcntl
import hashlib
import importlib.util
import json
import mimetypes
import tempfile
from pathlib import Path
import paquet

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('updater',HERE.parent/'actualiser-revue.py')
u=importlib.util.module_from_spec(spec); spec.loader.exec_module(u)
spec=importlib.util.spec_from_file_location('plan',HERE/'plan-revue.py')
planmod=importlib.util.module_from_spec(spec); spec.loader.exec_module(planmod)
WORKER=HERE/'worker-candidat.mjs'


def stage(archive, sha, report):
    frozen=paquet.verify_archive(archive,sha)
    if report.exists() or report.is_symlink(): raise ValueError('Rapport déjà existant')
    if not u.STATE.exists(): raise ValueError('État preview absent')
    with (u.LOCAL/'actualisation.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if u.PENDING.exists() or u.PENDING.is_symlink(): raise ValueError('Actualisation en attente')
        if u.CANDIDATE_HOLD.exists() or u.CANDIDATE_HOLD.is_symlink(): raise ValueError('Revue déjà verrouillée')
        token=u.keychain('la-malice-preview-cloudflare','la-malice-preview')
        state=json.loads(u.STATE.read_text()); previous=u.active(token)
        if previous != state['version']: raise ValueError('Preview modifiée hors du circuit')
        source=WORKER.read_bytes(); prefix='/workers/scripts/'+u.WORKER
        with tempfile.TemporaryDirectory(prefix='malice-version-privee-') as name:
            site=Path(name)/'site'
            plan=planmod.prepare(archive,sha,state['manifest'],site)
            # Refuse a concurrent change before any upload to the account.
            if u.active(token)!=previous: raise ValueError('Preview modifiée avant préparation')
            session=u.request(prefix+'/assets-upload-session',token,method='POST',data={'manifest':plan['cloudflare_manifest']})
            buckets=session.get('buckets',[]);jwt=session.get('jwt');completion=jwt if not buckets else None
            by_hash={}
            for path,info in plan['assets'].items():
                file=site/path.removeprefix('/__candidat/')
                data=file.read_bytes()
                if hashlib.sha256(data).hexdigest()!=info['sha256']: raise ValueError('Fichier extrait modifié')
                by_hash[info['hash']]=(file.name,data)
            missing={item for bucket in buckets for item in bucket}
            if not missing <= by_hash.keys(): raise ValueError('Actifs de référence manquants : arrêt')
            for bucket in buckets:
                parts=[]
                for item in bucket:
                    filename,data=by_hash[item]; mime=mimetypes.guess_type(filename)[0] or 'application/octet-stream'
                    parts.append((item,item,mime,base64.b64encode(data)))
                body,ctype=u.multipart(parts)
                result=u.request('/workers/assets/upload?base64=true',token,method='POST',data=body,bearer=jwt,content_type=ctype)
                completion=result.get('jwt') or completion
            if not completion: raise ValueError('Session de fichiers incomplète')
            if u.active(token)!=previous: raise ValueError('Preview modifiée avant création de version')
            metadata={'main_module':'review.mjs','compatibility_date':'2026-12-06',
                      'bindings':[{'type':'assets','name':'ASSETS'},{'type':'inherit','name':'REVIEW_KEY'},
                                  {'type':'inherit','name':'REVIEW_SHARE_KEY'}],
                      'assets':{'jwt':completion,'config':{'html_handling':'none','run_worker_first':True}},
                      'annotations':{'workers/message':'Candidat privé figé non déployé'}}
            body,ctype=u.multipart([('metadata',None,'application/json',json.dumps(metadata).encode()),
                                    ('review.mjs','review.mjs','application/javascript+module',source)])
            version=u.request(prefix+'/versions',token,method='POST',data=body,content_type=ctype)
            resources=version['resources']
            bindings={(item['name'],item['type']) for item in resources['bindings']}
            if not resources['script_runtime']['assets'].get('raw_run_worker_first') or not {('ASSETS','assets'),('REVIEW_KEY','secret_text'),('REVIEW_SHARE_KEY','secret_text')} <= bindings:
                raise ValueError('Version préparée sans protections attendues ; ne pas déployer')
            record={'candidate':frozen['candidate'],'archive_sha256':sha,'source_commit':frozen['source_commit'],
                    'worker_sha256':hashlib.sha256(source).hexdigest(),'previous_version':previous,
                    'prepared_version':version['id'],'candidate_assets':len(plan['assets']),
                    'deployed':False,'manifest':plan['cloudflare_manifest']}
            # Persist the identity even if a concurrent actor subsequently changes the active version.
            u.atomic_json(report,record)
            if u.active(token)!=previous: raise ValueError('Version préparée, mais preview modifiée ; rapport conservé')
            return record


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('report',type=Path);p.add_argument('--sha256',required=True)
    a=p.parse_args(); r=stage(a.archive,a.sha256,a.report)
    print(json.dumps({k:r[k] for k in ('candidate','archive_sha256','previous_version','prepared_version','candidate_assets','deployed')}))
if __name__=='__main__':main()
