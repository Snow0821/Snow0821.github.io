"""Generate responsive Korean reading pages from the same copy as the PDFs."""
from hashlib import sha256
from html import escape
import json
from pathlib import Path

from content import DATA, publication_links
from design import css_tokens

ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS = {
    "cv": ("국문 CV", "Choi-Soon-Ho-CV-KO.pdf"),
    "career-statement": ("경력기술서", "Choi-Soon-Ho-Career-Statement-KO.pdf"),
}


def read_copy(slug):
    return json.loads((ROOT / "data" / f"{slug}-public.json").read_text(encoding="utf-8"))


def write_if_changed(path, data):
    if not path.is_file() or path.read_bytes() != data:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def document_links(block):
    if 'paperLinks' not in block:
        return []
    paper = next(p for p in DATA['papers'] if p['id'] == block['paperLinks'])
    return publication_links(paper)


def html_block(block):
    tag = {"heading": "h2", "lead": "h3", "body": "p", "meta": "p"}[block["role"]]
    value = "<br>".join(escape(line) for line in block["text"].splitlines())
    if block.get("link"):
        value = f'<a href="{escape(block["link"], quote=True)}">{value}</a>'
    for name, url in document_links(block):
        value += f' · <a href="{escape(url, quote=True)}">{escape(name)}</a>'
    attrs = ' class="entry-meta"' if block["role"] == "meta" else ""
    return f"<{tag}{attrs}>{value}</{tag}>"


def build():
    from html_components import footer, nav

    css_version = sha256((ROOT / "cv/documents.css").read_bytes()).hexdigest()[:12]
    site_version = sha256((ROOT / "assets/site.css").read_bytes()).hexdigest()[:12]
    for slug, (title, filename) in DOCUMENTS.items():
        copy = read_copy(slug)
        sections = []
        blocks = []
        for page in copy["pages"]:
            for block in page["blocks"]:
                if block["role"] == "heading":
                    key = "section-" + str(len(sections) + 1)
                    sections.append(f'<a href="#{key}">{escape(block["text"])}</a>')
                    blocks.append(f'<h2 id="{key}">{escape(block["text"])}</h2>')
                else:
                    blocks.append(html_block(block))
        date = copy["updated"]
        related = '<a href="../assets/Choi-Soon-Ho-CV-EN.pdf">English CV (PDF)</a>' if slug == "cv" else '<a href="../cv/">국문 CV</a>'
        html = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="독립연구자이자 AI·CS 강사 최순호의 {title}">
<title>{title} · 최순호</title><style>{css_tokens()}</style>
<link rel="stylesheet" href="/assets/site.css?v={site_version}">
<link rel="stylesheet" href="../cv/documents.css?v={css_version}">
</head><body data-page="reader"><a class="skip-link" href="#document">본문 바로가기</a>
{nav('reader','ko')}<main class="shell" id="document">
<a class="back-link" href="/documents/">문서 서가</a>
<header class="reader-head"><div><h1>{title}</h1><p>최순호 · 독립연구자 · AI·CS 강사</p></div>
<div class="doc-actions"><a class="pdf-action" href="../assets/{filename}" download>PDF 다운로드</a>{related}</div></header>
<div class="reader-grid"><aside><h2>목차</h2><nav class="contents" aria-label="문서 목차">{''.join(sections)}</nav></aside>
<article class="reader-text" aria-label="{title}">{''.join(blocks)}<p class="reader-date"><time datetime="{date}">{date.replace('-', '.')} 기준</time></p></article></div>
</main>{footer('ko')}</body></html>
"""
        write_if_changed(ROOT / slug / "index.html", html.encode("utf-8"))


if __name__ == "__main__":
    build()
