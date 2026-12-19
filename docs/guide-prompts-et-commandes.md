# Guide pratique — prompts et commandes La Malice

Ce guide aide Patrice à demander une action à Codex ou à retrouver une commande. Les exemples sont à adapter : les noms de branches, l'état de la preview et le paquet peuvent évoluer. Avant d'agir, Codex doit relire l'état réel et les règles du dépôt.

## Retrouver ce guide

Dans un nouveau chat, on peut demander :

> Retrouve dans le dépôt le guide des prompts et commandes La Malice. Vérifie aussi les worktrees et les branches si le guide n'est pas sur la branche courante, puis aide-moi à choisir la bonne action.

Le dépôt peut contenir plusieurs worktrees. `git worktree list` indique les dossiers et leurs branches ; le fichier à chercher est `docs/guide-prompts-et-commandes.md`.

## Prompts à copier dans Codex

### Voir où on en est

> Quel est l'état du futur site La Malice ? Vérifie la preview, le candidat, les retours attendus et les points restant avant publication. Ne modifie rien.

Pour revoir le site :

> Quel lien complet de preview Cloudflare puis-je utiliser pour la revue avec Émilie et Doudou ? Vérifie qu'il fonctionne. Ne rends pas publics les médias privés.

Le lien de partage privé peut contenir une clé : ne pas le recopier dans un fichier versionné ou un message public.

### Préparer une modification

> Je veux modifier [description]. Vérifie l'existant, travaille depuis `preview` dans un worktree dédié, applique les changements et teste-les. Prépare une preview pour relecture, sans publier en production.

Pour un sujet déjà commencé :

> Reprends [sujet] dans son worktree. Vérifie l'état actuel et les changements existants, puis termine les vérifications et dis-moi ce que je peux relire.

### Traiter les retours de revue

> Voici les retours d'Émilie et Doudou : [retours]. Applique-les dans la preview privée, puis montre-moi la nouvelle version. Si le site change, constitue un nouveau paquet complet et teste-le, sans toucher à la production.

Préciser qui a validé quoi ; l'absence de réponse n'est pas une validation. Émilie valide la communication et Doudou apporte son regard graphique.

### Préparer une publication

> Prépare la publication du candidat actuellement en revue et son retour arrière. Vérifie les dates, liens, médias, sauvegardes, différences éventuelles entre le paquet et la preview, et les déclencheurs concurrents. Fais les tests possibles hors production ; ne publie pas encore.

Pour savoir ce qui manque :

> Qu'est-ce qui manque avant de publier le candidat que je vois en preview ? Distingue ce qui est testé, ce qui doit encore être fait et ce qui nécessite mon accord.

### Donner le feu vert

À utiliser seulement après avoir identifié et relu le candidat voulu :

> Je valide la preview [identifiant ou lien de la version] en l'état et j'autorise sa publication en production. Vérifie les derniers contrôles et la sauvegarde, puis publie exactement le paquet relu, sans reconstruction ni nouvel appel IA. Vérifie le site public et rends-moi compte.

Ce message autorise une publication. Si un contrôle échoue, si l'identité de la preview est incertaine ou si une correction est nécessaire, la publication doit s'arrêter pour diagnostic ; un changement de contenu exige une nouvelle preview.

### Demander un retour arrière

> Le site publié présente [problème]. Vérifie immédiatement la version publique et la sauvegarde. Je t'autorise à rétablir la version précédente vérifiée si c'est nécessaire ; garde les déclencheurs concurrents sous contrôle et vérifie le site après restauration.

Pour demander seulement un diagnostic, remplacer l'autorisation par : « Ne change rien en production ». Un retour arrière peut nécessiter une nouvelle référence Git ; suivre la procédure courante plutôt que relancer aveuglément une ancienne exécution.

### Incident sur le site public actuel

> Vérifie [problème] sur le site public actuel. Recherche la vraie cause, isole tout correctif V0 depuis `main`, teste-le et présente-moi le résultat avant publication. Ne mélange pas ce correctif avec le futur site.

## Commandes terminal facultatives

Ces commandes concernent le futur site. Elles ne sont pas nécessaires si l'on demande l'action à Codex. Lancer les commandes depuis les dossiers indiqués ; remplacer `mon-sujet` par la clé du sujet en minuscules avec des tirets.

```sh
# Voir les worktrees et les branches présentes.
git worktree list

# Depuis le worktree preview propre : créer ou rouvrir le sujet.
cd /Users/patrice/GitHub/la-malice.fr-preview
./scripts/worktree.sh start mon-sujet

# Depuis le worktree annoncé par la commande précédente : contrôler le contexte.
./scripts/worktree.sh assert mon-sujet

git status --short --branch
```

Depuis le worktree `preview` :

- `./scripts/worktree.sh merge mon-sujet` fusionne le sujet **localement** dans `preview` et conserve le worktree.
- `./scripts/worktree.sh close mon-sujet` fusionne **localement** et supprime le worktree et la branche locaux du sujet, après les vérifications du cycle. Une demande explicite de clôture est nécessaire.
- `./scripts/worktree.sh integrate mon-sujet` fusionne, **pousse `preview`**, vérifie `origin/preview`, puis supprime le worktree et la branche locaux. Ce geste nécessite une demande explicite ; il ne publie pas sur `main`.

Les commandes `start`, `merge`, `close` et `integrate` vérifient l'état et peuvent faire un `fetch`. Ne pas les lancer depuis `main` pour un sujet du futur site. Pour le détail et les exceptions, voir [le cycle de livraison](WORKFLOW.md), [les règles du dépôt](../AGENTS.md) et [le cycle de story](../skills/la-malice-story-lifecycle/SKILL.md).

## Publication : où trouver la procédure détaillée

La publication en production est distincte du cycle `preview`. Actuellement, un push sur `main` déclenche le workflow Pages existant. Ne pas utiliser les commandes ci-dessus comme une commande de publication.

La préparation technique du candidat et du retour arrière se trouve actuellement dans le worktree du sujet `feat/simulation-paquet-publication`, notamment `docs/preparation-bascule-et-retour-20261219.md`. Elle comprend un patch et un contrôle préalable, préparés et testés hors production : vérifier que ces fichiers sont encore à jour et intégrés avant de les utiliser. Si ce sujet n'est pas sur la branche courante, demander à Codex de le retrouver avec `git worktree list` ; ne pas supposer qu'il est déjà sur `preview` ou `main`.

Pour le contrôle technique préparé dans ce worktree, si le sujet et ses fichiers sont toujours présents :

```sh
cd /Users/patrice/GitHub/la-malice.fr-simulation-paquet-publication
python3 -B scripts/release-candidate/controle-bascule.py
```

Cette commande lit notamment GitHub, la preview et le site public ; elle ne publie pas. Elle peut demander l'accès au trousseau Mac et s'arrête si les références ou les sauvegardes attendues ont changé. Son résultat ne remplace ni les validations humaines ni le feu vert. Elle est liée au candidat et à l'état préparés le 19 décembre 2026 : après un changement, Codex doit d'abord actualiser la préparation au lieu de forcer le contrôle.

Le mot de passe de sauvegarde est conservé dans Proton Pass sous « La Malice — clé de sauvegarde du site » ; ne pas le coller dans le chat, les commandes ou Git. La récupération sans le Mac reste à tester si elle n'a pas été vérifiée depuis la dernière recette.
