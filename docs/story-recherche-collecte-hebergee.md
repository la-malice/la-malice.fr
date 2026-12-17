# Story 4.2 — Rechercher une collecte indépendante du Mac

**Statut : à faire.** Sujet distinct du circuit provisoire de publication utilisant le Mac (story 4.8). Cette recherche ne conditionne pas la première bascule en production.

En tant que responsable du site, je veux que les données Instagram et Linktree soient récupérées depuis un service hébergé afin que les actualisations ne dépendent plus de la disponibilité du Mac.

## Critères d'acceptation

- Retrouver automatiquement les nouvelles publications du compte Instagram de La Malice et les liens Linktree utiles, avec une qualité au moins équivalente à la collecte Mac, sans accès administrateur Instagram ni abonnement Linktree.
- Comparer les solutions selon les accès réellement disponibles, les conditions d'utilisation, la fraîcheur, les coûts, l'exploitation et la pérennité. Une piste ou un simple code d'intégration n'est pas une collecte vérifiée.
- Depuis un environnement hébergé, tester des ajouts et retraits réels ou des fixtures représentatives, les indisponibilités, la conservation de la dernière donnée valide et la reprise.
- Exécuter un parcours complet hors production jusqu'à une preview protégée : collecte, génération des dates et actualités, déploiement et vérification. Mesurer la fraîcheur. Ne pas exposer les médias privés.
- Documenter migration et retour arrière ; ne remplacer le collecteur Mac en production qu'après validation du résultat et décision explicite.

## Point de départ

Le 17 décembre 2026, le runner GitHub récupérait HatCast et l'instantané social déjà sauvegardé, mais pas de publication Instagram datée ; Linktree renvoyait HTTP 403. Le déploiement protégé vers Cloudflare a été testé depuis GitHub avec cet instantané, puis la version précédente a été restaurée. L'oEmbed du profil Instagram répondait, sans démonstration de la récupération de publications structurées. Ces résultats ne prouvent pas qu'aucune solution hébergée n'existe.
