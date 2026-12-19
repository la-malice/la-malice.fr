import importlib.util,json,tempfile,unittest
from pathlib import Path
import paquet
spec=importlib.util.spec_from_file_location('prepare_version',Path(__file__).with_name('preparer-version-candidat.py'));v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
class PrepareVersionTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name)
  for name in ('LOCAL','STATE','PENDING','CANDIDATE_HOLD','active','keychain','request'):
   old=getattr(v.u,name);self.addCleanup(setattr,v.u,name,old)
  v.u.LOCAL=self.p;v.u.STATE=self.p/'state';v.u.STATE.write_text(json.dumps({'version':'v1','manifest':{'/index.html':{'hash':'old','size':1}}}));v.u.PENDING=self.p/'pending';v.u.CANDIDATE_HOLD=self.p/'hold'
  v.u.keychain=lambda *a:'test';v.u.active=lambda *a:'v1';self.calls=[]
  def fake(path,token,**kwargs):
   self.calls.append(path)
   if path.endswith('/assets-upload-session'):
    hashes={x['hash'] for k,x in kwargs['data']['manifest'].items() if k.startswith('/__candidat/')};return {'jwt':'upload','buckets':[list(hashes)]}
   if path.startswith('/workers/assets/upload'):return {'jwt':'complete'}
   if path.endswith('/versions'):return {'id':'prepared','resources':{'bindings':[{'name':'ASSETS','type':'assets'},{'name':'REVIEW_KEY','type':'secret_text'},{'name':'REVIEW_SHARE_KEY','type':'secret_text'}],'script_runtime':{'assets':{'raw_run_worker_first':True}}}}
   raise AssertionError('Unexpected Cloudflare operation: '+path)
  v.u.request=fake; self.site=self.p/'site';self.site.mkdir()
  for n in ('index.html','festival-impro-malice-2026.html','favicon.png','CNAME','.nojekyll'):(self.site/n).write_text(n)
  self.arc=self.p/'rc.zip';self.sha,_=paquet.make_archive(self.site,self.arc,'v1.0.0-rc.1','a'*40)
 def test_create_non_deployed_version(self):
  report=self.p/'report.json';result=v.stage(self.arc,self.sha,report)
  self.assertEqual(result['prepared_version'],'prepared');self.assertFalse(result['deployed']);self.assertEqual(json.loads(report.read_text()),result)
  self.assertEqual(len(self.calls),3);self.assertFalse(any('deployments' in p for p in self.calls))
 def test_existing_hold_refuses_upload(self):
  v.u.CANDIDATE_HOLD.write_text('{}')
  with self.assertRaises(ValueError):v.stage(self.arc,self.sha,self.p/'report.json')
  self.assertFalse(self.calls)
 def test_concurrent_version_refuses_upload(self):
  v.u.active=lambda *a:'other'
  with self.assertRaises(ValueError):v.stage(self.arc,self.sha,self.p/'report.json')
  self.assertFalse(self.calls)
 def test_missing_old_assets_refuses_upload(self):
  v.u.request=lambda *a,**k: {'jwt':'upload','buckets':[['missing-old-hash']]}
  with self.assertRaises(ValueError):v.stage(self.arc,self.sha,self.p/'report.json')
  self.assertFalse((self.p/'report.json').exists())
if __name__=='__main__':unittest.main()
