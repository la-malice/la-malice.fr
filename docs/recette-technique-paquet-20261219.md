# Recette hors production et préparation de la revue du paquet figé

État du 19 décembre 2026 ; cette préparation n'autorise ni publication ni activation de la revue du candidat.

## Paquet et version Cloudflare préparée

- Archive privée locale : `.local/candidats/simulation-20261218/candidat.zip`, SHA-256 `f32ce567161e330055a9bed5ccc2cbd8499f5094defa97805447d72ae8297350` ; 28 fichiers. Elle contient des médias et avis dont les droits restent à confirmer et n'est pas chiffrée.
- Version du Worker créée **sans déploiement** : `d4683e5d-50af-4903-85ba-b252f372ede0`. Elle comporte 26 fichiers web placés sous `/__candidat/` ; `CNAME` et `.nojekyll` demeurent dans l'archive pour la destination simulée, sans route de revue.
- La version active lors de la préparation et du contrôle après préparation était `197fbc5d-6fad-41bc-86b5-57192cfc27aa`. L'état local correspondait, aucun déploiement n'était en attente et les contrôles anonymes de la preview active ainsi que le `noindex` passaient.
- L'API indiquait `previews_enabled: false` : une URL de version Cloudflare n'est donc pas utilisable en l'état. Ne pas l'activer globalement pour ce test : cela pourrait rendre d'autres versions accessibles. La présence d'une version non déployée ne prouve pas une revue effective ni une protection Cloudflare vérifiée sur cette version. Les versions peuvent être supprimées selon la politique de rétention de Cloudflare.
- Rapport privé de création : `.local/candidats/simulation-20261218/version-nondeployee.json`, avec le manifeste fusionné, les empreintes du paquet et du Worker, et les versions avant/après. Le SHA du commit dans l'archive identifie la branche de départ, pas une preuve de provenance du contenu généré.

## Résultats de la recette

`recette-candidat.py` vérifie le SHA de confiance, prépare le manifeste des routes et exécute les essais sans réseau. Sur le paquet réel :

- Les 26 routes du Worker ont été comparées octet pour octet aux fichiers extraits, en GET et en HEAD, dans un harnais Node simulant le service d'actifs. Les accès anonymes aux chemins internes, aux galeries et aux vignettes HatCast ont été refusés ; noindex, no-store et la séparation des actifs publics ont été vérifiés.
- Le même Worker et les 26 fichiers réels ont aussi été testés dans Miniflare/workerd local, avec un service d'actifs simulé : octets, refus anonymes et authentification conformes. Le binaire déjà disponible ne supportait que la date `2026-12-04`, au lieu de `2026-12-06` configurée sur Cloudflare. Ce n'est pas une preuve d'exécution de la version hébergée.
- Une destination locale fictive a reçu la totalité des 28 fichiers depuis l'archive sans reconstruction. Les interruptions après extraction, après journalisation et après changement de référence ont été reprises ; empreintes et inventaire ont été comparés.
- Une seconde simulation a placé les 28 fichiers exacts dans un dépôt Git local jetable : comparaison des blobs, contrôle avant changement de référence, constat après changement, refus d’une écriture concurrente obsolète et retour arrière local réussis. Aucun dépôt distant, workflow Pages ni service de publication n’a été utilisé.
- La comparaison de référence attendue a été testée avec deux promotions concurrentes : une seule a réussi. Le verrou de collecte et la suspension sur marqueur, y compris marqueur cassé, ont été testés localement. Les 28 tests Python du répertoire passent.

Les essais locaux ne remplacent pas une recette de propagation Cloudflare, une comparaison HTTP authentifiée de la version hébergée, ni une promotion GitHub Pages et son retour arrière. La simulation de concurrence n'est pas un test de collecte réelle. Les polices Google restent externes ; le HTML du paquet localise cinq vignettes HatCast et doit être relu dans cette forme. La récupération par Chrome de la page source n'établit pas l'égalité octet pour octet avec la réponse HTTP initiale. Voir `docs/simulation-candidat-20261218.md`.

## Éléments préparés pour la suite

- `worker-candidat.mjs` sert les fichiers du paquet en session authentifiée sous leurs chemins habituels, sans réécriture du HTML candidat ; il maintient les réponses publiques et refuse directement les chemins internes et les images privées anonymes.
- `plan-revue.py` vérifie et extrait l'archive, contrôle que tous les chemins sont pris en charge et produit un manifeste privé pour le Worker. `preparer-version-candidat.py` téléverse une version non déployée en prenant le verrou de collecte, avec contrôle de la version active et des bindings. Il ne fait aucun appel de déploiement.
- `actualiser-revue.py` contient une garde préparée ; `verrou-revue.py` refuse d'activer son marqueur si cette garde exacte n'est pas installée dans le worktree `preview`. Il prend le même verrou que l'actualisation et refuse tout décalage d'état ou opération en attente. Il refuse de lever le verrou tant que la version antérieure n'est pas active. **La garde n'est pas installée dans la preview en service et aucun marqueur n'a été posé.**
- Avant une mise en revue effective, il reste à intégrer et vérifier cette garde, recontrôler l'identité de la version active et l'état de la collecte, puis réaliser une activation privée contrôlée du paquet, vérifier la propagation, les protections anonymes et les 26 réponses authentifiées octet pour octet. Prévoir une restauration vérifiée sur échec et la reprise après interruption ; ne pas désactiver les protections ni publier les fichiers privés. Si la preview a changé, réconcilier la version préparée avec le manifeste et les contenus courants plutôt que l'appliquer à l'aveugle.
- Il reste à construire et tester la promotion effective de ce paquet vers une destination Pages de test, son retour arrière, les courses avec collecte/correction/restauration, et la conservation chiffrée avec une clé récupérable hors Mac. La revue finale et les autorisations de contenu précèdent tout go de publication.

## Rejouer localement

Le manifeste JSON de base est l'objet `manifest` de l'état local de la preview. Le conserver hors Git. La commande suivante ne contacte pas Cloudflare et ne fait aucun appel IA :

```sh
python3 -B scripts/release-candidate/recette-candidat.py \
  .local/candidats/simulation-20261218/candidat.zip /chemin/prive/manifeste-base.json \
  --sha256 f32ce567161e330055a9bed5ccc2cbd8499f5094defa97805447d72ae8297350
python3 -B -m unittest discover -s scripts/release-candidate -p 'test_*.py'
```
