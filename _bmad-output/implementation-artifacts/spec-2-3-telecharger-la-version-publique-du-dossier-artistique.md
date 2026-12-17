---
title: 'Télécharger la version publique du dossier artistique'
type: 'feature'
created: '2026-12-05'
status: 'done'
baseline_commit: '38fcfd87b7627ab363b8bf4cdc650cbd566648d1'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intention

Un organisateur doit pouvoir consulter le dossier autorisé pour préparer sa programmation. Un aperçu local avec un PDF fictif permet de comparer la visibilité du téléchargement et de « Nous contacter » avant de décider de leur ordre et de leur poids visuel.

## Périmètre

**Toujours.** L’artefact Pages exclut le PDF et son lien jusqu’à validation de la version diffusable, des droits et des coordonnées qu’elle présente. Nicolas identifie la version exacte. La hiérarchie finale est soumise à l’essai sur téléphone et à la validation éditoriale d’Émilie.

**Validation préalable.** Consigner les validations dans la documentation de découverte. L’autorisation de diffuser le dossier, la clôture, la fusion et la publication font l’objet de demandes séparées.

**Hors périmètre.** Réutiliser le dossier interne dans l’aperçu ou dans les fichiers publics, activer le téléchargement public et modifier les textes de 2.1 ou l’adresse de 2.2.

| État | Fichier | Lien |
| --- | --- | --- |
| Build Pages avant autorisation | Absent | Absent du HTML |
| Aperçu local | PDF fictif identifié comme document de test | « Télécharger le dossier artistique » ouvre le PDF fictif |
| Publication ultérieure autorisée | Version exacte identifiée puis validée | Le même libellé ouvre la version validée |

</frozen-after-approval>

## Code Map

- `index.html` après les formats. Utiliser le bloc « Proposer une représentation ou une rencontre » et le lien mailto existant comme point d’insertion dans la copie d’aperçu.
- `scripts/build-pages.sh` produit le site selon une liste explicite de fichiers autorisés et contrôle l’inventaire. Construire d’abord cet artefact, puis injecter le bloc de test uniquement dans une copie distincte destinée à l’aperçu.
- `_bmad-output/planning-artifacts/epics.md` porte les critères de 2.3. Le tracker adjacent au présent fichier suit la story 2.3.
- `spec-2-2-joindre-la-troupe-apres-la-comparaison.md` documente l’essai de réception réussi pour l’adresse du site. L’attribution du suivi de la boîte reste ouverte. Cet essai ne valide aucune coordonnée du PDF.
- `docs/discovery/validation-comparatif-formats.md` consigne les validations de 2.1 avant publication. La synthèse d’atelier du worktree cadrage et le backlog découverte du worktree de recherche identifient le dossier 2027–2028 comme interne et signalent un numéro personnel. Aucune validation de la version diffusable, des droits ou des coordonnées du PDF n’a été retrouvée dans les sources locales inspectées.

## Tâches et critères d’acceptation

- [x] Préparer en dehors du répertoire publié un aperçu sur loopback à partir de l’artefact Pages, avec le même bloc de contact et un PDF de test sans coordonnées.
- [x] Comparer deux variantes sur téléphone. L’une conserve « Nous contacter » comme action principale, l’autre donne cette place au dossier. Noter la proposition, les différences observées et les points à faire valider par Émilie.
- [x] Vérifier séparément l’inventaire Pages, le HTML et l’ouverture du PDF fictif. Documenter les résultats et l’URL locale de revue dans la story.

Étant donné le build Pages avant autorisation, quand on examine les fichiers et le HTML, alors aucun PDF ni lien de téléchargement du dossier n’est présent et « Nous contacter » ouvre toujours le parcours email prévu.

Étant donné l’aperçu en largeur de téléphone, quand un organisateur termine la comparaison des formats, alors il retrouve les deux actions, peut les activer et voit la distinction entre le dossier fictif et un document publiable. Les actions sont aussi accessibles au clavier.

## Spec Change Log

## Vérification

- Exécuter `scripts/build-pages.sh` vers un répertoire temporaire neuf et vérifier l’absence de PDF et de lien ainsi que la présence du mailto.
- Comparer les deux variantes aux largeurs de 320 et 390 px, en vérifiant débordement, ordre visuel, ordre de focus et activation. Indiquer si l’essai utilise un navigateur émulé.

### Résultats du 6 décembre 2026

- Aperçu reproductible avec `python3 scripts/preview-artistic-dossier.py --port 8233`. Serveur de revue sur loopback. Les URL sont accessibles depuis le Mac qui exécute la commande.
- [Contact en premier](http://127.0.0.1:8233/#dossier-revue) et [Dossier en premier](http://127.0.0.1:8233/dossier-en-premier.html#dossier-revue).
- Chrome émulé à 320 et 390 px, les deux actions sont visibles à l’arrivée sur les deux variantes, sans débordement horizontal. Tab suit l’ordre visuel. Entrée active le lien vers le PDF, servi en HTTP 200 avec le type attendu. Le texte extrait confirme le caractère fictif et l’absence de coordonnées. L’activation du mailto a été vérifiée en interceptant le clic, sans ouvrir de client mail.
- À 320 px, le libellé du dossier passe sur deux lignes. Il tient sur une ligne à 390 px. Proposition à soumettre à Émilie avec des organisateurs sur appareil physique : conserver le contact en premier, dans la continuité de l’invitation à écrire.
- L’artefact Pages compte dix fichiers. Aucun PDF et aucun lien PDF dans les pages générées. Le lien de contact est présent.
- Avant publication, consigner le choix éditorial de 2.1, l’attribution du suivi de la boîte de 2.2 et les validations du dossier de 2.3.

## Ordre de revue proposé

- Construire Pages puis isoler les ajouts de revue dans une copie temporaire.
  [`preview-artistic-dossier.py:78`](../../scripts/preview-artistic-dossier.py#L78)

- Comparer les deux ordres visuels et leur ordre de lecture au clavier.
  [`preview-artistic-dossier.py:54`](../../scripts/preview-artistic-dossier.py#L54)

- Générer le document fictif sans contenu interne ni coordonnées.
  [`preview-artistic-dossier.py:28`](../../scripts/preview-artistic-dossier.py#L28)
