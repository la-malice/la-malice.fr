import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

spec = importlib.util.spec_from_file_location('paquet', Path(__file__).with_name('paquet.py'))
p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)

class PaquetTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name); self.site = self.base/'site'; self.site.mkdir()
        (self.site/'index.html').write_text('<html>version relue</html>')
        (self.site/'assets').mkdir(); (self.site/'assets'/'photo.webp').write_bytes(b'photo')
        self.arc = self.base/'rc.zip'; self.rc='v1.2.3-rc.1'; self.commit='a'*40
    def test_roundtrip_frozen_and_modified_source(self):
        sha, manifest = p.make_archive(self.site, self.arc, self.rc, self.commit)
        (self.site/'index.html').write_text('modification ultérieure')
        result = self.base/'restitution'; p.extract_archive(self.arc, sha, result)
        self.assertEqual((result/'index.html').read_text(), '<html>version relue</html>')
        self.assertEqual((result/'assets'/'photo.webp').read_bytes(), b'photo')
        self.assertEqual(manifest['candidate'], self.rc)
    def test_reject_modified_package(self):
        sha, _ = p.make_archive(self.site, self.arc, self.rc, self.commit)
        with self.arc.open('ab') as out: out.write(b'tamper')
        with self.assertRaises(ValueError): p.verify_archive(self.arc, sha)
    def test_refuse_overwrite_and_symlink(self):
        (self.site/'symlink').symlink_to(self.site/'index.html')
        with self.assertRaises(ValueError): p.make_archive(self.site, self.arc, self.rc, self.commit)
        (self.site/'symlink').unlink(); p.make_archive(self.site, self.arc, self.rc, self.commit)
        with self.assertRaises(ValueError): p.make_archive(self.site, self.arc, self.rc, self.commit)
    def test_malicious_member_rejected_even_with_matching_archive_hash(self):
        with zipfile.ZipFile(self.arc,'w') as z:
            z.writestr('manifest.json',json.dumps({'format':1,'candidate':self.rc,'source_commit':self.commit,'files':{}}))
            z.writestr('../outside','oops')
        with self.assertRaises(ValueError): p.verify_archive(self.arc,p.digest(self.arc.read_bytes()))
    def test_cannot_extract_over_existing(self):
        sha,_=p.make_archive(self.site,self.arc,self.rc,self.commit)
        with self.assertRaises(ValueError): p.extract_archive(self.arc,sha,self.site)
        self.assertEqual((self.site/'index.html').read_text(),'<html>version relue</html>')

    def test_encrypted_release_roundtrip_and_wrong_digest(self):
        sha, _ = p.make_archive(self.site, self.arc, self.rc, self.commit)
        encrypted = self.base/'rc.zip.enc'; decrypted = self.base/'decrypted.zip'
        p.crypt_file(self.arc, encrypted, 'a-private-test-key-with-more-than-32-characters')
        self.assertNotIn(b'version relue', encrypted.read_bytes())
        p.crypt_file(encrypted, decrypted, 'a-private-test-key-with-more-than-32-characters', decrypt=True)
        self.assertEqual(p.verify_archive(decrypted, sha)['candidate'], self.rc)
        with self.assertRaises(ValueError): p.verify_archive(decrypted, 'b'*64)

if __name__ == '__main__': unittest.main()
