import unittest
from agenda_hatcast import fusionner
from apercu_sources import normalized


def carte(titre, **modifs):
    return dict({'titre': titre, 'date': '2027-01-23', 'heure': '20:30',
                 'salle': 'Salle Capranie', 'ville': 'Ondres',
                 'lien_reservation': 'https://example.org/reserver'}, **modifs)


class RapprochementTest(unittest.TestCase):
    def test_titres_differents_meme_seance(self):
        lien = carte('Malice Vs Solycate')
        public = carte('Match vs Solycate', salle='Salle Caprani, Ondres', lien_reservation=None)
        resultat = fusionner([lien], [public], normalized)
        self.assertEqual(len(resultat), 1)
        self.assertEqual(resultat[0]['lien_reservation'], lien['lien_reservation'])

    def test_billetterie_precise_preferee_au_profil(self):
        lien = carte('Malice Vs Solycate', lien_reservation='https://www.helloasso.com/associations/arteateou/evenements/match')
        public = carte('Match vs Solycate', salle='Salle Caprani, Ondres',
                       lien_reservation='https://helloasso.com/associations/arteateou')
        self.assertEqual(fusionner([lien], [public], normalized)[0]['lien_reservation'], lien['lien_reservation'])
        public['lien_reservation'] = 'https://www.helloasso.com/associations/autre'
        self.assertEqual(fusionner([lien], [public], normalized)[0]['lien_reservation'], public['lien_reservation'])

    def test_protege_seances_et_ambiguite(self):
        lien = carte('Malice Vs Solycate')
        public = carte('Match vs Solycate', salle='Salle Capranie, Ondres')
        for modification in ({'heure': '18:30'}, {'date': '2027-01-24'},
                             {'salle': 'Autre salle, Ondres'}, {'titre': 'Match vs Autre equipe'}):
            self.assertEqual(len(fusionner([lien], [dict(public, **modification)], normalized)), 2)
        self.assertEqual(len(fusionner([lien], [public, public], normalized)), 3)
        self.assertEqual(len(fusionner([lien, lien], [public], normalized)), 3)
        self.assertEqual(len(fusionner([dict(lien, salle=None)], [public], normalized)), 2)


if __name__ == '__main__':
    unittest.main()
