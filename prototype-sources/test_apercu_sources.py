import datetime
from html import unescape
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

    def test_chronology_public_fields_and_booking_link(self):
        later = observation('Second spectacle', '20 décembre 2026 à 21 h 30',
                            date='2026-12-20', heure='21:30', url=SHOW_URL)
        partial = observation('Annonce partielle', '19 décembre', date='--12-19')
        draft = ({'titre': 'Brouillon interne', 'statut': 'brouillon'}, None)
        ongoing = observation('Spectacle en cours', '12 décembre 2026 à 19 h 00',
                              description_partage='Salle Test, 5 rue de l’Église, Ustaritz. Tarif 8 €. Fin du spectacle à 22 h 00.',
                              date='2026-12-12', heure='19:00', heure_fin='22:00', salle='Salle Test',
                              adresse='5 rue de l’Église', ville='Ustaritz', prix='8 €',
                              note_interne='INFORMATION INTERNE')
        upcoming = observation('Billetterie prévue', '18 décembre 2026',
                               date='2026-12-18')
        free = observation('Spectacle gratuit', '19 décembre 2026', date='2026-12-19')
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
        self.assertIn('>Réserver</a>', self.card(html, 'Second spectacle'))
        self.assertNotIn('event-actions', self.card(html, 'Billetterie prévue'))
        self.assertNotIn('event-actions', self.card(html, 'Spectacle gratuit'))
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
        self.assertIn(f'href="{url}">Réserver</a>', html)
        revised = observation('Spectacle déplacé', '24 novembre 2026 à 19 h 00',
                              date='2026-11-24', heure='19:00', url=url)
        html = self.generate([revised], now=now)
        self.assertIn('24 novembre 2026 · 19 h 00', html)
        self.assertIn(f'href="{url}">Réserver</a>', html)
        self.assertNotIn('20 h 15', html)
        self.assertNotIn('Annonce retirée', html)
        self.assertNotIn('annulé', html)
        new_url = 'https://example.org/nouvelle-billetterie'
        new_link = observation('Spectacle déplacé', '24 novembre 2026 à 19 h',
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

    def test_booking_link_without_status_and_general_link(self):
        history = observation('Billetterie inconnue', '13 décembre 2026', date='2026-12-13',
                              billetterie=None)
        mismatched = observation(
            'Autre lien', '14 décembre 2026', date='2026-12-14', url='https://www.helloasso.com/associations/la-malice',
            billetterie={'statut': 'ouverte', 'date': '2026-12-14', 'url': 'https://example.org/other'})
        qualified = observation('Séance qualifiée', '15 décembre 2026',
                                date='2026-12-15', url=SHOW_URL)
        multiple = observation(
            'Dates multiples', '16 décembre 2026 ou 17 décembre 2026',
            date='2026-12-16', url=SHOW_URL)
        html = self.generate([history, mismatched, qualified, multiple])
        self.assertEqual(html.count('>Réserver</a>'), 1)
        for title in ('Billetterie inconnue', 'Autre lien', 'Dates multiples'):
            self.assertNotIn('event-actions', self.card(html, title))
        self.assertIn(f'href="{SHOW_URL}">Réserver</a>', self.card(html, 'Séance qualifiée'))

    def test_button_anchors_session_and_refuses_ambiguous_booking(self):
        same_day_late = observation('Séance du soir', '17 décembre 2026 à 21 h 30',
                                    date='2026-12-17', heure='21:30')
        revised = observation('Nouvelle séance', '17 décembre 2026 à 19 h',
                              titre_partage='Ancienne séance le 16 décembre 2026 à 20 h',
                              description_partage='Fin du spectacle à 21 h.',
                              date='2026-12-16', heure='20:00', heure_fin='21:00', url=SHOW_URL)
        shared_date = observation('Dates communes', '18 et 19 décembre 2026',
                                  date='2026-12-19')
        mixed_times = observation('Horaires mixtes', '17 décembre 2026 à 19 h et 21 h 30',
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
        data = '<a data-testid="LinkClickTriggerLink" aria-label="Cabaret – 15 décembre 2026 à 19 h" href="https://example.org/billetterie/cabaret"></a>'
        entry, = parse(data)
        entry['image'] = 'data:image/jpeg;base64,invalid'
        good = (entry, responses_for('Cabaret', date='2026-12-15', heure='19:00'))
        bad_urls = [
            'https://exam ple.org/billetterie', 'https://example.org/billetterie/​secret',
            'https://example.org:90000/billetterie', 'https://example.org/billetterie/secret\t',
        ]
        invalid = [observation(f'Lien invalide {n}', '16 décembre 2026', url=url)
                   for n, url in enumerate(bad_urls)]
        hidden = [({'titre': 'Privé', 'public': False}, None),
                  ({'titre': 'Annulation', 'statut': 'annulée'}, None),
                  ({'titre': 'Non publié', 'statut': 'unpublished'}, None)]
        html = self.generate([good, *invalid, *hidden])
        card = self.card(html, 'Cabaret')
        self.assertIn('href="https://example.org/billetterie/cabaret">Réserver</a>', card)
        self.assertNotIn('<img', card)
        self.assertEqual(html.count('>Réserver</a>'), 1)
        for title in ('Privé', 'Annulation', 'Non publié'):
            self.assertNotIn(f'<h3>{title}</h3>', html)


SHOW_URL = 'https://www.helloasso.com/associations/la-malice/evenements/test'
FIELDS = ('date', 'heure', 'heure_fin', 'format', 'salle', 'ville', 'adresse', 'prix')


def responses_for(title, **fields):
    return {'categorie': 'spectacle', 'titre': title, **dict.fromkeys(FIELDS), **fields}


def observation(title, announcement, *, url=None, **fields):
    response = responses_for(title, **{key: fields.pop(key) for key in FIELDS if key in fields})
    return {'titre': f'{title} – {announcement}', 'url': url, **fields}, response


class InstagramPreviewTest(unittest.TestCase):
    def test_injects_collected_cards_and_preserves_fallback_for_links_only(self):
        template = ProjectionTest.TEMPLATE.read_text()
        fallback_cards = re.findall(r'<article class="panel post">.*?</article>', template, re.S)
        self.assertEqual(len(fallback_cards), 3)
        url = 'https://www.instagram.com/lamaliceimprovise/p/PublicationTest/'
        post = {
            'url': url,
            'image': 'data:image/png;base64,'
                     'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRrsAAAAASUVORK5CYII=',
            'date_publication': '2026-12-07',
            'description_source': 'Les coulisses de La Malice',
        }
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / 'index.html'
            with patch('apercu_sources.synthesize', return_value={
                'titre': 'Une répétition', 'alt': 'La troupe répète sur scène',
            }) as synthesize:
                render({'spectacles': [], 'instagram': [url, post]}, template, output)
                synthesize.assert_called_once()
            result = output.read_text()
            cards = re.findall(r'<article class="panel post">.*?</article>', result, re.S)
            self.assertEqual(len(cards), 1)
            for text in (url, 'Une répétition', 'La troupe répète sur scène', '7 décembre 2026'):
                self.assertIn(text, cards[0])

            with patch('apercu_sources.synthesize') as synthesize:
                render({'spectacles': [], 'instagram': [url]}, template, output)
                synthesize.assert_not_called()
            self.assertEqual(
                re.findall(r'<article class="panel post">.*?</article>', output.read_text(), re.S),
                fallback_cards,
            )


class AgendaAvailabilityTest(unittest.TestCase):
    NOW = ProjectionTest.NOW
    TEMPLATE = ProjectionTest.TEMPLATE
    PROFILE = 'https://www.instagram.com/lamaliceimprovise/'

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.output = Path(folder.name) / 'index.html'
        self.template = self.TEMPLATE.read_text()
        self.show, self.extraction = observation(
            'Cabaret test', '18 décembre 2026', date='2026-12-18', url=SHOW_URL)
        self.success = {
            'observe_le': '2026-12-02T10:00:00+02:00',
            'disponible': True,
            'spectacles': [self.show],
        }
        self.failure = {'observe_le': '2026-12-02T08:30:00Z', 'disponible': False}
        self.empty = {'observe_le': '2026-12-02T09:00:00Z', 'disponible': True, 'spectacles': []}

    def generate(self, history, *, responses=(), now=NOW):
        # Le champ historique doit être ignoré en présence d'observations explicites.
        data = {'observations_linktree': history, 'spectacles': 'ignoré', 'instagram': []}
        with patch('apercu_sources.synthesize', side_effect=responses):
            render(data, self.template, self.output, now=now)
        return self.output.read_text()

    def assert_agenda_access(self, result, available):
        self.assertEqual(result.count('id="dates"'), int(available))
        self.assertEqual(result.count('href="#dates"'), 3 if available else 0)
        for opening, closing in (
            ('<nav class="desktop-nav"', '</nav>'),
            ('<details class="mobile-menu"', '</details>'),
        ):
            element = result.split(opening, 1)[1].split(closing, 1)[0]
            self.assertEqual('href="#dates"' in element, available)
        hero = result.split('<section class="hero"', 1)[1].split('</section>', 1)[0]
        self.assertEqual('href="#dates">Voir les prochains spectacles</a>' in hero, available)
        self.assertIn(f'href="{self.PROFILE}">La Malice sur Instagram</a>', hero)
        heading = re.search(r'<h1\b[^>]*>(.*?)</h1>', hero, re.S)
        self.assertIsNotNone(heading)
        heading_text = unescape(re.sub(r'<[^>]+>', '', heading[1]))
        self.assertEqual(' '.join(heading_text.split()), 'La Malice entre en scène.')
        for text in ('théâtre d’improvisation', 'côte basque'):
            self.assertIn(text, hero)
        for section in ('presentation', 'contact'):
            self.assertIn(f'id="{section}"', result)
            self.assertIn(f'href="#{section}"', result)
        self.assertIn(f'href="{self.PROFILE}">Instagram</a>', result)

    def test_old_success_stays_visible_until_show_expires(self):
        result = self.generate([self.success], responses=[self.extraction])
        self.assert_agenda_access(result, True)
        self.assertIn('<h3>Cabaret test</h3>', result)
        self.assertIn(f'href="{SHOW_URL}">Réserver</a>', result)

        expired = self.generate([self.success], responses=[self.extraction], now=self.NOW.replace(day=19))
        self.assert_agenda_access(expired, True)
        agenda = expired.split('<section id="dates"', 1)[1].split('</section>', 1)[0]
        self.assertIn('Pas de spectacle annoncé pour le moment', agenda)
        self.assertIn(f'href="{self.PROFILE}"', agenda)
        self.assertNotIn('<article class="panel event">', agenda)

    def test_newest_failure_wins_despite_reception_order_and_offset(self):
        for history in ([self.failure, self.success], [self.success, self.failure]):
            with self.subTest(history=history):
                result = self.generate(history)
                self.assert_agenda_access(result, False)
                self.assertNotIn('<article class="panel event">', result)
                self.assertNotIn('Pas de spectacle annoncé pour le moment', result)
                self.assertIn('id="avis-spectateurs"', result)
                self.assertIn('Laisser un avis sur Google', result)
                for section in ('actualites', 'programmer', 'presentation', 'ressources'):
                    self.assertIn(f'id="{section}"', result)
                for name in ('spectacles.json', 'spectacles-a-verifier.json'):
                    self.assertEqual(json.loads(self.output.with_name(name).read_text()), [])

    def test_later_success_restores_empty_or_populated_agenda(self):
        restored = dict(self.success, observe_le='2026-12-02T10:00:00+01:00')
        for success, responses in ((self.empty, []), (restored, [self.extraction])):
            for history in ([self.failure, success], [success, self.failure]):
                with self.subTest(history=history):
                    result = self.generate(history, responses=responses)
                    self.assert_agenda_access(result, True)
                    self.assertEqual('Pas de spectacle annoncé pour le moment' in result, not responses)
                    self.assertEqual('<h3>Cabaret test</h3>' in result, bool(responses))

    def test_failure_removes_shortcuts_with_nested_labels_and_attributes(self):
        self.template = self.template.replace('<section id="dates"', "<section class='shows' id='dates'")
        self.template = self.template.replace(
            '<a href="#dates">Dates</a>', "<a aria-label='Spectacles' href='#dates'><span>Dates</span></a>")
        result = self.generate([self.failure])
        self.assertNotIn("id='dates'", result)
        self.assertNotIn("href='#dates'", result)
        self.assertNotIn('<span>Dates</span>', result)

    def test_identical_observations_at_the_same_instant(self):
        duplicate = dict(self.success, observe_le='2026-12-02T08:00:00Z')
        result = self.generate([self.success, duplicate], responses=[self.extraction])
        self.assertEqual(result.count('<h3>Cabaret test</h3>'), 1)

    def test_invalid_or_contradictory_history_is_rejected(self):
        for history in (
            [],
            None,
            [None],
            [dict(self.success, observe_le='2026-12-02T10:00:00'), self.empty],
            [dict(self.success, observe_le='2026-02-31T10:00:00Z')],
            [dict(self.success, observe_le='2026-12-02?08:30:00Z')],
            [dict(self.success, observe_le='2026-12-02T08:30:00+00:99')],
            [dict(self.success, observe_le='2026-12-02T08:30:00.1234567Z')],
            [dict(self.success, spectacles=[dict(self.show, public='false')])],
            [dict(self.empty, disponible=1)],
            [dict(self.empty, spectacles={})],
            [dict(self.empty, spectacles=['lien'])],
            [dict(self.failure, spectacles=[self.show])],
            [{'observe_le': '2026-12-02T08:30:00Z', 'disponible': True}],
            [self.success, dict(self.failure, observe_le='2026-12-02T08:00:00Z'), self.empty],
            [self.success, dict(self.empty, observe_le='2026-12-02T08:00:00Z')],
        ):
            with self.subTest(history=history), self.assertRaises(ValueError):
                self.generate(history)
            self.assertFalse(self.output.exists())
