---
name: la-malice-story-lifecycle
description: Démarre, reprend ou clôture une feature ou une story de La Malice dans un worktree isolé. Utiliser quand Patrice demande de commencer, reprendre ou clôturer le travail sur un sujet La Malice.
---

# Cycle des stories La Malice

Lire `AGENTS.md` et [le workflow du dépôt](../../docs/WORKFLOW.md). Résoudre la clé BMad si le sujet est suivi, ou réutiliser sa clé kebab existante. Demander une précision seulement si plusieurs sujets correspondent.

## Démarrer ou reprendre

Appeler `scripts/worktree.sh start <clé>` depuis le worktree `preview`, puis `scripts/worktree.sh assert <clé>` depuis le worktree annoncé. Faire le travail dans ce worktree. Pour une story BMad, lire ses critères et le suivi disponible dans le sujet ou dans la branche de planification de référence. Les correctifs V0 suivent le circuit distinct de production.

Si un aperçu local aide la revue, le lancer depuis ce worktree et conserver l’identifiant de session ou le PID, la commande, le chemin du worktree et l’URL. Utiliser un port libre. Le site statique peut être servi avec Python sur loopback à partir d’un artefact de `scripts/build-pages.sh` ou du circuit d’aperçu propre au sujet. Communiquer l’URL réellement vérifiée et les scénarios à relire.

## Clôturer localement

La demande explicite de clôture autorise la clôture locale. Vérifier le diff, les validations applicables et le statut du sujet. Exécuter les vérifications pertinentes, notamment le build Pages pour un changement sur les fichiers publics. Mettre à jour le tracker BMad si la story et son fichier de suivi sont présents dans l’historique concerné. Pour un sujet sans story, passer directement au commit. Si un tracker existe dans une autre branche de planification, signaler son emplacement et le statut au lieu de créer une copie.

Arrêter les serveurs et observateurs prouvés comme appartenant au sujet. Utiliser en priorité leurs sessions de lancement. Pour un processus détaché, contrôler la commande et son répertoire de travail avec `ps` et `lsof` avant l’arrêt, puis vérifier l’arrêt. Un port seul ne prouve aucune appartenance. En cas d’incertitude, conserver le worktree et signaler le processus concerné.

Committer les fichiers du sujet avec un message Conventional Commits en anglais. Vérifier les fichiers locaux à préserver et la propreté du worktree. Depuis le worktree `preview`, appeler `scripts/worktree.sh close <clé>`. Le script fusionne dans `preview`, vérifie l’ascendance et retire uniquement le worktree et la branche locaux du sujet. En cas d’échec, conserver le travail et expliquer où la reprise doit se faire.

Rendre le commit intégré, les vérifications et le résultat du nettoyage. Une publication requiert une demande explicite et suit la procédure de production en vigueur. Un commit seul et une fusion de revue conservent le worktree.
