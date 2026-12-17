# Mettre à jour la première page

Émilie a demandé la mise en ligne de la version présentée le 14 novembre 2026 et prévoit des commentaires ensuite ; la direction visuelle pourra être retravaillée avec Doudou. Les dates, médias, crédits, coordonnées, responsable et relais restent à confirmer. La photo d’accueil `assets/img/accueil-essai.webp` est un essai fourni par Patrice ; elle a été présentée à Émilie ; son crédit reste à préciser. Vérifier cette procédure avec le responsable et son relais lorsqu’ils seront désignés.

## Préparer les contenus

Dans `index.html`, faire relire les textes et confirmer les droits, crédits et coordonnées avant publication. Les visuels locaux du gabarit servent de repli. Publier et corriger les annonces de spectacles dans Linktree, puis laisser le collecteur alimenter la branche `data/sources-sociales`. Le générateur utilise ces données pour afficher les spectacles à venir et leurs liens de réservation lorsqu’ils sont fournis. En l’absence de date éligible, il affiche un message et un lien Instagram. Si la dernière observation signale une indisponibilité de Linktree, il retire l’agenda et ses raccourcis.

## Relais des publications Instagram

Publier sur le compte de La Malice avec les contenus et visuels autorisés. Le collecteur du Mac passe à 8 h 17, 14 h 17 et 20 h 17, heure de Paris. Quand les données changent, il actualise `data/sources-sociales` et envoie l’événement `social-sources-changed`. GitHub Actions génère les cartes à partir de ces données. Le générateur examine les trois premières entrées Instagram, ignore celles qui ne contiennent qu’un lien et conserve les cartes du gabarit si aucune carte n’est générée. Retirer du gabarit et de la liste des fichiers publics tout visuel de repli dont l’autorisation est retirée. Chaque carte renvoie à sa publication Instagram d’origine. Le lien permanent vers le compte reste accessible sans carte et quand l’agenda est indisponible.

Le 5 décembre 2026, le déploiement s’est terminé 47 secondes après le commit des données. Ce délai mesure le trajet entre le commit et la mise en ligne. L’attente avant collecte dépend des horaires et de la disponibilité du Mac. [Exécution Pages du 5 décembre](https://github.com/la-malice/la-malice.fr/actions/runs/47524185895)

### Relancer Pages après un échec

Si aucune exécution n’apparaît après la collecte attendue, consulter le journal du collecteur sur le Mac et la branche `data/sources-sociales` pour savoir si les données ont été envoyées et l’événement accepté. Une relance Pages ne récupère pas une publication absente de cette branche.

1. Dans [GitHub Actions](https://github.com/la-malice/la-malice.fr/actions/workflows/pages.yml), ouvrir la dernière exécution et relever l’étape en échec. Corriger la cause et confirmer que la branche `data/sources-sociales` contient les données attendues.
2. Une fois la publication autorisée, ouvrir le workflow **Deploy static site to Pages**, choisir **Run workflow**, sélectionner la branche **main**, puis lancer. Ce lancement lit les données courantes et déploie sur le domaine public si les étapes réussissent.
3. Vérifier la réussite des étapes de génération et de déploiement. Sur le site public, contrôler la carte attendue, son visuel, son texte alternatif, son lien Instagram d’origine et le lien permanent vers le compte.

Si la génération échoue, GitHub Pages continue de servir la version précédente. Une collecte identique ne redéclenche pas Pages après un événement accepté par GitHub, même si le workflow échoue ensuite. Si l’envoi de l’événement échoue avant son acceptation, le collecteur peut le retenter au passage suivant.

Chaque nouveau fichier public doit être ajouté explicitement à la liste `files` de `scripts/build-pages.sh` ; ne jamais y ajouter de document interne. Préserver `CNAME` et la route `festival-impro-malice-2026.html`.

## Vérifier et publier

Depuis le worktree du sujet, utiliser une révision identifiée de `data/sources-sociales` et les mêmes étapes que GitHub Pages. Le générateur utilise `OPENAI_API_KEY` et `OPENAI_MODEL` pour extraire les cartes.

```bash
review="$(mktemp -d)"
git show origin/data/sources-sociales:sources.json > "$review/sources.json"
mkdir "$review/staging"
scripts/build-pages.sh "$review/site"
python3 prototype-sources/apercu_sources.py "$review/sources.json" index.html "$review/staging/index.html"
cp "$review/staging/index.html" "$review/site/index.html"
python3 -m http.server 8000 --bind 127.0.0.1 --directory "$review/site"
```

Utiliser le commit retenu à la place du nom de branche si nécessaire. Examiner l’inventaire de `site` et vérifier que les diagnostics restent dans `staging`. Dans le navigateur, tester la page, les liens, le clavier, les formats mobile et bureau et la route festival. Pour les évolutions suivantes, faire relire la prévisualisation, appliquer les corrections et tracer les validations nécessaires. Un test local ne remplace pas leur contrôle sur téléphone.

Pour la recette à deux sources, ajouter `--hatcast-origine https://hatcast.app` à la commande Python avant de copier le HTML. Cette option lit uniquement l’agenda public de La Malice. Le workflow Pages actuel ne l’active pas. Si une source est indisponible, les dates de l’autre restent visibles. Si seule une source vide répond, le site affiche le message d’agenda vide. Si aucune source ne répond, la rubrique des dates et ses raccourcis sont retirés. Vérifier les dates et les liens retenus avant toute demande d’activation.

Après autorisation, suivre `docs/WORKFLOW.md` pour intégrer et publier depuis `main`. Un lancement manuel sur une autre branche ne doit pas déployer. Contrôler le résultat dans GitHub Actions, puis le domaine et HTTPS, la page réellement servie, ses liens et la route festival. Ne pas modifier le domaine sans vérification et décision.

## Retour arrière

Si nécessaire, créer sur une branche dédiée un nouveau commit restaurant les fichiers publics de la version précédente, le vérifier puis le faire intégrer et publier selon le workflow. Si le problème vient des données sociales, rétablir les données validées avant de relancer Pages. Le workflow relit la branche de données à chaque lancement. Ne pas réécrire l’historique partagé. Contrôler à nouveau Actions, domaine, page et route festival après déploiement.
