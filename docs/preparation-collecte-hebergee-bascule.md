# Préparation de la collecte hébergée et de la bascule

État au 17 décembre 2026. Document de travail de la branche `feat/4-2-collecte-hebergee-preview`. Il ne constitue ni une validation éditoriale ni une autorisation de mise en production.

## Essais GitHub Actions

La sonde s'exécute sur un runner GitHub hébergé, sans accès au Mac et sans secret ni déploiement. Résultats de l'exécution [49996962315](https://github.com/la-malice/la-malice.fr/actions/runs/49996962315) :

- HatCast : quatre dates publiques reçues.
- Dernier instantané public `data/sources-sociales` : trois actualités et quatre liens de spectacles. Il est consultable mais sa fraîcheur dépend encore de la collecte existante.
- Instagram : aucune publication datée accessible par le navigateur automatisé du runner ; ce test ne démontre pas qu'aucune autre intégration n'est possible.
- Linktree : réponse HTTP 403. Les [conditions Linktree](https://linktr.ee/s/terms) interdisent la collecte automatisée des contenus des profils ; il faut identifier une voie autorisée ou une autre source, en préservant si possible la saisie unique.

La sonde est volontairement en échec si une source manque. Elle ne modifie ni la preview ni la production.

## Preview : travaux restant à réaliser

1. Déterminer un accès autorisé et exploitable aux nouvelles actualités Instagram et aux changements Linktree. Tant que ce point est ouvert, ne pas annoncer une actualisation complète et autonome. Définir explicitement la conservation du dernier instantané en cas de panne et signaler son âge.
2. Adapter le générateur et le déploiement de la revue au runner hébergé. La revue et ses médias non validés ne doivent pas être committés dans le dépôt public ni exposés dans les journaux ou les artefacts accessibles. Stocker les clés dédiées dans un environnement protégé, limité à la preview.
3. Prévoir un état durable pour les empreintes, la version Cloudflare active et la reprise après interruption ; sérialiser les déploiements et arrêter sur modification concurrente. Préserver les secrets de revue et le routage protégé des médias.
4. Effectuer un premier déploiement réel depuis GitHub, vérifier les dates et les actualités dans la revue authentifiée, ainsi que l'absence d'accès anonyme et le noindex ; tester changement, retrait, absence de changement et panne. Ensuite seulement désactiver la tâche Mac **de preview**.
5. Programmer la tâche hébergée et vérifier effectivement son exécution. Les [tâches planifiées GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) s'exécutent sur la branche par défaut : une branche de test seule ne suffit pas. En dépôt public, GitHub peut désactiver la planification après 60 jours sans activité.

## Bascule de production à préparer

La production actuelle est publiée par GitHub Pages depuis `main`. Ne pas pousser `main` pour activer la collecte sans considérer cet effet. Les décisions déjà consignées dans le lot de lancement prévoient `main` pour le développement et `prod` pour la production, la promotion de l'archive exactement relue, puis la conservation du dernier site publié en cas d'échec.

- Documenter et répéter la transition du workflow Pages actuel vers la référence `prod`, y compris un retour arrière vérifié.
- Identifier l'archive finale approuvée et son empreinte ; promouvoir cette archive sans reconstruction ni nouvel appel IA, sur demande explicite.
- Prévoir que les actualisations utilisent le code de `prod`, éviter les publications concurrentes et vérifier l'effet public, les retraits et la reprise après échec.
- Terminer la validation des photos, galeries, avis, droits et logo, puis la recette humaine du candidat final.
- Ne désactiver le collecteur Mac de production qu'après validation du circuit hébergé et de sa reprise. Ce collecteur est distinct de la tâche Mac de preview.

Aucune de ces étapes de bascule n'est attestée par la sonde ; aucune production n'a été déployée dans cet exercice.

## Pistes officielles examinées le 17 décembre 2026

- Linktree propose son propre serveur MCP à `https://mcp.linktr.ee/mcp`, associé à une connexion OAuth du titulaire. Son [aide officielle](https://linktr.ee/help/articles/15551042-how-to-manage-your-linktree-with-ai-tools) annonce cet accès sur les formules Premium et indique que l'outil agit avec les droits de l'administrateur. Il reste à vérifier le forfait du compte, les fonctions de lecture réellement exposées, la durée de l'autorisation et la possibilité d'un accès exploitable de manière récurrente depuis Actions. Aucun accès en lecture seule n'est établi à ce stade.
- Pour Instagram, la piste officielle est l'API avec connexion Instagram d'un compte professionnel et autorisation par son gestionnaire ; le compte Instagram de La Malice et les droits disponibles restent à vérifier. L'endpoint [oEmbed](https://developers.secure.facebook.com/docs/graph-api/reference/instagram-oembed) attend déjà l'URL de chaque publication et ne découvre donc pas les nouvelles publications d'un compte. L'existence de services RSS tiers ne démontre ni leur autorisation par Meta ni leur pérennité.
- Dans l'attente de ces accès, la lecture de l'instantané existant permet un essai technique partiel, pas une preuve d'actualisation des sources. Le test complet de déploiement GitHub et la programmation ne sont pas réalisés.

## Essai de déploiement depuis GitHub du 17 décembre 2026

Le [job 154129079608](https://github.com/la-malice/la-malice.fr/actions/runs/50001626078/job/154129079608), exécuté sur un runner hébergé, a généré la revue à partir de l'instantané social sauvegardé et de HatCast, créé et déployé la version Cloudflare `092e8264-d205-4fac-b6d1-c17ca536c7ef`, contrôlé le noindex et le refus d'accès anonyme à la revue et à un média, puis restauré la version précédente et revérifié ces protections. La tâche Mac de preview a été suspendue pour éviter la concurrence, puis réactivée. Les copies temporaires des secrets GitHub ont été supprimées.

Cet essai établit le parcours de déploiement et de restauration ; il n'établit ni la collecte de nouvelles données Instagram ou Linktree, ni une planification durable, ni une vérification visuelle de la revue authentifiée. La version d'essai utilisait un instantané social existant ; la preview a été restaurée après l'essai. Le reste de l'exécution GitHub comprenait une sonde indépendante des sources, dont le résultat doit être interprété séparément.

## Recherche sans accès Instagram ni abonnement Linktree

La [sonde GitHub du 17 décembre](https://github.com/la-malice/la-malice.fr/actions/runs/50002045275) a obtenu du point oEmbed officiel de Meta un code d'intégration pour le profil Instagram, sans identifiant. Le rendu réel, son contenu et sa mise à jour restent à vérifier ; le code seul ne prouve pas l'obtention de publications structurées pour la maquette actuelle. La collecte existante du profil échoue toujours sur le runner. Côté Linktree la même sonde reçoit toujours HTTP 403. Aucun circuit de collecte complet n'est activé.

La formule gratuite de [RSS.app](https://help.rss.app/en/articles/10547439-my-account-faq) ne prend pas en charge les flux sociaux, contrairement à certaines descriptions tierces. Un tiers capable de produire un flux peut être étudié mais sa fiabilité, son tarif et ses droits d'accès n'ont pas été établis pour La Malice. L'interface Linktree permet d'utiliser un flux RSS comme entrée ; ce n'est pas une exportation des liens Linktree existants et cela imposerait de réorganiser leur source de saisie.
