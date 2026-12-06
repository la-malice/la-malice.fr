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

1. Retrouver l’emplacement public après les prochaines dates. [index.html:554](../../index.html#L554)
2. Relancer la maquette avec `python3 scripts/preview-spectator-reviews.py` pour comparer les états avec et sans avis. [preview-spectator-reviews.py:60](../../scripts/preview-spectator-reviews.py#L60)
3. Consulter la [validation des avis intégrés à la page et du violet de Festibask’impro](../../docs/discovery/validation-apercu-extraits-avis.md).

## Vérifications

- Build Pages réussi. L’artefact contient le texte et le bouton de la 3.6. Les trois citations, le libellé de la maquette et l’API de test sont absents de l’artefact. Le fond violet Festibask et le comportement du carrousel sont intégrés à la page.
- Liens HTTPS vérifiés en Chromium à 320, 390 et 1 280 px. Carrousel automatique sur téléphone, avec balayage, touches fléchées et pause/reprise intégrée au compteur. La lecture automatique démarre quand les cartes sont visibles, prévoit au moins sept secondes par avis et respecte la préférence de réduction des animations. Trois citations de largeurs différentes sur ordinateur, intégrées au fond de la page avec un filet coloré. Sur téléphone, le bord de la carte suivante reste visible. Balayage et navigation au clavier vérifiés à 320 et 390 px, ainsi que l’avancement automatique, la pause et la reprise à 390 px. Ancre visible, focus visible via Tab, activation au toucher et par Entrée vérifiées. La navigation vers Google a été interceptée. Aucun appel externe lors du test. L’accueil d’aperçu utilise les polices de repli pour éviter le chargement de Google Fonts.
- Les cartes s’affichent à la réponse de l’API locale. Sur une connexion ralentie, l’invitation de la 3.6 peut apparaître brièvement avant elles. Une erreur de l’API affiche un message distinct.

## Fermeture de l’aperçu

- La session 7852 (PID 13235) a été arrêtée. Le proxy HTTPS Tailscale Serve 20043 vers `http://127.0.0.1:18771` a été retiré après vérification de sa cible.
