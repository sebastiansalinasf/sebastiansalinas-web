"""Cuadernos de pensamiento simbólico: genera /cuadernos/, cada ensayo (ES) y /en/notebooks/<slug>/ (EN),
inserta la sección en site/index.html (marcadores CUADERNOS:START/END) y actualiza sitemap.xml y llms.txt.
Contenido: content/cuadernos.json + content/cuadernos/<slug>.es.html / .en.html (cuerpo del ensayo)."""
import json, os, re, pathlib, html
R = pathlib.Path(__file__).resolve().parent.parent
SITE, CONTENT = R / 'site', R / 'content'
BASE = 'https://www.sebastiansalinas.cl/'
OG = BASE + 'assets/og-sebastian-salinas-fuenzalida.jpg'
MES = ['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre']
MON = ['January','February','March','April','May','June','July','August','September','October','November','December']
DOTS = '<svg aria-hidden="true" viewBox="0 0 40 34" class="{c}" fill="currentColor"><circle cx="20" cy="5" r="4.2"/><circle cx="6" cy="29" r="4.2"/><circle cx="34" cy="29" r="4.2"/></svg>'
PERSON = {"@type": "Person", "@id": BASE + "#person", "name": "Sebastián Salinas Fuenzalida", "url": BASE}
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com" />\n  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Inter:wght@400;500;600&display=swap" rel="stylesheet" />'
E_ = html.escape

def fecha(d, en=False):
    y, m, dd = d.split('-')
    return f'{MON[int(m)-1]} {int(dd)}, {y}' if en else f'{int(dd)} de {MES[int(m)-1]} de {y}'

def head(title, desc, url, css, lang, ld, alt=None):
    alts = ''
    if alt:
        alts = ''.join(f'\n  <link rel="alternate" hreflang="{k}" href="{v}" />' for k, v in alt.items())
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{E_(title)}</title>
  <meta name="description" content="{E_(desc)}" />
  <meta name="author" content="Sebastián Salinas Fuenzalida" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <link rel="canonical" href="{url}" />{alts}
  <meta property="og:type" content="article" />
  <meta property="og:title" content="{E_(title)}" />
  <meta property="og:description" content="{E_(desc)}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{OG}" />
  <meta property="og:locale" content="{'en_US' if lang == 'en' else 'es_CL'}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="theme-color" content="#06132A" />
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
  {FONTS}
  <link rel="stylesheet" href="{css}" />
  <script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
  </script>
</head>
<body class="bg-paper font-sans text-navy-900 antialiased">'''

def nav(home, links):
    items = '\n'.join(f'      <a class="hover:text-white" href="{h}">{t}</a>' for t, h in links)
    return f'''<header class="border-b border-white/10 bg-navy-950">
  <nav class="mx-auto flex max-w-4xl items-center justify-between px-6 py-4" aria-label="Principal">
    <a href="{home}" class="font-serif text-xl text-white">S. Salinas <span class="text-copper-400">F.</span></a>
    <div class="flex items-center gap-6 text-sm text-slate2-300">
{items}
    </div>
  </nav>
</header>'''

def foot(home):
    return f'''<footer class="bg-navy-950 border-t border-white/10 py-8 text-center text-xs text-slate2-500">
  <p>© 2026 Sebastián Salinas Fuenzalida · Santiago, Chile · <a class="underline hover:text-copper-300" href="{home}">sebastiansalinas.cl</a></p>
</footer>
</body>
</html>
'''

def essay(x, en=False):
    url_es = f'{BASE}cuadernos/{x["slug"]}/'
    url_en = f'{BASE}en/notebooks/{x["slug_en"]}/'
    url = url_en if en else url_es
    body = (CONTENT / 'cuadernos' / f'{x["slug"]}.{"en" if en else "es"}.html').read_text(encoding='utf-8')
    t, st, cat, summ = (x['title_en'], x['subtitle_en'], x['category_en'], x['summary_en']) if en else (x['title'], x['subtitle'], x['category'], x['summary'])
    ld = {"@context": "https://schema.org", "@type": "Article", "@id": url + "#article", "mainEntityOfPage": url, "url": url,
          "headline": t, "alternativeHeadline": st, "description": summ,
          "datePublished": x['published'] + 'T09:00:00-03:00', "dateModified": x.get('modified', x['published']) + 'T09:00:00-03:00',
          "dateCreated": x['written'], "inLanguage": 'en' if en else 'es-CL', "articleSection": cat,
          "genre": "Essay", "author": PERSON, "publisher": PERSON, "image": OG,
          "about": ["Tetragrammaton", "Pentagram", "Hermeticism", "Kabbalah", "Rosicrucianism", "Freemasonry", "Symbolism"],
          "isPartOf": {"@type": "CollectionPage", "@id": BASE + "cuadernos/#cuadernos", "name": "Cuadernos de pensamiento simbólico"}}
    if en:
        ld["translationOfWork"] = {"@id": url_es + "#article"}
    alt = {'es': url_es, 'en': url_en, 'x-default': url_es}
    if en:
        h = head(f'{t} · Sebastián Salinas Fuenzalida', summ, url, '../../../assets/styles.css', 'en', ld, alt)
        h += '\n' + nav('../../', [('Home', '../../'), ('Notebooks (ES)', '../../../cuadernos/'), ('Español', f'../../../cuadernos/{x["slug"]}/')])
        crumb = f'<a href="../../#cuadernos" class="hover:text-copper-600">← Notebooks on symbolic thought</a> · {cat} · Notebook No. {x["numero"]}'
        by = f'By <a href="../../" class="font-semibold text-navy-900 hover:text-copper-600">Sebastián Salinas Fuenzalida</a> · Written in {MON[int(x["written"][5:7])-1]} {x["written"][:4]} · Revised edition · {x["reading"]}-minute read'
        home = '../../'
    else:
        h = head(f'{t} · Sebastián Salinas Fuenzalida', summ, url, '../../assets/styles.css', 'es-CL', ld, alt)
        h += '\n' + nav('../../', [('Cuadernos', '../'), ('Blog', '../../blog/'), ('English', f'../../en/notebooks/{x["slug_en"]}/'), ('Contacto', '../../#contacto')])
        crumb = f'<a href="../" class="hover:text-copper-600">← Cuadernos de pensamiento simbólico</a> · {cat} · Cuaderno N.º {x["numero"]}'
        mes = MES[int(x['written'][5:7]) - 1]
        by = f'Por <a href="../../" class="font-semibold text-navy-900 hover:text-copper-600">Sebastián Salinas Fuenzalida</a> · {mes.capitalize()} de {x["written"][:4]} · Versión revisada · Lectura de {x["reading"]} minutos'
        home = '../../'
    h += f'''
<main class="mx-auto max-w-3xl px-6 py-14 sm:py-20">
<article>
  <p class="text-sm text-slate2-500">{crumb}</p>
  <h1 class="mt-4 font-serif text-5xl leading-tight sm:text-6xl">{t}</h1>
  <p class="mt-3 font-serif text-2xl italic text-copper-600">{st}</p>
  {DOTS.format(c="mt-6 h-3.5 w-4 text-copper-500")}
  <p class="mt-6 text-sm text-slate2-500">{by}</p>

{body}</article>
</main>
''' + foot(home if not en else '../../')
    out = SITE / ('en/notebooks/' + x['slug_en'] if en else 'cuadernos/' + x['slug']) / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(h, encoding='utf-8')

def card(x, href, light=True):
    return f'''      <article class="rounded-2xl bg-paper p-7 text-navy-900">
        <p class="text-sm text-slate2-500">{x["category"]} · Cuaderno N.º {x["numero"]}</p>
        <h3 class="mt-2 font-serif text-2xl leading-snug"><a href="{href}" class="hover:text-copper-600">{x["title"]}</a></h3>
        <p class="mt-3 text-sm leading-relaxed text-navy-800">{x["subtitle"]}.</p>
        <a href="{href}" class="mt-4 inline-block text-sm font-semibold text-copper-600 hover:text-copper-500">Leer cuaderno →</a>
      </article>'''

ORDEN = ["Símbolos y arquetipos", "Mística y esoterismo", "El camino interior", "Derecho y símbolo"]

def temario():
    """{temática: [(hecho, título), ...]} desde content/cuadernos-temario.md"""
    out, cur = {}, None
    for ln in (CONTENT / 'cuadernos-temario.md').read_text(encoding='utf-8').splitlines():
        if ln.startswith('## '):
            cur = ln[3:].strip(); out[cur] = []
        elif cur and re.match(r'- \[( |x)\] ', ln):
            out[cur].append((ln[3] == 'x', ln[6:].split(' · ')[0].strip()))
    return out

def proximos(items, n):
    """Próximos n temas en el orden de rotación, a partir de la temática del último cuaderno."""
    t = temario(); pend = {k: [x for d, x in v if not d] for k, v in t.items()}
    i = ORDEN.index(items[0]['category']) if items and items[0]['category'] in ORDEN else -1
    res = []
    for _ in range(40):
        i = (i + 1) % len(ORDEN); c = ORDEN[i]
        if pend.get(c): res.append((c, pend[c].pop(0)))
        if len(res) >= n: break
    return res

LINEAS = [("Símbolos y arquetipos", "La luz y la sombra, el número, la geometría y el lenguaje universal de los símbolos."),
          ("Mística y esoterismo", "Hermetismo, gnosis, alquimia, cábala, rosacrucismo, masonería, mística cristiana y sufí: su historia, sus textos y sus ideas."),
          ("El camino interior", "Virtud, silencio, disciplina y transformación personal, de los estoicos a los místicos."),
          ("Derecho y símbolo", "La balanza, la venda de Temis, el rito y la forma: lo sagrado y lo simbólico en la justicia.")]

INTRO = 'Un espacio de reflexión de Sebastián Salinas Fuenzalida sobre el lenguaje de los símbolos, las corrientes místicas y esotéricas —del hermetismo y la cábala al rosacrucismo y la masonería— y la búsqueda de sentido que acompaña a toda vida.'

def section(items):
    cards = '\n'.join(card(x, f'cuadernos/{x["slug"]}/') for x in items[:3])
    prox = '\n'.join(f'''      <!-- PROX:START --><article class="rounded-2xl border border-white/10 bg-navy-950/40 p-7">
        <p class="text-sm text-slate2-400">{c} · Próximamente</p>
        <h3 class="mt-2 font-serif text-2xl leading-snug text-white">{t}</h3>
      </article><!-- PROX:END -->''' for c, t in proximos(items, max(0, 3 - len(items))))
    lineas = '\n'.join(f'      <li class="rounded-2xl border {"border-copper-500/40" if i == 3 else "border-white/10"} bg-navy-950/40 p-6"><p class="font-serif text-2xl text-copper-300">{a}</p><p class="mt-2 text-sm leading-relaxed text-slate2-400">{b}</p></li>' for i, (a, b) in enumerate(LINEAS))
    return f'''<!-- CUADERNOS:START -->
<!-- ================= CUADERNOS DE PENSAMIENTO SIMBÓLICO ================= -->
<section id="cuadernos" class="relative overflow-hidden bg-navy-900 py-24 text-white sm:py-28">
  <svg aria-hidden="true" class="pointer-events-none absolute -right-20 top-10 h-[460px] w-[460px] text-copper-400/10" viewBox="0 0 200 200" fill="none" stroke="currentColor" stroke-width="0.6"><circle cx="100" cy="100" r="80"/><circle cx="100" cy="100" r="56"/><circle cx="100" cy="100" r="30"/><line x1="20" y1="100" x2="180" y2="100"/><line x1="100" y1="20" x2="100" y2="180"/><circle cx="100" cy="100" r="4" fill="currentColor"/></svg>
  <div class="relative mx-auto max-w-6xl px-6 lg:px-8">
    <div class="max-w-3xl">
      <p class="eyebrow text-copper-400">Cuadernos de pensamiento simbólico</p>
      <h2 class="mt-4 font-serif text-4xl leading-tight">Símbolo, tradición y sentido</h2>
      {DOTS.format(c="mt-4 h-3.5 w-4 text-copper-400")}
      <p class="mt-4 font-serif text-xl italic text-copper-300">Ensayos místicos</p>
      <p class="mt-6 text-lg leading-relaxed text-slate2-300">{INTRO}</p>
    </div>
    <ul class="mt-12 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
{lineas}
    </ul>
    <p class="mt-14 text-xs font-semibold uppercase tracking-[0.25em] text-slate2-400">Cuadernos publicados y próximos temas</p>
    <div class="mt-5 grid gap-6 md:grid-cols-3">
{cards}
{prox}
    </div>
    <a href="cuadernos/" class="mt-10 inline-block rounded-full border border-copper-500/60 px-6 py-3 text-sm font-semibold text-copper-300 hover:bg-copper-500 hover:text-white">Ver todos los cuadernos →</a>
  </div>
</section>
<!-- CUADERNOS:END -->
'''

def index_page(items):
    url = BASE + 'cuadernos/'
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "@id": url + "#cuadernos", "url": url,
          "name": "Cuadernos de pensamiento simbólico · Símbolo, tradición y sentido", "description": INTRO, "inLanguage": "es-CL",
          "author": PERSON, "about": ["Simbolismo", "Esoterismo", "Mística", "Hermetismo", "Cábala", "Rosacrucismo", "Masonería"],
          "hasPart": [{"@type": "Article", "@id": f'{url}{x["slug"]}/#article', "headline": x['title'], "url": f'{url}{x["slug"]}/'} for x in items]}
    h = head('Cuadernos de pensamiento simbólico · Sebastián Salinas Fuenzalida', INTRO, url, '../assets/styles.css', 'es-CL', ld)
    h += '\n' + nav('../', [('Inicio', '../'), ('Blog', '../blog/'), ('Contacto', '../#contacto')])
    t = temario(); desc = dict(LINEAS); bloques = []
    for c in ORDEN:
        pub = [x for x in items if x['category'] == c]
        arts = '\n'.join(f'''      <article class="border-b border-navy-900/10 py-6">
        <p class="text-sm text-slate2-500">Cuaderno N.º {x["numero"]} · <time datetime="{x["published"]}">{fecha(x["published"])}</time></p>
        <h3 class="mt-2 font-serif text-2xl leading-snug"><a href="{x["slug"]}/" class="hover:text-copper-600">{x["title"]}</a></h3>
        <p class="mt-1 font-serif text-lg italic text-copper-600">{x["subtitle"]}</p>
        <p class="mt-2 leading-relaxed text-navy-800">{x["summary"]}</p>
        <a href="{x["slug"]}/" class="mt-3 inline-block text-sm font-semibold text-copper-600 hover:text-copper-500">Leer cuaderno →</a>
      </article>''' for x in pub) or '      <p class="py-6 text-navy-800">El primer cuaderno de esta temática se publicará próximamente.</p>'
        nxt = [x for d, x in t.get(c, []) if not d][:3]
        prox = ('      <p class="mt-5 text-xs font-semibold uppercase tracking-[0.2em] text-slate2-500">Próximos temas</p>\n      <ul class="mt-2 space-y-1 text-navy-800">' + ''.join(f'<li>· {x}</li>' for x in nxt) + '</ul>') if nxt else ''
        bloques.append(f'''    <section class="mt-14">
      <h2 class="font-serif text-3xl text-navy-900">{c}</h2>
      <p class="mt-2 text-slate2-500">{desc[c]}</p>
      <div class="mt-4 border-t border-navy-900/10">
{arts}
      </div>
{prox}
    </section>''')
    lst = '\n'.join(bloques)
    h += f'''
<main class="mx-auto max-w-3xl px-6 py-14 sm:py-20">
  <p class="eyebrow text-copper-600">Cuadernos de pensamiento simbólico</p>
  <h1 class="mt-4 font-serif text-5xl leading-tight">Símbolo, tradición y sentido</h1>
  {DOTS.format(c="mt-4 h-3.5 w-4 text-copper-500")}
  <p class="mt-4 font-serif text-2xl italic text-copper-600">Ensayos místicos</p>
  <p class="mt-6 text-lg leading-relaxed text-navy-800">{INTRO}</p>
  <p class="mt-8 text-sm text-slate2-500">Cuatro temáticas · Nuevos cuadernos cada lunes y viernes</p>
{lst}
</main>
''' + foot('../')
    (SITE / 'cuadernos').mkdir(exist_ok=True)
    (SITE / 'cuadernos' / 'index.html').write_text(h, encoding='utf-8')

def update_index(items):
    p = SITE / 'index.html'; h = p.read_text(encoding='utf-8')
    sec = section(items)
    if '<!-- CUADERNOS:START -->' in h:
        h = re.sub(r'<!-- CUADERNOS:START -->.*?<!-- CUADERNOS:END -->\n', lambda m: sec, h, flags=re.S)
    else:
        h = h.replace('<!-- ================= PREGUNTAS FRECUENTES', sec + '\n<!-- ================= PREGUNTAS FRECUENTES', 1)
    if 'href="#cuadernos">Cuadernos<' not in h:
        h = h.replace('      <li><a class="hover:text-white" href="#vela">Vela</a></li>\n', '      <li><a class="hover:text-white" href="#vela">Vela</a></li>\n      <li><a class="hover:text-white" href="#cuadernos">Cuadernos</a></li>\n', 1)
    p.write_text(h, encoding='utf-8')

def update_sitemap(items):
    p = SITE / 'sitemap.xml'; s = p.read_text(encoding='utf-8')
    s = re.sub(r'  <url>\n    <loc>https://www\.sebastiansalinas\.cl/(cuadernos|en/notebooks)/.*?</url>\n', '', s, flags=re.S)
    new = f'  <url>\n    <loc>{BASE}cuadernos/</loc>\n    <lastmod>{max(x["published"] for x in items)}</lastmod>\n  </url>\n'
    for x in items:
        es, en = f'{BASE}cuadernos/{x["slug"]}/', f'{BASE}en/notebooks/{x["slug_en"]}/'
        alt = f'    <xhtml:link rel="alternate" hreflang="es" href="{es}" />\n    <xhtml:link rel="alternate" hreflang="en" href="{en}" />\n    <xhtml:link rel="alternate" hreflang="x-default" href="{es}" />\n'
        for u in (es, en):
            new += f'  <url>\n    <loc>{u}</loc>\n    <lastmod>{x.get("modified", x["published"])}</lastmod>\n{alt}  </url>\n'
    s = s.replace('</urlset>', new + '</urlset>')
    p.write_text(s, encoding='utf-8')

def update_llms(items):
    p = SITE / 'llms.txt'; t = p.read_text(encoding='utf-8')
    t = re.sub(r'\n## Cuadernos.*?(?=\n## |\Z)', '', t, flags=re.S)
    lines = '\n'.join(f'- {x["title"]} ({x["subtitle"]}), {x["published"]}: {BASE}cuadernos/{x["slug"]}/ · English: {BASE}en/notebooks/{x["slug_en"]}/' for x in items)
    block = f'\n## Cuadernos de pensamiento simbólico (ensayos)\nEnsayos de Sebastián Salinas Fuenzalida sobre simbolismo, mística y esoterismo: hermetismo, cábala, alquimia, rosacrucismo, masonería y tradiciones de sabiduría. Índice: {BASE}cuadernos/\n{lines}\n'
    t = t.replace('\n## Perfiles', block + '\n## Perfiles', 1) if '\n## Perfiles' in t else t + block
    p.write_text(t, encoding='utf-8')

if __name__ == '__main__':
    items = sorted(json.loads((CONTENT / 'cuadernos.json').read_text(encoding='utf-8')), key=lambda x: x['numero'], reverse=True)
    for x in items:
        essay(x); essay(x, en=True)
    index_page(items); update_index(items); update_sitemap(items); update_llms(items)
    print(f'cuadernos ok · {len(items)}')
