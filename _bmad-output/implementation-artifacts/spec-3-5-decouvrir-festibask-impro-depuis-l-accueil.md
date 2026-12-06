---
title: 'Découvrir Festibask’impro depuis l’accueil'
type: 'feature'
created: '2026-12-06'
status: 'done'
route: 'one-shot'
---

# Découvrir Festibask’impro depuis l’accueil

La rubrique « Les actualités » présente le festival de théâtre d’improvisation organisé à Anglet par La Malice et renvoie vers son site pour le programme et les informations pratiques. Le texte s’appuie sur « Le mot des organisateurs » dans le fichier index.html du projet festibask-impro.fr. La validation éditoriale d’Émilie reste ouverte.

## Ordre de revue

1. Lire l’encart sous les actualités. [Accueil](../../index.html#festibask-impro)
2. Ouvrir directement [l’encart dans l’aperçu privé](https://patrices-macbook-pro.tail3f7249.ts.net:20043/#festibask-impro). Vérifier que Tab affiche le focus et qu’Entrée ou le toucher ouvre le site du festival.

## Vérifications et fermeture de l’aperçu

- Build Pages vérifié. HTTPS 200 et contenu identique à l’artefact. Chrome émulé à 320, 390 et 1 280 px. Navigation vérifiée au clavier et au toucher avec interception de la destination. Le site du festival a répondu séparément en HTTPS 200.
- L’encart reste présent lorsque le prototype retire l’agenda. La suite du prototype reproduit les sept échecs de sous-tests déjà présents sur main, liés à la chaîne attendue dans le titre d’accueil.
- Serveur lancé depuis le worktree de la story dans la session 42386, PID 82287. Commande : `python3 -u -m http.server 18769 --bind 127.0.0.1 --directory /private/tmp/la-malice-3-5.Zh5d3X/pages`.
- Tailscale Serve, port HTTPS 20043, tailnet uniquement, vers `http://127.0.0.1:18769`. À la clôture, vérifier la cible dans `tailscale serve status` avant de retirer ce seul proxy avec `tailscale serve --https=20043 off`, puis arrêter la session du serveur.

## Validation locale

Patrice a confirmé l’affichage de l’encart sur son téléphone et validé l’aperçu le 6 décembre 2026. Le serveur de revue est arrêté, le proxy 20043 est retiré et le build Pages est vérifié. [Trace de validation](../../docs/discovery/validation-apercu-festibask-impro.md)
