---
project: Futur site de La Malice
status: draft-for-review
stepsCompleted: [requirements, epic-design, story-writing, consistency-check]
inputDocuments:
  - 'b3c00a4:_bmad-output/specs/spec-la-malice-futur-site/SPEC.md'
  - 'b3c00a4:_bmad-output/specs/spec-la-malice-futur-site/agenda.md'
  - 'b3c00a4:_bmad-output/specs/spec-la-malice-futur-site/parcours-contenus-et-validations.md'
  - 'b3c00a4:_bmad-output/specs/spec-la-malice-futur-site/livraison-et-exploitation.md'
  - '3723349:docs/discovery/validation-direction-futur-site.md'
  - '018ed7e:docs/adr/0004-architecture-site-et-agenda.md'
  - '018ed7e:_bmad-output/planning-artifacts/architecture/architecture-la-malice.fr-2026-12-04/ARCHITECTURE-SPINE.md'
---

# Futur site de La Malice · Epics et stories

## Périmètre et décisions

Émilie a validé le 4 décembre 2026, selon Patrice, la priorité des parcours sortie et programmation, ainsi que l’agenda Linktree au lancement, complété ultérieurement par HatCast pour les dates absentes de Linktree. Les choix GitHub Pages, GitHub Actions, collecte toutes les six heures, HTML statique et aperçu Cloudflare sont les orientations de Patrice dans l’ADR-0004 proposée. Le spine final documente cette architecture. Les validations de gouvernance sur hébergement, données personnelles, coûts, dépendances payantes et publication restent à instruire, avec coûts et responsabilités présentés par Patrice.

L’éditorial et la navigation relèvent d’Émilie. Doudou et Émilie valident la direction visuelle et les médias. Nicolas relit les formats et confirme les informations et responsabilités métier avec les personnes concernées. Les validations propres au dossier, au don, aux destinations publiques et à HatCast figurent dans les stories. Les pistes de design, de libellés, de routage, de don et de mesure d’audience restent des propositions. La billetterie intégrée et l’accès à l’interne sont hors périmètre, de même que les pistes distinctes de formulaire, témoignages, avis Google, kits média et sponsor et partage HatCast.

## Inventaire et couverture

| Capacité | Exigences du SPEC | Stories |
| --- | --- | --- |
| CAP-1 · Préparer une sortie | FR-01, découvrir les spectacles sur téléphone. FR-02, afficher les informations et la réservation de la représentation. | 1.1–1.3, 5.2–5.3 |
| CAP-2 · Tenir l’agenda | FR-03, suivre les dates publiées, leur évolution et leur retrait. FR-04, distinguer disponibilité, résultat vide, panne et reprise. | 1.2–1.3, 4.2, 4.4–4.6, 5.1–5.3 |
| CAP-3 · Programmer ou rencontrer la troupe | FR-05, comparer les formats. FR-06, écrire à la troupe et accéder au dossier validé. | 2.1–2.3 |
| CAP-4 · Suivre les publications | FR-07, relayer les publications d’Émilie et conserver le lien Instagram. | 1.1, 1.3, 3.1 |
| CAP-5 · Découvrir et soutenir | FR-08, comprendre la vie de la troupe et candidater. FR-09, proposer un partenariat ou faire un don après validation. | 3.2–3.3 |
| CAP-6 · Trouver les outils | FR-10, comprendre Matchpoint et HatCast et accéder à leurs destinations publiques. | 3.4 |

- **NFR-01** · Téléphone, clavier et réduction des animations. Vérifications dans 1.1, 2.2, 3.2 et 4.4.
- **NFR-02** · Champs, fichiers, destinations et médias autorisés, droits et crédits vérifiés. Contrôles dans 1.1–1.2, 2.2–2.3, 3.1–3.4, 4.1, 4.4 et 5.1.
- **NFR-03** · Saisie dans l’outil du responsable, sans relais courant de Patrice, et responsabilité d’incident identifiable. Vérifications dans 1.2, 3.1, 4.2, 4.6 et 5.1–5.3.
- **Architecture** · Projection unique et observations par source (AD-1, 1.2 et 5.2), disponibilité et HTML statique (AD-2, 1.3 et 4.2), cycle de vie et rapprochement (AD-3, 1.2 et 5.2), frontière publique (AD-4, 1.2, 2.1–3.4, 4.1 et 5.1), revue et exploitation (AD-5, épique 4 et 5.3).
- **UX** · Les parcours UJ-01 à UJ-03 et leur revue sur téléphone viennent des annexes du SPEC. La direction visuelle et la structure de navigation restent à valider.

## Liste des epics

| Epic | Résultat | Horizon |
| --- | --- | --- |
| 1 · Préparer une sortie | Le public trouve les dates et peut réserver depuis son téléphone. | Lancement Linktree |
| 2 · Inviter La Malice | Une salle compare les formats et écrit à la troupe. | Lancement pour les formats et le contact. Dossier après autorisation. |
| 3 · Suivre la troupe et participer | Le public retrouve Instagram, l’association et les destinations vérifiées. | Instagram et association accompagnent le lancement. Don et outils selon validation. |
| 4 · Relire et publier une version | L’équipe vérifie le site et maintient l’agenda public lors des mises à jour et incidents. | Socle de livraison Linktree, réutilisé ensuite |
| 5 · Compléter l’agenda avec HatCast | Les dates publiques HatCast complètent Linktree après revue conjointe. | Candidat de lancement après recette des deux sources |

## Premier lot · Revue des parcours sur téléphone

Objectif. Démontrer en aperçu qu’une personne peut choisir une sortie avec Linktree et qu’une salle peut comparer les formats puis joindre la troupe.

| Ordre proposé | Stories | Preuve attendue |
| --- | --- | --- |
| 1 · Ouvrir les deux chantiers | 1.2 et 2.1 en parallèle | Générer les cartes Linktree sur données de test. Présenter les quatre formats pour relecture par Nicolas et Émilie. |
| 2 · Terminer les interactions | 1.3, puis 1.1 en revue intégrée. 2.2 après 2.1. | Montrer dates, réservation, états vide et panne, puis accès au contact. En aperçu, utiliser des contenus et destinations de test tant que les validations manquent. |
| 3 · Faire converger la préversion et le site actuel | 4.7 après 3.2 | Un aperçu commun réunit la direction visuelle, les deux essais photo et les parcours du site actuel. |
| 4 · Revoir le candidat | 4.1 après 4.7, avec les parcours précédents | Vérifier les scénarios sur téléphone et au clavier, les médias autorisés et l’isolement de l’aperçu. Toute adoption du service d’aperçu suit la gouvernance. |

La vérification initiale des contenus, médias et adresse de contact peut commencer en parallèle. Le circuit Mac provisoire 4.8 et les protections de production 4.3–4.6 conditionnent la mise en ligne. La recherche de collecte hébergée 4.2 est indépendante du lancement. Instagram et l’association accompagnent le lancement. Le dossier, le don et les outils suivent leurs validations. Ce premier lot est historique. Le candidat de lancement suit désormais l’ordre de convergence ci-dessous.

## Lot prioritaire · Revoir les retours avec Doudou et Émilie

Décision de Patrice du 6 décembre 2026. Reprendre depuis ce lot à chaque reprise du chantier. L’objectif est de montrer une réponse concrète aux retours dans l’aperçu Cloudflare existant, dès que les ajouts visibles sont prêts.

| Ordre | Story | Résultat attendu dans l’aperçu |
| --- | --- | --- |
| 1 | **2.4** | Deux actions pour inviter La Malice et proposer un stage, reliées au contact vérifié de la 2.2. Un jalon intermédiaire peut être montré dès cette story. |
| 2 | **3.5** | Un encart court sur Festibask’impro qui mène au site du festival. Un texte et un lien suffisent pour la revue. |
| 3 | **3.6** | Un bouton pour laisser un avis sur la bonne fiche Google. Dès que la destination est vérifiée, intégrer le bouton à l’aperçu. |
| 4 | **Revue Doudou et Émilie** | Montrer les ajouts prêts sur le même lien et vérifier sur téléphone leur visibilité ainsi que les parcours dates et programmation. Demander à Doudou si l’équilibre graphique de la reprise convient. Signaler à Émilie les éventuels retours encore ouverts. |

Les stories 3.5 et 3.6 sont indépendantes et peuvent avancer en parallèle avec la 2.4. Si un contenu ou le lien Google bloque, montrer les éléments prêts et signaler le retour qui reste à couvrir ; il ne retarde pas à lui seul la revue. La 1.4 (SEO local) et la 3.7 (extraits d’avis soumis à sélection, attribution et droits) restent des suites des retours d’Émilie. La 2.5 (photos des formats) est un enrichissement distinct. Ces trois stories ne conditionnent pas la prochaine revue. Les stories 4.1 à 4.6 portent le circuit de livraison. Le candidat de lancement inclut la recette HatCast et Linktree.

## Lot de lancement · Réconcilier la preview et la publication

Décision de Patrice du 7 décembre 2026 pour la préparation du candidat. La dernière preview sert de référence éditoriale. Le candidat doit réunir ses textes, ses interactions et ses médias autorisés, les dates de Linktree et HatCast, et les actualités issues du compte Instagram de La Malice. L’arrivée du logo déclenche la préparation du candidat final. La mise en ligne suit une demande explicite.

| Ordre | Stories | Résultat attendu |
| --- | --- | --- |
| 1 · Réunir les contenus | 1.4, 2.5, 3.4, sur la base de 4.7 | Versionner les textes et interactions de la dernière preview, les métadonnées SEO utiles, les Ressources et les médias autorisés. Garder les galeries privées en revue tant que les droits sont à confirmer. |
| 2 · Raccorder les sources | 3.1, 5.1, 5.2 | Générer les dates depuis Linktree et l’API publique HatCast, et les actualités depuis les publications officielles déjà collectées. Préserver les parcours Linktree existants et vérifier les emplacements du gabarit. |
| 3 · Revoir le même build | 4.1, 4.8, 5.3 | Ouvrir un candidat Cloudflare identifié, tester les scénarios d’agenda et la collecte hors production, puis relire sur téléphone et au clavier. |
| 4 · Préparer la mise en ligne | 4.3–4.6 | Répéter la bascule, la promotion du paquet relu et la reprise. Livrer les scripts et le skill de publication. Après réception du logo, générer et revoir le candidat final avant promotion explicite. |

Le bloc de soutien (3.3) avance en parallèle selon les validations de son texte et de ses destinations.

## Epic 1: Préparer une sortie avec Linktree

### Story 1.1: Trouver les spectacles depuis l’accueil

Comme Camille, je veux comprendre ce que joue La Malice et trouver les dates sur mon téléphone pour choisir une sortie. **CAP-1, CAP-4 · FR-01, FR-07.**

- Avec des contenus approuvés par Émilie et une photo de scène autorisée par Doudou et Émilie, l’accueil présente la troupe puis les dates. Le raccourci « Voir les prochains spectacles » mène à l’agenda lorsque celui-ci est disponible.
- Sur téléphone et au clavier, le raccourci et le lien permanent Instagram sont utilisables. Avec mouvement réduit, les éventuels effets respectent la préférence. Le texte éditorial indexable identifie La Malice, l’improvisation et la Côte basque.
- En aperçu, les états d’agenda peuvent être vérifiés avec des données de test. Pour la revue complète Linktree, raccorder les stories 1.2 et 1.3.

### Story 1.2: Projeter les dates et les réservations publiées sur Linktree

Comme responsable des annonces, je veux que les changements effectués à la source se retrouvent dans le site pour garder un seul lieu de saisie. **CAP-1, CAP-2 · FR-01 à FR-03 · AD-1, AD-3, AD-4.**

- Sur un jeu publié, les dates à venir et en cours apparaissent dans le HTML par ordre chronologique. Les champs connus sont affichés, y compris le plan si l’adresse est connue. Une date confirmée et publiée peut paraître avec des champs manquants. Les champs et données internes sont exclus par liste d’autorisation avant rendu.
- Décision validée par Patrice le 4 décembre 2026. L’équipe ajoute le lien de billetterie dans Linktree quand elle l’a. La carte affiche « Réserver » si un lien de billetterie est publié pour cette représentation. La carte s’affiche sans bouton quand le lien manque. Aucun statut supplémentaire à renseigner.
- Après modification d’une date ou ajout de son lien dans Linktree, la génération suivante reflète le changement. Une date dépubliée disparaît sans mention d’annulation. Le premier passage après la fin l’enlève du HTML, avec minuit suivant la date locale Europe/Paris comme seuil en l’absence d’heure de fin.
- Le comportement Linktree confirmé par Patrice sert de référence. HatCast est inactif pour ces vérifications.

### Story 1.3: Reconnaître un agenda vide et une source indisponible

Comme visiteur, je veux comprendre si aucune date est annoncée ou si l’agenda est indisponible. **CAP-1, CAP-2, CAP-4 · FR-01, FR-04, FR-07 · AD-1, AD-2.** Dépend de la projection 1.2.

- Linktree répond avec zéro date publiable. Le HTML affiche « Pas de spectacle annoncé pour le moment » et le lien Instagram. Si une collecte constate que Linktree est indisponible, le HTML généré masque l’agenda et son raccourci. Le lien permanent Instagram, les formats et le contact restent accessibles.
- Après panne, le premier succès valide rétablit l’agenda et son raccourci, y compris si le résultat est vide. Un résultat inchangé reste valable lors d’un retard. Une observation ancienne reçue après une plus récente ne rétablit aucun état dépassé.
- Vérifier les états sur l’artefact généré indépendamment du mécanisme de production. La propagation d’un état corrigé lors d’un échec de publication relève de 4.6.

### Story 1.4: Trouver La Malice dans les recherches de sorties au Pays basque

Comme personne qui cherche une sortie au Pays basque, je veux identifier les spectacles de théâtre d’improvisation de La Malice et trouver les prochaines dates.

- Reprendre les métadonnées et les formulations SEO du commit `0d003ac` dans le gabarit issu de la dernière preview. Comparer les textes et préserver les choix éditoriaux récents.
- Relire les titres, descriptions et textes visibles de l’accueil, de l’agenda et de la page des formats. Employer les termes « sortie », « spectacle », « théâtre d’improvisation » et « Pays basque » là où ils décrivent la page. Mentionner Bayonne, Biarritz et Anglet selon les dates et lieux attestés.
- Vérifier les balises et l’éligibilité à l’indexation de l’artefact destiné à la production, ainsi que l’en-tête `X-Robots-Tag: noindex` sur l’aperçu. Vérifier l’indexation dans Search Console après publication.

## Epic 2: Inviter La Malice

### Story 2.1: Comparer les formats sur une page

Comme Alex, je veux comparer les formats pour trouver celui qui convient à ma salle et à mon public. **CAP-3 · FR-05 · AD-4.**

- Sur téléphone, cabaret, catch, match et format long sont comparables sur une même page, avec l’ambiance en premier, puis le public, le lieu et la durée. Après le format long figurent Retrouvailles, Commis d’Office et Braquage.
- Avant publication, Nicolas relit les descriptions, durées, âges et conditions, résout les divergences entre le dossier interne et la FAQ Festibask et vérifie le rapprochement Promo 2006–Retrouvailles. Émilie valide la page et la navigation. Les libellés « Programmer La Malice », « Accueillir un spectacle » et « Inviter la troupe » sont essayés avant de retenir un libellé.

### Story 2.2: Joindre la troupe après la comparaison

Comme organisateur ou membre d’une autre troupe, je veux écrire à La Malice pour proposer une représentation ou une rencontre. **CAP-3 · FR-06 · AD-4, AD-5.** S’appuie sur 2.1.

- Après les formats, « Nous contacter » ouvre l’adresse vérifiée et est accessible sur téléphone et au clavier. Une salle et une troupe peuvent chacune identifier l’action en revue.
- Avant ouverture du parcours, Patrice et les responsables vérifient la remise, la réception et le suivi par un essai. L’adresse candidate est contact@la-malice.fr, le routage reste à confirmer.

### Story 2.3: Télécharger la version publique du dossier artistique

Comme organisateur, je veux télécharger le dossier autorisé pour préparer ma programmation. **CAP-3 · FR-06 · AD-4.** S’appuie sur 2.1–2.2.

- Avant validation de la version publique, de ses coordonnées et de ses droits, le fichier et son lien sont absents de l’artefact public. Nicolas identifie la version diffusable. Après autorisation, « Télécharger le dossier artistique » ouvre ce fichier.
- En revue sur téléphone, un organisateur retrouve le contact et le dossier. La proposition de mettre le dossier en action principale est soumise à l’essai de hiérarchie et à validation éditoriale.

### Story 2.4: Inviter la troupe ou proposer un stage

Comme organisateur ou intervenant, je veux identifier l’action qui correspond à ma proposition et joindre La Malice. S’appuie sur le contact vérifié de 2.2.

- Sur téléphone et au clavier, repérer deux actions distinctes inspirées des formulations d’Émilie, « Vous voulez nous inviter ? La Malice se déplace » et « Vous animez des stages d’impro ? La Malice a soif d’apprendre ».
- Vérifier que le contact reçoit les deux types de demandes et que leur suivi est attribué. Émilie relit les libellés et les emplacements.

### Story 2.5: Illustrer les formats de spectacle

Comme Alex, je veux voir une photo représentative de chaque format pour comprendre son ambiance avant de programmer La Malice. S’appuie sur la 2.1 et la maquette de la 4.7. Les trois photos et les galeries existent en revue privée. Reprendre le rendu dans le candidat 4.1 et intégrer au build uniquement les médias autorisés.

- Dans « Nos formats favoris », tester une photo entre le titre et la description de chacune des trois cartes (cabaret, match et format long), dans un même aperçu sur téléphone et ordinateur. Décrire brièvement le déroulement de chaque format.
- Examiner en première sélection Apérock 2023 pour le cabaret et le jeu physique du match de mai 2023 pour le match. Nicolas confirme le format représenté. Remplacer les pistes qui ne peuvent pas être confirmées.
- Patrice retire le catch du comparatif. Le duo CCAS et DOM06062.JPG avaient été écartés lors de la recherche de visuels.
- Pour le format long, utiliser [Commis-14.jpg](https://drive.google.com/file/d/1gpiy6D3n50To-cgfd-xQobURYx3dG1fj/view), photo de comédiens en jeu et en tenue civile retenue par Patrice pour la maquette. Confirmer le spectacle avant toute légende nominative.
- Comparer cadrages et lisibilité des cartes avec Doudou et Émilie. Renseigner les textes alternatifs, les crédits et les autorisations des photos retenues avant publication.

## Epic 3: Suivre la troupe et participer

### Story 3.1: Retrouver les publications d’Émilie

Comme visiteur, je veux suivre l’actualité de La Malice pour retrouver les annonces d’origine. **CAP-4 · FR-07 · AD-2, AD-4, AD-5.**

- Patrice vérifie le relais existant, ses déclencheurs, son délai et sa reprise. Le guide décrit une sélection manuelle initiale, tandis que le workflow Pages génère des cartes à partir de données sociales. Consigner ce que fait le circuit observé avant de décider d’une évolution.
- Lors d’une publication autorisée d’Émilie, le relais affiche la carte sans double saisie et le lien ouvre la publication d’origine. Le lien permanent du compte est utilisable avec zéro carte ou pendant une panne d’agenda.

### Story 3.2: Comprendre la vie associative et candidater

Comme personne intéressée par la troupe, je veux comprendre le fonctionnement des ateliers et comment candidater. **CAP-5 · FR-08 · AD-4, AD-5.**

- Sur téléphone, en revue avec les contenus approuvés, les ateliers sont compris comme réservés aux adhérents. Le contact vérifié est utilisable au clavier et la candidature est présentée selon les places disponibles.
- Émilie relit la présentation, dont les indications rapportées par Patrice sur la troupe et ses entraînements. Le nom du CCAS et le remerciement sont confirmés avant leur éventuelle publication.

### Story 3.3: Proposer un partenariat ou faire un don

Comme personne qui souhaite soutenir La Malice, je veux comprendre à quoi sert mon soutien et trouver la destination appropriée. **CAP-5 · FR-09 · AD-4.** S’appuie sur 3.2.

- Le bloc « Soutenir La Malice », relu par l’association, explique les usages des dons, notamment projets, locations et équipement. Le lien de partenariat ouvre un contact vérifié.
- « Faire un don » apparaît lorsque la destination est approuvée et son lien ouvre la page attendue. HelloAsso reste une piste.

### Story 3.4: Trouver Matchpoint et HatCast

Comme improvisateur, je veux comprendre l’usage de chaque outil pour ouvrir celui qui correspond à mon besoin. **CAP-6 · FR-10 · AD-4.**

- La rubrique Ressources de la dernière preview contient déjà les deux textes et les deux liens publics vérifiés. Reprendre cette rubrique dans le gabarit versionné et vérifier sa présence dans le build.
- Matchpoint est présenté comme un tableau d’affichage installable pour les matchs. HatCast dispose d’une description et d’un lien de présentation publique confirmé par Patrice.
- Vérifier chaque destination sans accès interne. La publication du lien de présentation HatCast est indépendante du raccordement de l’agenda.

### Story 3.5: Découvrir Festibask’impro depuis l’accueil

Comme visiteur, je veux comprendre le lien entre La Malice et le festival d’improvisation à Anglet et accéder au site du festival.

- Afficher un encart court sur l’accueil, avec un lien vers [Festibask’impro](https://festibask-impro.fr/), accessible sur téléphone et au clavier. Le site du festival porte le programme et les informations pratiques.
- Utiliser comme source le projet Codex local `festibask-impro.fr`, notamment la présentation dans `index.html`. Émilie valide le texte, et Doudou et Émilie valident le visuel et son crédit si l’encart en utilise un.

### Story 3.6: Laisser un avis Google

Comme spectateur, je veux trouver facilement le lien pour noter La Malice et partager mon avis.

- Vérifier que le bouton « Laisser un avis sur Google » ouvre le formulaire de la bonne fiche. Faire relire par Émilie sa visibilité sur téléphone et vérifier son accès au clavier.

### Story 3.7: Lire des extraits d’avis de spectateurs

Comme visiteur, je veux lire quelques retours de spectateurs sur La Malice.

- Prévoir l’emplacement près du lien Google et le rendre visible lorsqu’une sélection est validée. Émilie choisit les extraits. Vérifier les conditions de réutilisation et l’attribution avant affichage. La story 3.6 peut être livrée indépendamment.

## Epic 4: Relire et publier une version

### Décisions de Patrice sur la livraison

Ces décisions précisent le backlog. Elles sont reportées dans l’ADR-0004 et l’annexe de livraison du SPEC. Les validations de gouvernance restent à instruire.

| Décision | Comportement retenu | Stories |
| --- | --- | --- |
| A · Agenda modifié depuis la revue | Promouvoir l’archive approuvée telle quelle. Un changement d’agenda ne déclenche ni nouvelle revue ni intervention. Le prochain passage du job recalcule et publie si nécessaire. | 4.8, 4.4 |
| B · Branches de développement et de production | Réserver `main` au développement et utiliser `prod` comme référence de production. Le rafraîchissement périodique utilise le code de `prod`. La séquence de bascule depuis le workflow actuel reste à préparer. | 4.3–4.6 |
| C · Échec de génération ou de publication | Continuer à servir le dernier état publié avec succès jusqu’à la remise en route des services. Au prochain passage réussi, publier l’état calculé si celui-ci diffère de l’état servi. | 4.8, 4.6 |

Le scénario de promotion A accepte qu’un agenda relu soit temporairement dépassé, y compris qu’une date retirée réapparaisse jusqu’au rafraîchissement. Les jobs périodiques concurrents restent soumis aux protections contre les observations anciennes. La restauration des pages conserve son exigence existante de préserver l’état publiable de l’agenda. L’ADR propose de préparer et relire un candidat compatible si l’archive à restaurer contient un agenda dépassé.

### Story 4.7: Reprendre la préversion visuelle sur le site actuel

Comme membre de l’équipe, je veux revoir la direction visuelle et les photos sur le site à jour pour décider avec Doudou et Émilie de la version à retenir. À réaliser après 3.2 et avant 4.1.

- Partir de `main` avec la story 3.2 intégrée. Reprendre la préversion présentée à Doudou et Émilie (`feat/identite-visuelle`, révision `f81cc39`), en prenant la piste typographique Affiche comme point de départ et en tenant compte de la demande de Doudou de calmer le graphisme. Préserver les parcours existants, dont « Rejoindre La Malice » et le lien de candidature.
- Dans le même aperçu, essayer la photo de Briscous (`briscous-2026-trio-original.jpg`) à la place de la photo principale d’accueil, et la photo de Capbreton (`capbreton-2025-scene-banc-original.jpg`) près du texte « De l’impro, ensemble. » dans « La troupe ». Utiliser les originaux de `docs/discovery/photos-reference/`.
- Vérifier les cadrages sur téléphone et ordinateur ainsi que la visibilité du lien de candidature. Soumettre cet aperçu commun à Doudou et Émilie, consigner les visuels et cadrages retenus, puis vérifier les droits et crédits avant publication.

### Story 4.1: Examiner un candidat isolé et identifiable

La revue du candidat s’appuie sur l’aperçu commun issu de la story 4.7 et le gabarit réconcilié. Une archive est le paquet de fichiers générés, notamment le HTML, les images et les autres fichiers publics. Revoir ce paquet en aperçu avant sa promotion. Vérifier la réinjection des dates et des actualités dans les emplacements du gabarit.

Comme relectrice, je veux ouvrir un aperçu fidèle à un build pour approuver des fichiers identifiés. **CAP-1 à CAP-6 · AD-4, AD-5.**

- En appliquant l’orientation proposée, déclencher un build candidat GitHub Actions depuis le worktree et via l’interface Actions. Le build archive les fichiers publics une fois avec commit source, identifiant et empreinte. La commande de prévisualisation restitue ces références et l’URL.
- L’aperçu Cloudflare sert l’archive sur une URL publique avec `X-Robots-Tag: noindex` en réponse. Le HTML reste éligible à l’indexation en production. L’aperçu utilise des jeux autorisés ou de test et ses accès ne permettent aucune écriture dans les sources ou la production.
- Un contrôle de l’archive confirme les seuls fichiers, médias et données autorisés. Les secrets restent côté collecte. La durée de rétention couvre revue, promotion et restauration selon le circuit adopté.

### Story 4.2: Rechercher une collecte hébergée indépendante du Mac

Comme responsable de l’agenda, je veux rechercher une collecte côté serveur pour ne plus dépendre du Mac. **CAP-2 · FR-03, FR-04 · AD-1, AD-2, AD-5.** Sujet distinct de la première mise en production avec le Mac (4.8), sans bloquer celle-ci. S’appuie sur 1.2–1.3. Vérification hors production.

- Établir une lecture Instagram et Linktree équivalente à celle du Mac, sans identifiant administrateur Instagram ni abonnement Linktree ; comparer fraîcheur, accès, coût et conditions de service. Tester récupération réelle, retrait, panne et reprise depuis un environnement hébergé. Ne remplacer le circuit Mac qu’après essai complet et décision explicite.

- Reprendre la collecte Mac et le déclenchement sur changement déjà en service. Vérifier hors production le passage prévu au runner hébergé avec la cadence proposée de six heures, en réutilisant le flux Linktree et le générateur existant. Le navigateur reçoit l’agenda complet dans le HTML et peut le lire sans requête JSON.
- À résultat normalisé et état publiable identiques à ceux du dernier état publié avec succès, le job termine sans appel IA, génération ou déploiement. Une observation calculée lors d’un déploiement en échec ne devient pas la référence de ce contrôle. Un retrait, la fin locale, une indisponibilité constatée ou un succès après panne modifient l’état publiable lorsque leur effet change la vue.
- En exercice, relever détection, propagation, retrait et reprise, caches inclus, sur les éléments modifiés. Le branchement de la publication périodique dépend de 4.3–4.4 et sa reprise en exploitation de 4.6.

### Story 4.3: Basculer vers une publication explicitement approuvée

Comme responsable de livraison, je veux maîtriser la mise en production lors du changement de workflow. **CAP-1 à CAP-6 · AD-5.** Applique la décision B. S’appuie sur 4.1 et 4.8 ; 4.2 reste indépendant.

- Consigner la séquence de bascule du déploiement actuel vers `prod` et son retour arrière. Après bascule, pousser une évolution sur `main` pendant un rafraîchissement. Vérifier que le push ne déploie rien et que le rafraîchissement utilise le code de production sur `prod`.
- Vérifier domaine CNAME, HTTPS et `festival-impro-malice-2026.html` pendant la bascule et son retour arrière. Mettre à jour le workflow du dépôt de façon cohérente avec l’ADR adoptée.

### Story 4.4: Promouvoir une archive relue

Comme responsable de livraison, je veux publier les fichiers approuvés et vérifier l’état public résultant. **CAP-1 à CAP-6 · AD-2, AD-4, AD-5.** Applique les décisions A et B. S’appuie sur 4.1 et 4.3.

- Sur demande explicite de promotion vers la production, le job sélectionne le build approuvé et vérifie son origine, son empreinte et l’équivalence du contenu source avec la révision retenue pour `prod`, y compris si le commit de merge diffère. Il publie l’archive sélectionnée sans rebuild ni appel IA.
- Rejouer une promotion avec agenda inchangé, puis une date retirée ou terminée depuis la revue. Dans les deux cas, vérifier que les fichiers relus sont publiés sans nouvelle revue liée à l’agenda. Au prochain passage réussi, vérifier que le job repart de `prod` et corrige l’agenda servi, y compris si l’état recalculé avait déjà été observé avant la promotion.
- Vérifier publiquement l’artefact, les données autorisées, l’indexabilité et les deux parcours prioritaires sur téléphone, au clavier et avec mouvement réduit. La commande GitHub CLI et l’interface Actions passent les mêmes contrôles et rendent le résultat vérifiable.

### Story 4.5: Actualiser, corriger ou restaurer depuis le poste

Comme responsable d’exploitation, je veux déclencher une intervention immédiate et vérifier l’effet en production. **CAP-1, CAP-2 · AD-2, AD-5.** Applique la décision B au parcours manuel. S’appuie sur 4.8 et 4.3–4.4.

- Démontrer les commandes distinctes de collecte immédiate, correctif urgent explicite à partir du code retenu pour `prod` et restauration d’un artefact identifié. En urgence, le circuit de production fonctionne si l’aperçu est indisponible ou omis, avec contrôles d’intégrité, de contenu publiable et de fraîcheur.
- Rejouer la concurrence d’une exécution périodique ancienne et d’un correctif ou d’un retrait récent. Les jobs partagent la sérialisation des mises en production et l’exécution ancienne ne réintroduit ni version ni date dépassées.
- Restaurer des pages en préservant l’état publiable courant de l’agenda selon le scénario proposé dans l’ADR-0004, à valider avant adoption. Vérifier domaine CNAME, HTTPS, route festival et état public.
- Le skill de publication documente les parcours et appelle les scripts, qui utilisent les mêmes workflows et contrôles qu’Actions. En exercice, une demande explicite précède la mise en production manuelle et le suivi va jusqu’à la vérification publique. Le circuit suppose GitHub Actions et Pages disponibles.

### Story 4.6: Suivre et reprendre une publication en échec

Comme responsable de suivi, je veux distinguer une panne de source d’un échec de mise en ligne pour appliquer la reprise décidée. **CAP-2 · FR-04, NFR-03 · AD-2, AD-5.** Applique C, avec le raccordement de production prévu en B. S’appuie sur les états de 1.3 et 4.8.

- Injecter une indisponibilité Linktree constatée, puis un échec de génération ou de déploiement. Le suivi interne distingue observation, génération, publication, reprise et propagation publique par source. Une panne de publication ne vaut ni collecte vide ni reprise réussie.
- Vérifier que le dernier état publié avec succès reste servi pendant l’échec. Après remise en route des services, vérifier qu’un passage réussi publie l’état FR-04 constaté s’il diffère de l’état servi, même si les sources sont inchangées depuis le passage en échec. Contrôler le résultat public, caches inclus. Rejouer un succès valide vide et vérifier le retour de l’agenda.
- Consigner les délais constatés de détection, propagation, retrait et reprise ainsi que les preuves de vérification publique et les rôles de suivi à confirmer.

### Story 4.8: Actualiser la production avec la collecte Mac provisoire

Comme responsable du site, je veux utiliser la collecte Mac existante pour actualiser automatiquement le site après sa bascule, sans attendre la solution hébergée. Décision de Patrice du 17 décembre 2026 ; la production du candidat reste soumise à une demande de bascule explicite et aux validations de contenus.

- Conserver Instagram et Linktree sur le Mac. Le scheduler local lance périodiquement la collecte et actualise la preview ; même sans changement social, une actualisation permet de prendre en compte HatCast et les dates passées. La production n'est actualisée qu'après un go sur une version précise de preview.
- En cas d'échec de collecte, conserver le dernier instantané valide et signaler l'échec ; ne pas le remplacer par une liste vide. Tester la reprise et éviter la perte de données. Le Mac doit être disponible pour que la collecte périodique s'exécute.
- Préparer la promotion de l'archive exactement relue, la séparation `main` / `prod`, la sérialisation des publications et le retour arrière. N'activer le nouveau circuit qu'à la bascule explicitement demandée. Le go de Patrice sur la version de preview vaut validation de son paquet complet, photos et avis compris ; une modification souhaitée est effectuée en preview avant le go, sans filtre supplémentaire à la promotion.
- Tester hors production le changement et le retrait dans chaque source, la fin des dates, la panne et la reprise, puis vérifier un premier passage complet et la sortie publique après bascule.

## Epic 5: Compléter l’agenda avec HatCast

### Story 5.1: Vérifier le circuit des dates publiques HatCast

L’API de production est en service. Le 7 décembre, la route publique a répondu HTTP 200 avec une liste vide. Reprendre la validation au premier cas de date publique réelle autorisée, puis constater son retrait.

Comme responsable éditorial, je veux établir qui publie et retire une date, et quels champs peuvent sortir de HatCast, pour préparer son activation. **CAP-2 · FR-03, NFR-02, NFR-03 · AD-1, AD-4, AD-5.**

- Patrice vérifie le contrat consommé et les données publiques avec Nicolas et les responsables. Sur des données autorisées, montrer que le contrôle public/privé existant retire une date du flux tout en la conservant en interne. Vérifier les seuls champs publics consommés et les droits. Utiliser des exemples de l’Aperock si disponibles.
- Consigner avec Nicolas et Émilie les rôles de saisie, de confirmation du statut, d’ajout du lien et de retrait coordonné. Le geste de Nicolas et le lien facultatif restent une orientation avec accord de principe. Nommer un responsable d’incident et son relais.
- À partir des données réelles, faire approuver les règles de correspondance, la complétude, le traitement des statuts de réservation manquants et l’autorité sur l’heure de fin d’une carte fusionnée. Ces conclusions conditionnent 5.2 et la revue d’activation.

### Story 5.2: Rapprocher les dates publiques des deux sources

Le prototype a validé le rapprochement en aperçu local. Porter son lecteur et sa fusion dans le générateur actuel en conservant la projection Linktree, la génération Instagram et les contrôles de publication. Vérifier le contrat réel pour les liens et l’heure de fin.

Comme visiteur, je veux retrouver les spectacles HatCast absents de Linktree et réserver la bonne séance. **CAP-1, CAP-2 · FR-01 à FR-04 · AD-1 à AD-4.** Dépend de 1.2–1.3 et des règles confirmées en 5.1.

- Avec HatCast inactif, sa contribution est absente. En aperçu avec les deux sources actives, les dates publiques non couvertes dans Linktree enrichissent l’agenda. Une correspondance confirmée donne une seule carte. Sa date, son heure, son lieu et, s’il existe, son lien viennent de HatCast. Linktree peut compléter le lien de la même représentation en l’absence de lien HatCast.
- Avec des titres identiques, deux séances distinctes le même jour ou une correspondance incertaine, les entrées gardent leurs propres champs et liens. Vérifier les statuts de réservation avec le lien effectivement retenu et les règles de champs manquants convenues. Évaluer la fin après rapprochement et vérifier minuit Europe/Paris en l’absence d’heure de fin.
- Dépublier d’une seule source une date toujours publiée par l’autre. Elle reste visible jusqu’à sa fin tant qu’une source disponible la publie. Après retrait coordonné de toutes les sources, elle disparaît sans mention d’annulation.

### Story 5.3: Vérifier deux sources indépendantes avant activation

Comme responsable de lancement HatCast, je veux démontrer que l’agenda résiste à la panne et suit les retraits avant de l’activer. **CAP-1, CAP-2 · FR-01 à FR-04 · AD-2, AD-3, AD-5.** Revue sur 5.1–5.2 et 4.1. Mise en service conditionnée par l’adoption du circuit 4.3–4.6 et l’autorisation d’activation.

- Rejouer la matrice en aperçu avec les deux sources disponibles, chacune indisponible à tour de rôle, puis les deux indisponibles. Vérifier la contribution de la source qui répond, HatCast vide pendant une panne Linktree, l’état vide avec Instagram, l’agenda et son raccourci masqués si aucune ne répond, puis le premier succès valide même vide. Rejouer aussi les cas Linktree seul touchés par le raccordement.
- Rejouer fin locale, séances distinctes, retrait public conservé en interne et annulation retirée partout. Mesurer les délais de détection, propagation, retrait et reprise avec caches. Confirmer l’organisation sur ces résultats.
- Après autorisation explicite, le contrôle d’activation ajoute HatCast à la projection. Vérifier publiquement les dates et destinations attendues, ainsi que l’absence de données internes.
