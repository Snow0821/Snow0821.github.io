"""Shared, escaped markup for the static portfolio pages."""
from html import escape

from content import DATA, localized, text


PATHS = {
    'home': '', 'work': 'portfolio/', 'research': 'portfolio/research/',
    'teaching': 'portfolio/teaching/', 'projects': 'portfolio/projects/',
    'career': 'career/', 'documents': 'documents/',
}
STUDY_SLUGS = {'2026': 'learning-to-wire', '2025': 'ternary-vit', '2024': 'sign-layers'}
for paper_id, slug in STUDY_SLUGS.items():
    PATHS['study-' + paper_id] = PATHS['research'] + slug + '/'
FIELDS = ('research', 'teaching', 'projects')


def h(value):
    return escape(str(value), quote=True)


def route(page, lang):
    return ('/' if lang == 'ko' else f'/{lang}/') + PATHS[page]


def label(key, lang):
    return h(text(key, lang))


def local(value, lang):
    return h(localized(value, lang))


def anchor(href, caption, css=''):
    style = f' class="{h(css)}"' if css else ''
    return f'<a{style} href="{h(href)}">{h(caption)}</a>'


def nav(page, lang):
    who = DATA['profile']
    links = []
    for target in ('work', 'career', 'documents'):
        state = ''
        if page == target:
            state = ' aria-current="page"'
        elif (target == 'work' and (page in FIELDS or page.startswith('study-'))) or (page == 'reader' and target == 'documents'):
            state = ' aria-current="location"'
        links.append(f'<a href="{route(target,lang)}"{state}>{label("nav."+target,lang)}</a>')
    other = 'en' if lang == 'ko' else 'ko'
    language = 'EN' if other == 'en' else '한국어'
    alternate = route('documents' if page == 'reader' else page, other)
    switch_label = label('nav.alt',lang) if page != 'reader' else 'English document shelf'
    switch = f'<a class="language-link" href="{alternate}" hreflang="{other}" lang="{other}" aria-label="{switch_label}">{language}</a>'
    current = ' aria-current="page"' if page == 'home' else ''
    return f'''<header class="site-header"><div class="shell header-inner">
<a class="wordmark" href="{route('home',lang)}"{current}><i class="mark" aria-hidden="true"></i>{local(who['name'],lang)}</a>
<nav class="site-nav" aria-label="{label("nav.label",lang)}">{"".join(links)}</nav>{switch}
</div></header>'''


def field_nav(lang, active=None):
    links = []
    for field in FIELDS:
        state = ' aria-current="page"' if field == active else ''
        links.append(f'<a href="{route(field,lang)}"{state}>{label("archive."+field,lang)}</a>')
    return f'<nav class="field-nav" aria-label="{label("archive.route",lang)}">{"".join(links)}</nav>'


def footer(lang):
    who = DATA['profile']
    networks = [anchor(item['url'], item['label']) for item in who['links']]
    networks.append(anchor('mailto:'+who['email'], text('footer.contact',lang)))
    date = h(DATA['updated'])
    return f'''<footer class="site-footer"><div class="shell footer-inner">
<div class="footer-id"><strong>{local(who['name'],lang)}</strong><span>{label('label.updated',lang)} <time datetime="{date}">{date.replace('-', '.')}</time></span></div>
<nav class="social-links" aria-label="{label('footer.links',lang)}">{"".join(networks)}</nav>
</div></footer>'''
