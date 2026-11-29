window.createStudyScene = function ({ svg, controls, lang, uid }) {
  const ko = String(lang).startsWith('ko');
  const palette = {
    stage: '#101824', gate: '#1b2a3b', text: '#f4f5ec', muted: '#bdcbda',
    edge: '#687e94', blue: '#78b7ff', gold: '#ffd178', mint: '#81dfbd'
  };

  function draw(parent, tag, attributes, content) {
    const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
    if (content !== undefined) node.textContent = content;
    parent.append(node);
    return node;
  }

  function label(parent, x, y, content, options = {}) {
    return draw(parent, 'text', {
      x, y, fill: palette.text, 'text-anchor': 'middle', 'font-size': 26,
      'font-weight': 550, ...options
    }, content);
  }

  svg.setAttribute('viewBox', '0 0 720 340');
  svg.setAttribute('role', 'img');
  svg.setAttribute('aria-labelledby', uid + '-wire-title');
  svg.setAttribute('aria-describedby', uid + '-wire-desc');
  draw(svg, 'title', { id: uid + '-wire-title' }, ko ? '입력선을 옮기는 AND 회로' : 'Rewiring an AND circuit');
  const description = draw(svg, 'desc', { id: uid + '-wire-desc' });

  const bitSelect = document.createElement('select');
  bitSelect.id = uid + '-wire-bit';
  for (const bit of ['0', '1']) {
    const option = document.createElement('option');
    option.value = bit;
    option.textContent = bit;
    bitSelect.append(option);
  }
  bitSelect.value = '1';
  const bitLabel = document.createElement('label');
  bitLabel.htmlFor = bitSelect.id;
  bitLabel.textContent = ko ? '세 번째 입력 x₃' : 'Third input x₃';
  const readout = document.createElement('output');
  readout.setAttribute('for', bitSelect.id);
  readout.setAttribute('aria-live', 'polite');
  readout.setAttribute('aria-atomic', 'true');
  controls.append(bitLabel, bitSelect, readout);

  const rowHeights = [99, 181, 263];
  const sourceX = 170;
  const portX = 399;
  const portAY = 150;
  const portBY = 212;

  const headerStyle = { fill: palette.muted, 'font-size': 25 };
  label(svg, 105, 41, ko ? '이전 층' : 'Previous layer', headerStyle);
  label(svg, 458, 41, ko ? '게이트' : 'Gate', headerStyle);
  label(svg, 636, 41, ko ? '출력' : 'Output', headerStyle);

  function wirePath(x, y, portY) {
    return `M ${x} ${y} C ${x + 81} ${y}, ${portX - 84} ${portY}, ${portX} ${portY}`;
  }

  const wireStyle = {
    fill: 'none', 'stroke-width': 5, 'stroke-linecap': 'round',
    pathLength: 1, 'stroke-dasharray': '1 1'
  };
  const wireA = draw(svg, 'path', {
    ...wireStyle, d: wirePath(sourceX, rowHeights[0], portAY), stroke: palette.blue
  });
  const wireB = draw(svg, 'path', { ...wireStyle, stroke: palette.gold });

  // The output remains undefined while either physical socket is open.
  const outputWire = draw(svg, 'path', {
    d: 'M 533 181 H 601', fill: 'none', stroke: palette.edge, 'stroke-width': 4
  });
  draw(svg, 'path', {
    d: 'M 399 109 H 461 A 72 72 0 0 1 461 253 H 399 Z',
    fill: palette.gate, stroke: palette.muted, 'stroke-width': 3
  });
  label(svg, 467, 191, 'AND', { 'font-size': 33, 'font-weight': 700 });
  label(svg, 423, portAY + 8, 'A', { fill: palette.blue, 'font-size': 25 });
  label(svg, 423, portBY + 8, 'B', { fill: palette.gold, 'font-size': 25 });

  const inputSymbols = ['x₁', 'x₂', 'x₃'];
  const sources = rowHeights.map((y, index) => {
    const group = draw(svg, 'g', {});
    const box = { x: 39, y: y - 25, width: 127, height: 50, rx: 13 };
    draw(group, 'rect', { ...box, fill: palette.gate, stroke: palette.edge, 'stroke-width': 2 });
    const accent = draw(group, 'rect', {
      ...box, fill: 'none', stroke: index === 0 ? palette.blue : palette.gold, 'stroke-width': 3
    });
    label(group, 72, y + 8, inputSymbols[index], { fill: palette.muted });
    const value = label(group, 134, y + 11, index === 1 ? '0' : '1', { 'font-size': 34, 'font-weight': 700 });
    draw(group, 'circle', { cx: sourceX, cy: y, r: 6, fill: palette.stage, stroke: palette.edge, 'stroke-width': 3 });
    return { accent, value };
  });

  function socket(y, colour) {
    draw(svg, 'circle', { cx: portX, cy: y, r: 7, fill: palette.stage, stroke: palette.edge, 'stroke-width': 3 });
    return draw(svg, 'circle', { cx: portX, cy: y, r: 7, fill: colour });
  }
  const socketA = socket(portAY, palette.blue);
  const socketB = socket(portBY, palette.gold);

  // This plug stays on the B wire as its free end lifts away from one source and docks at another.
  const plugA = draw(svg, 'circle', { cx: sourceX, cy: rowHeights[0], r: 6, fill: palette.blue });
  const plugB = draw(svg, 'circle', { r: 6, fill: palette.gold });
  const outputRing = draw(svg, 'circle', {
    cx: 636, cy: 181, r: 35, fill: palette.gate, stroke: palette.edge, 'stroke-width': 3
  });
  const outputBit = label(svg, 636, 195, '?', { 'font-size': 42, 'font-weight': 700 });
  const assignment = label(svg, 360, 313, '', { fill: palette.muted, 'font-size': 24 });

  function easeBetween(value, start, end) {
    const t = Math.min(1, Math.max(0, (value - start) / (end - start)));
    return t * t * (3 - 2 * t);
  }

  function revealWire(wire, amount) {
    wire.setAttribute('stroke-dashoffset', 1 - amount);
    wire.setAttribute('opacity', amount > 0 ? 1 : 0);
  }

  function updateText(node, value) {
    if (node.textContent !== value) node.textContent = value;
  }

  function render(progress) {
    const bit = bitSelect.value === '1' ? 1 : 0;
    const values = [1, 0, bit];
    const aDrawn = easeBetween(progress, 0.03, 0.65);
    const bDrawn = easeBetween(progress, 0.27, 0.94);
    const move = easeBetween(progress, 1.06, 1.94);

    // The cable grows towards its socket first. It then remains seated at the gate while its source moves.
    const x = sourceX + 52 * Math.sin(Math.PI * move);
    const y = rowHeights[1] + (rowHeights[2] - rowHeights[1]) * move;
    wireB.setAttribute('d', wirePath(x, y, portBY));
    plugB.setAttribute('cx', x);
    plugB.setAttribute('cy', y);
    plugA.setAttribute('opacity', Math.min(1, 5 * aDrawn));
    plugB.setAttribute('opacity', Math.min(1, 5 * bDrawn));
    revealWire(wireA, aDrawn);
    revealWire(wireB, bDrawn);
    socketA.setAttribute('opacity', easeBetween(aDrawn, 0.96, 1));
    socketB.setAttribute('opacity', easeBetween(bDrawn, 0.96, 1));
    sources[0].accent.setAttribute('opacity', aDrawn);
    sources[1].accent.setAttribute('opacity', bDrawn * (1 - move));
    sources[2].accent.setAttribute('opacity', move);
    updateText(sources[2].value, String(bit));

    const aReady = aDrawn === 1;
    let bSource = null;
    if (bDrawn === 1 && move === 0) bSource = 1;
    else if (move === 1) bSource = 2;
    const connected = aReady && bSource !== null;
    const result = connected ? (values[0] & values[bSource]) : '?';
    updateText(outputBit, String(result));
    outputBit.setAttribute('fill', connected ? palette.text : palette.muted);
    outputRing.setAttribute('stroke', connected ? palette.mint : palette.edge);
    outputWire.setAttribute('stroke', connected ? palette.mint : palette.edge);
    outputWire.setAttribute('stroke-dasharray', connected ? 'none' : '5 8');

    const aName = aReady ? inputSymbols[0] : '?';
    const bName = bSource === null ? '?' : inputSymbols[bSource];
    updateText(assignment, `A = ${aName}     ·     B = ${bName}`);
    const state = ko
      ? `세 입력은 1, 0, ${bit}입니다. A = ${aName}, B = ${bName}. ` + (connected ? `AND 출력은 ${result}입니다.` : '두 입력이 연결되면 출력이 정해집니다.')
      : `The three inputs are 1, 0, and ${bit}. A = ${aName}, B = ${bName}. ` + (connected ? `The AND output is ${result}.` : 'The output is undetermined until both inputs are connected.');
    updateText(description, state);
    const pending = ko ? '연결 대기' : 'pending';
    updateText(readout, (ko ? '출력 ' : 'Output ') + (connected ? result : pending));
  }

  render(0);
  return render;
};
