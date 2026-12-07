/* KTD Ders Notları — etkileşimli grafikler (JSXGraph) */
(function () {
  'use strict';
  var C = {
    mavi: '#1F4E79', yesil: '#2E6B3A', turuncu: '#B35C00', kirmizi: '#9E2A2B',
    gri: '#888888', mor: '#5B3F8C', acikmavi: '#cfe0f0'
  };
  JXG.Options.text.useMathJax = false;
  JXG.Options.text.fontSize = 13;
  JXG.Options.text.cssDefaultStyle = 'font-family: inherit;';

  function board(el, bbox, opts) {
    var div = document.createElement('div');
    div.className = 'jxgbox';
    div.id = 'jxg' + Math.random().toString(36).slice(2);
    el.appendChild(div);
    var o = {
      boundingbox: bbox, axis: true, showCopyright: false, showNavigation: true,
      keepaspectratio: false, pan: { enabled: true, needTwoFingers: true },
      zoom: { wheel: true, needShift: true, pinch: true, min: 0.2, max: 8 },
      defaultAxes: {
        x: { ticks: { drawZero: true, insertTicks: true, minorTicks: 0, label: { fontSize: 11 } } },
        y: { ticks: { insertTicks: true, minorTicks: 0, label: { fontSize: 11 } } }
      }
    };
    for (var k in (opts || {})) o[k] = opts[k];
    return JXG.JSXGraph.initBoard(div.id, o);
  }

  function controls(el) {
    var d = document.createElement('div');
    d.className = 'etk-kontrol';
    el.appendChild(d);
    return d;
  }

  function slider(ctrl, label, min, max, step, val, fn) {
    var w = document.createElement('label');
    w.className = 'etk-surgu';
    var s = document.createElement('span');
    var inp = document.createElement('input');
    inp.type = 'range'; inp.min = min; inp.max = max; inp.step = step; inp.value = val;
    var out = document.createElement('output');
    s.innerHTML = label;
    w.appendChild(s); w.appendChild(inp); w.appendChild(out);
    ctrl.appendChild(w);
    var dec = (String(step).split('.')[1] || '').length;
    function upd() { out.textContent = Number(inp.value).toFixed(dec); fn(Number(inp.value)); }
    inp.addEventListener('input', upd);
    upd();
    return {
      input: inp,
      set: function (v) { inp.value = v; upd(); },
      get: function () { return Number(inp.value); }
    };
  }

  function select(ctrl, label, options, fn) {
    var w = document.createElement('label');
    w.className = 'etk-secim';
    w.innerHTML = '<span>' + label + '</span>';
    var sel = document.createElement('select');
    options.forEach(function (o, i) {
      var op = document.createElement('option'); op.value = i; op.textContent = o; sel.appendChild(op);
    });
    sel.addEventListener('change', function () { fn(Number(sel.value)); });
    w.appendChild(sel); ctrl.appendChild(w);
    return sel;
  }

  /* Oynat/Durdur: bir kaydırıcıyı zamanla ilerletir */
  function player(ctrl, sl, speed, loop) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'etk-dugme'; b.textContent = '▶ Oynat';
    ctrl.appendChild(b);
    var run = false, last = null;
    function step(ts) {
      if (!run) return;
      if (last !== null) {
        var v = sl.get() + speed * (ts - last) / 1000;
        var mx = Number(sl.input.max);
        if (v > mx) {
          if (loop) v = Number(sl.input.min);
          else { v = mx; stop(); }
        }
        sl.set(v);
      }
      last = ts;
      requestAnimationFrame(step);
    }
    function stop() { run = false; last = null; b.textContent = '▶ Oynat'; }
    b.addEventListener('click', function () {
      if (run) { stop(); return; }
      if (sl.get() >= Number(sl.input.max) && !loop) sl.set(Number(sl.input.min));
      run = true; b.textContent = '❚❚ Durdur'; requestAnimationFrame(step);
    });
    return { stop: stop };
  }

  function note(ctrl) {
    var p = document.createElement('div'); p.className = 'etk-not'; ctrl.appendChild(p); return p;
  }

  function curve(brd, fn, a, b, attr) {
    return brd.create('functiongraph', [fn, a, b], Object.assign({ strokeWidth: 2, highlight: false, numberPointsHigh: 600, numberPointsLow: 300 }, attr));
  }

  var W = {};

  /* ---------------------------------------------------------------- */
  W.dalembert = function (el) {
    var shapes = [
      function (x) { return Math.max(0, 1 - Math.abs(x)); },
      function (x) { return Math.exp(-2 * x * x); },
      function (x) { return Math.abs(x) <= 1 ? 1 : 0; },
      function (x) { return x > -1 && x < 1 ? Math.cos(Math.PI * x / 2) * (x > 0 ? 1 : 0.5) : 0; }
    ];
    var f = shapes[0], t = 0, c = 1;
    var ctrl = controls(el);
    select(ctrl, 'Başlangıç şekli f(x):', ['Üçgen tepe', 'Gauss tepesi', 'Dikdörtgen', 'Asimetrik tümsek'], function (i) { f = shapes[i]; brd.update(); });
    var brd = board(el, [-7, 1.3, 7, -0.35]);
    curve(brd, function (x) { return f(x); }, -7, 7, { strokeColor: C.gri, dash: 2, strokeWidth: 1.5, name: 'f(x)' });
    curve(brd, function (x) { return f(x - c * t) / 2; }, -7, 7, { strokeColor: C.turuncu, dash: 3, strokeWidth: 1.5 });
    curve(brd, function (x) { return f(x + c * t) / 2; }, -7, 7, { strokeColor: C.yesil, dash: 3, strokeWidth: 1.5 });
    curve(brd, function (x) { return (f(x - c * t) + f(x + c * t)) / 2; }, -7, 7, { strokeColor: C.mavi, strokeWidth: 3 });
    var ctrl2 = controls(el);
    var st = slider(ctrl2, 't =', 0, 5, 0.01, 0, function (v) { t = v; brd.update(); });
    slider(ctrl2, 'c =', 0.5, 2, 0.1, 1, function (v) { c = v; brd.update(); });
    player(ctrl2, st, 0.8, true);
    var lg = note(el);
    lg.innerHTML = '<span style="color:' + C.mavi + '">━ u(x,t)</span> &nbsp; <span style="color:' + C.turuncu + '">┅ f(x−ct)/2 (sağa giden)</span> &nbsp; <span style="color:' + C.yesil + '">┅ f(x+ct)/2 (sola giden)</span> &nbsp; <span style="color:' + C.gri + '">┅ f(x)</span>';
  };

  /* ---------------------------------------------------------------- */
  W.karucgen = function (el) {
    var c = 1;
    var brd = board(el, [-1, 4.2, 9, -0.7]);
    var P = brd.create('point', [4, 2.2], { name: '(x₀,t₀)', size: 5, fillColor: C.kirmizi, strokeColor: C.kirmizi, label: { offset: [8, 10] } });
    var A = brd.create('point', [function () { return P.X() - c * P.Y(); }, 0], { visible: false });
    var B = brd.create('point', [function () { return P.X() + c * P.Y(); }, 0], { visible: false });
    brd.create('polygon', [A, P, B], { fillColor: C.mavi, fillOpacity: 0.15, borders: { strokeColor: C.mavi, strokeWidth: 2 }, vertices: { visible: false }, highlight: false });
    brd.create('segment', [A, B], { strokeColor: C.kirmizi, strokeWidth: 5, highlight: false });
    brd.create('line', [P, A], { strokeColor: C.mavi, dash: 2, strokeWidth: 1, straightFirst: true, straightLast: true, highlight: false });
    brd.create('line', [P, B], { strokeColor: C.mavi, dash: 2, strokeWidth: 1, straightFirst: true, straightLast: true, highlight: false });
    brd.create('text', [function () { return P.X() - 0.15; }, function () { return P.Y() / 3; }, 'Δ'], { fontSize: 18 });
    P.on('drag', function () { if (P.Y() < 0.05) P.moveTo([P.X(), 0.05]); upd(); });
    var ctrl = controls(el);
    slider(ctrl, 'c =', 0.3, 2.5, 0.1, 1, function (v) { c = v; brd.update(); upd(); });
    n = note(el);
    var n = null;
    function upd() {
      if (!n) return;
      n.innerHTML = 'Bağımlılık bölgesi: [x₀ − c t₀, x₀ + c t₀] = [' + (P.X() - c * P.Y()).toFixed(2) + ', ' + (P.X() + c * P.Y()).toFixed(2) +
        '] &nbsp;·&nbsp; Kesikli çizgiler: x − ct = sabit ve x + ct = sabit karakteristikleri';
    }
    upd();
  };

  /* ---------------------------------------------------------------- */
  W.tekgenisletme = function (el) {
    var t = 0;
    function f(x) { return x * (1 - x); }
    function F(x) {                      /* tek ve 2 periyotlu genişletme */
      var y = ((x % 2) + 2) % 2;          /* [0,2) */
      return y <= 1 ? f(y) : -f(2 - y);
    }
    function u(x) { return (F(x - t) + F(x + t)) / 2; }
    var brd = board(el, [-2.2, 0.38, 3.2, -0.38]);
    curve(brd, F, -2.2, 3.2, { strokeColor: C.gri, strokeWidth: 1.2, dash: 2 });
    curve(brd, u, -2.2, 3.2, { strokeColor: '#9bb4cc', strokeWidth: 1.5 });
    curve(brd, u, 0, 1, { strokeColor: C.mavi, strokeWidth: 4 });
    brd.create('point', [0, 0], { name: '', size: 4, fixed: true, fillColor: '#000', strokeColor: '#000' });
    brd.create('point', [1, 0], { name: '', size: 4, fixed: true, fillColor: '#000', strokeColor: '#000' });
    var ctrl = controls(el);
    var st = slider(ctrl, 't =', 0, 2, 0.01, 0, function (v) { t = v; brd.update(); });
    player(ctrl, st, 0.4, true);
    note(el).innerHTML = 'Bir tam salınım periyodu 2L/c = 2. Kesikli gri eğri: f\'nin tek, 2 periyotlu genişletmesi F(x). Uzak bölgelerdeki açık mavi eğri yalnız hesap içindir; fiziksel tel [0,1] aralığıdır.';
  };

  /* ---------------------------------------------------------------- */
  W.modlar = function (el) {
    var mode = 0, n = 2, N = 3, t = 0, h = 0.25, nt = null;
    var ctrl = controls(el);
    var sel = select(ctrl, 'Görünüm:', ['Tek mod: sin(nπx) cos(nπt)', 'Ortadan çekilmiş tel: N terimli Fourier serisi'], function (i) {
      mode = i; sn.input.parentNode.style.display = i === 0 ? '' : 'none'; sN.input.parentNode.style.display = i === 1 ? '' : 'none'; brd.update(); upd();
    });
    var brd = board(el, [-0.08, 0.32, 1.08, -0.32]);
    function tri(x) { return x <= 0.5 ? 2 * h * x : 2 * h * (1 - x); }
    function Tri(x) { var y = ((x % 2) + 2) % 2; return y <= 1 ? tri(y) : -tri(2 - y); }
    function exact(x) { return (Tri(x - t) + Tri(x + t)) / 2; }
    function series(x) {
      var s = 0;
      for (var k = 1; k <= N; k++) s += 8 * h / (k * k * Math.PI * Math.PI) * Math.sin(k * Math.PI / 2) * Math.sin(k * Math.PI * x) * Math.cos(k * Math.PI * t);
      return s;
    }
    var amp = 0.25;
    curve(brd, function (x) { return mode === 0 ? amp * Math.sin(n * Math.PI * x) : exact(x); }, 0, 1, { strokeColor: C.gri, dash: 2, strokeWidth: 1.2 });
    curve(brd, function (x) { return mode === 0 ? -amp * Math.sin(n * Math.PI * x) : NaN; }, 0, 1, { strokeColor: C.gri, dash: 2, strokeWidth: 1.2 });
    curve(brd, function (x) { return mode === 0 ? amp * Math.sin(n * Math.PI * x) * Math.cos(n * Math.PI * t) : series(x); }, 0, 1, { strokeColor: C.mavi, strokeWidth: 3 });
    var ctrl2 = controls(el);
    var sn = slider(ctrl2, 'n =', 1, 6, 1, 2, function (v) { n = v; brd.update(); upd(); });
    var sN = slider(ctrl2, 'N =', 1, 25, 1, 3, function (v) { N = v; brd.update(); upd(); });
    sN.input.parentNode.style.display = 'none';
    var st = slider(ctrl2, 't =', 0, 2, 0.01, 0, function (v) { t = v; brd.update(); });
    player(ctrl2, st, 0.25, true);
    nt = note(el);
    function upd() {
      if (!nt) return;
      nt.innerHTML = mode === 0
        ? 'n. modun periyodu 2/n; düğüm noktaları x = k/n. Kesikli çizgiler genlik zarfı ±sin(nπx).'
        : 'Mavi: ilk N terimin toplamı, b<sub>n</sub> = 8h sin(nπ/2)/(n²π²). Kesikli gri: tam çözüm (tek genişletme). N büyüdükçe köşe keskinleşir.';
    }
    upd();
  };


  /* ---------------------------------------------------------------- */
  /* Küçük 3B yüzey çizicisi (canvas): sürükleyerek döndürülür.       */
  function Surf3D(el, o) {
    var wrap = document.createElement('div'); wrap.className = 'yuzey3d';
    var cv = document.createElement('canvas'); wrap.appendChild(cv);
    var ipucu = document.createElement('div'); ipucu.className = 'yuzey-ipucu'; ipucu.textContent = '↻ Döndürmek için sürükleyin';
    wrap.appendChild(ipucu); el.appendChild(wrap);
    var az = o.az != null ? o.az : -0.9, elv = o.el != null ? o.el : 0.5, ctx = cv.getContext('2d');
    var xr = o.xr, yr = o.yr, zr = o.zr, nx = o.nx || 36, ny = o.ny || 36, W, H;
    function cmap(t) {            /* mavi -> açık -> turuncu */
      t = Math.max(0, Math.min(1, t));
      var a = [31, 78, 121], b = [200, 220, 238], c = [179, 92, 0], p, q, u;
      if (t < 0.5) { p = a; q = b; u = t / 0.5; } else { p = b; q = c; u = (t - 0.5) / 0.5; }
      return [p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, p[2] + (q[2] - p[2]) * u];
    }
    function nrm(x, y, z) {       /* kutuyu [-1,1]^3'e ölçekle */
      return [2 * (x - xr[0]) / (xr[1] - xr[0]) - 1, 2 * (y - yr[0]) / (yr[1] - yr[0]) - 1,
              (2 * (z - zr[0]) / (zr[1] - zr[0]) - 1) * (o.zscale || 0.75)];
    }
    function proj(v) {
      var ca = Math.cos(az), sa = Math.sin(az), ce = Math.cos(elv), se = Math.sin(elv);
      var x1 = v[0] * ca - v[1] * sa, y1 = v[0] * sa + v[1] * ca;
      var depth = y1 * ce + v[2] * se, up = v[2] * ce - y1 * se;
      var s = Math.min(W, H) * 0.3;
      return [W / 2 + s * x1, H / 2 - s * up + H * 0.04, depth];
    }
    function P(x, y, z) { return proj(nrm(x, y, z)); }
    function draw() {
      var r = window.devicePixelRatio || 1;
      W = cv.clientWidth; H = cv.clientHeight;
      cv.width = W * r; cv.height = H * r; ctx.setTransform(r, 0, 0, r, 0, 0);
      ctx.clearRect(0, 0, W, H);
      var f = o.f, i, j, g = [];
      for (i = 0; i <= nx; i++) {
        g[i] = [];
        for (j = 0; j <= ny; j++) {
          var x, y, z;
          if (o.g) { var gg = o.g(o.ur[0] + (o.ur[1] - o.ur[0]) * i / nx, o.vr[0] + (o.vr[1] - o.vr[0]) * j / ny); x = gg[0]; y = gg[1]; z = gg[2]; }
          else { x = xr[0] + (xr[1] - xr[0]) * i / nx; y = yr[0] + (yr[1] - yr[0]) * j / ny; z = f(x, y); }
          if (!isFinite(z)) z = NaN;
          z = Math.max(zr[0], Math.min(zr[1], z));
          g[i][j] = { p: P(x, y, z), z: z };
        }
      }
      /* taban kutusu */
      ctx.strokeStyle = '#c3cfdb'; ctx.lineWidth = 1;
      var cs = [[xr[0], yr[0]], [xr[1], yr[0]], [xr[1], yr[1]], [xr[0], yr[1]]];
      ctx.beginPath();
      cs.forEach(function (c, k) { var q = P(c[0], c[1], zr[0]); if (k) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); });
      ctx.closePath(); ctx.stroke();
      cs.forEach(function (c) { var a = P(c[0], c[1], zr[0]), b = P(c[0], c[1], zr[1]); ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke(); });
      /* yüzey dörtgenleri (ressam algoritması) */
      var quads = [];
      for (i = 0; i < nx; i++) for (j = 0; j < ny; j++) {
        var q = [g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]];
        if (q.some(function (v) { return isNaN(v.z); })) continue;
        quads.push({ q: q, d: (q[0].p[2] + q[1].p[2] + q[2].p[2] + q[3].p[2]) / 4, z: (q[0].z + q[1].z + q[2].z + q[3].z) / 4 });
      }
      quads.sort(function (a, b) { return b.d - a.d; });
      quads.forEach(function (Q) {
        var c = cmap((Q.z - zr[0]) / (zr[1] - zr[0]));
        ctx.fillStyle = 'rgba(' + c.map(Math.round).join(',') + ',' + (o.alpha || 0.92) + ')';
        ctx.strokeStyle = 'rgba(255,255,255,0.35)';
        ctx.beginPath();
        Q.q.forEach(function (v, k) { if (k) ctx.lineTo(v.p[0], v.p[1]); else ctx.moveTo(v.p[0], v.p[1]); });
        ctx.closePath(); ctx.fill(); ctx.stroke();
      });
      /* ek eğriler */
      (o.curves ? o.curves() : []).forEach(function (cu) {
        ctx.strokeStyle = cu.color || C.kirmizi; ctx.lineWidth = cu.width || 2.5; ctx.beginPath();
        cu.pts.forEach(function (pt, k) { var q = P(pt[0], pt[1], pt[2]); if (k) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); });
        ctx.stroke();
      });
      /* eksen adları */
      ctx.fillStyle = '#333'; ctx.font = 'italic 15px Georgia, serif';
      var L = o.labels || ['x', 'y', 'z'];
      var a1 = P(xr[1] + (xr[1] - xr[0]) * 0.08, yr[0], zr[0]), a2 = P(xr[0], yr[1] + (yr[1] - yr[0]) * 0.08, zr[0]), a3 = P(xr[0], yr[0], zr[1] + (zr[1] - zr[0]) * 0.06);
      ctx.fillText(L[0], a1[0], a1[1]); ctx.fillText(L[1], a2[0], a2[1]); ctx.fillText(L[2], a3[0], a3[1]);
    }
    var drag = null;
    cv.addEventListener('pointerdown', function (e) { drag = [e.clientX, e.clientY, az, elv]; cv.setPointerCapture(e.pointerId); ipucu.style.opacity = 0; });
    cv.addEventListener('pointermove', function (e) {
      if (!drag) return;
      az = drag[2] - (e.clientX - drag[0]) * 0.01;
      elv = Math.max(-0.2, Math.min(1.45, drag[3] + (e.clientY - drag[1]) * 0.01));
      draw();
    });
    cv.addEventListener('pointerup', function () { drag = null; });
    window.addEventListener('resize', draw);
    draw();
    return { draw: draw };
  }

  /* Bir aralıkta Simpson ile sinüs katsayıları: b_n = 2/L ∫ f sin(nπx/L) */
  function sinKatsayi(f, L, N) {
    var b = [0], M = 400, h = L / M;
    for (var n = 1; n <= N; n++) {
      var s = 0;
      for (var k = 0; k <= M; k++) {
        var x = k * h, w = (k === 0 || k === M) ? 1 : (k % 2 ? 4 : 2);
        s += w * f(x) * Math.sin(n * Math.PI * x / L);
      }
      b.push(2 / L * s * h / 3);
    }
    return b;
  }

  /* 1.2 Taşınım denklemi */
  W.tasinim = function (el) {
    var t = 0, c = 1;
    var brd = board(el, [-3, 1.35, 9, -0.25]);
    curve(brd, function (x) { return Math.exp(-3 * x * x); }, -3, 9, { strokeColor: C.gri, dash: 2, strokeWidth: 1.5 });
    curve(brd, function (x) { return Math.exp(-3 * Math.pow(x - c * t, 2)); }, -3, 9, { strokeColor: C.mavi, strokeWidth: 3 });
    var ctrl = controls(el);
    var st = slider(ctrl, 't =', 0, 6, 0.01, 0, function (v) { t = v; brd.update(); });
    slider(ctrl, 'c =', -1, 1.5, 0.1, 1, function (v) { c = v; brd.update(); });
    player(ctrl, st, 1, true);
    note(el).innerHTML = 'Gri: u(x,0) = e<sup>−3x²</sup>. Mavi: u(x,t) = e<sup>−3(x−ct)²</sup>. Profil biçimini koruyarak c hızıyla kayar; c &lt; 0 iken sola gider.';
  };

  /* 2.1 Sabit katsayılı denklemin karakteristikleri: 2u_x + 3u_y = 0 */
  W.sabitkar = function (el) {
    var brd = board(el, [-3, 3.6, 4, -0.6], { keepaspectratio: true });
    for (var k = -9; k <= 12; k += 1.5) (function (k) {
      curve(brd, function (x) { return (3 * x - k) / 2; }, -3, 4, { strokeColor: C.acikmavi, strokeWidth: 1 });
    })(k);
    var P = brd.create('point', [1.5, 1.6], { name: 'P', size: 5, fillColor: C.kirmizi, strokeColor: C.kirmizi });
    function k0() { return 3 * P.X() - 2 * P.Y(); }
    curve(brd, function (x) { return (3 * x - k0()) / 2; }, -3, 4, { strokeColor: C.kirmizi, strokeWidth: 2.5 });
    var Q = brd.create('point', [function () { return k0() / 3; }, 0], { name: 'x₀', size: 4, fillColor: C.turuncu, strokeColor: C.turuncu, fixed: true });
    curve(brd, function (x) { return 0.8 * Math.exp(-x * x); }, -3, 4, { strokeColor: C.turuncu, strokeWidth: 1.5, dash: 2 });
    var n = note(el);
    function upd() {
      var x0 = k0() / 3;
      n.innerHTML = 'P = (' + P.X().toFixed(2) + ', ' + P.Y().toFixed(2) + ') noktasından geçen karakteristik 3x − 2y = ' + k0().toFixed(2) +
        '. Bu doğru x eksenini x₀ = ' + x0.toFixed(2) + ' noktasında keser; bu yüzden u(P) = u(x₀,0) = e<sup>−x₀²</sup> = ' + Math.exp(-x0 * x0).toFixed(3) + '. (Turuncu kesikli eğri: başlangıç verisi, ölçekli.)';
    }
    P.on('drag', upd); upd();
  };

  /* 2.2 Çözüm yüzeyi u = exp(-(x-2y/3)^2) */
  W.sabityuzey = function (el) {
    var y0 = 1.5;
    var S = Surf3D(el, { f: function (x, y) { return Math.exp(-Math.pow(x - 2 * y / 3, 2)); }, xr: [-3, 4], yr: [0, 4], zr: [0, 1.1], labels: ['x', 'y', 'u'],
      curves: function () {
        var a = [], b = [];
        for (var i = 0; i <= 60; i++) { var x = -3 + 7 * i / 60; a.push([x, 0, Math.exp(-x * x)]); }
        for (var j = 0; j <= 40; j++) { var y = 4 * j / 40, x2 = y0 + 2 * y / 3; if (x2 <= 4) b.push([x2, y, Math.exp(-y0 * y0)]); }
        return [{ pts: a, color: C.kirmizi }, { pts: b, color: '#111', width: 2 }];
      } });
    var ctrl = controls(el);
    slider(ctrl, 'x₀ =', -2.5, 2.5, 0.1, 0.0, function (v) { y0 = v; S.draw(); });
    note(el).innerHTML = 'Kırmızı: başlangıç eğrisi u(x,0) = e<sup>−x²</sup>. Siyah: x₀\'dan çıkan karakteristik boyunca u sabittir; yüzey bu doğrularla örülür.';
  };

  /* 2.6 yp - xq = 0, z(x,0)=x^4: dönel yüzey */
  W.cauchydonel = function (el) {
    var r0 = 0.7;
    var S = Surf3D(el, { g: function (r, th) { return [r * Math.cos(th), r * Math.sin(th), Math.pow(r, 4)]; }, ur: [0, 1], vr: [0, 2 * Math.PI], xr: [-1, 1], yr: [-1, 1], zr: [0, 1.05], labels: ['x', 'y', 'z'], nx: 14, ny: 48, el: 0.35,
      curves: function () {
        var a = [], b = [];
        for (var i = 0; i <= 60; i++) { var x = -1 + 2 * i / 60; a.push([x, 0, Math.pow(x, 4)]); }
        for (var j = 0; j <= 80; j++) { var th = 2 * Math.PI * j / 80; b.push([r0 * Math.cos(th), r0 * Math.sin(th), Math.pow(r0, 4)]); }
        return [{ pts: a, color: C.kirmizi }, { pts: b, color: '#111', width: 2 }];
      } });
    var ctrl = controls(el);
    slider(ctrl, 'r =', 0.1, 1, 0.05, 0.7, function (v) { r0 = v; S.draw(); });
    note(el).innerHTML = 'Kırmızı: Γ eğrisi z(x,0) = x⁴. Siyah: x² + y² = r² karakteristik çemberi; üzerinde z = r⁴ sabittir. Çözüm z = (x² + y²)².';
  };

  /* 3.1 Çemberler ailesinin zarfı */
  W.zarf2b = function (el) {
    var a = 0;
    var brd = board(el, [-4, 2, 4, -2], { keepaspectratio: true });
    for (var k = -4; k <= 4; k += 0.5) brd.create('circle', [[k, 0], 1], { strokeColor: '#c9d8e8', strokeWidth: 1, fixed: true, highlight: false, fillOpacity: 0 });
    brd.create('line', [[0, 1], [1, 1]], { strokeColor: C.kirmizi, strokeWidth: 3, fixed: true, highlight: false });
    brd.create('line', [[0, -1], [1, -1]], { strokeColor: C.kirmizi, strokeWidth: 3, fixed: true, highlight: false });
    var M = brd.create('point', [function () { return a; }, 0], { name: '', size: 3, fillColor: C.mavi, strokeColor: C.mavi, fixed: true });
    brd.create('circle', [M, 1], { strokeColor: C.mavi, strokeWidth: 2.5, fixed: true, highlight: false });
    brd.create('point', [function () { return a; }, 1], { name: '', size: 4, fillColor: C.turuncu, strokeColor: C.turuncu, fixed: true });
    brd.create('point', [function () { return a; }, -1], { name: '', size: 4, fillColor: C.turuncu, strokeColor: C.turuncu, fixed: true });
    var ctrl = controls(el);
    var st = slider(ctrl, 'a =', -3, 3, 0.01, 0, function (v) { a = v; brd.update(); });
    player(ctrl, st, 1, true);
    note(el).innerHTML = '(x − a)² + y² = 1 çemberi her a için y = ±1 doğrularına (x, y) = (a, ±1) noktasında (turuncu) teğettir. Zarf: (x − a)² + y² = 1 ve −2(x − a) = 0 sisteminden a yok edilerek y² = 1.';
  };

  /* 5.1 Tipi bölgeye göre değişen denklem */
  W.tipbolge = function (el) {
    var brd = board(el, [-2.2, 2.2, 2.2, -2.2], { keepaspectratio: true });
    brd.create('circle', [[0, 0], 1], { strokeColor: C.kirmizi, strokeWidth: 2.5, fillColor: C.acikmavi, fillOpacity: 0.5, fixed: true, highlight: false });
    var P = brd.create('point', [1.4, 0.8], { name: 'P', size: 5, fillColor: C.mor, strokeColor: C.mor });
    var n = note(el);
    function upd() {
      var x = P.X(), y = P.Y(), D = 4 * (x * x + y * y - 1);
      var tip = Math.abs(D) < 0.04 ? 'parabolik' : (D > 0 ? 'hiperbolik' : 'eliptik');
      n.innerHTML = 'P = (' + x.toFixed(2) + ', ' + y.toFixed(2) + '):  Δ = B² − 4AC = 4(x² + y² − 1) = ' + D.toFixed(3) + '  ⇒  denklem bu noktada <b>' + tip + '</b>.';
    }
    P.on('drag', upd); upd();
  };

  /* 5.2 x²+y² = sabit ve x²−y² = sabit aileleri */
  W.karhiperbol = function (el) {
    var brd = board(el, [-2.2, 2.2, 2.2, -2.2], { keepaspectratio: true });
    var P = brd.create('point', [1.2, 0.6], { name: 'P', size: 5, fillColor: C.kirmizi, strokeColor: C.kirmizi });
    brd.create('circle', [[0, 0], function () { return Math.hypot(P.X(), P.Y()); }], { strokeColor: C.mavi, strokeWidth: 2.5, fixed: true, highlight: false });
    function K() { return P.X() * P.X() - P.Y() * P.Y(); }
    brd.create('curve', [function (s) { var k = K(); return k >= 0 ? Math.sqrt(k + s * s) : s; }, function (s) { var k = K(); return k >= 0 ? s : Math.sqrt(-k + s * s); }, -2.5, 2.5], { strokeColor: C.turuncu, strokeWidth: 2.5, highlight: false });
    brd.create('curve', [function (s) { var k = K(); return k >= 0 ? -Math.sqrt(k + s * s) : s; }, function (s) { var k = K(); return k >= 0 ? s : -Math.sqrt(-k + s * s); }, -2.5, 2.5], { strokeColor: C.turuncu, strokeWidth: 2.5, highlight: false });
    var n = note(el);
    function upd() { n.innerHTML = 'P\'den geçen iki karakteristik: x² + y² = ' + (P.X() * P.X() + P.Y() * P.Y()).toFixed(2) + ' (mavi çember) ve x² − y² = ' + K().toFixed(2) + ' (turuncu hiperbol). P\'yi sürükleyin.'; }
    P.on('drag', upd); upd();
  };

  /* 7.2 Isı denklemi: Fourier serisiyle sıcaklık profili */
  W.isiprofil = function (el) {
    var L = Math.PI, t = 0, N = 15, k = 1, which = 0, b;
    var fs = [function (x) { return x * (Math.PI - x); },
              function (x) { return (x > Math.PI / 4 && x < 3 * Math.PI / 4) ? 2 : 0; },
              function (x) { return x < Math.PI / 2 ? 6 * x / Math.PI : 6 * (Math.PI - x) / Math.PI; },
              function (x) { return 2 * Math.sin(x) + Math.sin(4 * x); }];
    function hesap() { b = sinKatsayi(fs[which], L, 60); }
    hesap();
    function u(x) { var s = 0; for (var n = 1; n <= N; n++) s += b[n] * Math.exp(-k * n * n * t) * Math.sin(n * x); return s; }
    var ctrl = controls(el);
    select(ctrl, 'Başlangıç sıcaklığı f(x):', ['x(π − x)  (Örnek 7.4)', 'Kare darbe', 'Üçgen', '2 sin x + sin 4x'], function (i) { which = i; hesap(); brd.update(); });
    var brd = board(el, [-0.15, 3.8, 3.3, -0.9]);
    curve(brd, function (x) { return fs[which](x); }, 0, L, { strokeColor: C.gri, dash: 2, strokeWidth: 1.5 });
    curve(brd, u, 0, L, { strokeColor: C.kirmizi, strokeWidth: 3 });
    var ctrl2 = controls(el);
    var st = slider(ctrl2, 't =', 0, 2, 0.005, 0, function (v) { t = v; brd.update(); });
    slider(ctrl2, 'N =', 1, 60, 1, 15, function (v) { N = v; brd.update(); });
    slider(ctrl2, 'k =', 0.2, 2, 0.1, 1, function (v) { k = v; brd.update(); });
    player(ctrl2, st, 0.3, false);
    note(el).innerHTML = 'u(x,t) = Σ b<sub>n</sub> e<sup>−k n² t</sup> sin nx, uçlar 0 sıcaklıkta. Yüksek modlar (büyük n) çok hızlı söner: kısa sürede profil sin x biçimine yaklaşır. Gri kesikli: başlangıç sıcaklığı.';
  };

  /* 7.3 Isı çözümünün yüzeyi u(x,t) */
  W.sonme = function (el) {
    function u(x, t) { var s = 0; for (var n = 1; n <= 9; n += 2) s += 8 / (Math.PI * n * n * n) * Math.exp(-n * n * t) * Math.sin(n * x); return s; }
    Surf3D(el, { f: u, xr: [0, Math.PI], yr: [0, 2], zr: [0, 2.5], labels: ['x', 't', 'u'], az: -0.6, el: 0.45 });
    note(el).innerHTML = 'Örnek 7.4\'ün çözümü u(x,t), 0 ≤ t ≤ 2. Zaman ekseni boyunca yüzey hızla alçalır ve tek bir sinüs tümseğine dönüşür.';
  };

  /* 8.3 Dikdörtgende Dirichlet problemi */
  W.laplaceyuzey = function (el) {
    var which = 0, N = 15, b;
    var fs = [function (x) { return Math.pow(Math.sin(x), 3); }, function (x) { return x * (Math.PI - x) / 2.5; }, function (x) { return (x > 1 && x < 2.1) ? 1 : 0; }];
    function hesap() { b = sinKatsayi(fs[which], Math.PI, 40); }
    hesap();
    function u(x, y) {
      var s = 0;
      for (var n = 1; n <= N; n++) s += b[n] * Math.sin(n * x) * Math.exp(n * (y - Math.PI)) * (1 - Math.exp(-2 * n * y)) / (1 - Math.exp(-2 * n * Math.PI));
      return s;
    }
    var S;
    var ctrl = controls(el);
    select(ctrl, 'Üst kenar verisi u(x,π) = f(x):', ['sin³x  (Şekil 8.3)', 'x(π − x)/2.5', 'Basamak'], function (i) { which = i; hesap(); S.draw(); });
    S = Surf3D(el, { f: u, xr: [0, Math.PI], yr: [0, Math.PI], zr: [-0.1, 1.1], labels: ['x', 'y', 'u'], az: -2.1, el: 0.5, nx: 32, ny: 32 });
    var ctrl2 = controls(el);
    slider(ctrl2, 'N =', 1, 40, 1, 15, function (v) { N = v; if (S) S.draw(); });
    note(el).innerHTML = 'u = Σ b<sub>n</sub> sin nx · sinh(ny)/sinh(nπ); diğer üç kenarda u = 0. Basamak verisinde N küçükken üst kenarda Gibbs salınımları görülür; içeride çözüm hep düzgündür.';
  };

  /* 8.4 Poisson çekirdeği */
  W.poissoncekirdek = function (el) {
    var r = 0.5;
    var brd = board(el, [-3.4, 3.2, 3.4, -0.3]);
    curve(brd, function (x) { return (1 - r * r) / (2 * Math.PI * (1 - 2 * r * Math.cos(x) + r * r)); }, -Math.PI, Math.PI, { strokeColor: C.mavi, strokeWidth: 3 });
    brd.create('segment', [[-Math.PI, 1 / (2 * Math.PI)], [Math.PI, 1 / (2 * Math.PI)]], { strokeColor: C.gri, dash: 2, fixed: true, highlight: false });
    var ctrl = controls(el);
    var n = note(el);
    slider(ctrl, 'r/a =', 0, 0.9, 0.01, 0.5, function (v) { r = v; brd.update(); n.innerHTML = 'Tepe değeri (1 + r)/(2π(1 − r)) = ' + ((1 + r) / (2 * Math.PI * (1 - r))).toFixed(3) + '. Eğri altındaki alan her r için 1\'dir. r = 0\'da çekirdek sabit 1/(2π) (gri) olur: merkezdeki değer sınır değerlerinin ortalamasıdır.'; });
  };

  function init(root) {
    (root || document).querySelectorAll('.etkilesim[data-widget]').forEach(function (box) {
      if (box.dataset.hazir) return;
      var fn = W[box.dataset.widget];
      if (!fn) return;
      box.dataset.hazir = '1';
      try { fn(box.querySelector('.etk-alan')); } catch (e) { console.error(e); }
    });
  }
  window.KTDEtkilesim = { init: init, W: W };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { init(); });
  else init();
})();
