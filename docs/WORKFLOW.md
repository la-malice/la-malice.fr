# Cycle de livraison

## Principes

Le checkout principal est `main`, donc le point de publication actuel. Il reste propre. Chaque sujet vit dans un worktree voisin et une branche `feat/`.

```
main propre
  -> start <sujet>
  -> ../la-malice.fr-<sujet> sur feat/<sujet>
  -> revue et validations
  -> close <sujet> (fusion locale sur main, verification, nettoyage local)
  -> publication explicite selon le circuit en vigueur
```

Cette mecanique n'impose ni framework ni fournisseur. Les controles de build, test, preview et deploiement additionnels seront ajoutes avec l'architecture.

## Worktrees manuels

Depuis `main` propre :

```sh
./scripts/worktree.sh start nom-du-sujet
cd ../la-malice.fr-nom-du-sujet
./scripts/worktree.sh assert nom-du-sujet
```

Une nouvelle branche part du `main` local s’il inclut `origin/main`, sinon d’`origin/main`. Un sujet déjà enregistré est rouvert. Le script refuse un nom invalide, un checkout principal sale ou une branche déjà ouverte au mauvais endroit.

Dire « démarre la feature X » ou « clôture la story X » active le [cycle La Malice](../skills/la-malice-story-lifecycle/SKILL.md). Pour la clôture, Codex vérifie le sujet, arrête ses serveurs identifiés, met à jour son suivi BMad si applicable et committe ses changements. Puis, depuis le checkout principal, il exécute `./scripts/worktree.sh close <sujet>`. La fusion conserve les commits locaux et doit inclure `origin/main`. En cas de conflit, la fusion tentée est annulée et le sujet est conservé. Après vérification, la commande retire le worktree et la branche locaux du sujet.

`merge` sert a une revue locale. En cas de probleme, revenir sur le worktree du sujet et le corriger ; ne pas forcer le merge. `integrate` est volontairement explicite, car il pousse une version publiable. Il ne supprime jamais la branche distante. Le push sur `main` déclenche le déploiement actuel. Le passage futur à `prod` suit l’ADR-0004 et sa propre bascule.

## BMad Loop

L'installation BMad fournit les skills de cadrage et de delivery. Loop est un outil d'orchestration, pas un outil de decouverte : ne l'utiliser qu'une fois les stories et le sprint planifies.

Sur chaque machine, lancer une fois `bmad-loop init --project <chemin> --cli codex`, ouvrir Codex dans le projet et accepter la confiance du workspace puis la revue des hooks. La politique locale doit choisir `codex` comme adaptateur.

Avant un premier run, executer `bmad-loop validate --project .`. Un echec pour absence de `sprint-status.yaml` est attendu tant que `bmad-sprint-planning` n'a pas produit le backlog.
