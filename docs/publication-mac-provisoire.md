# Publication avec collecte Mac provisoire

Décision de Patrice du 17 décembre 2026 : préparer une première exploitation avec le collecteur du Mac ; la recherche d'une solution côté serveur est séparée (story 4.2). Ce document et la branche qui le contient ne constituent pas une autorisation de mise en production.

## Circuit préparé

Le service macOS collecte Instagram et Linktree à 08:17, 14:17 et 20:17, puis envoie l'instantané valide vers la branche `data/sources-sociales` et déclenche GitHub Actions. Le mode préparé `--periodique` déclenche aussi une actualisation si cet instantané n'a pas changé, pour tenir compte des modifications HatCast et de la fin des spectacles. Si la collecte échoue et qu'un instantané existe déjà, celui-ci est conservé, l'actualisation est demandée et le service se termine en erreur pour que la panne soit visible. Sans instantané il ne publie rien. Le Mac doit être allumé, la session ouverte et Chrome disponible.

Le workflow préparé utilise le code de `prod` et l'instantané social le plus récent, récupère HatCast, construit le paquet public, puis déploie sur Pages. En cas d'échec HatCast ou de génération, aucun paquet n'est déployé. Il sérialise ses jobs ; il vérifie les révisions `prod` et sociales avant de déployer. Ces vérifications ne constituent pas un verrou atomique contre une modification externe entre contrôle et déploiement. Chaque passage périodique peut appeler le modèle OpenAI de production et entraîner un coût ; le cache et le saut de build sur données strictement identiques ne sont pas encore implémentés.

## Préparation et activation distinctes

Les fichiers `scripts/collecte-mac/collecter-et-envoyer.py` et `fr.la-malice.collecte-sources.plist` sont préparés mais **ne sont pas installés** : le service existant continue comme avant. Le workflow est préparé dans cette branche et **n'est pas actif**. Installer et activer ces éléments uniquement pendant une bascule explicitement demandée ; sauvegarder les versions actuelles, arrêter le LaunchAgent pendant la transition, contrôler la branche `prod`, les permissions et secrets, puis réactiver et vérifier le prochain passage. Un `push main` déploie encore le site actuel tant que l'ancien workflow est en place.

## Points encore obligatoires avant bascule

- La revue Cloudflare privée et le candidat public versionné ne sont pas identiques. Les médias et avis de la revue privée restent hors du build public jusqu'à validation de la sélection, des droits et des crédits ; achever le rapprochement du candidat final et sa recette humaine.
- Implémenter et répéter la promotion de l'archive exactement relue sans reconstruction, ainsi que l'installation et le retour arrière de la référence `prod` ; le workflow préparé ne réalise pas cette promotion. Rejouer aussi les courses entre collecte, publication, correction et restauration.
- Tester de bout en bout sur un environnement hors production : collecte réelle, envoi, déclenchement, HatCast, changements et retraits, panne de source et reprise, dates échues et absence d'appel ou de déploiement inutile. Le test unitaire du mode périodique et le build ne suffisent pas.
- Corriger ou valider les données HatCast avant lancement ; la description du match contre Solycate contenait précédemment des informations relatives à La BIM.
- Après bascule seulement, vérifier publiquement le domaine, HTTPS, la page festival, l'indexabilité et la prochaine actualisation, puis surveiller `~/Library/Application Support/La Malice Sources/collecte.log`.
