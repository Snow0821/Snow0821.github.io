"""Static, bilingual reading pages for the interactive publication figures."""
import json
from functools import cache

from content import DATA, ROOT, localized, text
from html_components import STUDY_SLUGS, anchor, h, label, local, route
from publications import paper_title


@cache
def load_studies():
    return {
        pid: json.loads((ROOT / 'data' / f'study-{pid}.json').read_text(encoding='utf-8'))
        for pid in STUDY_SLUGS
    }


def reading_page(paper, studies, lang):
    pid = paper['id']
    study = studies[pid]
    question = local(study['question'], lang)
    venue = local(DATA['venues'][paper['venue']]['short'], lang)
    steps = []
    selectors = []
    for number, step in enumerate(study['steps'], start=1):
        title = local(step['title'], lang)
        name = h(text('study.step', lang, n=number))
        selectors.append(f'<button type="button" data-step="{number-1}" aria-label="{name} · {title}" '
                         f'aria-controls="note-{number}">{number}</button>')
        steps.append(f'''<section class="study-note" data-note id="note-{number}">
<h2>{title}</h2><p>{local(step['caption'],lang)}</p>
<p class="study-equation">{local(step['equation'],lang)}</p></section>''')

    sources = ' '.join(anchor(s['url'], localized(s['label'], lang), 'source-link') for s in study['sources'])
    record = anchor(route('research',lang)+'#paper-'+pid, text('study.record',lang), 'source-link')
    others = []
    for other, item in studies.items():
        if other != pid:
            href = route('study-'+other,lang)
            others.append(f'<li><a href="{href}"><small>{other}</small>'
                          f'<span>{local(item["question"],lang)}</span><i aria-hidden="true">↗</i></a></li>')

    return f'''<article class="study">
<header class="study-head"><div class="study-meta"><a href="{route('research',lang)}">← {label('study.back',lang)}</a>
<span>{paper['year']} · {venue}</span></div>
<h1>{question}</h1><p>{local(study['lead'],lang)}</p></header>
<section class="study-viewer" data-study="{pid}" aria-label="{label('study.scene',lang)}">
<div class="study-stage" data-stage hidden>
<div class="study-plot"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 340" role="img"
 aria-label="{question}" focusable="false" data-figure></svg></div>
<div class="study-transport"><button type="button" class="study-play" data-play
 data-start="{label('study.play',lang)}" data-pause="{label('study.pause',lang)}"
 data-replay="{label('study.replay',lang)}"><span data-icon aria-hidden="true">▶</span>
 <span data-play-label>{label('study.play',lang)}</span></button>
<input data-seek type="range" min="0" max="2" step="0.01" value="0" aria-label="{label('study.seek',lang)}"></div>
<div class="study-params" data-params></div></div>
<div class="study-reading"><div class="study-reading-top" data-chapters hidden>
<div role="group" class="study-chapters" aria-label="{label('study.chapters',lang)}">{''.join(selectors)}</div></div>
<div class="study-notes">{''.join(steps)}</div>
<span class="study-sr" data-step-status role="status"></span></div></section>
<div class="study-evidence"><section><h2>{label('study.finding',lang)}</h2>
<p>{local(study['finding'],lang)}</p></section><section><h2>{label('study.limit',lang)}</h2>
<p>{local(study['limit'],lang)}</p></section></div>
<section class="study-sources"><h2>{label('study.paper',lang)}</h2><p>{h(paper_title(paper,lang))}</p>
<div>{sources} {record}</div></section>
<nav class="study-related" aria-label="{label('study.related',lang)}"><h2>{label('study.related',lang)}</h2>
<ul>{''.join(others)}</ul></nav></article>'''
