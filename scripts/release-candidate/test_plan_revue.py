import importlib.util, json, tempfile, unittest
from pathlib import Path
import paquet
spec=importlib.util.spec_from_file_location('plan',Path(__file__).with_name('plan-revue.py')); p=importlib.util.module_from_spec(spec); spec.loader.exec_module(p)

class PlanTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name);self.site=self.p/'site';self.site.mkdir()
  for n in ('index.html','festival-impro-malice-2026.html','favicon.png','CNAME','.nojekyll'):(self.site/n).write_text(n)
  (self.site/'assets/img/formats-revue').mkdir(parents=True);(self.site/'assets/img/formats-revue/a.webp').write_bytes(b'photo')
  self.arc=self.p/'rc.zip';self.sha,_=paquet.make_archive(self.site,self.arc,'v1.0.0-rc.1','a'*40)
 def test_exact_plan_and_public_base_unchanged(self):
  base={'/index.html':{'hash':'old','size':3},'/__candidat/old':{'hash':'x','size':1}}
  out=self.p/'out'; plan=p.prepare(self.arc,self.sha,base,out)
  self.assertEqual(plan['archive_sha256'],self.sha);self.assertEqual(plan['cloudflare_manifest']['/index.html'],base['/index.html'])
  self.assertNotIn('/__candidat/old',plan['cloudflare_manifest']);self.assertEqual(len(plan['assets']),4)
  self.assertEqual((out/'assets/img/formats-revue/a.webp').read_bytes(),b'photo')
 def test_reject_modified_and_existing_destination(self):
  out=self.p/'out';out.mkdir()
  with self.assertRaises(ValueError):p.prepare(self.arc,self.sha,{},out)
  with self.arc.open('ab') as f:f.write(b'tamper')
  with self.assertRaises(ValueError):p.prepare(self.arc,self.sha,{},self.p/'next')
 def test_reject_unroutable_files(self):
  (self.site/'private.txt').write_text('x'); arc=self.p/'bad.zip';sha,_=paquet.make_archive(self.site,arc,'v1.0.0-rc.1','a'*40)
  with self.assertRaises(ValueError):p.prepare(arc,sha,{},self.p/'bad')
if __name__=='__main__':unittest.main()
