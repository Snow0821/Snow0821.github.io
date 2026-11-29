"""Generate the bilingual portfolio and the three field collections."""
import hashlib
import re

from content import DATA, LANGUAGES, ROOT, localized, text, validate, write_if_changed
from design import DESIGN, css_tokens
from html_components import footer, h, nav, route
import site_sections


PAGES = {
    'home': ('archive.home', 'meta.home', site_sections.home),
    'work': ('nav.work', 'archive.indexIntro', site_sections.portfolio),
    'research': ('archive.research', 'archive.researchDesc', site_sections.research),
    'teaching': ('archive.teaching', 'archive.teachingDesc', site_sections.teaching),
    'projects': ('archive.projects', 'archive.projectsDesc', site_sections.projects),
    'career': ('nav.career', 'career.intro', site_sections.career),
    'documents': ('archive.documents', 'archive.docIntro', site_sections.documents),
}


def build():
    validate()
    template = (ROOT/'src/index.template.html').read_text(encoding='utf-8')
    origin = DATA['profile']['portfolioUrl'].rstrip('/')
    versions = {ext: hashlib.sha256((ROOT/'assets'/('site.'+ext)).read_bytes()).hexdigest()[:12]
                for ext in ('css', 'js')}
    for lang in LANGUAGES:
        for page, (name, desc, builder) in PAGES.items():
            path = route(page, lang)
            person = localized(DATA['profile']['name'],lang)
            title = text(name,lang) + ' · ' + person
            alternate = [f'<link rel="alternate" hreflang="{code}" href="{origin}{route(page,code)}">' for code in LANGUAGES]
            alternate.append(f'<link rel="alternate" hreflang="x-default" href="{origin}{route(page,"ko")}">')
            context = {'lang':lang,'page':page,'title':h(title),'description':h(text(desc,lang)),
                       'canonical':origin+path,'alternates':'\n'.join(alternate),'tokens':css_tokens(),
                       'cssversion':versions['css'],'jsversion':versions['js'],
                       'lightpaper':DESIGN['palette']['light']['paper'],'darkpaper':DESIGN['palette']['dark']['paper'],
                       'skip':h(text('nav.skip',lang)),'header':nav(page,lang),'content':builder(lang),'footer':footer(lang)}
            html = re.sub(r'\{\{([a-z]+)\}\}',lambda m:context[m[1]],template)
            write_if_changed(ROOT/path.strip('/')/'index.html',html)


if __name__ == '__main__':
    build()
