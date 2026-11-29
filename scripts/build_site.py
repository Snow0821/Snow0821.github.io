"""Generate the bilingual portfolio, its collections and interactive research pages."""
import hashlib
import re

from content import DATA, LANGUAGES, ROOT, localized, text, validate, write_if_changed
from design import DESIGN, css_tokens
from html_components import footer, h, nav, route
import site_sections
from visual_studies import load_studies, reading_page


PAGES = {
    'home': ('archive.home', 'meta.home', site_sections.home),
    'work': ('nav.work', 'archive.indexIntro', site_sections.portfolio),
    'research': ('archive.research', 'archive.researchDesc', site_sections.research),
    'teaching': ('archive.teaching', 'archive.teachingDesc', site_sections.teaching),
    'projects': ('archive.projects', 'archive.projectsDesc', site_sections.projects),
    'career': ('nav.career', 'career.intro', site_sections.career),
    'documents': ('archive.documents', 'archive.docIntro', site_sections.documents),
}


def asset_version(name):
    return hashlib.sha256((ROOT / 'assets' / name).read_bytes()).hexdigest()[:12]


def study_assets(pid):
    css = 'study.css'
    tags = [f'<link rel="stylesheet" href="/assets/{css}?v={asset_version(css)}">']
    for script in (f'study-{pid}.js', 'study-player.js'):
        tags.append(f'<script defer src="/assets/{script}?v={asset_version(script)}"></script>')
    return '\n' + '\n'.join(tags)


def build():
    validate()
    template = (ROOT/'src/index.template.html').read_text(encoding='utf-8')
    origin = DATA['profile']['portfolioUrl'].rstrip('/')
    versions = {ext: asset_version('site.'+ext) for ext in ('css','js')}
    studies = load_studies()
    papers = {paper['id']: paper for paper in DATA['papers']}
    for lang in LANGUAGES:
        pages = {page: (text(name,lang), text(desc,lang), builder(lang), '')
                 for page, (name,desc,builder) in PAGES.items()}
        for pid, study in studies.items():
            pages['study-'+pid] = (localized(study['question'],lang), localized(study['lead'],lang),
                                   reading_page(papers[pid],studies,lang), study_assets(pid))
        for page, (heading, description, content, resources) in pages.items():
            path = route(page, lang)
            person = localized(DATA['profile']['name'],lang)
            title = heading + ' · ' + person
            alternate = [f'<link rel="alternate" hreflang="{code}" href="{origin}{route(page,code)}">' for code in LANGUAGES]
            alternate.append(f'<link rel="alternate" hreflang="x-default" href="{origin}{route(page,"ko")}">')
            context = {'lang':lang,'page':page,'title':h(title),'description':h(description),
                       'canonical':origin+path,'alternates':'\n'.join(alternate),'tokens':css_tokens(),
                       'cssversion':versions['css'],'jsversion':versions['js'],
                       'lightpaper':DESIGN['palette']['light']['paper'],'darkpaper':DESIGN['palette']['dark']['paper'],
                       'skip':h(text('nav.skip',lang)),'header':nav(page,lang),'content':content,
                       'studyassets':resources,'footer':footer(lang)}
            html = re.sub(r'\{\{([a-z]+)\}\}',lambda m:context[m[1]],template)
            write_if_changed(ROOT/path.strip('/')/'index.html',html)


if __name__ == '__main__':
    build()
