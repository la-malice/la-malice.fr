import datetime
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agenda_hatcast import LIENS_LINKTREE_CONFIRMES, lire_agenda
from apercu_sources import render


ORIGIN = 'https://hatcast.app'
NOW = datetime.datetime.fromisoformat('2026-12-07T18:00:00+00:00')
BOOKING = 'https://www.helloasso.com/associations/la-malice/evenements/recette'
TEMPLATE = Path(__file__).resolve().parents[1] / 'index.html'


def fixture(identifier='1', **changes):
    return {
        'id': identifier, 'title': 'Match de recette', 'description': 'Scénario fictif.',
        'location': 'Salle de recette, Bayonne', 'timeZone': 'Europe/Paris',
        'startsAt': '2026-12-12T20:30:00+01:00', 'endsAt': '2026-12-13T00:30:00+01:00',
        **changes,
    }


def read_pages(*pages):
    urls = []
    responses = iter(pages)

    def open_page(url, *, timeout):
        urls.append(url.full_url)
        assert url.get_header('Accept') == 'application/json'
        return io.StringIO(json.dumps(next(responses)))

    return lire_agenda(ORIGIN, ouvrir=open_page), urls


class HatcastTest(unittest.TestCase):
    def generate(self, links_available, hatcast, *, now=NOW, links=None):
        linktree = {
            'titre': 'Match de recette — 12 décembre 2026 à 20h30',
            'description_partage': 'Match de recette à la Salle de recette, Bayonne.',
            'url': BOOKING,
        }
        observations = [{
            'observe_le': NOW.isoformat(), 'disponible': links_available,
            'spectacles': ([linktree] if links is None else links) if links_available else [],
        }]
        data = {'observations_linktree': observations, 'instagram': []}
        answer = dict(categorie='spectacle', titre='Match de recette', salle='Salle de recette',
                      ville='Bayonne', date='2026-12-12', heure='20:30')
        with tempfile.TemporaryDirectory() as folder, patch(
            'apercu_sources.synthesize', return_value=answer,
        ):
            output = Path(folder) / 'index.html'
            render(data, TEMPLATE.read_text(), output, now=now, hatcast=hatcast)
            return output.read_text(), json.loads(output.with_name('spectacles.json').read_text())

    def test_pagination_and_private_fields(self):
        items, urls = read_pages(
            {'events': [fixture(privateNote='interne')], 'nextCursor': 'a+b'},
            {'events': [fixture('2')]},
        )
        self.assertEqual(len(items), 2)
        self.assertTrue(urls[1].endswith('?cursor=a%2Bb'))
        self.assertNotIn('privateNote', items[0])
        with self.assertRaisesRegex(ValueError, 'Curseur'):
            read_pages({'events': [], 'nextCursor': 'a'}, {'events': [], 'nextCursor': 'a'})

    def test_source_availability_and_recovery(self):
        events, _ = read_pages({'events': [fixture()]})
        for links, hatcast, count, visible in (
            (True, None, 1, True), (False, events, 1, True), (True, [], 1, True),
            (False, None, 0, False), (False, [], 0, True),
        ):
            with self.subTest(links=links, hatcast=hatcast):
                page, cards = self.generate(links, hatcast)
                self.assertEqual(len(cards), count)
                self.assertEqual('id="dates"' in page, visible)
                self.assertEqual('href="#dates"' in page, visible)
                self.assertEqual('Pas de spectacle annoncé' in page, visible and count == 0)
                self.assertIn('Laisser un avis sur Google', page)
                self.assertIn('id="actualites"', page)

    def test_one_match_with_booking_precedence(self):
        for booking in (None, 'https://example.org/reserver'):
            with self.subTest(booking=booking):
                items, _ = read_pages({'events': [fixture(bookingUrl=booking)]})
                page, cards = self.generate(True, items)
                self.assertEqual(len(cards), 1)
                self.assertEqual(cards[0]['description'], 'Scénario fictif.')
                self.assertIn(f'href="{booking or BOOKING}">Réserver', page)

    def test_confirmed_match_uses_hatcast_despite_different_fields(self):
        identifier, old_url = next(iter(LIENS_LINKTREE_CONFIRMES.items()))
        link = {'titre': 'Match de recette — 12 décembre 2026 à 20h30', 'url': old_url}
        items, _ = read_pages({'events': [fixture(
            identifier, title='Titre HatCast', location='Salle HatCast',
            startsAt='2026-12-12T20:00:00+01:00', bookingUrl=BOOKING,
        )]})
        _, cards = self.generate(True, items, links=[link])
        self.assertEqual(len(cards), 1)
        self.assertEqual((cards[0]['titre'], cards[0]['heure'], cards[0]['salle'],
                          cards[0]['lien_reservation']),
                         ('Titre HatCast', '20:00', 'Salle HatCast', BOOKING))

    def test_distinct_sessions_keep_own_links(self):
        items, _ = read_pages({'events': [
            fixture(location='Autre salle', bookingUrl='https://example.org/salle'),
            fixture('2', startsAt='2026-12-12T18:30:00+01:00',
                    bookingUrl='https://example.org/18h'),
        ]})
        _, cards = self.generate(True, items)
        self.assertEqual([card['heure'] for card in cards], ['18:30', '20:30', '20:30'])
        self.assertCountEqual([card['lien_reservation'] for card in cards],
                              ['https://example.org/18h', 'https://example.org/salle', BOOKING])

    def test_expiry_after_merge_and_local_midnight_fallback(self):
        for end, before, after in (
            ('2026-12-13T00:30:00+01:00', '23:29', '23:30'),
            (None, '22:59', '23:00'),
        ):
            items, _ = read_pages({'events': [fixture(endsAt=end)]})
            for time, count in ((before, 1), (after, 0)):
                now = datetime.datetime.fromisoformat(f'2026-12-12T{time}:00+00:00')
                _, cards = self.generate(True, items, now=now)
                self.assertEqual(len(cards), count)

    def test_removed_from_both_sources_and_unsafe_links(self):
        items, _ = read_pages({'events': [fixture(
            bookingUrl='http://example.org/reserver', thumbnailUrl='javascript:alert(1)',
        )]})
        page, cards = self.generate(True, items, links=[])
        self.assertEqual(len(cards), 1)
        self.assertNotIn('javascript:', page)
        self.assertNotIn('http://example.org/reserver', page)
        _, cards = self.generate(True, [], links=[])
        self.assertEqual(cards, [])
