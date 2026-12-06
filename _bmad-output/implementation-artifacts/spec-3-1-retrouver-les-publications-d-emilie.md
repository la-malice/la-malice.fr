---
title: 'Retrouver les publications d’Émilie'
type: 'feature'
created: '2026-12-06'
status: 'done'
route: 'one-shot'
---

# Retrouver les publications d’Émilie

Le guide décrit le relais observé et la relance manuelle après échec. La reprise automatique après acceptation de l’événement relève de 4.6.

## Revue locale

- [Sans cartes](http://127.0.0.1:8234/sans-cartes.html#actualites). Un gabarit temporaire sans cartes de repli et une liste Instagram vide permettent de vérifier l’état sans cartes. Le générateur conserve normalement le repli du gabarit si le flux ne fournit aucune carte exploitable.
- [Agenda indisponible](http://127.0.0.1:8234/panne-agenda.html#actualites). Une observation Linktree indisponible passée au générateur masque la section Dates et ses raccourcis. Les cartes Instagram de repli restent présentes.
- Chrome émulé à 320 et 390 px. Le lien dans Actualités est visible et la touche Entrée atteint l’URL exacte du compte Instagram. La requête vers Instagram a été interceptée pour isoler le test.
- Build Pages et 21 tests du générateur réussis. Les deux pages de revue sont générées après le build dans un répertoire temporaire servi sur le Mac.
- Le contrôle du site du 6 décembre a retrouvé le [reel du 4 décembre](https://www.instagram.com/lamaliceimprovise/reel/DgiYnKPRlds/) dans une carte. [Exécution Pages correspondante](https://github.com/la-malice/la-malice.fr/actions/runs/47524185895). La relance en production est documentée et reste à exécuter uniquement en cas de besoin autorisé.

## Ordre de revue proposé

- Vérifier le déroulé de la collecte et les étapes de relance. [gestion-premiere-page.md](../../docs/gestion-premiere-page.md#relancer-pages-après-un-échec)
- Ouvrir les deux scénarios ci-dessus et repérer le lien permanent depuis Actualités.

## Validation

Patrice valide la revue de la story 3.1 et autorise son intégration dans main local.
