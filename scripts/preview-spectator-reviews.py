#!/usr/bin/env python3
"""Sert les deux états privés de la maquette à partir du build Pages."""

import argparse
from hashlib import sha256
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

AVIS_FICTIFS = (
    "On a ri du début à la fin.",
    "C’était notre premier match d’impro. On a vite compris comment voter et on s’est pris au jeu.",
    "On était venus à quatre sans trop savoir à quoi s’attendre. À la sortie, chacun avait sa scène préférée. "
    "On a continué à en parler sur le chemin du retour.",
)

SCRIPT = """<script type="module">
    const state = new URLSearchParams(location.search).get('avis') ?? 'avec';
    const excerpts = document.querySelector('#extraits-avis');
    const label = document.createElement('p');
    label.className = 'copy';
    function addCarousel(list) {
      const controls = document.createElement('div');
      controls.className = 'review-controls';
      controls.innerHTML = `<button type="button" aria-label="Avis précédent" aria-controls="liste-avis">←</button>
        <span class="review-position" role="status"></span>
        <button type="button" aria-label="Avis suivant" aria-controls="liste-avis">→</button>`;
      const [previous, position, next] = controls.children;
      const cards = [...list.children];
      let active = 0;
      function update(index) {
        active = index;
        position.textContent = (active + 1) + ' / ' + cards.length;
      }
      function go(step) {
        const index = (active + step + cards.length) % cards.length;
        const left = cards[index].offsetLeft - cards[0].offsetLeft;
        const behavior = matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth';
        list.scrollTo({ left, behavior });
        update(index);
      }
      previous.addEventListener('click', () => go(-1));
      next.addEventListener('click', () => go(1));
      list.addEventListener('scrollend', () => {
        const first = cards[0].offsetLeft;
        const index = cards.findIndex(card => Math.abs(card.offsetLeft - first - list.scrollLeft) < 2);
        if (index >= 0) update(index);
      });
      list.after(controls);
      update(0);
    }
    try {
      const response = await fetch('/api/avis?etat=' + encodeURIComponent(state));
      if (!response.ok) throw new Error('Bouchon indisponible');
      const { avis } = await response.json();
      if (avis.length) {
        label.className = 'review-preview-label';
        label.textContent = 'Avis fictifs pour la maquette';
        const list = excerpts.querySelector('ul');
        for (const text of avis) {
          const item = document.createElement('li');
          const quote = document.createElement('blockquote');
          const mark = document.createElement('span');
          mark.className = 'review-quote-mark';
          mark.setAttribute('aria-hidden', 'true');
          mark.textContent = '«';
          const paragraph = document.createElement('p');
          paragraph.textContent = text;
          quote.append(mark, paragraph);
          item.append(quote);
          list.append(item);
        }
        if (avis.length > 1) addCarousel(list);
        document.querySelector('#invitation-avis').hidden = true;
        excerpts.prepend(label);
        excerpts.hidden = false;
      }
    } catch {
      label.setAttribute('role', 'alert');
      label.textContent = 'Impossible de charger cet état de la maquette.';
      excerpts.before(label);
    }
  </script>"""


class PreviewHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Robots-Tag", "noindex, nofollow")
        super().end_headers()

    def send_head(self):
        url = urlsplit(self.path)
        if url.path != "/api/avis":
            return super().send_head()

        state = parse_qs(url.query).get("etat", ["avec"])
        if state not in (["avec"], ["sans"]):
            self.send_error(400, "État inconnu")
            return None

        avis = AVIS_FICTIFS if state == ["avec"] else ()
        body = json.dumps({"avis": avis}, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()

        return BytesIO(body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=0)
    args = parser.parse_args()
    build = Path(__file__).resolve().with_name("build-pages.sh")

    with TemporaryDirectory(prefix="la-malice-avis-") as directory:
        pages = Path(directory) / "pages"
        subprocess.run(["bash", str(build), str(pages)], check=True)
        index = pages / "index.html"
        html = index.read_text(encoding="utf-8")
        if any(html.count(marker) != 1 for marker in ("</body>", 'id="extraits-avis"', 'id="invitation-avis"')):
            raise SystemExit("La structure de la page d’accueil a changé.")
        html = re.sub(r'^  <link [^\n]*href="https://fonts\.googleapis\.com/[^\n]*\n', "", html, flags=re.MULTILINE)
        index.write_text(html.replace("</body>", f"  {SCRIPT}\n</body>"), encoding="utf-8")

        revision = sha256(index.read_bytes() + Path(__file__).read_bytes()).hexdigest()[:12]
        handler = partial(PreviewHandler, directory=pages)
        with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
            for state in ("avec", "sans"):
                url = f"http://127.0.0.1:{server.server_port}/?avis={state}&rev={revision}#avis-spectateurs"
                print(url, flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


if __name__ == "__main__":
    main()
