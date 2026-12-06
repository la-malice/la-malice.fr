---
title: 'Comprendre la vie associative et candidater'
type: 'feature'
created: '2026-12-06'
status: 'done'
route: 'one-shot'
---

# Comprendre la vie associative et candidater

La rubrique « La troupe » présente les entraînements réservés aux adhérents et propose une candidature par e-mail selon les places disponibles.

## Sources et décisions éditoriales

- Le [dossier produit, parcours et validations](../../../la-malice.fr-prd-futur-site/_bmad-output/specs/spec-la-malice-futur-site/parcours-contenus-et-validations.md#découvrir-la-troupe-la-suivre-et-la-soutenir-uj-03-cap-4-à-cap-6) indique que les ateliers sont réservés aux adhérents et qu’une personne peut écrire pour candidater selon les places disponibles. Le [rapprochement des sources du PRD](../../../la-malice.fr-prd-futur-site/_bmad-output/planning-artifacts/prds/prd-la-malice-futur-site-2026-12-03/reconcile-sources.md) cite la même adresse candidate pour les demandes de spectacle, d’adhésion et de partenariat.
- Le test de réception du 5 décembre est documenté dans la [story 2.2](spec-2-2-joindre-la-troupe-apres-la-comparaison.md#vérification-du-5-décembre-2026). Confirmer qui traite les candidatures avant ouverture du parcours.
- Émilie doit relire la présentation de la troupe, la fréquence des entraînements et l’encadrement par des coachs professionnels, rapportés par Patrice. Préciser avec elle ce que « joue chaque semaine » recouvre avant d’ajouter cette mention. Confirmer le nom du CCAS et le texte du remerciement avant leur éventuelle publication.

## Ordre de revue

1. Vérifier la présentation et le bouton « Programmer La Malice », qui mène au comparatif des formats. [index.html:154](../../index.html#L154)
2. Sur téléphone connecté à Tailscale, ouvrir [La troupe](http://100.100.23.15:8235/#presentation), puis repérer l’action [Écrire pour candidater](http://100.100.23.15:8235/#candidater). Vérifier que les places sont une condition de candidature et que l’action ouvre un brouillon à la bonne adresse. [index.html:164](../../index.html#L164)
3. Sur ordinateur, ouvrir l’[aperçu local](http://127.0.0.1:8235/). Rejoindre « La troupe » au clavier et appuyer sur Tab pour atteindre « Programmer La Malice », puis à nouveau pour atteindre « Écrire pour candidater ». Le focus doit être visible et Entrée doit activer le lien.

## Vérifications du 6 décembre 2026

- Build Pages et contrôle du diff réussis.
- Chrome émulé à 320, 390 et 1 280 px. Le lien est atteint par Tab après l’entrée dans la rubrique, son focus est visible et Entrée active le bon `mailto:`. Le toucher active aussi le lien à 320 et 390 px. L’activation a été interceptée dans le navigateur.
- Aperçu servi depuis le worktree de la story avec `python3 -m http.server 8235 --bind <adresse> --directory /tmp/la-malice-3-2.Jq6eTE/site`. Sessions 22404 sur loopback et 1190 sur l’adresse Tailscale. L’accès Tailscale a été vérifié depuis le Mac.

## Validation locale

Patrice valide la version avec la présentation étoffée et le bouton « Programmer La Malice » et demande la clôture locale le 6 décembre 2026. Le build Pages est vérifié et les aperçus locaux sont arrêtés. Les validations éditoriales et la prise en charge des candidatures restent à confirmer avant publication.
