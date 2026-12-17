# Correct Course · Réunir la preview et le site publiable

## Déclencheur et preuves

Patrice a signalé le 7 décembre 2026 que les contenus de la preview étaient plus avancés que le suivi BMad et qu’il voulait préparer la mise en ligne à l’arrivée du logo d’Émilie. Il a approuvé la réorganisation du suivi. Le site public actualise déjà ses dates Linktree et ses cartes Instagram depuis la collecte Mac et GitHub Actions. La preview Cloudflare utilise une version figée à la révision de données `cfe734e`. Sa variante de revue comporte les galeries privées. Le SEO vit dans le commit `0d003ac`, les photos dans le worktree 2.5 et le prototype HatCast dans `feat/agenda-hatcast`. La route publique HatCast a répondu HTTP 200 avec une liste vide le 7 décembre. La suite actuelle présente sept échecs liés à une assertion sur le balisage du titre, à remettre au vert sur le gabarit commun.

## Impact

Le changement est une réorganisation du backlog. La SPEC de la branche `feat/prd-futur-site` et l’ADR-0004 proposée sur `feat/architecture-futur-site` décrivent le phasage historique Linktree puis HatCast. La cible de préparation est maintenant un candidat qui couvre les deux sources, avec revue d’activation avant mise en ligne. Les textes approuvés restent la référence éditoriale. Les critères de publication des médias et les validations de gouvernance restent applicables. Aucune adoption de l’ADR proposée ni autorisation de mise en production ne découle de cet ajustement.

## Approche retenue

Ajuster les stories existantes et réunir les contributions dans un même build. Les deux parcours du site, le générateur et les essais déjà faits sont réutilisables. L’effort principal est l’intégration et la recette du gabarit, des sources et du circuit de publication. Les points à vérifier avant de dater la mise en ligne sont les médias autorisés, une date HatCast réelle et la répétition de la bascule.

## Changements appliqués

| Sujet | Avant | Après |
| --- | --- | --- |
| 1.4 · SEO | Backlog générique | En revue sur le travail existant. Reprendre le SEO dans le gabarit de la preview et vérifier l’indexation après sortie. |
| 2.5 · Photos | Quatre formats à illustrer | Trois formats illustrés en revue privée. Finaliser les médias autorisés et leur intégration. |
| 3.3 · Soutien | Backlog | Bloc à créer en parallèle, avec destinations confirmées. |
| 3.4 · Ressources | Rubrique à concevoir | En revue. Les deux entrées existent et leurs liens répondent. Vérifier la reprise dans le build. |
| 4.1–4.6 · Publication | Circuit futur et aperçu traités dans des stories séparées | Un même trajet du paquet généré à la mise en ligne. Réutiliser la collecte existante et livrer scripts, skill et reprise. |
| 5.1–5.3 · HatCast | Lot après le lancement Linktree | API publique vérifiée, prototype à porter, scénario réel et recette des deux sources au sein du candidat de lancement. |

## Passage à l’implémentation

Patrice pilote l’intégration et la préparation technique. La relecture éditoriale et graphique couvre les textes, les visuels et le logo. Nicolas contribue à la vérification des dates publiques et des attributions concernées. L’ordre de travail et les preuves attendues figurent dans [les epics](epics.md). Le premier travail de développement consiste à réunir le gabarit de la preview et les contributions SEO, formats et Ressources, puis à vérifier la génération des contenus officiels sur ce gabarit.
