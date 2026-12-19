#!/usr/bin/env python3
"""Build the English and Spanish guides from trusted, author-written fragments."""
import argparse
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://holybeans.jacortes.me'
CHAPTERS = json.loads((ROOT / '_guide/chapters.json').read_text())
TEXT = {
    'es': dict(
        guide='Guía de usuario', navguide='Guía', home='Inicio', privacy='Privacidad', terms='Condiciones',
        other='English', skip='Ir al contenido', nav='Navegación principal', chapters='Capítulos',
        menu='Explorar la guía', contents='En esta página', updated='Revisado el 19 de diciembre de 2026',
        prev='Anterior', next='Siguiente', top='Volver arriba', index='Todos los capítulos',
        intro='Aprende a registrar una taza, ajustar la molienda y repetir tu mejor receta.',
        start='Mi primera preparación', chapter='Capítulo', explore='¿Qué quieres hacer?',
        version='Hasta HolyBeans 1.43.1. Las funciones pueden variar según tu versión. Capturas de un diario ficticio en un Samsung Galaxy A53.',
        zoom='Ampliar captura', sections='Ver temas', jump='Capítulos',
        shortcuts=[('beans/#link', 'Importar un café'), ('equipment/#scale', 'Conectar una báscula'),
                   ('statistics/#caffeine', 'Simular otro café'), ('backups/#restore', 'Cambiar de móvil')],
    ),
    'en': dict(
        guide='User guide', navguide='User guide', home='Home', privacy='Privacy', terms='Terms',
        other='Español', skip='Skip to content', nav='Main navigation', chapters='Chapters',
        menu='Explore the guide', contents='On this page', updated='Reviewed 19 December 2026',
        prev='Previous', next='Next', top='Back to top', index='All chapters',
        intro='Learn to log a cup, fine-tune your grind and repeat your favourite recipe.',
        start='My first brew', chapter='Chapter', explore='What would you like to do?',
        version='Through HolyBeans 1.43.1. Features may vary by version. Screenshots from a fictional journal on a Samsung Galaxy A53.',
        zoom='Enlarge screenshot', sections='Show topics', jump='Chapters',
        shortcuts=[('beans/#link', 'Import a coffee'), ('equipment/#scale', 'Connect a scale'),
                   ('statistics/#caffeine', 'Simulate another coffee'), ('backups/#restore', 'Move to a new phone')],
    ),
}


def guide_url(lang, slug=''):
    return ('/es' if lang == 'es' else '') + '/docs/' + (slug + '/' if slug else '')


def link(url, label, current=False):
    state = ' aria-current="page"' if current else ''
    return f'<a href="{url}"{state}>{escape(label)}</a>'


def icon(slug):
    return (f'<svg class="icon" aria-hidden="true" width="32" height="32">'
            f'<use href="/media/icons.svg#{slug}"></use></svg>')


def index_page(lang):
    t = TEXT[lang]
    base = guide_url(lang)
    shortcuts = ''.join(link(base + path, label) for path, label in t['shortcuts'])
    cards = []
    for chapter in CHAPTERS:
        url = guide_url(lang, chapter['slug'])
        content = chapter[lang]
        topics = ''.join(f'<li>{link(url + "#" + s["id"], s["title"])}</li>'
                         for s in content['sections'])
        cards.append(f"""<section>
          {icon(chapter['slug'])}
          <div>
            <h3>{link(url, content['title'])}</h3>
            <p>{escape(content['description'])}</p>
            <details><summary>{t['sections']}</summary><ul>{topics}</ul></details>
          </div>
        </section>""")
    return f"""
    <main id="content" tabindex="-1">
      <header class="intro">
        <div>
          <p class="eyebrow">HolyBeans · Android</p>
          <h1>{t['guide']}</h1>
          <p class="subtitle">{t['intro']}</p>
          <div class="actions">
            <a class="button" href="{base}getting-started/">{t['start']} →</a>
            <a href="#chapters">{t['jump']}</a>
          </div>
        </div>
        <img src="/media/journal.svg" width="510" height="350" alt="">
      </header>
      <section id="chapters">
        <h2>{t['explore']}</h2>
        <div class="shortcuts">{shortcuts}</div>
        <div class="directory">{''.join(cards)}</div>
      </section>
    </main>"""


def render_section(lang, section, number):
    shot = ''
    if 'screen' in section:
        url = f'/media/{lang}/{section["screen"]}.webp'
        shot = f"""
        <figure>
          <a href="{url}">
            <img loading="lazy" src="{url}" width="768" height="1707" alt="{escape(section['alt'])}">
            <span>{TEXT[lang]['zoom']} ↗</span>
          </a>
        </figure>"""
    return f"""
      <section id="{section['id']}">
        <div>
          <h2><span>{number:02}</span> {escape(section['title'])}</h2>
          {section['body']}
        </div>{shot}
      </section>"""


def chapter_page(lang, chapter):
    t = TEXT[lang]
    content = chapter[lang]
    i = CHAPTERS.index(chapter)
    links = [link(guide_url(lang), t['index'])]
    links.extend(link(guide_url(lang, c['slug']), c[lang]['title'], c == chapter)
                 for c in CHAPTERS)
    navigation = '<ul>' + ''.join(f'<li>{item}</li>' for item in links) + '</ul>'
    topics = ''.join(f'<li>{link("#" + s["id"], s["title"])}</li>' for s in content['sections'])
    sections = ''.join(render_section(lang, s, n) for n, s in enumerate(content['sections'], 1))
    adjacent = ''
    for label, pos in [(t['prev'], i - 1), (t['next'], i + 1)]:
        item = links[pos + 1] if 0 <= pos < len(CHAPTERS) else links[0]
        adjacent += f'<div><span class="eyebrow">{label}</span>{item}</div>'
    return f"""
    <details class="mobile-menu"><summary>{t['menu']}</summary>{navigation}</details>
    <div class="layout">
      <aside class="sidebar">
        <nav aria-label="{t['chapters']}">{navigation}</nav>
      </aside>
      <main id="content" tabindex="-1">
        <header class="chapter-heading">
          <p class="eyebrow">{t['chapter']} {i+1:02} / {len(CHAPTERS):02}</p>
          <h1>{escape(content['title'])}</h1>
          <p class="subtitle">{escape(content['description'])}</p>
          <nav class="contents" aria-label="{t['contents']}">
            <strong>{t['contents']}</strong><ul>{topics}</ul>
          </nav>
        </header>
{sections}
        <nav class="pagination" aria-label="{t['chapters']}">{adjacent}</nav>
      </main>
    </div>"""


def render(lang, chapter=None):
    t = TEXT[lang]
    slug = chapter['slug'] if chapter else ''
    content = chapter[lang] if chapter else dict(title=t['guide'], description=t['intro'])
    prefix = '/es' if lang == 'es' else ''
    other = 'en' if lang == 'es' else 'es'
    url = guide_url(lang, slug)
    body = chapter_page(lang, chapter) if chapter else index_page(lang)
    return f'''<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light">
  <meta name="theme-color" content="#fffbf3">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <title>{escape(content['title'])} · HolyBeans</title>
  <meta name="description" content="{escape(content['description'],quote=True)}">
  <link rel="canonical" href="{ORIGIN}{url}">
  <link rel="alternate" hreflang="{lang}" href="{ORIGIN}{url}">
  <link rel="alternate" hreflang="{other}" href="{ORIGIN}{guide_url(other,slug)}">
  <link rel="stylesheet" href="/styles.css">
  <link rel="stylesheet" href="/guide.css">
</head>
<body class="guide-site" id="top">
  <a class="skip" href="#content">{t['skip']}</a>
  <div class="wrap">
    <header class="site-header">
      <a class="brand" href="{prefix}/home/"><span class="bean" aria-hidden="true"><span class="halo"></span></span>HolyBeans</a>
      <nav aria-label="{t['nav']}">{link(prefix+'/home/',t['home'])}{link(guide_url(lang),t['navguide'],True)}{link(prefix+'/',t['privacy'])}{link(prefix+'/terms/',t['terms'])}<a href="{guide_url(other,slug)}" lang="{other}" hreflang="{other}">{t['other']}</a></nav>
    </header>
{body}
    <div class="edition"><p>{t['updated']} · {t['version']}</p><a href="#top">{t['top']} ↑</a></div>
    <footer><p>© 2026 HolyBeans · CaffeinatedDev</p><p>{link(prefix+'/home/',t['home'])} · {link(guide_url(lang),t['guide'])} · {link(prefix+'/',t['privacy'])} · {link(prefix+'/terms/',t['terms'])}</p></footer>
  </div>
</body>
</html>
'''


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    stale=[]
    for lang in TEXT:
        for chapter in [None,*CHAPTERS]:
            slug=chapter['slug'] if chapter else ''
            path=ROOT / guide_url(lang,slug).lstrip('/') / 'index.html'
            html=render(lang,chapter)
            if args.check:
                if not path.exists() or path.read_text()!=html: stale.append(str(path.relative_to(ROOT)))
            else:
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_text(html)
    if stale:
        raise SystemExit('Guide needs rebuilding: '+', '.join(stale))
    print(('Checked' if args.check else 'Built')+' 22 guide pages (ES/EN).')

if __name__=='__main__':main()
