#!/usr/bin/env bash
# Génère un aperçu local à partir de l’artefact Pages.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
out="${1:?Indiquer le chemin d’un nouveau dossier d’aperçu}"
"$root/scripts/build-pages.sh" "$out"

python3 - "$out/index.html" <<'PY'
import sys
from pathlib import Path

page = Path(sys.argv[1])
html = page.read_text(encoding="utf-8")
marker = "      <!-- APERÇU CONTACT PROGRAMMATION -->"
if html.count(marker) != 1:
    raise SystemExit("Emplacement du contact introuvable ou ambigu.")

contact = """      <h3>Proposer une représentation ou une rencontre</h3>
      <p class="copy">Vous programmez un spectacle dans votre salle ou vous souhaitez organiser une rencontre entre troupes&nbsp;? Écrivez-nous pour en parler.</p>
      <p class="copy" id="contact-apercu">Aperçu local · Adresse fictive utilisée pour l’essai. L’ouverture dépend de la messagerie configurée sur votre appareil.</p>
      <p><a class="button" href="mailto:contact@example.invalid" aria-describedby="contact-apercu">Nous contacter</a></p>"""
page.write_text(html.replace(marker, contact), encoding="utf-8")
PY
