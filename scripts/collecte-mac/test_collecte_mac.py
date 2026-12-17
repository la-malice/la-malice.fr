import importlib.util
import pathlib
import subprocess
import tempfile
import unittest
from unittest.mock import Mock

spec = importlib.util.spec_from_file_location('collecte', pathlib.Path(__file__).with_name('collecter-et-envoyer.py'))
collecte = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collecte)

class CollectePeriodiqueTest(unittest.TestCase):
    def test_periodique_force_un_declenchement_meme_si_collecte_identique(self):
        collect = Mock(); publish = Mock()
        collecte.execute(['--periodique'], collect=collect, publish=publish)
        collect.assert_called_once(); publish.assert_called_once_with(force=True)

    def test_panne_collecte_garde_instantane_et_signale_erreur(self):
        collect = Mock(side_effect=subprocess.CalledProcessError(1, 'collecter'))
        publish = Mock()
        with tempfile.TemporaryDirectory() as directory:
            snapshot = pathlib.Path(directory) / 'sources.json'; snapshot.write_text('{}')
            with self.assertRaises(subprocess.CalledProcessError):
                collecte.execute(['--periodique'], collect=collect, publish=publish, snapshot=snapshot)
            publish.assert_called_once_with(force=True)
            self.assertEqual(snapshot.read_text(), '{}')

    def test_panne_sans_instantane_ne_declenche_rien(self):
        collect = Mock(side_effect=subprocess.CalledProcessError(1, 'collecter'))
        publish = Mock()
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(subprocess.CalledProcessError):
                collecte.execute(['--periodique'], collect=collect, publish=publish,
                                  snapshot=pathlib.Path(directory) / 'absent')
        publish.assert_not_called()

    def test_envoi_seul_et_mode_invalide(self):
        collect = Mock(); publish = Mock()
        collecte.execute(['--envoi-seul'], collect=collect, publish=publish)
        collect.assert_not_called(); publish.assert_called_once_with(force=False)
        with self.assertRaises(ValueError):
            collecte.execute(['--erreur'], collect=collect, publish=publish)

if __name__ == '__main__': unittest.main()
