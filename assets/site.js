/* Links, language navigation and the full career record work without JavaScript. */
(() => {
  const legacy = {
    '#publications': 'portfolio/research/#papers', '#snow-panel-publications': 'portfolio/research/#papers',
    '#teaching': 'career/#teaching', '#snow-panel-teaching': 'career/#teaching'
  };
  if (document.body.dataset.page === 'home' && legacy[location.hash]) {
    const english = document.documentElement.lang === 'en';
    location.replace((english ? '/en/' : '/') + legacy[location.hash]);
    return;
  }

  // Keep a reader at the same work or career category when switching languages.
  const language = document.querySelector('.language-link');
  function languageAnchor() {
    if (!language) return;
    const next = new URL(language.href);
    next.hash = document.getElementById(location.hash.slice(1)) ? location.hash : '';
    language.href = next.href;
  }
  languageAnchor();
  window.addEventListener('hashchange', languageAnchor);

  async function copy(button) {
    const target = document.getElementById(button.dataset.copy);
    const text = target.content.textContent.trim();
    const actions = button.closest('.paper-actions');
    const status = actions.querySelector('[data-copy-status]');
    const oldField = actions.querySelector('.copy-field');
    if (oldField) oldField.remove();
    status.textContent = '';
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      const field = document.createElement('textarea');
      field.className = 'copy-field';
      field.value = text;
      field.readOnly = true;
      field.setAttribute('aria-label', actions.dataset.failure);
      actions.append(field);
      field.focus();
      field.select();
      let copied = false;
      try { copied = document.execCommand('copy'); } catch { /* Manual selection remains available. */ }
      if (!copied) {
        status.textContent = actions.dataset.failure;
        return;
      }
      field.remove();
      button.focus();
    }
    status.textContent = actions.dataset.success;
  }
  for (const button of document.querySelectorAll('button[data-copy]')) {
    button.addEventListener('click', () => copy(button));
  }
})();

for (const index of document.querySelectorAll('[data-work-index]')) {
  const cards = [...index.querySelectorAll('.work-entries > li')];
  const filters = [...index.querySelectorAll('[data-filter]')];
  const kinds = new Set(filters.map(link => link.dataset.filter));
  const query = index.querySelector('input[type="search"]');
  const status = index.querySelector('[data-result-count]');
  const empty = index.querySelector('[data-empty]');
  const language = document.querySelector('.language-link');
  const normalize = value => value.normalize('NFKC').toLocaleLowerCase().trim();
  const searchable = cards.map(card => normalize(card.textContent + ' ' + card.dataset.search));

  function followBookmark() {
    const id = location.hash.slice(1);
    const oldHeading = { 'heading-papers': 'papers', 'heading-projects': 'projects' };
    const target = document.getElementById(oldHeading[id] || id.replace(/^(?:ref|bib)-(?=\d{4}$)/, 'paper-'));
    if (!target?.dataset.destination) return false;
    location.replace(target.dataset.destination);
    return true;
  }

  function render() {
    const url = new URL(location.href);
    const kind = kinds.has(url.searchParams.get('type')) ? url.searchParams.get('type') : 'all';
    const phrase = url.searchParams.get('q') || '';
    if (query.value !== phrase) query.value = phrase;
    const words = normalize(phrase).split(/\s+/).filter(Boolean);
    let count = 0;
    cards.forEach((card, i) => {
      card.hidden = (kind !== 'all' && card.dataset.kind !== kind) || !words.every(word => searchable[i].includes(word));
      if (!card.hidden) count++;
    });
    for (const link of filters) {
      if (link.dataset.filter === kind) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    }
    status.textContent = index.dataset.count.replace('{shown}', count).replace('{total}', cards.length);
    empty.hidden = count > 0;
    const other = new URL(language.href);
    other.search = url.search;
    other.hash = document.getElementById(url.hash.slice(1)) ? url.hash : '';
    language.href = other.href;
  }

  function change(kind, phrase, push) {
    const url = new URL(location.href);
    url.hash = '';
    if (kind && kind !== 'all') url.searchParams.set('type', kind);
    else url.searchParams.delete('type');
    if (phrase) url.searchParams.set('q', phrase);
    else url.searchParams.delete('q');
    if (url.href !== location.href) {
      if (push) history.pushState(null, '', url);
      else history.replaceState(null, '', url);
    }
    render();
  }

  if (followBookmark()) continue;
  for (const link of filters) {
    link.addEventListener('click', event => {
      if (event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      change(link.dataset.filter, query.value, true);
    });
  }
  query.addEventListener('input', () => change(new URL(location.href).searchParams.get('type'), query.value, false));
  index.querySelector('[data-reset]').addEventListener('click', () => {
    change('all', '', true);
    query.focus();
  });
  window.addEventListener('popstate', () => { if (!followBookmark()) render(); });
  window.addEventListener('hashchange', () => { if (!followBookmark()) render(); });
  index.querySelector('[data-tools]').hidden = false;
  render();
}
