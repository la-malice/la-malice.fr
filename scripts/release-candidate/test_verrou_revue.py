import importlib.util, json, tempfile, unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('verrou',Path(__file__).with_name('verrou-revue.py'));v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)

class VerrouTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name)
  for obj,name in ((v,'RUNTIME'),(v,'SCRIPT'),(v.updater,'LOCAL'),(v.updater,'STATE'),(v.updater,'PENDING'),(v.updater,'CANDIDATE_HOLD'),(v.updater,'keychain'),(v.updater,'active')):
   old=getattr(obj,name);self.addCleanup(setattr,obj,name,old)
  v.SCRIPT=self.p/'dev.py';v.RUNTIME=self.p/'installed.py';src='if CANDIDATE_HOLD.exists() or CANDIDATE_HOLD.is_symlink(): pass\n';v.SCRIPT.write_text(src);v.RUNTIME.write_text(src)
  v.updater.LOCAL=self.p;v.updater.STATE=self.p/'state.json';v.updater.STATE.write_text(json.dumps({'version':'v1'}));v.updater.PENDING=self.p/'pending';v.updater.CANDIDATE_HOLD=self.p/'hold';v.updater.keychain=lambda *a:'test';v.updater.active=lambda *a:'v1'
 def test_hold_and_safe_release(self):
  v.change('activer','a'*64,'v1.0.0-rc.1');self.assertTrue(v.updater.CANDIDATE_HOLD.exists())
  with self.assertRaises(ValueError):v.change('lever','b'*64)
  self.assertTrue(v.updater.CANDIDATE_HOLD.exists());v.change('lever','a'*64);self.assertFalse(v.updater.CANDIDATE_HOLD.exists())
 def test_refuse_when_guard_not_installed(self):
  v.RUNTIME.write_text('old version')
  with self.assertRaises(ValueError):v.change('activer','a'*64)
  self.assertFalse(v.updater.CANDIDATE_HOLD.exists())
 def test_refuse_if_preview_changed_or_has_pending_deployment(self):
  v.updater.active=lambda *a:'v2'
  with self.assertRaises(ValueError):v.change('activer','a'*64)
  v.updater.active=lambda *a:'v1';v.updater.PENDING.write_text('{}')
  with self.assertRaises(ValueError):v.change('activer','a'*64)
  self.assertFalse(v.updater.CANDIDATE_HOLD.exists())
 def test_refuse_release_while_candidate_still_active(self):
  v.change('activer','a'*64,'rc'); v.updater.STATE.write_text(json.dumps({'version':'candidate'}));v.updater.active=lambda *a:'candidate'
  with self.assertRaises(ValueError):v.change('lever','a'*64)
  self.assertTrue(v.updater.CANDIDATE_HOLD.exists())
if __name__=='__main__':unittest.main()
