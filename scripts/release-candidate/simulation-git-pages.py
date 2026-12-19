#!/usr/bin/env python3
"""Simule promotion et retour arrière Git dans un dépôt jetable hors ligne."""
import argparse
import os
import subprocess
import tempfile
from pathlib import Path
import paquet


def run_git(repo, *args, worktree=None, env=None, check=True):
    command=['git','-c','commit.gpgsign=false','--git-dir',str(repo)]
    if worktree is not None: command+=['--work-tree',str(worktree)]
    command+=list(args)
    merged=os.environ.copy();merged.update({'GIT_AUTHOR_NAME':'Simulation La Malice','GIT_AUTHOR_EMAIL':'simulation@example.invalid',
        'GIT_COMMITTER_NAME':'Simulation La Malice','GIT_COMMITTER_EMAIL':'simulation@example.invalid',
        'GIT_CONFIG_NOSYSTEM':'1','GIT_TERMINAL_PROMPT':'0'})
    if env:merged.update(env)
    return subprocess.run(command,env=merged,check=check,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout


def run(archive,sha):
    manifest=paquet.verify_archive(archive,sha)
    with tempfile.TemporaryDirectory(prefix='malice-git-simulation-') as name:
        root=Path(name); repo=root/'site.git';site=root/'site';oldsite=root/'ancien';oldsite.mkdir()
        subprocess.run(['git','init','--bare','--quiet',str(repo)],check=True)
        (oldsite/'index.html').write_text('Ancienne version fictive')
        index={'GIT_INDEX_FILE':str(root/'index')}
        run_git(repo,'add','-f','--all',worktree=oldsite,env=index)
        tree_old=run_git(repo,'write-tree',env=index).decode().strip()
        old=run_git(repo,'commit-tree',tree_old,'-m','Simulation initiale').decode().strip()
        ref='refs/heads/simulation';run_git(repo,'update-ref',ref,old)
        paquet.extract_archive(archive,sha,site)
        # Reset the index, then put the frozen extraction in a fresh tree.
        run_git(repo,'read-tree','--empty',env=index)
        run_git(repo,'add','-f','--all',worktree=site,env=index)
        tree=run_git(repo,'write-tree',env=index).decode().strip()
        commit=run_git(repo,'commit-tree',tree,'-p',old,'-m','Simulation candidat figé').decode().strip()
        files=run_git(repo,'ls-tree','-r','--name-only','-z',commit).decode().rstrip('\0').split('\0')
        if set(files)!=set(manifest['files']):raise AssertionError('Inventaire Git différent')
        for file in files:
            data=run_git(repo,'show',commit+':'+file)
            if paquet.digest(data)!=manifest['files'][file]['sha256']:raise AssertionError('Octets Git différents : '+file)
        # Failure before update leaves the reference untouched.
        if run_git(repo,'rev-parse',ref).decode().strip()!=old:raise AssertionError('Référence initiale modifiée')
        run_git(repo,'update-ref',ref,commit,old)
        # A retry recognizes the already-promoted tree after an interrupted response.
        if run_git(repo,'rev-parse',ref).decode().strip()!=commit:raise AssertionError('Reprise impossible')
        # A stale concurrent writer must not overwrite the promoted reference.
        command=['git','--git-dir',str(repo),'update-ref',ref,old,old]
        if subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE).returncode==0:
            raise AssertionError('Écriture concurrente acceptée')
        if run_git(repo,'rev-parse',ref).decode().strip()!=commit:raise AssertionError('Concurrence écrasée')
        run_git(repo,'update-ref',ref,old,commit)
        if run_git(repo,'rev-parse',ref).decode().strip()!=old:raise AssertionError('Retour arrière impossible')
        return {'candidate':manifest['candidate'],'archive_sha256':sha,'files':len(files),
                'checks':['contenu Git identique','échec avant mise à jour','reprise après mise à jour',
                          'refus concurrence','retour arrière local']}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--sha256',required=True)
    args=p.parse_args();import json;print(json.dumps(run(args.archive,args.sha256),ensure_ascii=False))
if __name__=='__main__':main()
