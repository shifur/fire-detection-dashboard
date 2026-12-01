(() => {
  "use strict";

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const clamp = (x, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, x));
  const percent = x => `${(100 * x).toFixed(1)}%`;

  // Keep the compact navigation synchronized with the visible section.
  const navLinks = $$('.navlinks a[href^="#"]');
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(entries => {
      const visible = entries.filter(e => e.isIntersecting).sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
      if (!visible) return;
      navLinks.forEach(a => a.classList.toggle("active", a.getAttribute("href") === `#${visible.target.id}`));
    }, {rootMargin:"-18% 0px -68%", threshold:[0.01, 0.15, 0.4]});
    $$("main section[id]").forEach(section => observer.observe(section));
  }

  // Axis-aligned nominal footprint demonstration. The production project uses
  // reconstructed quadrilateral footprints; no rotation is approximated here.
  const gridSize = 375;
  const footprintSize = 1000;
  const canvasSize = 1500;
  const xSlider = $("#offset-x");
  const ySlider = $("#offset-y");
  const geometrySvg = $("#geometry-svg");
  const overlapList = $("#overlap-list");

  function rectOverlap(ax, ay, aw, ah, bx, by, bw, bh) {
    const w = Math.max(0, Math.min(ax + aw, bx + bw) - Math.max(ax, bx));
    const h = Math.max(0, Math.min(ay + ah, by + bh) - Math.max(ay, by));
    return w * h;
  }

  function renderGeometry() {
    if (!geometrySvg) return;
    const x = Number(xSlider.value);
    const y = Number(ySlider.value);
    const cells = [];
    let svg = `<rect x="0" y="0" width="${canvasSize}" height="${canvasSize}" fill="#f8fbfc"/>`;
    for (let row = 0; row < 4; row += 1) {
      for (let col = 0; col < 4; col += 1) {
        const cx = col * gridSize;
        const cy = row * gridSize;
        const area = rectOverlap(x, y, footprintSize, footprintSize, cx, cy, gridSize, gridSize);
        const intersects = area > 1e-6;
        if (intersects) cells.push({row, col, area});
        const fill = intersects ? "#f6bd7c" : "#eef3f5";
        svg += `<rect x="${cx}" y="${cy}" width="${gridSize}" height="${gridSize}" fill="${fill}" stroke="#7e97a5" stroke-width="4"/>`;
        svg += `<text x="${cx + 16}" y="${cy + 32}" font-size="26" fill="#435464">${row + 1},${col + 1}</text>`;
      }
    }
    svg += `<rect x="${x}" y="${y}" width="${footprintSize}" height="${footprintSize}" fill="none" stroke="#d46a3a" stroke-width="16"/>`;
    svg += `<ellipse cx="${x + 515}" cy="${y + 500}" rx="62" ry="42" fill="#d94c3d" stroke="#fff" stroke-width="8"/>`;
    svg += `<text x="${x + 25}" y="${y + 60}" font-size="35" font-weight="800" fill="#8f3b19">MODIS FIRE evidence</text>`;
    geometrySvg.setAttribute("viewBox", `0 0 ${canvasSize} ${canvasSize}`);
    geometrySvg.innerHTML = svg;

    const total = cells.reduce((sum, c) => sum + c.area, 0);
    $("#offset-x-value").textContent = `${x.toFixed(0)} m`;
    $("#offset-y-value").textContent = `${y.toFixed(0)} m`;
    $("#cell-count").textContent = String(cells.length);
    $("#overlap-sum").textContent = `${(total / 1e6).toFixed(6)}`;
    overlapList.innerHTML = cells.map(c => {
      const footprintFraction = c.area / 1e6;
      const cellFraction = c.area / (gridSize * gridSize);
      return `<li><span>Cell ${c.row + 1},${c.col + 1}</span><span>${percent(footprintFraction)} footprint · ${percent(cellFraction)} cell</span></li>`;
    }).join("");
  }
  [xSlider, ySlider].filter(Boolean).forEach(input => input.addEventListener("input", renderGeometry));
  renderGeometry();

  // Analytically consistent pseudoreplication illustration:
  // Beta(1,1) prior; one success -> Beta(2,1); duplicated nine times -> Beta(10,1).
  function betaA1Density(x, a) { return a * Math.pow(x, a - 1); }
  function drawPosteriorChart() {
    const canvas = $("#posterior-chart");
    if (!canvas) return;
    const ratio = window.devicePixelRatio || 1;
    const width = Math.max(520, canvas.clientWidth);
    const height = 300;
    canvas.width = width * ratio;
    canvas.height = height * ratio;
    const ctx = canvas.getContext("2d");
    ctx.scale(ratio, ratio);
    ctx.clearRect(0, 0, width, height);
    const pad = {l:52, r:20, t:26, b:42};
    const plotW = width - pad.l - pad.r;
    const plotH = height - pad.t - pad.b;
    const maxY = 10;
    ctx.strokeStyle = "#9fb0b9";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(pad.l, pad.t); ctx.lineTo(pad.l, height - pad.b); ctx.lineTo(width - pad.r, height - pad.b); ctx.stroke();
    ctx.fillStyle = "#586674";
    ctx.font = "13px Arial";
    for (let i = 0; i <= 5; i += 1) {
      const x = i / 5;
      const px = pad.l + x * plotW;
      ctx.fillText(x.toFixed(1), px - 9, height - 18);
    }
    ctx.save();
    ctx.translate(15, pad.t + plotH / 2);
    ctx.rotate(-Math.PI / 2);
    ctx.fillText("posterior density", -45, 0);
    ctx.restore();
    ctx.fillText("fire probability θ", pad.l + plotW / 2 - 45, height - 3);

    [{a:2,color:"#157a9c",label:"one observation"},{a:10,color:"#d94c3d",label:"same observation ×9"}].forEach(line => {
      ctx.strokeStyle = line.color;
      ctx.lineWidth = 4;
      ctx.beginPath();
      for (let i = 0; i <= 300; i += 1) {
        const x = i / 300;
        const y = betaA1Density(x, line.a);
        const px = pad.l + x * plotW;
        const py = height - pad.b - (y / maxY) * plotH;
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke();
    });
    ctx.fillStyle = "#157a9c"; ctx.fillRect(pad.l + 15, pad.t + 3, 18, 4);
    ctx.fillStyle = "#18212b"; ctx.fillText("Counted once: Beta(2,1)", pad.l + 42, pad.t + 9);
    ctx.fillStyle = "#d94c3d"; ctx.fillRect(pad.l + 15, pad.t + 24, 18, 4);
    ctx.fillStyle = "#18212b"; ctx.fillText("Incorrectly copied ×9: Beta(10,1)", pad.l + 42, pad.t + 30);
  }
  drawPosteriorChart();
  window.addEventListener("resize", drawPosteriorChart, {passive:true});

  // Valid joint Bernoulli model. A dependence slider interpolates between the
  // Fréchet lower bound, independence, and the Fréchet upper bound.
  function jointTable(pV, pM, dependence) {
    const lower = Math.max(0, pV + pM - 1);
    const upper = Math.min(pV, pM);
    const independent = pV * pM;
    const q11 = dependence >= 0
      ? independent + dependence * (upper - independent)
      : independent + (-dependence) * (lower - independent);
    return {
      "11": q11,
      "10": pV - q11,
      "01": pM - q11,
      "00": 1 - pV - pM + q11,
      lower, upper, q11
    };
  }

  function posterior(prior, like1, like0) {
    const numerator = prior * like1;
    const denominator = numerator + (1 - prior) * like0;
    return denominator > 0 ? numerator / denominator : NaN;
  }

  const calcIds = ["prior","alpha-v","alpha-m","beta-v","beta-m","dependence"];
  function calcValue(id) { return Number($(`#${id}`).value); }
  function evidenceKey() { return $("#observed-pair").value; }
  function marginalLikelihood(p, state) { return state === "1" ? p : 1 - p; }

  function renderCalculator() {
    if (!$("#prior")) return;
    calcIds.forEach(id => { $(`#${id}-value`).textContent = calcValue(id).toFixed(2); });
    const prior = calcValue("prior");
    const aV = calcValue("alpha-v"), aM = calcValue("alpha-m");
    const bV = calcValue("beta-v"), bM = calcValue("beta-m");
    const dep = calcValue("dependence");
    const key = evidenceKey();
    const vState = key[0], mState = key[1];
    const table1 = jointTable(aV, aM, dep);
    const table0 = jointTable(bV, bM, dep);
    const pV = posterior(prior, marginalLikelihood(aV, vState), marginalLikelihood(bV, vState));
    const pM = posterior(prior, marginalLikelihood(aM, mState), marginalLikelihood(bM, mState));
    const pJoint = posterior(prior, table1[key], table0[key]);
    [["viirs-posterior",pV],["modis-posterior",pM],["joint-posterior",pJoint]].forEach(([id,value]) => {
      $(`#${id}`).textContent = Number.isFinite(value) ? percent(value) : "undefined";
      $(`#${id}-bar`).style.width = Number.isFinite(value) ? percent(value) : "0%";
    });
    $("#joint-detail").textContent = `Joint likelihoods: P(${key}|F=1)=${table1[key].toFixed(4)}, P(${key}|F=0)=${table0[key].toFixed(4)}.`;
  }
  calcIds.map(id => $(`#${id}`)).filter(Boolean).forEach(input => input.addEventListener("input", renderCalculator));
  $("#observed-pair")?.addEventListener("change", renderCalculator);
  renderCalculator();

  // Small conceptual maps. These are explicitly labeled illustrations in HTML.
  const patterns = {
    modis:[0,0,0,0,0,0,1,1,1,0,0,1,1,1,0,0,1,1,1,0,0,0,0,0,0],
    viirs:[0,0,0,0,0,0,0,1,1,0,0,1,1,0,0,0,1,0,0,0,0,0,0,0,0],
    mapped:[0,0,0,0,0,0,1,1,1,0,0,1,1,1,0,0,1,1,1,0,0,0,0,0,0],
    posterior:[0,0,0,0,0,0,0,2,1,0,0,2,4,2,0,0,1,2,0,0,0,0,0,0,0],
    reference:[0,0,0,0,0,0,0,1,0,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0]
  };
  $$(".map-grid[data-pattern]").forEach(grid => {
    const name = grid.dataset.pattern;
    grid.innerHTML = patterns[name].map(v => {
      let cls = "";
      if (name === "modis" && v) cls = "mfire";
      if (name === "viirs" && v) cls = "vfire";
      if (name === "mapped" && v) cls = "mapped";
      if (name === "reference" && v) cls = "fire";
      if (name === "posterior" && v) cls = `p${v}`;
      return `<i class="${cls}"></i>`;
    }).join("");
  });

  // FAQ controls are enhancements; answers remain accessible without JS.
  $("#faq-expand")?.addEventListener("click", () => $$("#faq details").forEach(d => { d.open = true; }));
  $("#faq-collapse")?.addEventListener("click", () => $$("#faq details").forEach(d => { d.open = false; }));

  // Expose a read-only validation hook used by the local scientific checks.
  window.NASAFireMethodology = Object.freeze({rectOverlap, jointTable, posterior});
})();
