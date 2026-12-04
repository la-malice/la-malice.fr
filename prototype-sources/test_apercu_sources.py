import datetime
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from apercu_sources import render
from linktree import parse


class PreviewTest(unittest.TestCase):
    def test_undated_titles_and_unsupported_fields(self):
        links = [
            {'titre': 'Cabaret d’impro', 'description_partage': 'Le 4 avril au Microphone.'},
            {'titre': '12 avril — Cours de théâtre'},
            {'titre': 'En savoir plus'},
            {'titre': 'Spectacle surprise'},
        ]
        base = dict(titre=None, date=None, heure=None, format=None, salle=None, ville=None)
        answers = [
            dict(base, categorie='spectacle', titre='Cabaret d’impro', date='2027-04-04',
                 heure='20:30', salle='Microphone', ville='Paris'),
            dict(base, categorie='autre'),
            dict(base, categorie='incertain'),
            dict(base, categorie='spectacle', date='2027-02-31'),
        ]
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / 'index.html'
            with patch('apercu_sources.synthesize', side_effect=answers):
                render({'spectacles': links, 'instagram': []},
                       '<head></head><article class="panel event">Ancienne carte</article>', output)
            html = output.read_text()
            shows = json.loads(output.with_name('spectacles.json').read_text())
            review = json.loads(output.with_name('spectacles-a-verifier.json').read_text())
        self.assertEqual([show['titre'] for show in shows], ['Cabaret d’impro', 'Spectacle surprise'])
        self.assertEqual(shows[0]['date'], '--04-04')
        self.assertEqual(shows[0]['salle'], 'Microphone')
        for field in ('heure', 'ville', 'url'):
            self.assertIsNone(shows[0][field])
        self.assertIsNone(shows[1]['date'])
        self.assertEqual(review, [{'titre': 'En savoir plus', 'url': None}])
        self.assertIn('4 avril', html)
        self.assertNotIn('Réserver', html)
        self.assertNotIn('Cours de théâtre', html)


class ProjectionTest(unittest.TestCase):
    NOW = datetime.datetime(2026, 12, 12, 20, 0, tzinfo=datetime.timezone.utc)
    TEMPLATE = Path(__file__).resolve().parents[1] / 'index.html'

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.output = Path(folder.name) / 'index.html'

    def generate(self, observations, *, now=NOW):
        links, responses = zip(*observations) if observations else ((), ())
        with patch('apercu_sources.synthesize', side_effect=responses):
            render({'spectacles': links, 'instagram': []}, self.TEMPLATE.read_text(), self.output, now=now)
        result = self.output.read_text()
        return "\n".join(re.findall(r'<article class="panel event">.*?</article>', result, re.S))

    def card(self, html, title):
        return next(card for card in html.splitlines() if f'<h3>{title}</h3>' in card)

    def test_chronology_public_fields_and_booking_states(self):
        later = observation('Second spectacle', '20 décembre 2026 à 21 h 30 – Billetterie ouverte',
                            date='2026-12-20', heure='21:30')
        partial = observation('Annonce partielle', '19 décembre', date='--12-19')
        draft = ({'titre': 'Brouillon interne', 'statut': 'brouillon'}, None)
        ongoing = observation('Spectacle en cours', '12 décembre 2026 à 19 h 00',
                              description_partage='Salle Test, 5 rue de l’Église, Ustaritz. Tarif 8 €. Fin du spectacle à 22 h 00.',
                              date='2026-12-12', heure='19:00', heure_fin='22:00', salle='Salle Test',
                              adresse='5 rue de l’Église', ville='Ustaritz', prix='8 €',
                              note_interne='INFORMATION INTERNE')
        upcoming = observation('Billetterie prévue', '18 décembre 2026 – Réservation à venir',
                               date='2026-12-18')
        free = observation('Spectacle gratuit', '19 décembre 2026 – Entrée libre', date='2026-12-19')
        other_session = observation(
            'Autre séance', '17 décembre 2026 à 20 h 00', date='2026-12-17', heure='20:00',
            billetterie={'statut': 'ouverte', 'date': '2026-12-17', 'heure': '21:00', 'url': SHOW_URL})
        older = observation('Ancienne date', '11 décembre 2026', date='2026-12-11')
        # Un brouillon doit être écarté avant l’extraction.
        html = self.generate([later, partial, older, upcoming, free, other_session, ongoing, draft])
        order = ['Spectacle en cours', 'Autre séance', 'Billetterie prévue',
                 'Spectacle gratuit', 'Second spectacle', 'Annonce partielle']
        self.assertEqual(sorted(order, key=html.index), order)
        self.assertEqual(html.count('>Réserver</a>'), 1)
        self.assertEqual(html.count('>Réservation à venir</p>'), 1)
        self.assertEqual(html.count('>Entrée libre</p>'), 1)
        self.assertIn('>Réserver</a>', self.card(html, 'Second spectacle'))
        self.assertIn('>Réservation à venir</p>', self.card(html, 'Billetterie prévue'))
        self.assertIn('>Entrée libre</p>', self.card(html, 'Spectacle gratuit'))
        self.assertNotIn('event-actions', self.card(html, 'Autre séance'))
        self.assertIn('query=5+rue+de+l%E2%80%99%C3%89glise+Ustaritz', html)
        self.assertIn('Salle Test, Ustaritz · 8 €', html)
        self.assertIn('>19 décembre</p>', html)
        for absent in ('INFORMATION INTERNE', 'Ancienne date', 'Brouillon interne'):
            self.assertNotIn(absent, html)

    def test_update_with_reused_url_and_removal(self):
        url = ('https://reservation.seignanx.com/'
               'spectacle-improvisation-theatrale-retrouvailles-par-la-malice.html')
        before = observation('Spectacle déplacé', '20 novembre 2026', date='2026-11-20', url=url)
        withdrawn = observation('Annonce retirée', '21 novembre 2026', date='2026-11-21')
        now = datetime.datetime(2026, 11, 19, tzinfo=datetime.timezone.utc)
        html = self.generate([before, withdrawn], now=now)
        self.assertIn('20 novembre 2026 · 20 h 15', html)
        self.assertIn('Annonce retirée', html)
        self.assertNotIn('>Réserver</a>', html)
        revised = observation('Spectacle déplacé', '24 novembre 2026 à 19 h 00 – Billetterie ouverte',
                              date='2026-11-24', heure='19:00', url=url)
        html = self.generate([revised], now=now)
        self.assertIn('24 novembre 2026 · 19 h 00', html)
        self.assertIn(f'href="{url}">Réserver</a>', html)
        self.assertNotIn('20 h 15', html)
        self.assertNotIn('Annonce retirée', html)
        self.assertNotIn('annulé', html)
        new_url = 'https://example.org/nouvelle-billetterie'
        new_link = observation('Spectacle déplacé', '24 novembre 2026 à 19 h – Billetterie ouverte',
                               date='2026-11-24', heure='19:00', url=new_url)
        html = self.generate([new_link], now=now)
        self.assertIn(f'href="{new_url}">Réserver</a>', html)
        self.assertNotIn(url, html)

    def test_explicit_finish_and_local_midnight_with_unchanged_observation(self):
        explicit = observation('Fin explicite', '12 décembre 2026 à 20 h 00',
                               description_partage='Fin du spectacle à 22 h.',
                               date='2026-12-12', heure='20:00', heure_fin='22:00')
        implicit = observation('Fin implicite', '12 décembre 2026 à 20 h 00',
                               description_partage='Fin des inscriptions à 22 h 30.',
                               date='2026-12-12', heure='20:00', heure_fin='22:30')
        partial = observation('Année inconnue', '12 décembre', date='--12-12')
        entries = [explicit, implicit, partial]
        for hour, minute, seconds, visible in [
            (20, 59, 59, ('Fin explicite', 'Fin implicite')),
            (21, 0, 0, ('Fin implicite',)),
            (22, 59, 59, ('Fin implicite',)),
            (23, 0, 0, ()),
        ]:
            with self.subTest(hour=hour, minute=minute, seconds=seconds):
                now = self.NOW.replace(hour=hour, minute=minute, second=seconds)
                html = self.generate(entries, now=now)
                for title in ('Fin explicite', 'Fin implicite'):
                    self.assertEqual(title in html, title in visible)
                self.assertIn('Année inconnue', html)

    def test_historical_billetterie_without_public_qualification(self):
        history = observation('Billetterie inconnue', '13 décembre 2026', date='2026-12-13',
                              billetterie=None)
        mismatched = observation(
            'Autre lien', '14 décembre 2026', date='2026-12-14',
            billetterie={'statut': 'ouverte', 'date': '2026-12-14', 'url': 'https://example.org/other'})
        qualified = observation('Séance qualifiée', '15 décembre 2026 – Billetterie ouverte',
                                date='2026-12-15')
        multiple = observation(
            'Dates multiples', '16 décembre 2026 ou 17 décembre 2026 – Billetterie ouverte',
            date='2026-12-16')
        html = self.generate([history, mismatched, qualified, multiple])
        self.assertEqual(html.count('>Réserver</a>'), 1)
        for title in ('Billetterie inconnue', 'Autre lien', 'Dates multiples'):
            self.assertNotIn('event-actions', self.card(html, title))
        self.assertIn(f'href="{SHOW_URL}">Réserver</a>', self.card(html, 'Séance qualifiée'))

    def test_button_anchors_session_and_refuses_ambiguous_booking(self):
        same_day_late = observation('Séance du soir', '17 décembre 2026 à 21 h 30',
                                    date='2026-12-17', heure='21:30')
        revised = observation('Nouvelle séance', '17 décembre 2026 à 19 h – Billetterie ouverte',
                              titre_partage='Ancienne séance le 16 décembre 2026 à 20 h',
                              description_partage='Fin du spectacle à 21 h.',
                              date='2026-12-16', heure='20:00', heure_fin='21:00')
        shared_date = observation('Dates communes', '18 et 19 décembre 2026 – Billetterie ouverte',
                                  date='2026-12-19')
        mixed_times = observation('Horaires mixtes', '17 décembre 2026 à 19 h et 21 h 30 – Billetterie ouverte',
                                  date='2026-12-17', heure='21:30')
        entries = [same_day_late, revised, shared_date, mixed_times]
        now = self.NOW.replace(day=17, hour=22)
        html = self.generate(entries, now=now)
        self.assertLess(html.index('Nouvelle séance'), html.index('Séance du soir'))
        revised_card = self.card(html, 'Nouvelle séance')
        self.assertIn('17 décembre 2026 · 19 h 00', revised_card)
        self.assertIn('>Réserver</a>', revised_card)
        for title in ('Dates communes', 'Horaires mixtes'):
            self.assertNotIn('Billetterie ouverte', self.card(html, title))
            self.assertNotIn('>Réserver</a>', self.card(html, title))
        self.assertNotIn('21 h 30', self.card(html, 'Horaires mixtes'))

    def test_public_linktree_parse_to_render_and_invalid_public_inputs(self):
        data = '<a data-testid="LinkClickTriggerLink" aria-label="Cabaret – 15 décembre 2026 à 19 h – Billetterie ouverte" href="https://example.org/cabaret"></a>'
        entry, = parse(data)
        entry['image'] = 'data:image/jpeg;base64,invalid'
        good = (entry, responses_for('Cabaret', date='2026-12-15', heure='19:00'))
        bad_urls = [
            'https://exam ple.org', 'https://example.org/​secret',
            'https://example.org:90000/', 'https://example.org/secret\t',
        ]
        invalid = [observation(f'Lien invalide {n}', '16 décembre 2026 – Billetterie ouverte', url=url)
                   for n, url in enumerate(bad_urls)]
        hidden = [({'titre': 'Privé', 'public': False}, None),
                  ({'titre': 'Annulation', 'statut': 'annulée'}, None),
                  ({'titre': 'Non publié', 'statut': 'unpublished'}, None)]
        html = self.generate([good, *invalid, *hidden])
        card = self.card(html, 'Cabaret')
        self.assertIn('href="https://example.org/cabaret">Réserver</a>', card)
        self.assertNotIn('<img', card)
        self.assertEqual(html.count('>Réserver</a>'), 1)
        for title in ('Privé', 'Annulation', 'Non publié'):
            self.assertNotIn(f'<h3>{title}</h3>', html)


SHOW_URL = 'https://www.helloasso.com/spectacles/test'
FIELDS = ('date', 'heure', 'heure_fin', 'format', 'salle', 'ville', 'adresse', 'prix')


def responses_for(title, **fields):
    return {'categorie': 'spectacle', 'titre': title, **dict.fromkeys(FIELDS), **fields}


def observation(title, announcement, *, url=SHOW_URL, **fields):
    response = responses_for(title, **{key: fields.pop(key) for key in FIELDS if key in fields})
    return {'titre': f'{title} – {announcement}', 'url': url, **fields}, response
