/* Workshop pages: small diagrams driven by sliders, checked answers, saved progress. Drawing uses Book.Kit from engine.js. */
(function () {
  "use strict";
  var A = "#ffb547", INK = "#ece6da", DIM = "rgba(236,230,218,.4)", RED = "#e0735a", PI = Math.PI;
  function f(x, d) { return x.toFixed(d == null ? 2 : d).replace("-", "−"); }
  function all(s, c) { return [].slice.call((c || document).querySelectorAll(s)); }
  function shade(k, ax, fn, a, b, col) { var c = k.ctx, i, n = 160; c.fillStyle = col || "rgba(255,181,71,.35)"; c.beginPath(); c.moveTo(ax.X(a), ax.Y(0)); for (i = 0; i <= n; i++) { var x = a + (b - a) * i / n; c.lineTo(ax.X(x), ax.Y(fn(x))); } c.lineTo(ax.X(b), ax.Y(0)); c.fill(); }
  function herm(n, x) { var a = Math.pow(PI, -0.25) * Math.exp(-x * x / 2), b = Math.SQRT2 * x * a; if (n === 0) return a; for (var j = 2; j <= n; j++) { var t = Math.sqrt(2 / j) * x * b - Math.sqrt((j - 1) / j) * a; a = b; b = t; } return b; }
  function arrow(k, x0, y0, x1, y1, col, w) { var a = Math.atan2(y1 - y0, x1 - x0); k.line(x0, y0, x1, y1, col, w || 2); k.line(x1, y1, x1 - 9 * Math.cos(a - 0.4), y1 - 9 * Math.sin(a - 0.4), col, w || 2); k.line(x1, y1, x1 - 9 * Math.cos(a + 0.4), y1 - 9 * Math.sin(a + 0.4), col, w || 2); }

  function axes(k, x, y, w, h, xr, yr, o) { var l = o.xl; o.xl = null; var a = k.axes(x, y, w, h, xr, yr, o); if (l) k.text(l, x + w / 2, y + h + 32); return a; }
  function clip(lo, hi) { return function (y) { return y < lo || y > hi ? NaN : y; }; }

  /* sliders: [key, label, min, max, step, start, decimals, unit] */
  var VIZ = {
    /* 26 */
    area: { s: [["a", "from x/L", 0, 1, 0.01, 0, 2], ["b", "to x/L", 0, 1, 0.01, 0.25, 2]],
      p: function (a, b) { var F = function (u) { return u - Math.sin(2 * PI * u) / (2 * PI); }; return F(b) - F(a); },
      draw: function (k, v) { var fn = function (x) { return 2 * Math.pow(Math.sin(PI * x), 2); }, a = Math.min(v.a, v.b), b = Math.max(v.a, v.b), ax = axes(k, 34, 24, k.W - 50, k.H - 60, [0, 1], [0, 2.2], { xl: "x / L", yl: "L |ψ|²", xt: [0, 0.25, 0.5, 0.75, 1], yt: [0, 1, 2] }); shade(k, ax, fn, a, b); k.plot(ax, fn, [0, 1], A, 2); },
      read: function (v) { return "shaded area = probability = " + f(Math.abs(this.p(v.a, v.b)), 3); } },
    phase: { s: [["p", "relative phase", 0, 360, 5, 60, 0, "°"], ["r", "second amplitude", 0, 1, 0.05, 1, 2]],
      draw: function (k, v) { var th = v.p * PI / 180, L = Math.min(k.W / 4.6, k.H / 2.6), x0 = k.W / 2 - L * 0.7, y0 = k.H / 2; k.circle(x0 + L, y0, L * v.r, null, "rgba(236,230,218,.15)"); arrow(k, x0, y0, x0 + L, y0, INK); var x2 = x0 + L + L * v.r * Math.cos(th), y2 = y0 - L * v.r * Math.sin(th); if (v.r > 0.02) arrow(k, x0 + L, y0, x2, y2, DIM); arrow(k, x0, y0, x2, y2, A, 3); k.text("ψ₁", x0 + L / 2, y0 + 20, { color: INK, size: 15 }); k.text("sum", x0 - 24, y0 + 4, { color: A, size: 15 }); },
      read: function (v) { return "|sum|² = " + f(1 + v.r * v.r + 2 * v.r * Math.cos(v.p * PI / 180)) + "   (separately: " + f(1 + v.r * v.r) + ")"; } },
    /* 29 */
    shift: { s: [["a", "shift a", 0, 2, 0.05, 0.6, 2], ["n", "Taylor terms", 1, 10, 1, 2, 0]],
      draw: function (k, v) { var ax = axes(k, 20, 20, k.W - 40, k.H - 55, [-4, 6], [-0.6, 1.4], { xl: "x", xt: [-4, -2, 0, 2, 4, 6] }), g = function (x) { return Math.exp(-x * x / 2); };
        var tay = function (x) { var h0 = 1, h1 = x, s = 0, p = 1; for (var j = 0; j < v.n; j++) { var h = j === 0 ? 1 : h1; if (j > 1) { h = x * h1 - (j - 1) * h0; h0 = h1; h1 = h; } s += p * h; p *= v.a / (j + 1); } return s * g(x); };
        k.plot(ax, g, [-4, 6], DIM, 1.5); k.plot(ax, function (x) { return g(x - v.a); }, [-4, 6], INK, 2); k.ctx.setLineDash([6, 4]); k.plot(ax, function (x) { return clip(-0.6, 1.4)(tay(x)); }, [-4, 6], A, 2.5); k.ctx.setLineDash([]); },
      read: function () { return "faint: start · white: really shifted · amber dashes: built from derivatives"; } },
    order: { s: [["n", "power n in xⁿ", 0, 5, 1, 2, 0]],
      draw: function (k, v) { var y = [k.H * 0.28, k.H * 0.72], n = v.n, w = k.W, sz = w < 420 ? 11 : 14, S = "⁰¹²³⁴⁵⁶"; function box(x, yy, s, c) { k.rr(x - w * 0.13, yy - 20, w * 0.26, 40, 8, "#14120f", c || DIM); k.text(s, x, yy + 5, { color: INK, size: sz }); }
        var X = function (q) { return q === 0 ? "1" : q === 1 ? "x" : "x" + S[q]; };
        box(w * 0.15, y[0], X(n)); box(w * 0.5, y[0], n ? n + (n > 1 ? X(n - 1) : "") : "0"); box(w * 0.85, y[0], n ? n + X(n) : "0", A);
        box(w * 0.15, y[1], X(n)); box(w * 0.5, y[1], X(n + 1)); box(w * 0.85, y[1], (n + 1 === 1 ? "" : n + 1) + X(n), A);
        [0, 1].forEach(function (r) { arrow(k, w * 0.29, y[r], w * 0.36, y[r], DIM, 1.5); arrow(k, w * 0.64, y[r], w * 0.71, y[r], DIM, 1.5); k.text(r ? "times x" : "slope", w * 0.325, y[r] - 26, { size: 12 }); k.text(r ? "slope" : "times x", w * 0.675, y[r] - 26, { size: 12 }); });
        k.text("difference: " + (n + 1) + " − " + n + " = 1 copy of what you started with", w / 2, k.H * 0.52, { size: w < 420 ? 12 : 15, color: A }); },
      read: function () { return "The gap is always exactly 1, whatever n is."; } },
    /* 30 */
    cauchy: { s: [["t", "angle between", 0, 180, 5, 50, 0, "°"], ["g", "length of g", 0.3, 1.2, 0.05, 0.8, 2]],
      draw: function (k, v) { var L = Math.min(k.W * 0.36, k.H * 0.7), x0 = k.W * 0.45, y0 = k.H * 0.82, th = v.t * PI / 180, gx = x0 + L * v.g * Math.cos(th), gy = y0 - L * v.g * Math.sin(th); arrow(k, x0, y0, x0 + L, y0, INK); k.text("f", x0 + L + 14, y0 + 5, { color: INK, size: 16 }); arrow(k, x0, y0, gx, gy, A); k.text("g", gx + 12, gy - 6, { color: A, size: 16 }); k.line(gx, gy, gx, y0, DIM, 1, [4, 4]); k.line(x0, y0 + 9, gx, y0 + 9, RED, 4); k.text("shadow of g on f", (x0 + gx) / 2, y0 + 30, { color: RED, size: 13 }); },
      read: function (v) { return "|f||g| = " + f(v.g) + "   ≥   |f·g| = " + f(Math.abs(v.g * Math.cos(v.t * PI / 180))); } },
    squeeze: { s: [["r", "size r / a₀", 0.3, 4, 0.05, 2.5, 2]],
      draw: function (k, v) { var ax = axes(k, 44, 22, k.W - 60, k.H - 60, [0.25, 4], [-40, 60], { xl: "size r / a₀", yl: "energy (eV)", xt: [1, 2, 3, 4], yt: [-40, 0, 40], zeroY: true }), cl = clip(-40, 60); k.plot(ax, function (r) { return cl(13.606 / r / r); }, [0.25, 4], DIM, 1.5); k.plot(ax, function (r) { return cl(-27.211 / r); }, [0.25, 4], RED, 1.5); k.plot(ax, function (r) { return cl(13.606 / r / r - 27.211 / r); }, [0.25, 4], A, 2.5); k.circle(ax.X(v.r), ax.Y(Math.min(60, 13.606 / v.r / v.r - 27.211 / v.r)), 6, A); },
      read: function (v) { return "motion " + f(13.606 / v.r / v.r, 1) + "  +  attraction " + f(-27.211 / v.r, 1) + "  =  " + f(13.606 / v.r / v.r - 27.211 / v.r, 1) + " eV"; } },
    /* 31 */
    beat2: { anim: 1, s: [["m", "share of state 2", 0, 1, 0.05, 0.5, 2]],
      draw: function (k, v, t) { var c1 = Math.sqrt(1 - v.m), c2 = Math.sqrt(v.m), T = t / 1400, w = k.W, d1 = T, d2 = 4 * T, r = Math.min(34, w * 0.09); [[w * 0.12, d1, c1, "state 1"], [w * 0.12, d2, c2, "state 2"]].forEach(function (q, i) { var y = k.H * (0.27 + 0.42 * i); k.circle(q[0], y, r, null, "rgba(236,230,218,.25)"); arrow(k, q[0], y, q[0] + r * q[2] * Math.cos(q[1]), y + r * q[2] * Math.sin(q[1]), i ? DIM : INK); k.text(q[3], q[0], y + r + 17, { size: 12 }); });
        var ax = axes(k, w * 0.28, 22, w * 0.68, k.H - 60, [0, 1], [0, 3.8], { xl: "x / L", yl: "L |ψ|²", xt: [0, 0.5, 1] }), fn = function (x) { var a = c1 * Math.SQRT2 * Math.sin(PI * x), b = c2 * Math.SQRT2 * Math.sin(2 * PI * x); return a * a + b * b + 2 * a * b * Math.cos(d2 - d1); }; shade(k, ax, fn, 0, 1, "rgba(255,181,71,.25)"); k.plot(ax, fn, [0, 1], A, 2); },
      read: function (v) { return v.m === 0 || v.m === 1 ? "One energy: the arrow turns, the shape stands still." : "Two energies: the arrows drift apart and together, so the shape moves."; } },
    /* 33 */
    shoot: { s: [["e", "energy E / E₁", 0.2, 17, 0.1, 2.2, 1]],
      draw: function (k, v) { var ax = axes(k, 20, 20, k.W - 50, k.H - 55, [0, 1], [-1.35, 1.35], { zeroY: true, xl: "x / L", xt: [0, 0.5, 1] }), q = Math.sqrt(v.e) * PI, m = Math.sin(q), ok = Math.abs(m) < 0.03; k.line(ax.X(0), 14, ax.X(0), k.H - 35, INK, 4); k.line(ax.X(1), 14, ax.X(1), k.H - 35, INK, 4); k.plot(ax, function (x) { return Math.sin(q * x); }, [0, 1], ok ? A : DIM, 2.5); k.circle(ax.X(1), ax.Y(m), 7, ok ? A : RED); },
      read: function (v) { var m = Math.sin(Math.sqrt(v.e) * PI), n = Math.round(Math.sqrt(v.e)); return Math.abs(m) < 0.03 ? "It fits. E = " + n * n + " E₁, the n = " + n + " state." : "Misses the right wall by " + f(m) + ": not allowed."; } },
    fwell: { s: [["z", "well strength z₀", 0.3, 9, 0.1, 4.5, 1]],
      draw: function (k, v) { var z0 = v.z, ax = axes(k, 30, 20, k.W - 46, k.H - 58, [0, 9.4], [0, 9.4], { xl: "z = ka", xt: [0, 2, 4, 6, 8] }), i; for (i = 0; i * PI / 2 < 9.4; i++) { (function (i) { var lo = i * PI / 2 + 0.001, hi = Math.min(9.4, (i + 1) * PI / 2 - 0.001), fn = i % 2 ? function (z) { return -z / Math.tan(z); } : function (z) { return z * Math.tan(z); }, c = k.ctx, on = false; c.strokeStyle = i % 2 ? DIM : INK; c.lineWidth = 1.5; c.beginPath(); for (var j = 0; j <= 200; j++) { var z = lo + (hi - lo) * j / 200, y = fn(z); if (y > 9.4) break; if (on) c.lineTo(ax.X(z), ax.Y(y)); else { c.moveTo(ax.X(z), ax.Y(y)); on = true; } } c.stroke(); })(i); }
        k.plot(ax, function (z) { return Math.sqrt(Math.max(0, z0 * z0 - z * z)); }, [0, z0], A, 2.5); this.roots(z0).forEach(function (z) { k.circle(ax.X(z), ax.Y(Math.sqrt(Math.max(0, z0 * z0 - z * z))), 5, A); }); },
      roots: function (z0) { var o = []; for (var i = 0; i * PI / 2 < z0; i++) { var lo = i * PI / 2 + 1e-9, hi = Math.min(z0, (i + 1) * PI / 2 - 1e-9), g = function (z) { return (i % 2 ? -z / Math.tan(z) : z * Math.tan(z)) - Math.sqrt(Math.max(0, z0 * z0 - z * z)); }; for (var j = 0; j < 60; j++) { var m = (lo + hi) / 2; if (g(m) < 0) lo = m; else hi = m; } o.push(lo); } return o; },
      read: function (v) { var r = this.roots(v.z); return r.length + " crossing" + (r.length > 1 ? "s" : "") + " = " + r.length + " bound state" + (r.length > 1 ? "s" : ""); } },
    /* 34 */
    barrier: { anim: 1, s: [["e", "energy E / V₀", 0.1, 0.95, 0.05, 0.5, 2], ["l", "thickness", 0, 4, 0.1, 1.2, 1]],
      T: function (v) { return 1 / (1 + Math.pow(Math.sinh(v.l * Math.sqrt(1 - v.e)), 2) / (4 * v.e * (1 - v.e))); },
      draw: function (k, v, t) { var q = Math.sqrt(v.e), kap = Math.sqrt(1 - v.e), L = v.l, S = Math.sinh(kap * L), Ch = Math.cosh(kap * L), ax = axes(k, 12, 20, k.W - 24, k.H - 40, [-12, 16], [-2.2, 2.2], {}), th = -t / 900, c = Math.cos(th), s = Math.sin(th);
        /* transmitted amplitude F for incoming amplitude 1: 1/F = cosh + (i/2)(kap/q − q/kap) sinh */
        var d = 0.5 * (kap / q - q / kap) * S, n = Ch * Ch + d * d, Fr = Ch / n, Fi = -d / n;
        function psi(x) { var a, b; if (x >= L) { a = Math.cos(q * (x - L)); b = Math.sin(q * (x - L)); } else if (x >= 0) { a = Math.cosh(kap * (x - L)); b = q / kap * Math.sinh(kap * (x - L)); } else { /* continue from psi(0), psi'(0) */ var p0 = Ch, p1 = -q / kap * S, g0 = -kap * S, g1 = q * Ch; a = p0 * Math.cos(q * x) + g0 / q * Math.sin(q * x); b = p1 * Math.cos(q * x) + g1 / q * Math.sin(q * x); } return [a * Fr - b * Fi, a * Fi + b * Fr]; }
        if (L > 0) k.rr(ax.X(0), 20, Math.max(1, ax.X(L) - ax.X(0)), k.H - 40, 0, "rgba(224,115,90,.28)"); k.line(ax.X(-12), ax.Y(0), ax.X(16), ax.Y(0), "rgba(236,230,218,.15)");
        k.plot(ax, function (x) { var z = psi(x); return z[0] * c - z[1] * s; }, [-12, 16], A, 2, 400); },
      read: function (v) { return "gets through: " + (100 * this.T(v)).toPrecision(3) + "%"; } },
    /* 36 */
    ladder: { s: [["n", "rung n", 0, 7, 1, 1, 0]],
      draw: function (k, v) { var w = k.W, i, x0 = w * 0.05, x1 = w * 0.3, dy = (k.H - 40) / 8; for (i = 0; i < 8; i++) { var y = k.H - 20 - i * dy; k.line(x0, y, x1, y, i === v.n ? A : DIM, i === v.n ? 4 : 1.5); k.text(i + "½", x1 + 18, y + 4, { size: 12, color: i === v.n ? A : undefined }); }
        var ax = axes(k, w * 0.42, 22, w * 0.55, k.H - 60, [-5, 5], [-0.9, 0.9], { zeroY: true, xl: "x", xt: [-4, 0, 4] }), n = v.n; k.plot(ax, function (x) { return herm(n, x); }, [-5, 5], A, 2); },
      read: function (v) { return "up: ×√" + (v.n + 1) + (v.n ? "   down: ×√" + v.n : "   down: gives zero, the ladder ends") + "   E = " + v.n + ".5 ħω"; } },
    /* 38 */
    veff: { s: [["l", "angular momentum ℓ", 0, 3, 1, 1, 0]],
      draw: function (k, v) { var ax = axes(k, 46, 22, k.W - 62, k.H - 60, [0.05, 20], [-15, 8], { xl: "r / a₀", yl: "energy (eV)", xt: [0, 5, 10, 15, 20], yt: [-10, 0], zeroY: true }), cl = clip(-15, 8); k.plot(ax, function (r) { return cl(-27.211 / r); }, [0.05, 20], RED, 1.5, 600); if (v.l) k.plot(ax, function (r) { return cl(13.606 * v.l * (v.l + 1) / r / r); }, [0.05, 20], DIM, 1.5, 600); k.plot(ax, function (r) { return cl(13.606 * v.l * (v.l + 1) / r / r - 27.211 / r); }, [0.05, 20], A, 2.5, 600); },
      read: function (v) { return v.l ? "amber: total. Lowest point at r = " + v.l * (v.l + 1) + " a₀" : "ℓ = 0: no barrier; the electron can reach the nucleus"; } },
    cutoff: { s: [["n", "trial value 1/κ", 0.7, 4.2, 0.02, 1.7, 2], ["l", "ℓ", 0, 2, 1, 0, 0]],
      u: function (nu, l) { var kp = 1 / nu, c = [1], j; for (j = 0; j < 260; j++) c.push(c[j] * 2 * (kp * (j + l + 1) - 1) / ((j + 1) * (j + 2 * l + 2))); return function (r) { var s = 0, p = 1; for (j = 0; j < c.length; j++) { s += c[j] * p; p *= r; if (Math.abs(p) > 1e290) break; } return Math.pow(r, l + 1) * Math.exp(-kp * r) * s; }; },
      draw: function (k, v) { var R = 36, fn = this.u(v.n, v.l), mx = 0, r, lim = Math.min(R, 3 * v.n * v.n + 4); for (r = 0.1; r < lim * 0.8; r += 0.2) mx = Math.max(mx, Math.abs(fn(r))); var ax = axes(k, 20, 20, k.W - 36, k.H - 55, [0, R], [-1.3, 1.3], { zeroY: true, xl: "r / a₀", xt: [0, 10, 20, 30] }), ok = this.ok(v), c = k.ctx; c.strokeStyle = ok ? A : RED; c.lineWidth = 2.5; c.beginPath(); for (var i = 0; i <= 360; i++) { r = R * i / 360; var y = fn(r) / (mx || 1); if (!isFinite(y) || Math.abs(y) > 1.3) break; if (i) c.lineTo(ax.X(r), ax.Y(y)); else c.moveTo(ax.X(r), ax.Y(y)); } c.stroke(); },
      ok: function (v) { var n = Math.round(v.n); return Math.abs(v.n - n) < 0.005 && n > v.l; },
      read: function (v) { return this.ok(v) ? "The tail dies away. Allowed: n = " + Math.round(v.n) + ", E = " + f(-13.606 / Math.round(v.n) / Math.round(v.n), 2) + " eV" : "The tail runs away to infinity: not allowed."; } }
  };

  all(".viz").forEach(function (el) {
    var d = VIZ[el.getAttribute("data-viz")]; if (!d) { el.hidden = true; if (window.console) console.error("no diagram " + el.getAttribute("data-viz")); return; }
    var cv = el.querySelector("canvas"), k = Book.Kit(cv), v = {}, rd = el.querySelector(".rd"), ctl = el.querySelector(".ctl"), vis = false, raf = 0;
    cv.setAttribute("role", "img"); cv.setAttribute("aria-label", el.querySelector("figcaption").textContent);
    function paint(t) { k.clear(); d.draw(k, v, t || 0); }
    function show() { rd.textContent = d.read(v); if (!d.anim || !vis) paint(performance.now()); }
    d.s.forEach(function (s) {
      var l = document.createElement("label"), t = document.createElement("span"), i = document.createElement("input"), o = document.createElement("output");
      t.textContent = s[1]; i.type = "range"; i.min = s[2]; i.max = s[3]; i.step = s[4]; i.value = s[5]; i.setAttribute("aria-label", s[1]);
      function put() { v[s[0]] = +i.value; o.textContent = (+i.value).toFixed(s[6]) + (s[7] || ""); }
      i.addEventListener("input", function () { put(); show(); }); put(); l.appendChild(t); l.appendChild(i); l.appendChild(o); ctl.appendChild(l);
    });
    k.fit(); show(); el._viz = { v: v, d: d };
    window.addEventListener("resize", function () { k.fit(); show(); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(show);
    if (d.anim && window.IntersectionObserver && !matchMedia("(prefers-reduced-motion: reduce)").matches) new IntersectionObserver(function (e) { vis = e[e.length - 1].isIntersecting; cancelAnimationFrame(raf); if (vis) (function loop(t) { paint(t); raf = requestAnimationFrame(loop); })(performance.now()); }).observe(cv);
  });

  /* answers and progress */
  var CH = document.body.getAttribute("data-ch"), N = +document.body.getAttribute("data-problems"), KEY = "qbook.w" + CH, done = {};
  try { done = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) {}
  function score() { var n = 0; all(".prob").forEach(function (p) { var on = !!done[p.getAttribute("data-p")]; p.classList.toggle("done", on); if (on) n++; }); document.getElementById("score").textContent = n + "/" + N + " solved"; }
  /* accepts 1.5, 1,5, −2, 3e8, 3x10^8, 3×10⁸ and simple fractions such as 1/3 */
  function num(s) {
    s = String(s).trim().replace(/[−–]/g, "-").replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+/g, function (m) { return "^" + m.split("").map(function (c) { return c === "⁻" ? "-" : "⁰¹²³⁴⁵⁶⁷⁸⁹".indexOf(c); }).join(""); }).replace(/\s+/g, "");
    s = (/^-?[1-9]\d{0,2}(,\d{3})+(\.|e|$)/i.test(s) ? s.replace(/,/g, "") : s.replace(",", ".")).replace(/[x×*]10\^?/i, "e");
    var m = /^(-?[\d.]+)\/([\d.]+)$/.exec(s); if (m) return +m[1] / +m[2]; return s === "" ? NaN : +s;
  }
  window.Book.num = num;
  all("form.calc").forEach(function (fm) {
    fm.addEventListener("submit", function (e) {
      e.preventDefault(); var fb = fm.nextElementSibling, x = num(fm.querySelector("input").value), a = +fm.getAttribute("data-answer"), tol = +fm.getAttribute("data-tol"), p = fm.closest(".prob");
      if (isNaN(x)) { fb.textContent = "Type a number, such as 0.25 or 3e8."; return; }
      if (Math.abs(x - a) <= tol) { fb.textContent = "Right. Open the solution anyway and compare your method."; done[p.getAttribute("data-p")] = 1; try { localStorage.setItem(KEY, JSON.stringify(done)); } catch (_) {} score(); return; }
      var al = (fm.getAttribute("data-alt") || "").split("@@").filter(Boolean); for (var i = 0; i < al.length; i++) { var q = al[i].split("~"); if (Math.abs(x - +q[0]) <= Math.abs(+q[0]) * 0.02 + 1e-12) { fb.textContent = q[1]; return; } }
      fb.textContent = Math.abs(x + a) <= tol ? "The size is right. Check the sign." : "Not yet. Try the hint, then have another go.";
    });
  });
  score();
  all("details").forEach(function (d) { d.addEventListener("toggle", function () { Book.fitEqs(); }); });
  Book.fitEqs(); addEventListener("resize", function () { Book.fitEqs(); });
  addEventListener("scroll", function () { var m = document.documentElement.scrollHeight - innerHeight; document.getElementById("bar").style.width = (m > 0 ? Math.min(100, scrollY / m * 100) : 0) + "%"; }, { passive: true });
})();
