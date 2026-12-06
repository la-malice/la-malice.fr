---
title: 'Laisser un avis sur Google'
type: 'feature'
created: '2026-12-06'
status: 'done'
route: 'one-shot'
---

# Laisser un avis sur Google

Un spectateur peut laisser un avis depuis la rubrique « Avis des spectateurs », après les prochaines dates. Le lien officiel fourni par Patrice cible le parcours Google de rédaction d’avis. Google Maps identifie la fiche comme « La Malice », troupe d’arts scéniques, avec le site la-malice.fr. Google peut demander une connexion pour accéder à la saisie. Aucun avis soumis.

## Ordre de revue

1. Repérer le bouton dans [Avis des spectateurs](../../index.html#avis-spectateurs), entre les prochaines dates et les actualités.
2. Relire le bouton sur téléphone dans [l’aperçu privé](https://patrices-macbook-pro.tail3f7249.ts.net:20043/?rev=82e5ebc386c5#avis-spectateurs). La relecture d’Émilie reste ouverte.

Les futurs extraits pourront rejoindre cette rubrique après la sélection d’Émilie et la vérification des conditions de réutilisation et d’attribution prévues par la story 3.7.

## Vérifications et fermeture de l’aperçu

- Build Pages réussi. HTML servi en HTTPS identique à l’artefact. Ancre visible dans Chromium à 320, 390 et 1 280 px. Activation au toucher à 320 et 390 px, et parcours Tab, focus visible et Entrée à 1 280 px. La navigation du bouton a été interceptée dans ces tests. La fiche Google a été vérifiée séparément.
- Serveur loopback lancé depuis le worktree de la story. Session 25427, PID 90014. Commande `python3 -u -m http.server 18770 --bind 127.0.0.1 --directory /private/tmp/la-malice-3-6.u0sjIs/pages`.
- Tailscale Serve écoute sur 20043 en tailnet uniquement et pointe vers `http://127.0.0.1:18770`. À la clôture, vérifier la cible dans `tailscale serve status`, retirer ce proxy avec `tailscale serve --https=20043 off`, puis arrêter la session du serveur.

## Validation locale

Patrice a validé l’aperçu de la story 3.6 le 6 décembre 2026 après le déplacement de la rubrique et la révision du texte. La relecture sur téléphone par Émilie reste ouverte. Le build Pages de clôture est vérifié. Le serveur local a été arrêté et le proxy Tailscale retiré. [Trace de validation](../../docs/discovery/validation-apercu-avis-google.md)
