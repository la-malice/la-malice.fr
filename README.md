# La Malice — centre de contrôle du site

Ce dépôt rassemble le travail sur le site de La Malice, ses décisions et ses procédures de livraison. `main` correspond au site actuellement en production ; `preview` est la branche de travail du futur site et de sa revue privée Cloudflare.

## Commencer ici

- [Guide pratique : prompts et commandes](docs/guide-prompts-et-commandes.md) : quoi demander à Codex pour préparer une modification, revoir le site, publier ou revenir en arrière.
- [Cycle de livraison](docs/WORKFLOW.md) : branches, worktrees et différence entre revue et production.
- [Gouvernance](docs/PROJECT_GOVERNANCE.md) et [règles du projet](AGENTS.md) : rôles, décisions et sources de vérité.
- [Découverte](docs/discovery/README.md) et [décisions techniques](docs/adr/) : contexte et choix documentés.

Pour le futur site, partir de `preview` et utiliser un worktree dédié. Une intégration dans `preview` ne constitue pas une publication en production. Le workflow actuel de `main` publie sur GitHub Pages : la bascule est un geste distinct, demandé explicitement après revue.
