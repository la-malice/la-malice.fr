# Publication avec collecte Mac provisoire

Décision de Patrice du 17 décembre 2026 : préparer une première exploitation avec le collecteur du Mac ; la recherche d'une solution côté serveur est séparée (story 4.2). Ce document et la branche qui le contient ne constituent pas une autorisation de mise en production.

## Circuit préparé

Le service macOS existant collecte Instagram et Linktree à 08:17, 14:17 et 20:17, puis envoie l'instantané valide vers la branche `data/sources-sociales` et déclenche le workflow de production actuel lorsqu'il change. Le mode préparé `--periodique`, non installé, déclenche aussi une actualisation si cet instantané n'a pas changé, pour tenir compte des modifications HatCast et de la fin des spectacles. Son raccordement à la seule preview doit être réalisé avant activation ; son déclenchement actuel cible encore la production existante. Si la collecte échoue et qu'un instantané existe déjà, celui-ci est conservé, l'actualisation est demandée et le service se termine en erreur pour que la panne soit visible. Sans instantané il ne publie rien. Le Mac doit être allumé, la session ouverte et Chrome disponible.

La preview est la référence de publication : lorsqu'il valide une version précise, Patrice valide l'ensemble du paquet présenté, photos et avis compris. Un contenu à modifier est changé en preview avant un nouveau go. La promotion doit publier le paquet complet relu sans reconstruire ni relancer l'IA. Les protections propres à la preview ne doivent pas empêcher l'accès public en production.

La promotion de l'archive et le circuit reliant la collecte périodique Mac à la génération d'un paquet identique pour la preview et la production restent à implémenter et à tester. Le workflow de travail est limité au contrôle : il ne déclenche aucun déploiement. Chaque génération périodique peut appeler le modèle OpenAI et entraîner un coût ; le cache et le saut de build sur données strictement identiques ne sont pas encore implémentés.

## Préparation et activation distinctes

Les fichiers `scripts/collecte-mac/collecter-et-envoyer.py` et `fr.la-malice.collecte-sources.plist` sont préparés mais **ne sont pas installés** : le service existant continue comme avant. Le workflow est préparé dans cette branche et **n'est pas actif**. Installer et activer ces éléments uniquement pendant une bascule explicitement demandée ; sauvegarder les versions actuelles, arrêter le LaunchAgent pendant la transition, contrôler la branche `prod`, les permissions et secrets, puis réactiver et vérifier le prochain passage. Un `push main` déploie encore le site actuel tant que l'ancien workflow est en place.

## Points encore obligatoires avant bascule

- La revue Cloudflare privée et le candidat public versionné ne sont pas identiques. Le paquet complet de la version de preview approuvée doit être celui publié ; préparer sa conservation et sa restitution, puis réaliser la recette humaine de cette version.
- Implémenter et répéter la promotion de l'archive exactement relue sans reconstruction, ainsi que l'installation et le retour arrière de la référence `prod` ; le workflow préparé ne réalise pas cette promotion. Rejouer aussi les courses entre collecte, publication, correction et restauration.
- Tester de bout en bout sur un environnement hors production : collecte réelle, envoi, déclenchement, HatCast, changements et retraits, panne de source et reprise, dates échues et absence d'appel ou de déploiement inutile. Le test unitaire du mode périodique et le build ne suffisent pas.
- Corriger ou valider les données HatCast avant lancement ; la description du match contre Solycate contenait précédemment des informations relatives à La BIM.
- Après bascule, vérifier publiquement le domaine, HTTPS, la page festival et l'indexabilité ; les mises à jour restent en preview jusqu'à un nouveau go. Surveiller `~/Library/Application Support/La Malice Sources/collecte.log`.
