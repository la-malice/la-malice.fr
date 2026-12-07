"""Lecture de l’agenda public HatCast et rapprochement des séances."""
import datetime
import json
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo


PARIS = ZoneInfo('Europe/Paris')
CHEMIN = '/v1/public/troupes/la-malice/agenda'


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
    rapproches = set()
    for cle, positions in publics.items():
        candidats = liens.get(cle, [])
        if len(positions) != 1 or len(candidats) != 1:
            continue
        position, candidat = positions[0], candidats[0]
        public, lien = hatcast[position], linktree[candidat]
        salle = normaliser(lien['salle'] or '')
        lieu = normaliser(public['salle'])
        ville = normaliser(lien['ville'] or '')
        if any(partie and f' {partie} ' not in f' {lieu} ' for partie in (salle, ville)):
            continue
        cartes[candidat] = {
            **public,
            'lien_reservation': public['lien_reservation'] or lien['lien_reservation'],
        }
        rapproches.add(position)
    cartes.extend(carte for position, carte in enumerate(hatcast) if position not in rapproches)
    return cartes
