import os
import subprocess
import tempfile
from pathlib import Path

env = dict(os.environ, GIT_AUTHOR_NAME='Test', GIT_AUTHOR_EMAIL='test@example.org',
           GIT_COMMITTER_NAME='Test', GIT_COMMITTER_EMAIL='test@example.org')
def run(args, cwd, check=True):
    return subprocess.run(args, cwd=cwd, env=env, check=check, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True)
with tempfile.TemporaryDirectory(prefix='la-malice-lanceur-') as name:
    base = Path(name); env['HOME'] = name
    preview = base / 'GitHub/la-malice.fr-preview'; preview.mkdir(parents=True)
    remote = base / 'remote.git'; run(['git','init','--bare',str(remote)], base)
    run(['git','init','-b','preview'], preview)
    (preview/'scripts').mkdir(); (preview/'scripts/actualiser-revue.py').write_text("print('GENERATION')\n")
    (preview/'version.txt').write_text('v1')
    run(['git','add','.'], preview); run(['git','commit','-m','initial'], preview)
    run(['git','remote','add','origin',str(remote)], preview); run(['git','push','-u','origin','preview'],preview)
    other=base/'autre'; run(['git','clone','-b','preview',str(remote),str(other)],base)
    (other/'version.txt').write_text('v2'); run(['git','add','version.txt'],other)
    run(['git','commit','-m','update'],other); run(['git','push'],other)
    launcher=Path(__file__).parent/'lancer-preview.py'
    result=run(['/opt/homebrew/bin/python3','-B',str(launcher)],base)
    assert (preview/'version.txt').read_text()=='v2' and 'GENERATION' in result.stdout
    (preview/'version.txt').write_text('non enregistré')
    result=run(['/opt/homebrew/bin/python3','-B',str(launcher)],base,check=False)
    assert result.returncode != 0 and 'GENERATION' not in result.stdout
    assert (preview/'version.txt').read_text()=='non enregistré'
    print('Synchronisation distante et protection des modifications locales vérifiées')
