# Cycle de livraison

`main` représente la V0 en production. Son workflow actuel publie sur GitHub Pages ; tout push vers `main` est donc une publication et nécessite une demande explicite. Les hotfixes V0 partent de `main` et sont reportés sur `preview` lorsqu'ils restent pertinents.

`preview` est la branche de travail du futur site et de la revue privée Cloudflare. Son worktree est `../la-malice.fr-preview`. Pour chaque sujet du futur site, utiliser `scripts/worktree.sh start <sujet>` depuis ce worktree propre, puis `scripts/worktree.sh assert <sujet>` dans le worktree du sujet. Les sujets utilisent `feat/<sujet>` et un worktree voisin.

La demande de clôture autorise `scripts/worktree.sh close <sujet>` depuis `preview` : vérifications, fusion locale dans `preview`, puis suppression du seul worktree et de la seule branche locale du sujet. `merge` conserve le worktree pour revue. `integrate` pousse `preview` uniquement sur demande explicite et vérifie la référence distante. La branche distante du sujet est conservée. Le [cycle La Malice](../skills/la-malice-story-lifecycle/SKILL.md) détaille les contrôles.

La revue Cloudflare et ses médias privés restent protégés et non indexés. Le code de génération vient du worktree `preview` ; les sources privées et les clés demeurent hors du dépôt. Le service Mac récupère `origin/preview`, avance le worktree propre uniquement en fast-forward, puis actualise la revue. En cas de modifications locales ou de divergence, il s'arrête pour préserver le travail. Les changements sur `preview` ne doivent pas déclencher GitHub Pages.

La promotion de la prochaine version dans `main` reste une opération distincte, sur demande explicite : achever le circuit de publication et promouvoir le paquet exact relu, sans reconstruction, après vérification des médias, des accès et du retour arrière. Ne pas considérer une fusion de branches comme la preuve de cette équivalence.

Les outils BMad et Loop restent soumis aux règles de `AGENTS.md` ; ne lancer Loop qu'après planification et avec un checkout propre.
