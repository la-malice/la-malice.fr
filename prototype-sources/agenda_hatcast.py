"""Lecture de l’agenda public HatCast et rapprochement des séances."""
import datetime
import difflib
import json
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo


PARIS = ZoneInfo('Europe/Paris')
CHEMIN = '/v1/public/troupes/la-malice/agenda'
# Correspondances éditoriales vérifiées pour les deux matchs de la recette.
LIENS_LINKTREE_CONFIRMES = {
    '4e461db9-6df8-4795-81f7-24275ff9447f':
        'https://www.helloasso.com/associations/arteateou/evenements/match-cambo-12-decembre-26',
    '3c1a0b4a-0525-4c27-aa00-c60088968d03':
        'https://www.helloasso.com/associations/arteateou/evenements/match-cambo-12-decembre-26-2',
}



def instant(value):
    if not isinstance(value, str):
        raise ValueError('Horodatage HatCast absent')
    timestamp = datetime.datetime.fromisoformat(value)
    if timestamp.utcoffset() is None:
        raise ValueError('Horodatage HatCast sans fuseau')
    return timestamp


def lire_agenda(origine, ouvrir=urlopen):
    base = urlsplit(origine)
    if (base.scheme != 'https' or not base.hostname or base.username is not None
            or base.path not in ('', '/') or base.query or base.fragment):
        raise ValueError('Origine HTTPS HatCast invalide')
    url = origine.rstrip('/') + CHEMIN
    spectacles = {}
    curseurs = set()
    requete = url
    for _ in range(20):
        demande = Request(requete, headers={
            'Accept': 'application/json',
            'User-Agent': 'LaMalice-Agenda/1.0',
        })
        with ouvrir(demande, timeout=5) as reponse:
            page = json.load(reponse)
        if not isinstance(page, dict) or not isinstance(page.get('events'), list):
            raise ValueError('Page HatCast invalide')
        for evenement in page['events']:
            if not isinstance(evenement, dict) or any(
                not isinstance(evenement.get(champ), str) or not evenement[champ].strip()
                for champ in ('id', 'title', 'description', 'location', 'startsAt', 'timeZone')
            ):
                raise ValueError('Spectacle HatCast incomplet')
            debut = instant(evenement['startsAt']).astimezone(PARIS)
            fin = instant(evenement['endsAt']) if evenement.get('endsAt') is not None else None
            if evenement['timeZone'] != PARIS.key or (
                fin is not None and fin <= debut.astimezone(datetime.timezone.utc)
            ):
                raise ValueError('Horaire public HatCast invalide')
            carte = dict(
                id_hatcast=evenement['id'],
                titre=evenement['title'].strip(), description=evenement['description'].strip(),
                salle=evenement['location'].strip(), date=debut.date().isoformat(),
                heure=debut.strftime('%H:%M'), heure_fin=None, fin_hatcast=fin,
                format=None, ville=None, adresse=None, prix=None, image=None,
                lien_reservation=evenement.get('bookingUrl'),
                vignette_hatcast=evenement.get('thumbnailUrl'),
            )
            if spectacles.setdefault(evenement['id'], carte) != carte:
                raise ValueError('Séance HatCast contradictoire')
        if 'nextCursor' not in page:
            return list(spectacles.values())
        curseur = page['nextCursor']
        if not isinstance(curseur, str) or not curseur or curseur in curseurs:
            raise ValueError('Curseur HatCast invalide')
        curseurs.add(curseur)
        requete = f"{url}?{urlencode({'cursor': curseur})}"
    raise ValueError('Trop de pages HatCast')


def fusionner(linktree, hatcast, normaliser):
    def indexer(cartes):
        index = {}
        for position, carte in enumerate(cartes):
            date, heure, titre = carte['date'], carte['heure'], normaliser(carte['titre'])
            if date and not date.startswith('--') and heure and titre:
                index.setdefault((date, heure, titre), []).append(position)
        return index

    liens = indexer(linktree)
    publics = indexer(hatcast)
    cartes = list(linktree)
    rapprochees = set()
    liens_rapproches = set()

    def rapprocher(position, candidat):
        public, lien = hatcast[position], linktree[candidat]
        reservation = public['lien_reservation'] or lien['lien_reservation']
        publique = urlsplit(public['lien_reservation'] or '')
        precise = urlsplit(lien['lien_reservation'] or '')
        chemin = publique.path.rstrip('/')
        if (publique.hostname and precise.hostname
                and publique.hostname.lower().removeprefix('www.') == 'helloasso.com'
                and precise.hostname.lower().removeprefix('www.') == 'helloasso.com'
                and chemin.startswith('/associations/')
                and len(chemin.strip('/').split('/')) == 2
                and precise.path.startswith(chemin + '/evenements/')):
            reservation = lien['lien_reservation']
        cartes[candidat] = {
            **public,
            'lien_reservation': reservation,
        }
        rapprochees.add(position)
        liens_rapproches.add(candidat)

    for position, public in enumerate(hatcast):
        url = LIENS_LINKTREE_CONFIRMES.get(public.get('id_hatcast'))
        if not url:
            continue
        candidats = [i for i, lien in enumerate(linktree) if lien['lien_reservation'] == url]
        if len(candidats) == 1 and candidats[0] not in liens_rapproches:
            rapprocher(position, candidats[0])

    for cle, positions in publics.items():
        candidats = liens.get(cle, [])
        if len(positions) != 1 or len(candidats) != 1:
            continue
        position, candidat = positions[0], candidats[0]
        if position in rapprochees or candidat in liens_rapproches:
            continue
        public, lien = hatcast[position], linktree[candidat]
        salle = normaliser(lien['salle'] or '')
        lieu = normaliser(public['salle'])
        ville = normaliser(lien['ville'] or '')
        if any(partie and f' {partie} ' not in f' {lieu} ' for partie in (salle, ville)):
            continue
        rapprocher(position, candidat)

    # Des titres éditoriaux différents peuvent désigner la même séance. Exiger
    # une date, une heure, une salle et un mot distinctif communs, puis refuser
    # tout rapprochement ambigu dans l'un ou l'autre sens.
    generiques = {'malice', 'match', 'spectacle', 'improvisation', 'impro',
                  'cabaret', 'theatre', 'contre', 'avec', 'soiree'}

    def compatibles(lien, public):
        if not lien['date'] or lien['date'].startswith('--') or not lien['heure']:
            return False
        if (lien['date'], lien['heure']) != (public['date'], public['heure']):
            return False
        salle = normaliser(lien.get('salle') or '')
        lieu = normaliser(public.get('salle') or '')
        ville = normaliser(lien.get('ville') or '')
        salles_public = [normaliser(partie) for partie in (public.get('salle') or '').split(',')]
        salle_proche = any(len(salle) >= 8 and difflib.SequenceMatcher(None, salle, partie).ratio() >= 0.92
                           for partie in salles_public)
        if not salle or (f' {salle} ' not in f' {lieu} ' and not salle_proche):
            return False
        if ville and f' {ville} ' not in f' {lieu} ':
            return False
        mots_lien = set(normaliser(lien['titre']).split()) - generiques
        mots_public = set(normaliser(public['titre']).split()) - generiques
        return any(len(mot) >= 5 for mot in mots_lien & mots_public)

    candidats = {p: [i for i, lien in enumerate(linktree)
                      if i not in liens_rapproches and compatibles(lien, public)]
                 for p, public in enumerate(hatcast) if p not in rapprochees}
    for position, correspondances in candidats.items():
        if len(correspondances) != 1:
            continue
        candidat = correspondances[0]
        if sum(candidat in autres for autres in candidats.values()) == 1:
            rapprocher(position, candidat)
    cartes.extend(carte for position, carte in enumerate(hatcast) if position not in rapprochees)
    return cartes
