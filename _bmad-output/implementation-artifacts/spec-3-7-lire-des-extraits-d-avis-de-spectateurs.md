---
title: 'Lire des extraits d’avis de spectateurs'
type: 'feature'
created: '2026-12-06'
status: 'done'
route: 'one-shot'
baseline_commit: 'e24687226b13948c01a623e72831e3f9a9fad8e1'
---

# Lire des extraits d’avis de spectateurs

## Intention

Présenter quelques retours de spectateurs sous les prochaines dates. La maquette compare trois citations fictives à l’invitation Google validée en 3.6. Émilie doit choisir les extraits réels. Vérifier leurs conditions de réutilisation et leur attribution avant de renseigner la sélection publique.

## Ordre de revue

1. Vérifier les citations intégrées à la page et le bouton dans [l’état avec avis](https://patrices-macbook-pro.tail3f7249.ts.net:20043/?avis=avec&rev=6eab611d40b6#avis-spectateurs).
2. Comparer avec [l’état sans avis](https://patrices-macbook-pro.tail3f7249.ts.net:20043/?avis=sans&rev=6eab611d40b6#avis-spectateurs).
3. Retrouver l’emplacement public après les prochaines dates. [index.html:546](../../index.html#L546)
4. Vérifier où sont définis les deux états privés. [preview-spectator-reviews.py:152](../../scripts/preview-spectator-reviews.py#L152)

5. Voir le [fond violet sur Festibask’impro](https://patrices-macbook-pro.tail3f7249.ts.net:20043/?avis=avec&rev=6eab611d40b6#festibask-impro), proposé dans cet aperçu uniquement.

## Vérifications

- Build Pages réussi. L’artefact contient le texte et le bouton de la 3.6. Les trois citations, le libellé de la maquette, l’API de test et le fond violet Festibask sont absents de l’artefact.
- Liens HTTPS vérifiés en Chromium à 320, 390 et 1 280 px. Carrousel automatique sur téléphone, avec balayage, touches fléchées et pause/reprise intégrée au compteur. La lecture automatique démarre quand les cartes sont visibles, prévoit au moins sept secondes par avis et respecte la préférence de réduction des animations. Trois citations de largeurs différentes sur ordinateur, intégrées au fond de la page avec un filet coloré. Sur téléphone, le bord de la carte suivante reste visible. Balayage et navigation au clavier vérifiés à 320 et 390 px, ainsi que l’avancement automatique, la pause et la reprise à 390 px. Ancre visible, focus visible via Tab, activation au toucher et par Entrée vérifiées. La navigation vers Google a été interceptée. Aucun appel externe lors du test. L’accueil d’aperçu utilise les polices de repli pour éviter le chargement de Google Fonts.
- Les cartes s’affichent à la réponse de l’API locale. Sur une connexion ralentie, l’invitation de la 3.6 peut apparaître brièvement avant elles. Une erreur de l’API affiche un message distinct.

## Fermeture de l’aperçu

- Session 7852, PID 13235. Commande `python3 -u scripts/preview-spectator-reviews.py --port 18771` dans le worktree `/Users/patrice/GitHub/la-malice.fr-3-7-lire-des-extraits-d-avis-de-spectateurs`.
- Proxy HTTPS Tailscale Serve 20043, tailnet uniquement, vers `http://127.0.0.1:18771`. Vérifier cette cible dans `tailscale serve status` avant de retirer le proxy avec `tailscale serve --https=20043 off`, puis arrêter la session de la story.
