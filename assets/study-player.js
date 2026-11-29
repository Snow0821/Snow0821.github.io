/* Each paper supplies one deterministic drawing function for a position from 0 to 2. */
(() => {
  const viewer = document.querySelector('[data-study]');
  if (!viewer || typeof window.createStudyScene !== 'function') return;

  const svg = viewer.querySelector('[data-figure]');
  const controls = viewer.querySelector('[data-params]');
  const draw = window.createStudyScene({
    svg, controls, lang: document.documentElement.lang, uid: 'study-' + viewer.dataset.study
  });
  if (typeof draw !== 'function') return;

  const notes = [...viewer.querySelectorAll('[data-note]')];
  const chapters = [...viewer.querySelectorAll('[data-step]')];
  const position = viewer.querySelector('[data-seek]');
  const play = viewer.querySelector('[data-play]');
  const playLabel = play.querySelector('[data-play-label]');
  const icon = play.querySelector('[data-icon]');
  const status = viewer.querySelector('[data-step-status]');
  const end = Number(position.max);
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const msPerStep = 6200;
  let progress = 0;
  let active = -1;
  let playing = false;
  let frame = 0;
  let start = 0;

  function show(value) {
    progress = Math.max(0, Math.min(end, value));
    const step = Math.round(progress);
    draw(reducedMotion.matches ? step : progress);
    position.value = progress.toFixed(2);
    if (step !== active) {
      notes.forEach((note, i) => { note.hidden = i !== step; });
      chapters.forEach((button, i) => {
        if (i === step) button.setAttribute('aria-current', 'step');
        else button.removeAttribute('aria-current');
      });
      const caption = chapters[step].getAttribute('aria-label');
      position.setAttribute('aria-valuetext', caption);
      if (active >= 0) status.textContent = caption;
      active = step;
    }
  }

  function buttonState() {
    const label = playing ? play.dataset.pause : progress === end ? play.dataset.replay : play.dataset.start;
    playLabel.textContent = label;
    icon.textContent = playing ? 'Ⅱ' : progress === end ? '↺' : '▶';
  }

  function stop() {
    playing = false;
    window.cancelAnimationFrame(frame);
    buttonState();
  }

  function tick(now) {
    if (!playing) return;
    const value = (now - start) / msPerStep;
    show(value);
    if (value >= end) stop();
    else frame = window.requestAnimationFrame(tick);
  }

  play.addEventListener('click', () => {
    if (playing) {
      stop();
      return;
    }
    if (progress === end) show(0);
    start = performance.now() - progress * msPerStep;
    playing = true;
    buttonState();
    frame = window.requestAnimationFrame(tick);
  });

  function seek(value) {
    show(value);
    stop();
  }
  chapters.forEach(button => {
    button.addEventListener('click', () => seek(Number(button.dataset.step)));
  });
  position.addEventListener('input', () => seek(Number(position.value)));
  function redraw() { show(progress); }
  for (const event of ['input', 'change', 'click']) controls.addEventListener(event, redraw);
  reducedMotion.addEventListener('change', redraw);
  document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });

  show(0);
  viewer.classList.add('interactive');
  viewer.querySelector('[data-stage]').hidden = false;
  viewer.querySelector('[data-chapters]').hidden = false;
})();
