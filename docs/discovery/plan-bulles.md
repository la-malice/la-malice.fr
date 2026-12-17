# La Malice · rapprochement graphique progressif

Le 17 décembre 2026, Patrice a identifié [l’image de droite](https://www.figma.com/design/pzrqbNS3mJmbd9SnqKetXO?node-id=27-98) comme la proposition montrée par Doudou. Elle guide l’essai. La direction reste en travail et aucune publication n’est décidée.

## Ce que contient Figma

L’image de 2 127 × 5 762 px regroupe photo, textes et décor. Découper une bulle emporterait aussi le fond. Dans [la version 1.2](https://www.figma.com/design/pzrqbNS3mJmbd9SnqKetXO?node-id=13-154), les vagues (26:78, 27:97, 27:99), la photo (1:1112) et les petites ellipses sont séparées. Cette version ordinateur dérive d’un ancien import du site. Conserver les contenus et parcours actuels, dont les avis.

## Étapes proposées

1. [Essai local](bulles.html) sur deux fonds avec la photo et le logo du dépôt. Les grosses bulles sont recréées en CSS et la vague est provisoire. Comparer à l’arrêt et en mouvement sur téléphone et ordinateur. Vérifier avec Doudou le volume, les reflets et la place laissée aux visages.
2. Après retour, tester uniquement le haut de page et la transition vers les dates avec les vrais liens. Conserver le menu mobile et la réservation. Vérifier le contraste, le clavier, la réduction des animations et la coexistence avec l’effervescence déjà présente près des dates.
3. Étendre une section à la fois après revue. Commencer par les dates et les actualités. Adapter la densité sur mobile. Garder les textes, les cartes et les avis indépendants du décor.

Si Doudou prépare des éléments séparés, demander en priorité une bulle transparente et le cadrage photo souhaité. Le dessin de la bulle pourra changer sans refaire ses trajectoires. Aucun besoin de reconstituer les textes ou les cartes dans Figma pour cet essai.

## Recette du 17 décembre 2026

Patrice a validé la microanimation de l’essai et demandé d’enchaîner la conversion. Il donne la priorité aux contenus de la revue et à la direction graphique de Doudou. La page complète reste à relire.

La transformation s’applique après la génération de la revue privée 4.1. Elle conserve le HTML alimenté, les photos, les galeries et les scripts de la revue. Elle ajoute la navigation illustrée, le bandeau, les bulles, les vagues et les styles des sections jusqu’au pied de page. Le réglage de pause concerne les bulles. La réduction des animations les immobilise au chargement.

### À voir avec Doudou

- La maquette montre un lien pour les avis. La page conserve les trois extraits Google en fondu et le témoignage de Retrouvailles dans sa fiche. Vérifier la place des avis entre agenda et actualités.
- Les cartes et créations gardent leurs photos et leurs six galeries. Les icônes et les vagues sont redessinées. Les badges promotionnels de l’image ne sont pas repris car ils impliqueraient des informations nouvelles.
- Le verre animé de la revue est conservé. Vérifier l’équilibre avec les bulles et la photo. Sur mobile, le texte et les actions passent au-dessus des comédiens. Aucune maquette mobile n’était fournie.
- La rubrique Ressources de l’image avait été retirée de la revue privée. Elle reste absente. La typographie est celle de la revue.

### À vérifier dans l’agenda

La carte Solycate annonce le 23 janvier à Ondres. Son détail mentionne la BIM le 12 décembre à Cambo et la réservation pointe vers l’association HelloAsso. Le titre du cabaret écrit « Apérock » et le lieu « Aperock Café ». Les données de la revue sont conservées.

### Reproduire localement

Depuis ce worktree, avec le site privé disponible et Playwright accessible à Node, choisir un dossier de sortie neuf dans build, ignoré par Git. Les vignettes HatCast et les polices sont chargées à distance comme dans la revue.

```sh
source_revue=../la-malice.fr-4-1-candidat-isole/.local/revue-privee-20261217/site
python3 scripts/design/apercu.py "$source_revue" build/revue-bulles
node scripts/design/recette.cjs "$source_revue" build/revue-bulles
```

Ouvrir build/revue-bulles/index.html localement. Les médias et avis restent privés. Cette commande locale ne déploie rien.

## Déploiement privé du 17 décembre 2026

À la demande de Patrice, le thème du commit `5987469` a été déployé sur la revue privée Cloudflare `la-malice-preview`, version `4d9016fd-b66d-495d-96e1-37311bc13703`. Le modèle installé sur le Mac pour les actualisations automatiques est identique au HTML généré localement. Le générateur a conservé les six spectacles et les trois actualités de la revue en ligne. Une seconde génération a reproduit la page déployée.

Après propagation, deux séries de tests Chromium en sessions vierges à 390 et 1 440 px ont confirmé l’ouverture par le lien privé, le rechargement, la pause des bulles, les avis et la photo de Retrouvailles. Le menu mobile a été testé à 390 px. Les médias privés restent inaccessibles sans autorisation et la prévisualisation conserve la directive de non-indexation.

La recette sur téléphone réel et les retours de Doudou et Émilie restent à recueillir. La production et GitHub Pages sont inchangés.
