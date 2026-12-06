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

FESTIBASK_STYLES = """<style>
    #festibask-impro {
      padding: clamp(1.3rem, 3.5vw, 2.5rem);
      background: radial-gradient(ellipse at 98% 0%, #59338a, transparent 57%),
        radial-gradient(ellipse at 0% 100%, #2f3974, transparent 65%), #241640;
      color: #fffaf0;
    }
    #festibask-impro h3, #festibask-impro .copy { color: inherit; }
    #festibask-impro .button:focus-visible { outline-color: #ffe38d; }
  </style>"""

SCRIPT = """<script type="module">
    const state = new URLSearchParams(location.search).get('avis') ?? 'avec';
    const excerpts = document.querySelector('#extraits-avis');
    const label = document.createElement('p');
    label.className = 'copy';
    function addCarousel(list) {
      const controls = document.createElement('div');
      controls.className = 'review-controls';
      controls.innerHTML = `<span class="review-position"></span>
        <button type="button" aria-controls="liste-avis"><svg width="16" height="16" viewBox="0 0 16 16"
          aria-hidden="true" focusable="false"><path fill="currentColor"></path></svg></button>`;
      const [position, toggle] = controls.children;
      const icon = toggle.querySelector('path');
      const cards = [...list.children];
      const mobile = matchMedia('(max-width: 760px)');
      const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
      let active = 0;
      let paused = reduceMotion.matches;
      let visible = false;
      let rotation;
      let settle;

      function schedule() {
        clearTimeout(rotation);
        if (!paused && visible && mobile.matches && !document.hidden) {
          const readingTime = Math.max(7000, 4000 + cards[active].querySelector('p').textContent.length * 45);
          rotation = setTimeout(() => go(1), readingTime);
        }
      }
      function update(index) {
        active = index;
        position.textContent = (active + 1) + ' / ' + cards.length;
        schedule();
      }
      function setPaused(value) {
        paused = value;
        toggle.setAttribute('aria-label', paused ? 'Reprendre le défilement' : 'Mettre le défilement en pause');
        icon.setAttribute('d', paused ? 'M5 3l8 5-8 5z' : 'M4 3h3v10H4zm5 0h3v10H9z');
        schedule();
      }
      function go(step) {
        const index = (active + step + cards.length) % cards.length;
        const left = cards[index].offsetLeft - cards[0].offsetLeft;
        const behavior = reduceMotion.matches || Math.abs(index - active) > 1 ? 'instant' : 'smooth';
        list.scrollTo({ left, behavior });
        update(index);
      }
      function syncViewport() {
        list.tabIndex = mobile.matches ? 0 : -1;
        if (!mobile.matches) {
          list.scrollTo({ left: 0, behavior: 'instant' });
          update(0);
        }
        schedule();
      }

      list.after(controls);
      update(0);
      setPaused(paused);
      syncViewport();
      toggle.addEventListener('click', () => setPaused(!paused));
      list.addEventListener('pointerdown', () => setPaused(true));
      list.addEventListener('focus', () => setPaused(true));
      list.addEventListener('keydown', event => {
        if (!mobile.matches || !['ArrowLeft', 'ArrowRight'].includes(event.key)) return;
        event.preventDefault();
        go(event.key === 'ArrowRight' ? 1 : -1);
      });
      list.addEventListener('scroll', () => {
        clearTimeout(settle);
        settle = setTimeout(() => {
          const first = cards[0].offsetLeft;
          const index = cards.findIndex(card => Math.abs(card.offsetLeft - first - list.scrollLeft) < 2);
          if (index >= 0) update(index);
        }, 150);
      }, { passive: true });
      new IntersectionObserver(([entry]) => {
        visible = entry.intersectionRatio >= .6;
        schedule();
      }, { threshold: .6 }).observe(list);
      document.addEventListener('visibilitychange', schedule);
      mobile.addEventListener('change', syncViewport);
      reduceMotion.addEventListener('change', () => setPaused(reduceMotion.matches));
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
        if any(html.count(marker) != 1 for marker in ("</head>", "</body>", 'id="extraits-avis"', 'id="invitation-avis"')):
            raise SystemExit("La structure de la page d’accueil a changé.")
        html = re.sub(r'^  <link [^\n]*href="https://fonts\.googleapis\.com/[^\n]*\n', "", html, flags=re.MULTILINE)
        html = html.replace("</head>", f"  {FESTIBASK_STYLES}\n</head>")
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
