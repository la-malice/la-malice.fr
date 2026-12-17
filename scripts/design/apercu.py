"""Applique le décor au site de revue déjà alimenté. Ne jamais publier cette sortie."""
import argparse
import os
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def insert(html, marker, content):
    if html.count(marker) != 1:
        raise ValueError(f"Structure de la revue incompatible : {marker}")
    return html.replace(marker, content + marker)


def render(html):
    if 'id="decor-malice"' in html:
        raise ValueError("Décor déjà présent")
    # Garder « en scène » sur une ligne sans réécrire le titre.
    html = html.replace('<span>entre en scène.</span>', '<span>entre <b>en scène.</b></span>')
    icons = {
        'dates': 'M4 5h16v15H4z M4 10h16 M8 3v4 M16 3v4 M8 14h2 M14 14h2',
        'actualites': 'M12 2l2.4 7.6L22 12l-7.6 2.4L12 22l-2.4-7.6L2 12l7.6-2.4Z',
        'programmer': 'M3 4h18v15H3z M3 15Q10 13 10 4 M21 15Q14 13 14 4 M3 15l4 4 M21 15l-4 4',
        'presentation': 'M5 10a3 3 0 1 0 6 0a3 3 0 1 0-6 0 M2 20a6 5 0 0 1 12 0 M15 7a3 3 0 1 1 0 6 M16 15q6 0 6 5',
        'contact': 'M3 5h18v14H3z M3 6l9 7 9-7',
    }
    for target, path in icons.items():
        link = f'<a href="#{target}">'
        icon = (f'<svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" '
                f'fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" '
                f'stroke-linecap="round"><path d="{path}"/></svg>')
        html = html.replace(link, link + icon, 1)
    css = (HERE / 'malice.css').read_text()
    js = (HERE / 'bulles.js').read_text()
    html = insert(html, '</head>', f'<meta name="robots" content="noindex,nofollow">\n<style id="decor-malice">\n{css}</style>\n')
    html = insert(html, '</body>', f'<script>\n{js}</script>\n')
    return insert(html, '</div></header>', '''
    <button type="button" class="motion" aria-label="Mettre les bulles en pause" hidden>
      <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="currentColor">
        <path class="stop" d="M5 4h5v16H5zM14 4h5v16h-5z"/>
        <path class="play" d="M6 3l14 9-14 9z"/>
      </svg>
    </button>''')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    html = render((args.source / 'index.html').read_text())
    os.umask(0o077)
    args.output.mkdir(mode=0o700, parents=True, exist_ok=False)
    shutil.copytree(args.source / 'assets', args.output / 'assets')
    shutil.copyfile(args.source / 'favicon.png', args.output / 'favicon.png')
    (args.output / 'index.html').write_text(html)
