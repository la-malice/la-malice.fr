# Circuit release candidate — état de la préparation

## Ce qui est prêt et testé

`scripts/release-candidate/paquet.py` fige les fichiers d'un répertoire de site et leur inventaire dans un ZIP privé identifié par une RC, un commit et une empreinte SHA-256 ; il refuse les liens symboliques, les chemins dangereux et l'écrasement. La restitution vérifie l'empreinte globale et chaque fichier avant extraction. Le ZIP peut être chiffré avec une clé détenue hors du dépôt. Le déchiffrement ne suffit pas : toujours vérifier l'empreinte SHA-256 de confiance avant l'utilisation. Les six tests unitaires couvrent copie fidèle après modification des sources, altération, chemin malveillant, refus d'écrasement et chiffrement.

`scripts/release-candidate/brouillon.py` vérifie le ZIP, le chiffre, puis peut créer un brouillon GitHub contenant uniquement le fichier chiffré. La clé `LA_MALICE_RC_KEY` n'est pas écrite dans la release. Avec une fixture fictive, la création du brouillon, son téléchargement, le déchiffrement et la vérification ont réussi ; le brouillon de test a été supprimé. La garde et la récupération pérenne de la clé pour un candidat réel restent à concevoir avant utilisation opérationnelle.

## Essais Cloudflare du 17 décembre 2026

Une page fictive a été extraite d'un paquet gelé puis déployée temporairement derrière la protection de la preview ; une seconde extraction du même paquet vers une destination locale de test était identique au candidat. Le Worker initial transformait le HTML ; une variante conservée dans `scripts/release-candidate/worker-preview.mjs` laisse le HTML de la revue authentifiée intact, tout en conservant la transformation SEO de la page publique de preview. Après attente de propagation, le HTML fictif obtenu par accès authentifié était strictement identique aux octets du paquet, et la destination de test aussi ; le `noindex` et les protections anonymes étaient présents. La version d'origine a été restaurée. Cet essai ne prouve pas encore la correspondance des médias et du site complet, ni une promotion GitHub Pages.

Le premier essai a montré qu'une vérification immédiate de l'API Cloudflare peut constater l'ancienne version avant que le déploiement demandé apparaisse. La version temporaire est ensuite devenue active ; elle a été restaurée explicitement vers la version initiale et les contrôles d'accès ont été revérifiés. Les essais suivants ont attendu la confirmation et restauré la version initiale. Un dernier essai s'est arrêté sur un délai réseau avant déploiement. La version active a été comparée à l'état local d'origine après les essais. Aucun déploiement de production n'a eu lieu.

## Reste à construire

- Constituer le vrai paquet complet depuis la revue active, avec son HTML final SEO et tous les médias servis, et démontrer la correspondance avec le contenu effectivement vu en preview. Le Worker de test laisse maintenant le HTML authentifié intact ; les médias et chemins protégés doivent encore être comparés au paquet complet.
- Raccorder le paquet figé au Worker de preview, avec versions identifiées, accès protégé, `noindex`, attente de propagation, sérialisation contre le scheduler et restauration en cas d'erreur. Ne pas exposer les médias privés ou la clé temporaire.
- Assurer la sauvegarde et la récupération de la clé de déchiffrement sans Mac obligatoire pour la conservation, puis associer une release finale au candidat explicitement validé ; utiliser le même paquet sans reconstruction pour Pages. Le code actuel ne réalise pas la promotion, ni la création de release finale, ni le déploiement Pages.
- Rejouer le circuit complet avec une destination de production simulée, y compris la concurrence d'une nouvelle collecte et la reprise en cas d'échec. Ne pas activer un workflow ni toucher à la production avant la demande de bascule.
