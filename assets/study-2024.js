(() => {
  "use strict";

  window.createStudyScene = function createSignStudy({ svg, controls, lang, uid }) {
    const ko = lang === "ko";
    const color = {
      paper: "#f4f5ec",
      muted: "#b3c3d1",
      guide: "#52657a",
      blue: "#78b7ff",
      gold: "#ffd178",
      mint: "#81dfbd",
      stage: "#101824"
    };
    const origin = { x: 61, y: 282 };
    const unit = 76;
    const top = 44;
    const height = origin.y - top;
    const x = value => origin.x + unit * value;
    const y = value => origin.y - unit * value;

    function node(tag, attrs, parent = svg) {
      const element = document.createElementNS("http://www.w3.org/2000/svg", tag);
      Object.entries(attrs).forEach(([key, value]) => element.setAttribute(key, value));
      parent.appendChild(element);
      return element;
    }

    function words(value, left, baseline, size, fill, parent = svg, extra = {}) {
      const el = node("text", {
        x: left, y: baseline, fill, "font-size": size, ...extra
      }, parent);
      el.textContent = value;
      return el;
    }

    function line(x1, y1, x2, y2, stroke, width, parent = svg, extra = {}) {
      return node("line", {
        x1, y1, x2, y2, stroke, "stroke-width": width, "stroke-linecap": "round", ...extra
      }, parent);
    }

    function updateText(el, value) {
      if (el.textContent !== value) el.textContent = value;
    }

    function ease(value) {
      const t = Math.max(0, Math.min(1, value));
      return t * t * (3 - 2 * t);
    }

    // Both coefficients in this teaching example are nonzero. The singled-out
    // zeros below are scores on a boundary, independent of any quantizer's zero rule.
    function signedTenths(tenths) {
      if (tenths === 0) return "0";
      return (tenths > 0 ? "+" : "−") + (Math.abs(tenths) / 10).toString();
    }

    svg.setAttribute("viewBox", "0 0 720 340");
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-labelledby", uid + "-geometry-title");
    svg.setAttribute("aria-describedby", uid + "-geometry-desc");
    node("title", { id: uid + "-geometry-title" }).textContent = ko
      ? "가중치의 크기를 지울 때 움직이는 분류 경계"
      : "How a zero-score boundary moves when weight magnitudes are discarded";
    const description = node("desc", { id: uid + "-geometry-desc" });
    const drawing = node("g", {
      "font-family": "system-ui, sans-serif",
      "font-variant-numeric": "tabular-nums"
    });

    // The two rays meet the same horizontal edge of the coordinate plane.
    const blueEnd = origin.x + height / 2;
    const goldEnd = origin.x + height;
    const wedge = node("polygon", {
      points: origin.x + "," + origin.y + " " + blueEnd + "," + top + " " + goldEnd + "," + top,
      fill: color.gold, opacity: 0
    }, drawing);

    line(origin.x, origin.y, 350, origin.y, color.guide, 2, drawing);
    line(origin.x, origin.y, origin.x, top - 3, color.guide, 2, drawing);
    for (const tick of [1, 2, 3]) {
      line(x(tick), origin.y - 4, x(tick), origin.y + 4, color.guide, 2, drawing);
      words(String(tick), x(tick), 313, 20, color.muted, drawing, { "text-anchor": "middle" });
      line(origin.x - 4, y(tick), origin.x + 4, y(tick), color.guide, 2, drawing);
      words(String(tick), 45, y(tick) + 7, 20, color.muted, drawing, { "text-anchor": "end" });
    }
    words("x₁", 351, 311, 24, color.paper, drawing, { "text-anchor": "end" });
    words("x₂", origin.x, 29, 24, color.paper, drawing, { "text-anchor": "middle" });

    const verticalGuide = line(x(1), origin.y, x(1), origin.y, color.mint, 1.7, drawing, {
      "stroke-dasharray": "3 7", opacity: 0.68
    });
    const horizontalGuide = line(origin.x, origin.y, x(1), origin.y, color.mint, 1.7, drawing, {
      "stroke-dasharray": "3 7", opacity: 0.48
    });
    line(origin.x, origin.y, blueEnd, top, color.blue, 4.5, drawing);
    const goldLine = line(origin.x, origin.y, blueEnd, top, color.gold, 4.5, drawing, {
      "stroke-dasharray": "10 9", opacity: 0
    });
    const directLabel = { "text-anchor": "middle", "font-weight": 600 };
    words("s = 0", blueEnd, 29, 22, color.blue, drawing, directLabel);
    const goldLabel = words("s′ = 0", goldEnd, 29, 22, color.gold, drawing, directLabel);

    const point = node("g", {}, drawing);
    node("circle", { r: 13, fill: color.mint, "fill-opacity": 0.16 }, point);
    node("circle", { r: 6.5, fill: color.mint, stroke: color.stage, "stroke-width": 2 }, point);
    words("x", -15, -7, 24, color.mint, point, {
      "text-anchor": "end", "font-weight": 650, stroke: color.stage,
      "stroke-width": 4, "paint-order": "stroke"
    });

    const left = 398;
    const scores = node("g", { "font-family": "system-ui, sans-serif", "font-variant-numeric": "tabular-nums" });
    const divider = line(374, 37, 374, 300, color.guide, 1, scores, { opacity: 0.55 });
    words(ko ? "입력" : "Input", left, 55, 22, color.muted, scores);
    const coordinates = words("", left, 92, 33, color.mint, scores, { "font-weight": 600 });
    words(ko ? "원래 점수 s" : "Original score s", left, 140, 22, color.blue, scores);
    const originalScore = words("", left, 176, 32, color.paper, scores);
    const signValues = node("g", {}, scores);
    words(ko ? "부호 점수 s′" : "Sign-only score s′", left, 218, 22, color.gold, signValues);
    const signedScore = words("", left, 254, 32, color.paper, signValues);
    const verdict = words("", left, 305, 24, color.gold, scores, { "font-weight": 600 });

    const narrow = window.matchMedia("(max-width: 32rem)");
    function arrangePanels() {
      svg.setAttribute("viewBox", narrow.matches ? "0 0 560 320" : "0 0 720 340");
      svg.style.aspectRatio = narrow.matches ? "560 / 320" : "";
      drawing.setAttribute("transform", narrow.matches ? "translate(3 12) scale(.84)" : "translate(0)");
      scores.setAttribute("transform", narrow.matches ? "translate(-90 -3)" : "translate(0)");
      divider.setAttribute("display", narrow.matches ? "none" : "inline");
    }
    arrangePanels();
    narrow.addEventListener("change", arrangePanels);

    const slider = document.createElement("input");
    slider.type = "range";
    slider.id = uid + "-input-coordinate";
    slider.min = "0";
    slider.max = "3";
    slider.step = "0.1";
    slider.value = "1.5";
    const label = document.createElement("label");
    label.htmlFor = slider.id;
    label.textContent = ko ? "입력의 세로 좌표 x₂" : "Vertical input coordinate x₂";
    const value = document.createElement("output");
    value.setAttribute("for", slider.id);
    controls.append(label, slider, value);

    function render(progress) {
      const shift = ease(progress);
      const compare = ease(progress - 1);
      const tenths = Math.round(slider.valueAsNumber * 10);
      const coordinate = tenths / 10;
      const coordinateText = String(coordinate);
      const original = 20 - tenths;
      const signed = 10 - tenths;
      const pointY = y(coordinate);
      const boundaryEnd = origin.x + height / (2 - shift);

      goldLine.setAttribute("x2", boundaryEnd);
      goldLine.setAttribute("opacity", ease(progress * 2));
      goldLabel.setAttribute("opacity", ease((progress - 0.74) / 0.26));
      signValues.setAttribute("opacity", ease((progress - 0.70) / 0.30));
      wedge.setAttribute("opacity", 0.19 * compare);
      verdict.setAttribute("opacity", compare);

      verticalGuide.setAttribute("y2", pointY);
      horizontalGuide.setAttribute("y1", pointY);
      horizontalGuide.setAttribute("y2", pointY);
      point.setAttribute("transform", "translate(" + x(1) + " " + pointY + ")");
      updateText(value, coordinateText);
      updateText(coordinates, "x = (1, " + coordinateText + ")");
      updateText(originalScore, "2 − " + coordinateText + " = " + signedTenths(original));
      updateText(signedScore, "1 − " + coordinateText + " = " + signedTenths(signed));

      let outcome = ko ? "두 점수의 부호가 같음" : "Same sign";
      if (original === 0 || signed === 0) {
        outcome = ko ? "한 점수가 0인 경계" : "One score is zero";
      } else if (original * signed < 0) {
        outcome = ko ? "두 점수의 부호가 반대" : "Opposite signs";
      }
      updateText(verdict, outcome);
      let spoken = ko
        ? "입력 (1, " + coordinateText + ")의 원래 점수는 " + signedTenths(original) + "입니다."
        : "At input (1, " + coordinateText + "), the original score is " + signedTenths(original) + ".";
      if (progress >= 1) {
        spoken += ko ? " 부호 가중치 점수는 " + signedTenths(signed) + "입니다."
          : " The sign-only score is " + signedTenths(signed) + ".";
      }
      if (progress >= 2) spoken += " " + outcome + ".";
      updateText(description, spoken);
    }

    render(0);
    return render;
  };
})();
