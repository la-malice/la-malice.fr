#!/usr/bin/env python3
"""Recette hors ligne d'un paquet réel ; aucun réseau, aucune publication."""
import argparse
import importlib.util
import json
import subprocess
import tempfile
from pathlib import Path
import paquet
import simulation

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('plan_revue', HERE/'plan-revue.py')
plan_revue = importlib.util.module_from_spec(spec); spec.loader.exec_module(plan_revue)


def run(archive, sha, base):
    frozen = paquet.verify_archive(archive, sha)
    with tempfile.TemporaryDirectory(prefix='malice-recette-') as name:
        root=Path(name); site=root/'review'; expected_plan=root/'review.plan.json'
        plan=plan_revue.prepare(archive,sha,base,site)
        checked=subprocess.run(['node',str(HERE/'test-worker-candidat.mjs'),str(site),str(expected_plan)],
                               check=True,text=True,capture_output=True)
        assert len(plan['assets']) == len(frozen['files'])-2
        oldsite=root/'ancien';oldsite.mkdir();(oldsite/'index.html').write_text('Version antérieure fictive')
        oldarchive=root/'ancien.zip';oldsha,_=paquet.make_archive(oldsite,oldarchive,'v0.0.0-rc.2','a'*40)
        destination=root/'destination-simulee';destination.mkdir();(destination/'.simulation-la-malice').touch()
        for phase in ('extraction','journal','reference'):
            simulation.promote(destination,oldarchive,oldsha)
            try:
                simulation.promote(destination,archive,sha,phase,expected=oldsha)
            except RuntimeError:
                pass
            else:
                raise AssertionError('Échec simulé non déclenché : '+phase)
            current=json.loads((destination/'current.json').read_text())
            if current['sha256'] != (sha if phase=='reference' else oldsha):
                raise AssertionError('Référence inattendue après '+phase)
            simulation.promote(destination,archive,sha,expected=current['sha256'])
            if (destination/'pending.json').exists(): raise AssertionError('Journal non résorbé')
            release=destination/'releases'/sha
            if {p.relative_to(release).as_posix() for p in release.rglob('*') if p.is_file()} != set(frozen['files']):
                raise AssertionError('Inventaire de destination différent')
            for path,info in frozen['files'].items():
                if paquet.digest((release/path).read_bytes())!=info['sha256']:
                    raise AssertionError('Fichier différent : '+path)
        return {'candidate':frozen['candidate'],'archive_sha256':sha,'files':len(frozen['files']),
                'routes':len(plan['assets']),'worker_test':checked.stdout.strip(),
                'resume':['extraction','journal','reference']}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('manifest',type=Path);p.add_argument('--sha256',required=True)
    args=p.parse_args();print(json.dumps(run(args.archive,args.sha256,json.loads(args.manifest.read_text())),ensure_ascii=False))
if __name__=='__main__':main()
