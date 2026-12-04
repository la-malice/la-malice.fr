---
title: 'Joindre la troupe après la comparaison'
type: 'feature'
created: '2026-12-04'
status: 'in-review'
route: 'one-shot'
---

# Joindre la troupe après la comparaison

## Intent

**Besoin.** Après avoir comparé les formats, une salle peut proposer une représentation et une autre troupe peut proposer une rencontre.

**Approche.** L’aperçu ajoute « Nous contacter » après les quatre formats. Le lien utilise une adresse fictive et dépend du gestionnaire de messagerie configuré sur l’appareil. Le build Pages ordinaire exclut l’action et sa destination.

## Ordre de revue proposé

1. [Emplacement après les formats](../../index.html) et [bloc d’aperçu](../../scripts/build-contact-preview.sh). Sur téléphone, arriver au comparatif depuis « Programmer La Malice ». Une personne représentant une salle et une personne d’une autre troupe doivent chacune repérer l’action. Au clavier, vérifier le focus et activer avec Entrée.
2. [Validations du comparatif](../../docs/discovery/validation-comparatif-formats.md). Les relectures de Nicolas, le rapprochement Promo 2006–Retrouvailles et la validation de la page et du libellé par Émilie restent ouverts.

## Preuves et validations du contact

Le SPEC de la branche `feat/prd-futur-site` présente `contact@la-malice.fr` comme candidate. La requête DNS MX du 4 décembre retourne `mx1.forwardemail.net` et `mx2.forwardemail.net` pour le domaine. La recherche dans Gmail sur l’adresse exacte n’a retourné aucun message. Les MX identifient le service du domaine. L’alias et sa destination restent à confirmer.

Avec l’autorisation explicite de Patrice pour l’envoi, utiliser un message d’essai identifiable et consigner séparément les résultats suivants.

- **Routage et remise.** Confirmer l’existence de l’alias, sa destination et la remise à cette destination.
- **Réception.** Faire confirmer la présence du message dans la boîte attendue par la personne qui y a accès.
- **Suivi.** Identifier la personne chargée de relever la boîte et vérifier qu’elle peut prendre en charge la demande d’essai.

## Reproduire l’aperçu

Depuis le worktree, choisir un dossier neuf et un port libre.

```sh
apercu=$(mktemp -d)
./scripts/build-contact-preview.sh "$apercu/revue"
python3 -m http.server 8765 --bind 127.0.0.1 --directory "$apercu/revue"
```

Ouvrir http://127.0.0.1:8765/#programmer avec le port retenu. En cas d’échec de génération, utiliser un nouveau dossier de sortie.

Chrome a vérifié à 320, 390 et 1280 px la position de l’action, sa taille, le focus visible et l’activation avec Entrée. L’activation tactile a été vérifiée à 320 et 390 px. Le lien de test a été intercepté avant ouverture d’une messagerie. La revue avec une salle et une troupe et l’essai de remise, réception et suivi restent ouverts.
