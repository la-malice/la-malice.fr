import importlib.util, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import paquet
spec=importlib.util.spec_from_file_location('sim', Path(__file__).with_name('simulation.py')); sim=importlib.util.module_from_spec(spec); spec.loader.exec_module(sim)

class PromotionTest(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup); self.p=Path(self.t.name); self.site=self.p/'site'; self.site.mkdir(); (self.site/'index.html').write_text('review'); (self.site/'img.webp').write_bytes(b'image'); self.arc=self.p/'rc.zip'; self.sha,_=paquet.make_archive(self.site,self.arc,'v1.0.0-rc.1','a'*40); self.dest=self.p/'simulation'; self.dest.mkdir(); (self.dest/'.simulation-la-malice').touch()
 def promote(self, failure=None): return sim.promote(self.dest,self.arc,self.sha,failure)
 def test_exact_promotion_after_source_change(self):
  (self.site/'index.html').write_text('next collection'); self.promote(); current=json.loads((self.dest/'current.json').read_text()); self.assertEqual((self.dest/'releases'/current['sha256']/'index.html').read_text(),'review')
 def test_failures_and_resume(self):
  oldsite=self.p/'oldsite'; oldsite.mkdir(); (oldsite/'index.html').write_text('old')
  oldarc=self.p/'old.zip'; oldsha,_=paquet.make_archive(oldsite,oldarc,'v1.0.0-rc.2','b'*40)
  for phase in ('extraction','journal','reference'):
   with self.subTest(phase=phase):
    sim.promote(self.dest,oldarc,oldsha)
    with self.assertRaises(RuntimeError): self.promote(phase)
    current=json.loads((self.dest/'current.json').read_text())
    self.assertEqual(current['sha256'],self.sha if phase=='reference' else oldsha)
    self.promote(); self.assertFalse((self.dest/'pending.json').exists())
    self.assertEqual(json.loads((self.dest/'current.json').read_text())['sha256'],self.sha)
 def test_tampering_refused(self):
  self.promote(); (self.dest/'releases'/self.sha/'img.webp').write_bytes(b'changed')
  with self.assertRaises(ValueError): self.promote()
 def test_archive_altered_preserves_reference(self):
  self.promote(); before=(self.dest/'current.json').read_bytes(); self.arc.write_bytes(self.arc.read_bytes()+b'x')
  with self.assertRaises(ValueError): self.promote()
  self.assertEqual((self.dest/'current.json').read_bytes(),before)
 def test_refuse_concurrent_reference(self):
  with self.assertRaises(RuntimeError): self.promote('journal')
  (self.dest/'current.json').write_text('{"newer":true}')
  with self.assertRaises(ValueError): self.promote()
  self.assertEqual(json.loads((self.dest/'current.json').read_text()),{'newer':True})
 def test_parallel_promotions_compare_current_reference(self):
  oldsite=self.p/'oldsite'; oldsite.mkdir(); (oldsite/'index.html').write_text('old')
  oldarc=self.p/'old.zip'; oldsha,_=paquet.make_archive(oldsite,oldarc,'v1.0.0-rc.2','b'*40)
  sim.promote(self.dest,oldarc,oldsha)
  args=[sys.executable,'-B',str(Path(__file__).with_name('simulation.py')),str(self.dest),str(self.arc),'--sha256',self.sha,'--attendu',oldsha]
  processes=[subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE) for _ in range(2)]
  for process in processes:process.communicate(timeout=10)
  self.assertEqual(sorted(process.returncode for process in processes),[0,1])
  self.assertEqual(json.loads((self.dest/'current.json').read_text())['sha256'],self.sha)
 def test_reject_symlink_in_extracted_release(self):
  self.promote(); release=self.dest/'releases'/self.sha
  (release/'extra').symlink_to(self.site, target_is_directory=True)
  with self.assertRaises(ValueError):self.promote()
 def test_requires_simulation_marker(self):
  (self.dest/'.simulation-la-malice').unlink()
  with self.assertRaises(ValueError): self.promote()
if __name__=='__main__': unittest.main()
