import os
import subprocess
import tempfile
from pathlib import Path

env = dict(os.environ, GIT_AUTHOR_NAME='Test', GIT_AUTHOR_EMAIL='test@example.org',
           GIT_COMMITTER_NAME='Test', GIT_COMMITTER_EMAIL='test@example.org')
def run(args, cwd):
    return subprocess.run(args, cwd=cwd, env=env, check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True).stdout
with tempfile.TemporaryDirectory(prefix='la-malice-cycle-') as name:
    base = Path(name); preview = base / 'la-malice.fr-preview'; preview.mkdir()
    remote = base / 'remote.git'; run(['git', 'init', '--bare', str(remote)], base)
    run(['git', 'init', '-b', 'preview'], preview)
    (preview / 'scripts').mkdir()
    (preview / 'scripts/worktree.sh').write_text((Path(__file__).parent / 'worktree.sh').read_text())
    (preview / 'story.txt').write_text('avant')
    run(['git', 'add', '.'], preview); run(['git', 'commit', '-m', 'initial'], preview)
    run(['git', 'remote', 'add', 'origin', str(remote)], preview)
    run(['git', 'push', '-u', 'origin', 'preview'], preview)
    run(['bash', 'scripts/worktree.sh', 'start', 'test-cycle'], preview)
    topic = base / 'la-malice.fr-test-cycle'
    run(['bash', 'scripts/worktree.sh', 'assert', 'test-cycle'], topic)
    (topic / 'story.txt').write_text('apres')
    run(['git', 'add', 'story.txt'], topic); run(['git', 'commit', '-m', 'change'], topic)
    run(['bash', 'scripts/worktree.sh', 'close', 'test-cycle'], preview)
    assert (preview / 'story.txt').read_text() == 'apres'
    assert not topic.exists()
    assert run(['git', 'branch', '--show-current'], preview).strip() == 'preview'
    print('Cycle start / assert / close : intégration dans preview vérifiée')
