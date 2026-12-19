import contextlib, fcntl, importlib.util, io, tempfile, unittest
from pathlib import Path

spec=importlib.util.spec_from_file_location('updater',Path(__file__).resolve().parent.parent/'actualiser-revue.py');u=importlib.util.module_from_spec(spec);spec.loader.exec_module(u)

class ReviewHoldTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name)
  for name in ('LOCAL','STATE','CANDIDATE_HOLD','keychain'):
   old=getattr(u,name);self.addCleanup(setattr,u,name,old)
  u.LOCAL=self.p;u.STATE=self.p/'state.json';u.STATE.write_text('{}');u.CANDIDATE_HOLD=self.p/'candidate-hold.json'
  def no_network(*args): raise AssertionError('The updater must not contact Cloudflare')
  u.keychain=no_network
 def test_hold_stops_before_network_even_if_contents_are_invalid(self):
  u.CANDIDATE_HOLD.write_text('broken')
  with contextlib.redirect_stdout(io.StringIO()) as out:u.main()
  self.assertIn('suspendue',out.getvalue())
 def test_locked_scheduler_stops_before_network(self):
  with (self.p/'actualisation.lock').open('a') as f:
   fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
   with contextlib.redirect_stdout(io.StringIO()) as out:u.main()
  self.assertIn('déjà en cours',out.getvalue())
 def test_dangling_hold_symlink_also_stops(self):
  u.CANDIDATE_HOLD.symlink_to(self.p/'missing')
  with contextlib.redirect_stdout(io.StringIO()) as out:u.main()
  self.assertIn('suspendue',out.getvalue())
if __name__=='__main__':unittest.main()
