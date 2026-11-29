"""Generate the archive from the existing, bilingual public records."""
from dataclasses import dataclass
import json

from content import (
    DATA, ROOT, current_role_records, cv_filename, detail_program_titles, display_authors,
    localized, period, teaching_columns, teaching_detail_context, teaching_records, text,
)
from html_components import FIELDS, anchor, field_nav, h, label, local, route
from publications import detail as paper_detail, paper_title


CAREER_SECTIONS = ('education', 'employment', 'teaching', 'training', 'credentials', 'awards', 'writing')
KINDS = {'research': 'research', 'teaching': 'education', 'projects': 'development'}
MEASURES = {'research': 'papers', 'teaching': 'courses', 'projects': 'software'}


def page_head(title, description, lang):
    return f'<header class="page-intro"><h1>{label(title,lang)}</h1><p>{label(description,lang)}</p></header>'


def section_shell(key, title, body):
    return f'<section class="directory-section" id="{h(key)}" aria-labelledby="heading-{h(key)}"><h2 id="heading-{h(key)}">{h(title)}</h2>{body}</section>'


def contents(entries, lang):
    links = ''.join(anchor('#'+key,title) for key,title in entries)
    return f'<nav class="contents" aria-label="{label("jump.sections",lang)}">{links}</nav>'


def papers():
    return sorted(DATA['papers'], key=lambda p: p['year'], reverse=True)


def project_records():
    return sorted((p for p in DATA['otherExperience'] if p.get('portfolioProject')),
                  key=lambda p: p['start'], reverse=True)


def courses():
    return sorted((r for r in teaching_records() if r.get('careerCategory') != 'employment'),
                  key=lambda r: r['start'], reverse=True)


@dataclass(frozen=True)
class Entry:
    field: str
    url: str
    title: str
    meta: str
    summary: str
    search_text: str = ''


def entries(lang):
    items = {}
    for p in papers():
        venue = localized(DATA['venues'][p['venue']]['short'],lang)
        terms = ' '.join([*display_authors(p,lang), p.get('doi') or '', localized(p['title'],lang)])
        items[p['id']] = Entry('research', route('research',lang)+'#paper-'+p['id'],
            paper_title(p,lang), f"{p['year']} · {venue}", localized(p['summary'],lang), terms)
    for c in courses():
        info = teaching_columns(c,lang)
        context = ' · '.join(dict.fromkeys(s for s in (info['provider'],info['audience'],info['organization'],info['role']) if s))
        terms = ' '.join(localized(d['title'],lang) for d in c.get('details',[]))
        items[c['id']] = Entry('teaching', route('teaching',lang)+'#course-'+c['id'],
            info['subject'], context, localized(c['summary'],lang), terms)
    for p in project_records():
        items[p['id']] = Entry('projects', route('projects',lang)+'#project-'+p['id'],
            localized(p['title'],lang), localized(p['role'],lang)+' · '+period(p,lang), localized(p['description'],lang))
    return items


def art(field):
    return f'<img class="plate-image" src="/assets/atlas-{field}.webp" width="1200" height="880" alt="">'


def field_cover(field, lang, count, sample):
    unit = label('archive.'+MEASURES[field],lang)
    return f'''<a class="volume volume-{field}" href="{route(field,lang)}">
<div class="plate">{art(field)}</div>
<div class="volume-caption"><div class="volume-line"><h2>{label('archive.'+field,lang)}</h2><span class="volume-meta">{unit} · {count}</span></div>
<p>{h(sample)}</p></div></a>'''


def home(lang):
    items = entries(lang)
    profile = DATA['profile']
    representatives = {items[t['representative']].field: items[t['representative']] for t in reversed(themes())}
    samples = {f: v.title for f, v in representatives.items()}
    samples['research'] = samples['research'].split(':')[0] + ' · ' + representatives['research'].meta
    covers = ''.join(field_cover(f,lang,sum(r.field == f for r in items.values()),samples[f]) for f in FIELDS)
    work = anchor(route('work',lang),text('archive.all',lang),'text-link')
    featured = []
    for key in ('2026','incheon-ablearn-2026-11','kimanna-capstone'):
        item = items[key]
        featured.append(f'''<li><a class="feature-link" href="{h(item.url)}"><span class="feature-kind">{label('archive.'+item.field,lang)}</span>
<strong>{h(item.title)}</strong><small>{h(item.meta)}</small></a></li>''')
    roles = []
    for role in current_role_records():
        record = role.get('courseRecord') or role
        org = localized(DATA['organizations'][role['organization']],lang)
        title = localized(role['title'],lang)
        roles.append(f'<li>{anchor(route("career",lang)+"#record-"+record["id"],title)}<small>{h(org)} · {h(period(record,lang))}</small></li>')
    documents_link = anchor(route('documents',lang),text('archive.documents',lang),'text-link')
    cv_link = anchor('/assets/'+cv_filename(lang),text('hero.cv',lang)+' (PDF)','text-link')
    return f'''<header class="archive-mast"><h1>{label('archive.home',lang)}</h1>
<div class="mast-bio"><p>{local(profile['intro'],lang).replace(chr(10),'<br> ')}</p><span>{label('hero.role',lang)}</span></div></header>
<section class="volumes" aria-label="{label('archive.featured',lang)}">{covers}</section>
<div class="home-spread"><section class="featured"><div class="section-heading"><h2>{label('home.selected',lang)}</h2>{work}</div>
<ul class="feature-list">{''.join(featured)}</ul></section>
<aside class="profile-note"><h2>{label('section.current_roles',lang)}</h2><ul>{''.join(roles)}</ul>
{anchor(route('career',lang),text('home.allcareer',lang),'text-link')}</aside></div>
<section class="profile-band" id="documents"><div><h2>{label('archive.profile',lang)}</h2><p>{label('hero.body',lang)}</p></div>
<div>{documents_link}{cv_link}</div></section>'''


def field_head(field, lang):
    return f'''<div class="collection-bar">{anchor(route('home',lang),text('archive.home',lang),'back-link')}{field_nav(lang,field)}</div>
<header class="collection-head"><div><h1>{label('archive.'+field,lang)}</h1>
<p>{label('archive.'+field+'Desc',lang)}</p></div><div class="chapter-art">{art(field)}</div></header>'''


def research(lang):
    records = papers()
    toc = [(f"paper-{p['id']}",paper_title(p,lang)) for p in records]
    body = ''.join(paper_detail(p,lang) for p in records)
    chart = f'''<figure class="quant-figure"><a href="#paper-2025"><img src="/assets/ternary-quantization.png" width="1536" height="924" loading="lazy" alt="{label('figure.alt',lang)}"></a>
<figcaption><strong>{label('figure.name',lang)}</strong><span>{label('figure.caption',lang)}</span></figcaption></figure>'''
    return field_head('research',lang)+f'''<div class="reading-grid"><aside class="reading-rail">
<h2>{label('works.papers',lang)}</h2>{contents(toc,lang)}{chart}</aside><div class="reading-body" id="papers">{body}</div></div>'''


def teaching(lang):
    items = entries(lang)
    all_courses = courses()
    leads = {t['representative'] for t in themes() if items[t['representative']].field == 'teaching'}
    all_courses.sort(key=lambda course: course['id'] not in leads)
    groups = []
    menu = []
    for group in DATA['teachingGroups']:
        slug = group['id']
        title = text(group['label'],lang)
        menu.append((slug,title))
        rows = []
        for c in all_courses:
            programming = DATA['courses'][c['course']]['group'] == 'programming'
            if programming != (slug == 'programming'):
                continue
            item = items[c['id']]
            url = route('career',lang)+'#record-'+c['id']
            is_lead = c['id'] in leads
            sequence = ''
            if is_lead:
                stages = ''.join(f'<div><dt>{local(d["title"],lang)}</dt><dd>{local(d["curriculum"],lang)}</dd></div>'
                                 for d in c.get('details',[]) if d.get('curriculum'))
                if stages:
                    sequence = f'<dl class="course-sequence">{stages}</dl>'
            case_label = f'<strong>{label("archive.case",lang)}</strong>' if is_lead else ''
            css = 'course-row course-lead' if is_lead else 'course-row'
            rows.append(f'''<article id="course-{h(c['id'])}" class="{css}"><div class="row-margin">{case_label}{h(period(c,lang))}</div>
<div><h3>{h(item.title)}</h3><p class="byline">{h(item.meta)}</p><p>{h(item.summary)}</p>{sequence}
{anchor(url,text('archive.detail',lang),'source-link')}</div></article>''')
        groups.append(section_shell(slug,title,''.join(rows)))
    return field_head('teaching',lang)+f'''<div class="reading-grid"><aside class="reading-rail">
<h2>{label('archive.courses',lang)}</h2>{contents(menu,lang)}</aside><div class="reading-body">{''.join(groups)}</div></div>'''


def projects(lang):
    records = project_records()
    theme = next(t for t in themes() if t['id'] == 'software-projects')
    order = {key:i for i,key in enumerate([theme['representative'], *theme['related']])}
    records.sort(key=lambda p:order.get(p['id'],len(order)))
    projects_html = []
    for item in records:
        lead = item['id'] == theme['representative']
        css = 'project-feature' if lead else 'project-entry'
        link = anchor(item['url'],text('works.project_link',lang),'source-link') if item.get('url') else ''
        caption = f'<p class="project-label">{label("archive.case",lang)}</p>' if lead else ''
        projects_html.append(f'''<article class="{css}" id="project-{h(item['id'])}">
<div>{caption}<h2>{local(item['title'],lang)}</h2><p class="project-meta">{h(period(item,lang))} · {local(item['role'],lang)}</p></div>
<div class="project-description"><p>{local(item['description'],lang)}</p>{link}</div></article>''')
    return field_head('projects',lang)+f'<section id="projects" class="project-collection" aria-label="{label("archive.software",lang)}">{"".join(projects_html)}</section>'


def themes():
    return json.loads((ROOT/'data/portfolio-themes.json').read_text(encoding='utf-8'))


def theme_tree(lang, items):
    cards = []
    used = set()
    for theme in themes():
        keys = [theme['representative'], *theme['related']]
        if len(set(keys)) != len(keys) or used.intersection(keys) or any(k not in items for k in keys):
            raise ValueError(f"Invalid portfolio theme entries: {theme['id']}")
        used.update(keys)
        lead = items[keys[0]]
        related = ''.join('<li>'+anchor(items[k].url,items[k].title)+'</li>' for k in keys[1:])
        cards.append(f'''<li><h3 id="theme-{h(theme['id'])}">{local(theme['title'],lang)}</h3>
<div><span class="theme-label">{label('themes.representative',lang)}</span>{anchor(lead.url,lead.title,'theme-lead')}
<p>{h(lead.summary)}</p></div><div><span class="theme-label">{label('themes.related',lang)}</span>
<ul class="theme-children">{related}</ul></div></li>''')
    return f'''<section class="theme-section"><h2 id="portfolio-themes">{label('themes.title',lang)}</h2>
<ol class="theme-branches">{''.join(cards)}</ol></section>'''


def portfolio(lang):
    items = entries(lang)
    rows = []
    for key,item in items.items():
        # The old work-page bookmarks land on a real link even without JavaScript.
        legacy_id = item.url.split('#')[1]
        rows.append(f'''<li id="{h(legacy_id)}" data-kind="{KINDS[item.field]}" data-destination="{h(item.url)}" data-search="{h(item.search_text+" "+item.summary)}">
<a href="{h(item.url)}"><span class="kind">{label('archive.'+item.field,lang)}</span>
<span class="entry"><strong>{h(item.title)}</strong><small>{h(item.meta)}</small></span></a></li>''')
    filters = ''.join(f'<a class="index-filter" data-filter="{kind}" href="?type={kind}">{label("index."+kind,lang)}</a>'
                      for kind in ('all','research','education','development'))
    fields = ''.join(f'<a id="{slug}" data-destination="{route(field,lang)}" href="{route(field,lang)}">{label("archive."+field,lang)}</a>'
                     for field,slug in [('research','papers'),('teaching','courses'),('projects','projects')])
    pattern = h(text('archive.results',lang,shown='{shown}',total='{total}'))
    return page_head('nav.work','archive.indexIntro',lang)+f'''<section class="archive-index" id="activity-list" data-work-index data-count="{pattern}">
<aside class="index-aside"><h2>{label('archive.route',lang)}</h2><nav aria-label="{label('archive.route',lang)}">{fields}</nav></aside>
<div class="index-results"><h2 id="all-activities">{label('themes.all',lang)}</h2>
<div class="index-tools" data-tools hidden><label class="search-field"><span>{label('archive.query',lang)}</span>
<input type="search" name="q" autocomplete="off" placeholder="{label('archive.placeholder',lang)}"></label>
<nav class="index-filters" aria-label="{label('index.filters',lang)}">{filters}</nav>
<span data-result-count role="status" aria-live="polite"></span></div>
<ul class="work-entries">{''.join(rows)}</ul>
<div class="empty-results" data-empty hidden><p>{label('archive.noResults',lang)}</p><button type="button" data-reset>{label('archive.reset',lang)}</button></div>
</div></section>'''+theme_tree(lang,items)


def documents(lang='ko'):
    records = [
        ('cv-ko','archive.cvko',cv_filename('ko'),'ko',2,'home.doccv_desc','/cv/'),
        ('cv-en','archive.cven',cv_filename('en'),'en',3,'home.doccv_desc',None),
        ('statement','home.doccareer','Choi-Soon-Ho-Career-Statement-KO.pdf','ko',4,'home.doccareer_desc','/career-statement/'),
        ('instructor','home.docprofile','Choi-Soon-Ho-Instructor-Profile-KO.pdf','ko',1,'home.docprofile_desc',None),
    ]
    cards = []
    for key,title,file,language,pages,desc,reader in records:
        path = '/assets/'+file
        read = anchor(reader,text('archive.read',lang)+(' · KO' if lang=='en' else ''),'text-link') if reader else ''
        count = text('archive.page',lang) if pages == 1 else text('archive.pages',lang,n=pages)
        cards.append(f'''<article id="{key}" class="doc-card"><a class="doc-thumb" href="{h(reader or path)}" aria-label="{label(title,lang)}">
<img src="/assets/atlas-doc-{key}.webp" width="340" height="481" alt="" loading="lazy"></a><div>
<p class="doc-meta">{label('archive.'+language,lang)} · PDF · {h(count)}</p><h2>{label(title,lang)}</h2>
<p>{label(desc,lang)}</p><div class="doc-links">{anchor(path,text('archive.download',lang),'text-link')}{read}</div></div></article>''')
    return page_head('archive.documents','archive.docIntro',lang)+f'<div class="doc-shelf">{"".join(cards)}</div>'



def record_row(record_id, date, title, metadata='', summary='', extra=''):
    meta = f'<p class="byline">{h(metadata)}</p>' if metadata else ''
    body = f'<p>{h(summary)}</p>' if summary else ''
    return f'''<article class="record-row" id="record-{h(record_id)}" data-record="{h(record_id)}">
<div class="row-margin"><span class="year">{h(date)}</span></div><div><h3>{h(title)}</h3>{meta}{body}{extra}</div></article>'''


def school_details(item, lang):
    rows = []
    for school in item.get('details',[]):
        role = localized(DATA['roles'][school['role']],lang)
        date = period(school,lang)
        courses = []
        for title in detail_program_titles(school):
            name = localized(title,lang)
            if title.get('verifiedTeachingStart'):
                name += ' ('+title['verifiedTeachingStart'].replace('-','.')+'–'+title['verifiedTeachingEnd'].replace('-','.')+')'
            if name not in courses:
                courses.append(name)
        programs = f'<p class="school-program">{h(" · ".join(courses))}</p>' if courses else ''
        if school.get('tracks'):
            detail = ''.join(f'<p>{local(t["title"],lang)} · {local(t["curriculum"],lang)}</p>' for t in school['tracks'])
        else:
            detail = f'<p>{local(school["curriculum"],lang)}</p>' if school.get('curriculum') else ''
        note = f'<p>{local(school["note"],lang)}</p>' if school.get('note') else ''
        rows.append(f'<li data-detail="{h(school["id"])}"><div class="school-head"><strong>{local(school["title"],lang)}</strong><span>{h(date)} · {h(role)}</span></div>{programs}{detail}{note}</li>')
    return '<ul class="school-list">'+''.join(rows)+'</ul>' if rows else ''


def teaching_row(item, lang):
    info = teaching_columns(item,lang)
    org = localized(item.get('operator') or DATA['organizations'][item['organization']],lang)
    # Enterprise clients and program operators have distinct roles in the record.
    title = ' · '.join(dict.fromkeys(v for v in [info['provider'],info['audience'],info['subject']] if v))
    meta = ' · '.join(dict.fromkeys([org,info['role']]))
    context = teaching_detail_context(item,lang)
    secondary = [part for part in context if part != org and part.split(': ')[-1] != org]
    relationships = '<p class="program-context">'+h(' / '.join(secondary))+'</p>' if secondary else ''
    description = localized(item['summary'],lang) if item.get('summary') else ''
    return record_row(item['id'],period(item,lang),title,meta,description,relationships+school_details(item,lang))


def experience_row(item, lang):
    return record_row(item['id'],period(item,lang),localized(item['title'],lang),
                      localized(item['role'],lang),localized(item['description'],lang))


def career(lang):
    rows = {key:[] for key in CAREER_SECTIONS}
    for school in sorted(DATA['education'],key=lambda s:s['year'],reverse=True):
        date = school.get('awardedOn',str(school['year'])).replace('-','.')
        rows['education'].append(record_row(school['id'],date,localized(school['school'],lang),
            localized(school['field'],lang)+' · '+localized(school['degree'],lang)))
    history = sorted(teaching_records(),key=lambda t:(t['end'] is None,t['end'] or '',t['start']),reverse=True)
    for item in history:
        group = 'employment' if item.get('careerCategory')=='employment' else 'teaching'
        rows[group].append(teaching_row(item,lang))
    for development in sorted(DATA.get('professionalDevelopment',[]),key=lambda p:p['date'],reverse=True):
        rows['training'].append(record_row(development['id'],development['date'].replace('-','.'),
            localized(development['title'],lang),localized(development['organization'],lang),
            localized(development['summary'],lang)))
    for item in sorted(DATA['otherExperience'],key=lambda v:v['start'],reverse=True):
        if item.get('careerCategory') in ('training','employment'):
            rows[item['careerCategory']].append(experience_row(item,lang))
    for item in DATA['qualifications']:
        rows['credentials'].append(record_row(item['id'],str(item['year']),localized(item['title'],lang),localized(item['field'],lang)))
    groups = [(key,text('career.'+key,lang)) for key in CAREER_SECTIONS]
    parts = [section_shell(key,title,''.join(rows[key]) or '<p class="empty">'+label('career.empty',lang)+'</p>') for key,title in groups]
    return page_head('nav.career','career.intro',lang)+f'<div class="directory">{contents(groups,lang)}<div class="directory-body">{"".join(parts)}</div></div>'
