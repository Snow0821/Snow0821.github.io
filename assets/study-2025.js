(() => {
  "use strict";

  window.createStudyScene = function createTernaryStudy({ svg, controls, lang, uid }) {
    const ko = lang === "ko";
    const ink = "#f4f5ec";
    const muted = "#bdc9d5";
    const blue = "#78b7ff";
    const gold = "#ffd178";
    const mint = "#81dfbd";
    const stage = "#101824";
    const guide = "#43556a";
    const inputs = [4, 2, 3];
    const mono = "ui-monospace, SFMono-Regular, Consolas, monospace";

    function attr(element, name, value) {
      const next = String(value);
      if (element.getAttribute(name) !== next) element.setAttribute(name, next);
    }
    function write(element, value) {
      const text = String(value);
      if (element.textContent !== text) element.textContent = text;
    }
    function shape(type, attributes, parent = svg) {
      const element = document.createElementNS("http://www.w3.org/2000/svg", type);
      Object.entries(attributes).forEach(([key, value]) => element.setAttribute(key, value));
      parent.appendChild(element);
      return element;
    }
    function words(parent, value, x, y, size, fill = ink, anchor = "middle") {
      const element = shape("text", {
        x, y, fill, "font-size": size, "font-weight": 570, "text-anchor": anchor,
        "dominant-baseline": "central"
      }, parent);
      write(element, value);
      return element;
    }
    function digit(parent, value, size, fill = ink) {
      const element = words(parent, value, 0, 0, size, fill);
      attr(element, "font-family", mono);
      return element;
    }
    function place(element, x, y) {
      attr(element, "transform", `translate(${x.toFixed(2)} ${y.toFixed(2)})`);
    }
    function smooth(value) {
      const t = Math.max(0, Math.min(1, value));
      return t * t * (3 - 2 * t);
    }
    function between(start, end, t) {
      return start + (end - start) * t;
    }
    function signed(number) {
      return number < 0 ? "−" + Math.abs(number) : number > 0 ? "+" + number : "0";
    }
    function plain(number) {
      return number < 0 ? "−" + Math.abs(number) : String(number);
    }

    const label = document.createElement("label");
    const slider = document.createElement("input");
    const output = document.createElement("output");
    label.htmlFor = slider.id = uid + "-middle-weight";
    label.textContent = ko ? "가운데 가중치 w₂" : "Middle weight w₂";
    Object.assign(slider, { type: "range", min: "-1", max: "1", step: "1", value: "0" });
    output.setAttribute("for", slider.id);
    controls.append(label, slider, output);

    attr(svg, "viewBox", "0 0 720 340");
    const guides = shape("g", { stroke: guide, "stroke-width": 1.6, "stroke-dasharray": "4 7" });
    const inputLayer = shape("g", {});
    const single = shape("g", {});
    const split = shape("g", {});
    const carried = shape("g", {});
    const addition = shape("g", {});
    const answer = shape("g", {});
    const left = 38;
    const inputLabel = words(inputLayer, ko ? "입력 x" : "Input x", left, 0, 27, ink, "start");
    words(single, ko ? "가중치 w" : "Weight w", left, 177, 27, ink, "start");
    words(single, ko ? "곱 wᵢxᵢ" : "Product wᵢxᵢ", left, 267, 27, ink, "start");

    const lanes = [
      { color: blue, fill: "#20384d", name: ko ? "양수부 P" : "Positive P", dot: "P·x" },
      { color: gold, fill: "#3c3324", name: ko ? "음수부 N" : "Negative N", dot: "N·x" }
    ].map(spec => {
      const name = words(split, spec.name, left, 0, 27, spec.color, "start");
      const dot = words(addition, spec.dot, left, 0, 30, spec.color, "start");
      const operators = ["+", "+", "="].map(value => digit(addition, value, 30, muted));
      const sum = shape("g", {}, addition);
      shape("rect", {
        x: -36, y: -26, width: 72, height: 52, rx: 10,
        fill: spec.fill, stroke: spec.color, "stroke-width": 2
      }, sum);
      const total = digit(sum, "", 35, spec.color);
      return { ...spec, name, dot, operators, sum, total };
    });

    const columns = inputs.map(input => {
      const rail = shape("line", {}, guides);
      const source = shape("g", {}, inputLayer);
      shape("rect", {
        x: -33, y: -24, width: 66, height: 48, rx: 8, fill: "#202c3b", stroke: "#5c6c7d"
      }, source);
      digit(source, input, 34);
      const weight = shape("g", {}, single);
      const ring = shape("circle", { r: 33, "stroke-width": 2.5 }, weight);
      const weightNumber = digit(weight, "", 31);
      const product = digit(single, "", 32);
      const gates = lanes.map(lane => {
        const group = shape("g", {}, split);
        const box = shape("rect", { x: -34, y: -24, width: 68, height: 48, rx: 7 }, group);
        const bit = digit(group, "", 30);
        const term = digit(group, input, 32, lane.color);
        const falling = digit(carried, input, 30, lane.color);
        return { group, box, bit, term, falling };
      });
      return { input, rail, source, weight, ring, weightNumber, product, gates };
    });

    shape("line", { x1: 38, x2: 682, y1: 258, y2: 258, stroke: guide }, answer);
    const equation = words(answer, "", 360, 300, 39);
    attr(equation, "font-family", mono);
    const equationParts = [ink, blue, muted, gold, muted, mint].map(fill =>
      shape("tspan", { fill }, equation)
    );

    return function render(progress) {
      const w = [1, Number(slider.value), -1];
      const sums = [
        inputs.reduce((sum, x, i) => sum + (w[i] === 1 ? x : 0), 0),
        inputs.reduce((sum, x, i) => sum + (w[i] === -1 ? x : 0), 0)
      ];
      const y = sums[0] - sums[1];
      const fan = smooth(progress);
      const gather = smooth(progress - 1);
      const travel = smooth((gather - 0.16) / 0.53);
      const showSums = smooth((gather - 0.34) / 0.47);
      const inputY = 81 - 19 * fan - 8 * gather;
      const laneY = [between(177, 155, fan) - 26 * gather, between(177, 247, fan) - 38 * gather];
      const xs = [276, 427, 578].map((x, i) => x - (10 + i) * fan - (63 + 27 * i) * gather);
      const middle = signed(w[1]);
      write(output, middle);
      attr(slider, "aria-valuetext", middle);
      attr(inputLabel, "y", inputY);
      attr(single, "opacity", 1 - smooth(progress / 0.51));
      attr(split, "opacity", smooth((progress - 0.25) / 0.54));
      attr(addition, "opacity", showSums);
      attr(answer, "opacity", smooth((gather - 0.60) / 0.37));

      for (const [i, column] of columns.entries()) {
        const x = xs[i];
        const tint = w[i] > 0 ? blue : w[i] < 0 ? gold : muted;
        const fill = w[i] > 0 ? lanes[0].fill : w[i] < 0 ? lanes[1].fill : "#253243";
        place(column.source, x, inputY);
        place(column.weight, x, 177);
        place(column.product, x, 267);
        attr(column.rail, "x1", x);
        attr(column.rail, "x2", x);
        attr(column.rail, "y1", inputY + 25);
        attr(column.rail, "y2", between(244, laneY[1] + 9, fan));
        attr(column.rail, "opacity", 1 - gather * 0.72);
        attr(column.ring, "stroke", tint);
        attr(column.ring, "fill", fill);
        attr(column.weightNumber, "fill", tint);
        write(column.weightNumber, signed(w[i]));
        attr(column.product, "fill", tint);
        write(column.product, signed(column.input * w[i]));

        column.gates.forEach((gate, row) => {
          const lane = lanes[row];
          const on = w[i] === (row === 0 ? 1 : -1);
          place(gate.group, x, laneY[row]);
          attr(gate.box, "fill", on ? lane.fill : stage);
          attr(gate.box, "stroke", on ? lane.color : guide);
          attr(gate.box, "stroke-width", on ? 2.5 : 1.5);
          attr(gate.box, "stroke-dasharray", on ? "none" : "4 4");
          write(gate.bit, on ? 1 : 0);
          attr(gate.bit, "fill", on ? lane.color : muted);
          attr(gate.bit, "opacity", on ? 1 - smooth(gather / 0.40) : 1);
          attr(gate.term, "opacity", on ? smooth((travel - 0.79) / 0.21) : 0);
          place(gate.falling, x, between(inputY, laneY[row], travel));
          attr(gate.falling, "opacity", on ? Math.sin(Math.PI * travel) : 0);
        });
      }

      lanes.forEach((lane, row) => {
        attr(lane.name, "y", laneY[row]);
        attr(lane.name, "opacity", 1 - smooth(gather / 0.45));
        attr(lane.dot, "y", laneY[row]);
        const operatorX = [(xs[0] + xs[1]) / 2, (xs[1] + xs[2]) / 2, (xs[2] + 629) / 2];
        lane.operators.forEach((op, i) => place(op, operatorX[i], laneY[row]));
        place(lane.sum, 629, laneY[row]);
        write(lane.total, sums[row]);
      });
      ["y = ", sums[0], " − ", sums[1], " = ", plain(y)].forEach((value, i) =>
        write(equationParts[i], value)
      );
      const description = ko ? [
        `입력 4, 2, 3. 가중치 +1, ${middle}, −1. 각 곱은 +4, ${signed(2 * w[1])}, −3.`,
        `이진 마스크 P는 1, ${Number(w[1] > 0)}, 0. N은 0, ${Number(w[1] < 0)}, 1.`,
        `양수부의 합 ${sums[0]}에서 음수부의 합 ${sums[1]}을 빼면 출력은 ${plain(y)}.`
      ] : [
        `Inputs 4, 2, 3. Weights +1, ${middle}, −1. Products +4, ${signed(2 * w[1])}, −3.`,
        `Binary mask P is 1, ${Number(w[1] > 0)}, 0. N is 0, ${Number(w[1] < 0)}, 1.`,
        `The positive sum ${sums[0]} minus the negative sum ${sums[1]} gives ${plain(y)}.`
      ];
      attr(svg, "aria-label", description[Math.round(Math.max(0, Math.min(2, progress)))]);
    };
  };
})();
