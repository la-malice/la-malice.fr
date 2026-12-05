#!/usr/bin/env python3
"""Build and serve a local comparison of the two artistic-dossier layouts."""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory


CONTACT = '<p><a class="button" href="mailto:contact@la-malice.fr">Nous contacter</a></p>'
CONTACT_HEADING = "<h3>Proposer une représentation ou une rencontre</h3>"
PDF_NAME = "dossier-artistique-test.pdf"
STYLES = """
    #dossier-revue { scroll-margin-top: 1rem; }
    .review-variant, #dossier-revue { color: #d4e2ef; }
    .review-actions { display: flex; flex-wrap: wrap; align-items: flex-start; gap: .75rem; }
    .review-actions .button { max-width: 100%; }
    .review-actions .review-secondary { background: transparent; color: #e6f4ff; border: 1px solid #7291aa; }
    .review-actions .review-secondary:hover { background: #1b3a58; }
    .review-actions a:focus-visible, .review-variant a:focus-visible { outline: 3px solid #ffe38d; outline-offset: 3px; }
    @media (max-width: 600px) { .review-actions { flex-direction: column; } }
"""


def test_pdf(path):
    stream = (
        b"BT /F1 24 Tf 56 744 Td (Dossier artistique - document de test) Tj "
        b"/F1 12 Tf 0 -32 Td (Document fictif pour la revue locale.) Tj ET\n"
    )
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"endstream",
    ]
    content = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(len(content))
        content.extend(b"%d 0 obj\n" % number + body + b"\nendobj\n")
    start = len(content)
    content.extend(b"xref\n0 6\n0000000000 65535 f \n")
    for offset in offsets:
        content.extend(b"%010d 00000 n \n" % offset)
    content.extend(b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % start)
    path.write_bytes(content)


def variant(html, dossier_first):
    contact = CONTACT.removeprefix("<p>").removesuffix("</p>")
    dossier = (
        f'<a class="button" href="{PDF_NAME}" aria-describedby="dossier-test-note">'
        "Télécharger le dossier artistique</a>"
    )
    primary, secondary = (dossier, contact) if dossier_first else (contact, dossier)
    secondary = secondary.replace('class="button"', 'class="button review-secondary"')
    other_file = "index.html" if dossier_first else "dossier-en-premier.html"
    other_label = "Contact en premier" if dossier_first else "Dossier en premier"
    block = (
        f'<div class="review-actions">{primary} {secondary}</div>\n'
        '      <p id="dossier-test-note">PDF fictif pour la revue locale.</p>\n'
        f'      <p class="review-variant">Comparer avec <a href="{other_file}#dossier-revue">'
        f'{other_label}</a>.</p>'
    )
    heading = CONTACT_HEADING.replace("<h3>", '<h3 id="dossier-revue">')
    return (
        html.replace(CONTACT_HEADING, heading)
        .replace(CONTACT, block)
        .replace("  </style>", f"{STYLES}  </style>", 1)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8233)
    args = parser.parse_args()
    build = Path(__file__).resolve().with_name("build-pages.sh")
    with TemporaryDirectory(prefix="la-malice-revue-") as directory:
        pages = Path(directory) / "pages"
        preview = Path(directory) / "preview"
        subprocess.run(["bash", str(build), str(pages)], check=True)
        shutil.copytree(pages, preview)
        index = preview / "index.html"
        html = index.read_text(encoding="utf-8")
        if html.count(CONTACT) != 1 or html.count(CONTACT_HEADING) != 1:
            raise SystemExit("Le bloc de contact attendu a changé.")
        if html.count("  </style>") != 1:
            raise SystemExit("Le bloc de style attendu a changé.")
        index.write_text(variant(html, dossier_first=False), encoding="utf-8")
        (preview / "dossier-en-premier.html").write_text(
            variant(html, dossier_first=True), encoding="utf-8"
        )
        test_pdf(preview / PDF_NAME)

        handler = partial(SimpleHTTPRequestHandler, directory=preview)
        with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
            url = f"http://127.0.0.1:{server.server_port}"
            print(f"Contact en premier  {url}/#dossier-revue", flush=True)
            print(f"Dossier en premier  {url}/dossier-en-premier.html#dossier-revue", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


if __name__ == "__main__":
    main()
