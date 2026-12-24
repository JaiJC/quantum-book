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
    /* 21 */
    heat: { s: [["t", "temperature T / θ", 0.02, 2, 0.02, 0.3, 2]],
      c: function (t) { var x = 1 / t; return x > 60 ? 0 : x * x * Math.exp(x) / Math.pow(Math.exp(x) - 1, 2); },
      draw: function (k, v) { var ax = axes(k, 38, 22, k.W - 54, k.H - 64, [0, 2], [0, 1.15], { xl: "temperature T / θ", yl: "heat capacity / 3R", xt: [0, 0.5, 1, 1.5, 2], yt: [0, 0.5, 1] }), me = this; k.line(ax.X(0), ax.Y(1), ax.X(2), ax.Y(1), RED, 1.5, [5, 4]); k.plot(ax, function (t) { return t < 0.016 ? 0 : me.c(t); }, [0, 2], A, 2.5); k.circle(ax.X(v.t), ax.Y(me.c(v.t)), 6, A); },
      read: function (v) { return "quantum: " + f(this.c(v.t)) + "   classical: 1.00"; } },
    /* 22 */
    planck: { s: [["t", "temperature", 2500, 7000, 100, 5000, 0, " K"]],
      draw: function (k, v) { var ax = axes(k, 14, 22, k.W - 28, k.H - 64, [0, 1.5], [0, 1.1], { xl: "frequency (10¹⁵ Hz)", yl: "energy at each frequency", xt: [0, 0.5, 1, 1.5] }), a = 47.992 / (v.t / 1000), n = Math.pow(7, 3) * 1.4214 / Math.pow(47.992, 3), P = function (x) { return x < 0.004 ? 0 : x * x * x / (Math.exp(a * x) - 1) / n; }; k.ctx.fillStyle = "rgba(255,181,71,.12)"; k.ctx.fillRect(ax.X(0.4), 22, ax.X(0.79) - ax.X(0.4), k.H - 64); k.text("visible", (ax.X(0.4) + ax.X(0.79)) / 2, 36, { size: 12 }); k.plot(ax, function (x) { return clip(0, 1.1)(x * x / a / n); }, [0, 1.5], RED, 1.5); k.plot(ax, P, [0, 1.5], A, 2.5); },
      read: function (v) { return "peak at " + f(0.058789 * v.t / 1000 * 1, 2) + " ×10¹⁵ Hz · total grows as T⁴"; } },
    lumps: { s: [["x", "lump size hf / kT", 0.1, 6, 0.1, 1, 1]],
      draw: function (k, v) { var ax = axes(k, 20, 20, k.W - 36, k.H - 60, [0, 8], [0, 1.05], { xl: "energy / kT", xt: [0, 2, 4, 6, 8] }), n; k.plot(ax, function (e) { return Math.exp(-e); }, [0, 8], DIM, 1.5); for (n = 0; n * v.x <= 8; n++) k.line(ax.X(n * v.x), ax.Y(0), ax.X(n * v.x), ax.Y(Math.exp(-n * v.x)), A, 4); },
      read: function (v) { return "average energy = " + f(v.x / (Math.exp(v.x) - 1), 3) + " kT   (classical: 1)"; } },
    /* 23 */
    compton: { s: [["t", "photon angle", 0, 180, 5, 60, 0, "°"], ["e", "photon energy", 20, 1000, 20, 500, 0, " keV"]],
      draw: function (k, v) { var th = v.t * PI / 180, E = v.e, E2 = E / (1 + E / 511 * (1 - Math.cos(th))), sc = Math.min(k.W * 0.42, k.H * 0.8) / E, x0 = k.W * 0.47, y0 = k.H * 0.5, px = E - E2 * Math.cos(th), py = -E2 * Math.sin(th); arrow(k, x0 - E * sc, y0, x0 - 8, y0, INK); k.circle(x0, y0, 5, INK); arrow(k, x0, y0, x0 + E2 * sc * Math.cos(th), y0 - E2 * sc * Math.sin(th), A); if (v.t) arrow(k, x0, y0, x0 + px * sc, y0 - py * sc, RED); k.text("photon in", x0 - E * sc * 0.6, y0 - 12, { size: 12 }); k.text("photon out", k.W - 8, 20, { size: 12, color: A, align: "right" }); k.text("electron", k.W - 8, k.H - 12, { size: 12, color: RED, align: "right" }); },
      read: function (v) { var E2 = v.e / (1 + v.e / 511 * (1 - Math.cos(v.t * PI / 180))); return "photon keeps " + f(E2, 0) + " keV · electron gets " + f(v.e - E2, 0) + " keV"; } },
    /* 24 */
    ring: { s: [["n", "wavelengths round the orbit", 1, 8, 0.1, 3.4, 1]],
      draw: function (k, v) { var R = Math.min(k.W, k.H) * 0.33, c = k.ctx, ok = Math.abs(v.n - Math.round(v.n)) < 0.02, x0 = k.W / 2, y0 = k.H / 2; k.circle(x0, y0, R, null, "rgba(236,230,218,.25)"); k.circle(x0, y0, 4, RED); c.strokeStyle = ok ? A : DIM; c.lineWidth = 2.5; c.beginPath(); for (var i = 0; i <= 400; i++) { var a = i / 400 * 2 * PI, r = R * (1 + 0.2 * Math.sin(v.n * a)); c[i ? "lineTo" : "moveTo"](x0 + r * Math.cos(a), y0 - r * Math.sin(a)); } c.stroke(); if (!ok) k.circle(x0 + R * (1 + 0.1 * Math.sin(v.n * 2 * PI)), y0, 8, null, RED, 2); },
      read: function (v) { return Math.abs(v.n - Math.round(v.n)) < 0.02 ? "The wave meets itself. Allowed: n = " + Math.round(v.n) : "The ends do not join: not allowed."; } },
    /* 25 */
    slits: { s: [["d", "slit separation / λ", 2, 12, 0.5, 6, 1], ["a", "slit width / λ", 0.2, 4, 0.1, 1.5, 1]],
      draw: function (k, v) { var ax = axes(k, 14, 20, k.W - 28, k.H - 60, [-0.6, 0.6], [0, 1.08], { xl: "sin θ", xt: [-0.5, 0, 0.5] }), env = function (s) { var q = PI * v.a * s; return Math.abs(q) < 1e-6 ? 1 : Math.pow(Math.sin(q) / q, 2); }; k.plot(ax, env, [-0.6, 0.6], DIM, 1.5); k.plot(ax, function (s) { return env(s) * Math.pow(Math.cos(PI * v.d * s), 2); }, [-0.6, 0.6], A, 2, 700); },
      read: function (v) { return "stripes every " + f(1 / v.d, 3) + " in sin θ · envelope first zero at " + f(1 / v.a, 2); } },
    /* 27, 28 */
    basis: { s: [["s", "state direction", 0, 90, 5, 30, 0, "°"], ["b", "tilt of the axes", 0, 90, 5, 0, 0, "°"]],
      draw: function (k, v) { var L = Math.min(k.W, k.H) * 0.4, x0 = k.W / 2, y0 = k.H * 0.55, b = v.b * PI / 180, s = v.s * PI / 180, p = function (a, r) { return [x0 + L * r * Math.cos(a), y0 - L * r * Math.sin(a)]; }, e1 = p(b, 1), e2 = p(b + PI / 2, 1), st = p(s, 1), c1 = Math.cos(s - b), c2 = Math.sin(s - b), q1 = p(b, c1), q2 = p(b + PI / 2, c2); arrow(k, x0, y0, e1[0], e1[1], DIM, 1.5); arrow(k, x0, y0, e2[0], e2[1], DIM, 1.5); k.line(st[0], st[1], q1[0], q1[1], DIM, 1, [4, 4]); k.line(st[0], st[1], q2[0], q2[1], DIM, 1, [4, 4]); k.line(x0, y0, q1[0], q1[1], RED, 4); k.line(x0, y0, q2[0], q2[1], RED, 4); arrow(k, x0, y0, st[0], st[1], A, 3); },
      read: function (v) { var c = Math.cos((v.s - v.b) * PI / 180); return "probabilities " + f(c * c, 3) + " + " + f(1 - c * c, 3) + " = 1"; } },
    build: { s: [["n", "number of pieces", 1, 25, 1, 1, 0]],
      draw: function (k, v) { var ax = axes(k, 20, 20, k.W - 36, k.H - 60, [0, 1], [-0.1, 1.35], { xl: "x / L", xt: [0, 0.5, 1] }); k.line(ax.X(0), ax.Y(1), ax.X(1), ax.Y(1), DIM, 1.5); k.plot(ax, function (x) { var s = 0; for (var j = 0; j < v.n; j++) { var m = 2 * j + 1; s += 4 / PI / m * Math.sin(m * PI * x); } return s; }, [0, 1], A, 2, 500); },
      read: function (v) { var s = 0; for (var j = 0; j < v.n; j++) s += 8 / PI / PI / Math.pow(2 * j + 1, 2); return "probability captured: " + f(100 * s, 1) + "%"; } },
    /* 32 */
    spread: { s: [["w", "starting width", 0.4, 2, 0.1, 0.6, 1], ["t", "time", 0, 6, 0.1, 0, 1]],
      draw: function (k, v) { var w = v.w, sg = function (t) { return w * Math.sqrt(1 + Math.pow(t / (2 * w * w), 2)); }, g = function (t) { return function (x) { var s = sg(t); return Math.exp(-x * x / 2 / s / s) / s; }; }, ax = axes(k, 14, 20, k.W - 28, k.H - 60, [-12, 12], [0, 2.6], { xl: "x", xt: [-10, -5, 0, 5, 10] }); k.plot(ax, g(0), [-12, 12], DIM, 1.5); shade(k, ax, g(v.t), -12, 12, "rgba(255,181,71,.2)"); k.plot(ax, g(v.t), [-12, 12], A, 2.5); },
      read: function (v) { return "width " + f(v.w * Math.sqrt(1 + Math.pow(v.t / (2 * v.w * v.w), 2))) + " (started at " + f(v.w, 1) + ")"; } },
    /* 35 */
    corr: { s: [["n", "level n", 0, 30, 1, 2, 0]],
      draw: function (k, v) { var n = v.n, a = Math.sqrt(2 * n + 1), R = a + 2, ax = axes(k, 14, 20, k.W - 28, k.H - 60, [-R, R], [0, n ? 2.6 / PI / a * 1.6 : 0.62], { xl: "x" }), top = n ? 2.6 / PI / a * 1.6 : 0.62; k.plot(ax, function (x) { return Math.min(top, Math.pow(herm(n, x), 2)); }, [-R, R], A, 1.8, 900); k.plot(ax, function (x) { return Math.abs(x) >= a ? NaN : clip(0, top)(1 / PI / Math.sqrt(a * a - x * x)); }, [-a * 0.9995, a * 0.9995], INK, 1.5, 500); k.line(ax.X(-a), ax.Y(0), ax.X(-a), 20, RED, 1, [3, 4]); k.line(ax.X(a), ax.Y(0), ax.X(a), 20, RED, 1, [3, 4]); },
      read: function () { return "amber: quantum · white: classical · red: classical turning points"; } },
    /* 37 */
    ylm: { s: [["l", "ℓ", 0, 4, 1, 2, 0], ["m", "m (up to ℓ)", 0, 4, 1, 0, 0]],
      P: function (l, m, x) { var p = 1, i, s = Math.sqrt(1 - x * x); for (i = 1; i <= m; i++) p *= (2 * i - 1) * s; if (l === m) return p; var q = x * (2 * m + 1) * p, t; for (i = m + 2; i <= l; i++) { t = (x * (2 * i - 1) * q - (i + m - 1) * p) / (i - m); p = q; q = t; } return q; },
      draw: function (k, v) { var l = v.l, m = Math.min(v.m, l), mx = 0, i, me = this, c = k.ctx, R = Math.min(k.W, k.H) * 0.44, x0 = k.W / 2, y0 = k.H / 2; for (i = 0; i <= 200; i++) mx = Math.max(mx, Math.abs(me.P(l, m, Math.cos(i / 200 * PI)))); k.line(x0, 8, x0, k.H - 8, "rgba(236,230,218,.25)", 1, [3, 4]); [1, -1].forEach(function (sd) { c.beginPath(); for (i = 0; i <= 300; i++) { var th = i / 300 * PI, r = R * Math.pow(me.P(l, m, Math.cos(th)) / mx, 2); c[i ? "lineTo" : "moveTo"](x0 + sd * r * Math.sin(th), y0 - r * Math.cos(th)); } c.fillStyle = "rgba(255,181,71,.25)"; c.fill(); c.strokeStyle = A; c.lineWidth = 2; c.stroke(); }); k.text("z", x0 + 12, 18); },
      read: function (v) { var m = Math.min(v.m, v.l); return "ℓ = " + v.l + ", m = " + m + " · cones where it is never found: " + (v.l - m); } },
    /* 39 */
    cone: { s: [["d", "2j", 1, 6, 1, 2, 0]],
      draw: function (k, v) { var j = v.d / 2, L = Math.sqrt(j * (j + 1)), R = k.H * 0.43, x0 = k.W * 0.42, y0 = k.H / 2, m; k.line(x0, 6, x0, k.H - 6, "rgba(236,230,218,.3)"); k.circle(x0, y0, R, null, "rgba(236,230,218,.12)"); for (m = -j; m <= j; m++) { var y = R * m / L, x = Math.sqrt(R * R - y * y); arrow(k, x0, y0, x0 + x, y0 - y, A, 2); k.line(x0, y0 - y, x0 + x, y0 - y, DIM, 1, [3, 4]); k.text((m > 0 ? "+" : m < 0 ? "−" : "") + (v.d % 2 ? Math.abs(m * 2) + "/2" : Math.abs(m)), x0 - 18, y0 - y + 4, { size: 12, color: INK }); } },
      read: function (v) { var j = v.d / 2; return "j = " + (v.d % 2 ? v.d + "/2" : j) + " · " + (v.d + 1) + " steps · arrow length " + f(Math.sqrt(j * (j + 1))) + " ħ, tallest shadow " + f(j, 1) + " ħ"; } },
    /* 40 */
    rabi: { s: [["d", "mistuning Δ / Ω", 0, 3, 0.1, 0, 1]],
      draw: function (k, v) { var ax = axes(k, 34, 22, k.W - 48, k.H - 62, [0, 3], [0, 1.05], { xl: "time × Ω / 2π", yl: "chance of flipping", xt: [0, 1, 2, 3], yt: [0, 0.5, 1] }), g = Math.sqrt(1 + v.d * v.d), F = function (d) { var q = Math.sqrt(1 + d * d); return function (t) { return Math.pow(Math.sin(q * PI * t) / q, 2); }; }; k.plot(ax, F(0), [0, 3], "rgba(236,230,218,.2)", 1.5); k.plot(ax, F(v.d), [0, 3], A, 2.5); void g; },
      read: function (v) { return "most it can flip: " + f(100 / (1 + v.d * v.d), 0) + "% · " + f(Math.sqrt(1 + v.d * v.d)) + "× faster"; } },
    /* 41 */
    combine: { s: [["a", "2j₁", 1, 4, 1, 2, 0], ["b", "2j₂", 1, 4, 1, 1, 0]],
      draw: function (k, v) { var a = v.a, b = v.b, M, n, i, T = a + b, w = Math.min(46, (k.W - 30) / (T + 1)), x0 = k.W / 2 - w * T / 2, y0 = k.H - 34, h = Math.min(34, (k.H - 60) / (Math.min(a, b) + 1)); var pal = [A, INK, RED, "#b98a3a", "#8f887b"]; for (i = 0; i <= T; i++) { M = 2 * i - T; n = 0; for (var p = -a; p <= a; p += 2) if (Math.abs(M - p) <= b && (M - p + b) % 2 === 0) n++; for (var q = 0; q < n; q++) k.rr(x0 + i * w - w * 0.36, y0 - (q + 1) * h + 3, w * 0.72, h - 6, 4, pal[q]); k.text(T % 2 ? (M < 0 ? "−" : "") + Math.abs(M) + "/2" : f(M / 2, 0), x0 + i * w, y0 + 17, { size: 11 }); } k.text("total M", k.W / 2, k.H - 2, { size: 12 }); },
      read: function (v) { var o = []; for (var J = v.a + v.b; J >= Math.abs(v.a - v.b); J -= 2) o.push(J % 2 ? J + "/2" : J / 2); return (v.a + 1) + " × " + (v.b + 1) + " = " + (v.a + 1) * (v.b + 1) + " states → J = " + o.join(", "); } },
    /* 42 */
    landau: { s: [["b", "magnetic field", 0.2, 4, 0.1, 1.5, 1], ["n", "level n", 0, 4, 1, 1, 0]],
      draw: function (k, v) { var R = Math.sqrt((2 * v.n + 1) / v.b) * Math.min(k.W * 0.5, k.H) * 0.147, x0 = k.W * 0.27, i; k.circle(x0, k.H / 2, R, "rgba(255,181,71,.15)", A, 2.5); k.circle(x0, k.H / 2, 2.5, INK); var ax = axes(k, k.W * 0.6, 22, k.W * 0.36, k.H - 62, [0, 4], [0, 18.5], { xl: "field B", yl: "energy", xt: [0, 2, 4] }); for (i = 0; i < 5; i++) k.line(ax.X(0), ax.Y(0), ax.X(4), ax.Y(4 * (i + 0.5)), i === v.n ? A : DIM, i === v.n ? 2.5 : 1.2); k.circle(ax.X(v.b), ax.Y(v.b * (v.n + 0.5)), 5, A); },
      read: function (v) { return "orbit traps " + v.n + ".5 flux quanta (h/e), whatever the field"; } },
    /* 43 */
    swap: { s: [["s", "0 = bosons, 1 = fermions", 0, 1, 1, 1, 0], ["m", "second level", 2, 4, 1, 2, 0]],
      draw: function (k, v) { var N = 60, S = Math.min(k.W - 40, k.H - 34), x0 = (k.W - S) / 2, y0 = 6, i, j, h = S / N, c = k.ctx, sg = v.s ? -1 : 1, F = function (n, x) { return Math.sin(n * PI * x); }; for (i = 0; i < N; i++) for (j = 0; j < N; j++) { var a = (i + 0.5) / N, b = (j + 0.5) / N, p = F(1, a) * F(v.m, b) + sg * F(v.m, a) * F(1, b); c.fillStyle = "rgba(255,181,71," + Math.min(1, p * p / 2.6).toFixed(3) + ")"; c.fillRect(x0 + i * h, y0 + S - (j + 1) * h, h + 0.6, h + 0.6); } c.strokeStyle = DIM; c.lineWidth = 1; c.strokeRect(x0, y0, S, S); k.line(x0, y0 + S, x0 + S, y0, DIM, 1, [4, 4]); k.text("particle 1", k.W / 2, k.H - 8, { size: 12 }); c.save(); c.translate(x0 - 8, y0 + S / 2); c.rotate(-PI / 2); k.text("particle 2", 0, 0, { size: 12 }); c.restore(); },
      read: function (v) { return v.s ? "Fermions: always dark on the diagonal. Never in the same place." : "Bosons: brightest on the diagonal. They bunch."; } },
    /* 44 */
    avoid: { s: [["v", "coupling V", 0, 2, 0.1, 0.5, 1], ["d", "half gap δ", -4, 4, 0.1, 2, 1]],
      draw: function (k, v) { var ax = axes(k, 20, 20, k.W - 36, k.H - 60, [-4, 4], [-5, 5], { xl: "half gap δ", xt: [-4, -2, 0, 2, 4] }), E = function (s) { return function (d) { return s * Math.sqrt(d * d + v.v * v.v); }; }; k.line(ax.X(-4), ax.Y(-4), ax.X(4), ax.Y(4), DIM, 1, [4, 4]); k.line(ax.X(-4), ax.Y(4), ax.X(4), ax.Y(-4), DIM, 1, [4, 4]); k.plot(ax, E(1), [-4, 4], A, 2.5); k.plot(ax, E(-1), [-4, 4], INK, 2.5); [1, -1].forEach(function (s) { k.circle(ax.X(v.d), ax.Y(E(s)(v.d)), 5, s > 0 ? A : INK); }); },
      read: function (v) { var d = Math.abs(v.d), e = Math.sqrt(d * d + v.v * v.v); return "exact " + f(e, 3) + (d > 0.05 ? " · second-order formula " + f(d + v.v * v.v / 2 / d, 3) : " · second-order formula fails here"); } },
    /* 45 */
    sinc: { s: [["t", "time", 0.5, 6, 0.1, 3, 1]],
      draw: function (k, v) { var ax = axes(k, 14, 20, k.W - 28, k.H - 60, [-10, 10], [0, 37], { xl: "mismatch in frequency Δ", xt: [-10, -5, 0, 5, 10] }), g = function (d) { return Math.abs(d) < 1e-6 ? v.t * v.t : Math.pow(Math.sin(d * v.t / 2) / (d / 2), 2); }; shade(k, ax, g, -10, 10, "rgba(255,181,71,.25)"); k.plot(ax, g, [-10, 10], A, 2, 700); },
      read: function (v) { return "height t² = " + f(v.t * v.t, 1) + " · width about 2π/t = " + f(2 * PI / v.t, 1) + " · area 2πt = " + f(2 * PI * v.t, 1); } },
    /* 46 */
    helium: { s: [["z", "effective charge Z", 1, 2.4, 0.01, 2, 2]],
      draw: function (k, v) { var ax = axes(k, 46, 22, k.W - 60, k.H - 64, [1, 2.4], [-82, -60], { xl: "effective charge Z", yl: "energy (eV)", xt: [1, 1.5, 2], yt: [-80, -70, -60] }), E = function (z) { return 27.2114 * (z * z - 27 / 8 * z); }; k.line(ax.X(1), ax.Y(-79.005), ax.X(2.4), ax.Y(-79.005), RED, 1.5, [5, 4]); k.text("measured", ax.X(2.38), ax.Y(-79.005) + 15, { color: RED, size: 12, align: "right" }); k.plot(ax, E, [1, 2.4], A, 2.5); k.circle(ax.X(v.z), ax.Y(E(v.z)), 6, A); },
      read: function (v) { return "E = " + f(27.2114 * (v.z * v.z - 27 / 8 * v.z), 1) + " eV · never below −79.0"; } },
    /* 47 */
    action: { s: [["e", "energy E / ħω", 0.1, 6, 0.1, 1.2, 1]],
      draw: function (k, v) { var ax = axes(k, 20, 14, k.W - 36, k.H - 54, [-6, 6], [-4, 4], { xl: "position (momentum upwards)" }), r = Math.sqrt(2 * v.e), n, c = k.ctx, sc = [(k.W - 36) / 12, (k.H - 54) / 8]; function el(q, st, w, fl) { c.beginPath(); c.ellipse(ax.X(0), ax.Y(0), q * sc[0], q * sc[1], 0, 0, 2 * PI); if (fl) { c.fillStyle = fl; c.fill(); } c.strokeStyle = st; c.lineWidth = w; c.stroke(); } for (n = 0; n < 6; n++) el(Math.sqrt(2 * n + 1), "rgba(236,230,218,.25)", 1); var ok = Math.abs(v.e - 0.5 - Math.round(v.e - 0.5)) < 0.03; el(r, ok ? A : RED, 2.5, ok ? "rgba(255,181,71,.2)" : "rgba(224,115,90,.12)"); },
      read: function (v) { var q = v.e - 0.5, ok = Math.abs(q - Math.round(q)) < 0.03; return "loop area = " + f(v.e, 1) + " h · " + (ok ? "allowed: n = " + Math.round(q) : "not a whole number plus ½"); } },
    /* 48 */
    pshift: { s: [["d", "phase shift δ", -90, 90, 5, 40, 0, "°"]],
      draw: function (k, v) { var ax = axes(k, 14, 16, k.W - 28, k.H - 56, [0, 20], [-1.3, 1.3], { zeroY: true, xl: "distance × k", xt: [0, 5, 10, 15, 20] }), d = v.d * PI / 180; k.rr(ax.X(0), 16, ax.X(2) - ax.X(0), k.H - 56, 0, "rgba(224,115,90,.2)"); k.text("target", (ax.X(0) + ax.X(2)) / 2, 30, { size: 11 }); k.plot(ax, function (x) { return Math.sin(x); }, [0, 20], DIM, 1.5); k.plot(ax, function (x) { return Math.sin(x + d); }, [2, 20], A, 2.5); },
      read: function (v) { return "sin²δ = " + f(Math.pow(Math.sin(v.d * PI / 180), 2)) + " of the largest possible scattering · " + (v.d > 0 ? "pulled in: attraction" : v.d < 0 ? "pushed out: repulsion" : "no effect"); } },
    /* 49 */
    mix: { s: [["p", "share of first state", 0, 1, 0.05, 0.5, 2], ["a", "angle between arrows", 0, 180, 5, 120, 0, "°"]],
      draw: function (k, v) { var R = k.H * 0.4, x0 = k.W / 2, y0 = k.H / 2, a = v.a * PI / 180, A1 = [0, 1], A2 = [Math.sin(a), Math.cos(a)], m = [v.p * A1[0] + (1 - v.p) * A2[0], v.p + (1 - v.p) * A2[1]]; k.circle(x0, y0, R, null, DIM); k.line(x0 + R * A1[0], y0 - R * A1[1], x0 + R * A2[0], y0 - R * A2[1], "rgba(236,230,218,.3)", 1, [4, 4]); arrow(k, x0, y0, x0, y0 - R, DIM); arrow(k, x0, y0, x0 + R * A2[0], y0 - R * A2[1], DIM); if (Math.hypot(m[0], m[1]) > 0.04) arrow(k, x0, y0, x0 + R * m[0], y0 - R * m[1], A, 3); k.circle(x0 + R * m[0], y0 - R * m[1], 5, A); },
      read: function (v) { var a = v.a * PI / 180, r2 = v.p * v.p + (1 - v.p) * (1 - v.p) + 2 * v.p * (1 - v.p) * Math.cos(a); return "arrow length " + f(Math.sqrt(Math.max(0, r2))) + " · purity " + f((1 + r2) / 2); } },
    /* 50 */
    ent: { s: [["t", "angle θ", 0, 90, 5, 20, 0, "°"]],
      draw: function (k, v) { var c2 = Math.pow(Math.cos(v.t * PI / 180), 2), ax = axes(k, 34, 22, k.W - 48, k.H - 62, [0, 90], [0, 1.08], { xl: "angle θ (degrees)", yl: "entanglement (bits)", xt: [0, 45, 90], yt: [0, 0.5, 1] }), H = function (p) { return p < 1e-9 || p > 1 - 1e-9 ? 0 : -(p * Math.log(p) + (1 - p) * Math.log(1 - p)) / Math.LN2; }; k.plot(ax, function (t) { return H(Math.pow(Math.cos(t * PI / 180), 2)); }, [0, 90], A, 2.5); k.circle(ax.X(v.t), ax.Y(H(c2)), 6, A); this.H = H; },
      read: function (v) { var p = Math.pow(Math.cos(v.t * PI / 180), 2), H = p < 1e-9 || p > 1 - 1e-9 ? 0 : -(p * Math.log(p) + (1 - p) * Math.log(1 - p)) / Math.LN2; return "weights " + f(p) + " and " + f(1 - p) + " · " + f(H) + " bits"; } },
    /* 51 */
    chsh: { s: [["t", "spacing θ", 0, 90, 1, 20, 0, "°"]],
      S: function (t) { t *= PI / 180; return 3 * Math.cos(t) - Math.cos(3 * t); },
      draw: function (k, v) { var ax = axes(k, 34, 22, k.W - 48, k.H - 62, [0, 90], [-0.2, 3.1], { xl: "spacing θ (degrees)", yl: "S", xt: [0, 45, 90], yt: [0, 1, 2, 3] }), me = this; k.line(ax.X(0), ax.Y(2), ax.X(90), ax.Y(2), RED, 1.5, [5, 4]); k.text("limit for shared plans", ax.X(2), ax.Y(2) + 16, { color: RED, size: 12, align: "left" }); k.plot(ax, function (t) { return me.S(t); }, [0, 90], A, 2.5); k.circle(ax.X(v.t), ax.Y(me.S(v.t)), 6, A); },
      read: function (v) { var s = this.S(v.t); return "S = " + f(s, 3) + (s > 2 ? " · beats every shared plan" : " · a shared plan could do this"); } },
    /* 52 */
    decoh: { s: [["e", "turn per particle ε", 2, 60, 1, 10, 0, "°"]],
      draw: function (k, v) { var ax = axes(k, 34, 22, k.W - 48, k.H - 62, [0, 400], [0, 1.05], { xl: "particles in the environment", yl: "coherence left", xt: [0, 100, 200, 300, 400], yt: [0, 0.5, 1] }), c = Math.cos(v.e * PI / 360); k.plot(ax, function (n) { return Math.pow(c, n); }, [0, 400], A, 2.5); },
      read: function (v) { return "one particle keeps " + (100 * Math.cos(v.e * PI / 360)).toFixed(2) + "% · half gone after " + Math.round(Math.log(0.5) / Math.log(Math.cos(v.e * PI / 360))) + " particles"; } },
    /* 53 */
    cornu: { s: [["r", "include paths out to", 0.2, 6, 0.1, 2, 1]],
      draw: function (k, v) { var n = 600, x = 0, y = 0, i, P = [], c = k.ctx, d = 2 * v.r / n; for (i = 0; i <= n; i++) { P.push([x, y]); var s = -v.r + (i + 0.5) * d; x += Math.cos(s * s) * d; y += Math.sin(s * s) * d; } var sc = Math.min(k.W / 3.6, k.H / 3.4), ox = k.W / 2 - sc * x / 2, oy = k.H / 2 + sc * y / 2; c.strokeStyle = INK; c.lineWidth = 1.5; c.beginPath(); P.forEach(function (p, j) { c[j ? "lineTo" : "moveTo"](ox + sc * p[0], oy - sc * p[1]); }); c.stroke(); arrow(k, ox, oy, ox + sc * x, oy - sc * y, A, 3); this.L = Math.hypot(x, y); },
      read: function () { return "length of total: " + f(this.L || 0) + "   (all paths: " + f(Math.sqrt(PI)) + ")"; } },
    /* 54 */
    grw: { s: [["n", "log₁₀ of nucleons", 0, 27, 1, 3, 0]],
      draw: function (k, v) { var ax = axes(k, 44, 22, k.W - 58, k.H - 62, [0, 27], [-12, 18], { xl: "log₁₀ (number of nucleons)", yl: "log₁₀ (seconds to collapse)", xt: [0, 9, 18, 27], yt: [-10, 0, 10] }); k.line(ax.X(0), ax.Y(17.64), ax.X(27), ax.Y(17.64), DIM, 1, [4, 4]); k.text("age of the universe", ax.X(26.5), ax.Y(17.64) + 15, { size: 12, align: "right" }); k.line(ax.X(0), ax.Y(-1), ax.X(27), ax.Y(-1), DIM, 1, [4, 4]); k.text("a blink", ax.X(1), ax.Y(-1) + 15, { size: 12, align: "left" }); k.plot(ax, function (n) { return 16 - n; }, [0, 27], A, 2.5); k.circle(ax.X(v.n), ax.Y(16 - v.n), 6, A); },
      read: function (v) { return "average wait: 10^" + (16 - v.n) + " seconds"; } },
    /* 55 */
    confine: { s: [["d", "squeeze to Δx", 30, 600, 5, 300, 0, " fm"]],
      E: function (d) { var p = 197.327 / 2 / d; return (Math.sqrt(p * p + 0.511 * 0.511) - 0.511) / 0.511; },
      draw: function (k, v) { var ax = axes(k, 34, 22, k.W - 48, k.H - 62, [0, 600], [0, 5], { xl: "size of the region (fm)", yl: "energy cost / mc²", xt: [0, 200, 400, 600], yt: [0, 1, 2, 3, 4, 5] }), me = this, y = me.E(v.d); k.line(ax.X(0), ax.Y(2), ax.X(600), ax.Y(2), RED, 1.5, [5, 4]); k.text("enough to make a new pair", ax.X(590), ax.Y(2) - 9, { color: RED, size: 12, align: "right" }); k.line(ax.X(386), ax.Y(0), ax.X(386), ax.Y(1.5), DIM, 1, [3, 4]); k.text("ħ/mc", ax.X(386), ax.Y(1.5) - 7, { size: 12 }); k.plot(ax, function (d) { return d < 5 ? NaN : clip(0, 5)(me.E(d)); }, [5, 600], A, 2.5, 500); if (y <= 5) k.circle(ax.X(v.d), ax.Y(y), 6, A); },
      read: function (v) { var e = this.E(v.d); return "costs " + f(e) + " mc²" + (e > 2 ? " · you may find three particles, not one" : ""); } },
    /* 56 */
    yukawa: { s: [["m", "mass of the carrier", 0, 600, 20, 140, 0, " MeV"]],
      draw: function (k, v) { var ax = axes(k, 20, 14, k.W - 36, k.H - 54, [0, 4], [-3, 0.2], { xl: "distance (fm)", xt: [0, 1, 2, 3, 4] }), g = function (m) { return function (r) { return r < 0.05 ? NaN : clip(-3, 0.2)(-Math.exp(-m * r / 197.327) / r); }; }; k.line(ax.X(0), ax.Y(0), ax.X(4), ax.Y(0), DIM, 1); k.plot(ax, g(0), [0.05, 4], DIM, 1.5, 500); k.plot(ax, g(v.m), [0.05, 4], A, 2.5, 500); var R = v.m ? 197.327 / v.m : 9; if (R <= 4) { k.line(ax.X(R), ax.Y(-3), ax.X(R), ax.Y(0), RED, 1, [4, 4]); k.text("range", ax.X(R) + (R > 3.2 ? -6 : 6), ax.Y(-2.75), { color: RED, size: 12, align: R > 3.2 ? "right" : "left" }); } },
      read: function (v) { return v.m ? "range ħc/m = " + f(197.327 / v.m) + " fm" : "no mass: the force reaches for ever, like electricity"; } },
    /* 57 */
    spinor: { s: [["p", "momentum p / m", 0, 4, 0.1, 1, 1]],
      draw: function (k, v) { var w = k.W * 0.55, ax = axes(k, 20, 20, w, k.H - 60, [0, 4], [-4.4, 4.4], { zeroY: true, xl: "momentum p / m", xt: [0, 2, 4] }), E = Math.sqrt(1 + v.p * v.p), s = v.p / (E + 1), c = 1 / (1 + s * s), x0 = w + 48, bw = Math.min(34, (k.W - x0 - 14) / 2 - 6), H = k.H - 96, yb = k.H - 42; k.plot(ax, function (p) { return Math.sqrt(1 + p * p); }, [0, 4], A, 2.5); k.plot(ax, function (p) { return -Math.sqrt(1 + p * p); }, [0, 4], RED, 2); k.circle(ax.X(v.p), ax.Y(E), 6, A); k.text("energy", 26, 14, { size: 12, align: "left" }); k.rr(x0, yb - H * c, bw, H * c, 3, A); k.rr(x0 + bw + 12, yb - H * (1 - c), bw, Math.max(1, H * (1 - c)), 3, RED); k.line(x0 - 6, yb, x0 + 2 * bw + 18, yb, DIM, 1); k.text("upper", x0 + bw / 2, yb + 16, { size: 11 }); k.text("lower", x0 + bw * 1.5 + 12, yb + 16, { size: 11 }); },
      read: function (v) { var E = Math.sqrt(1 + v.p * v.p), s = v.p / (E + 1); return "speed " + f(v.p / E) + " c · lower pair holds " + f(100 * s * s / (1 + s * s), 0) + "% of the state"; } },
    /* 58 */
    chain: { s: [["k", "wavenumber ka / π", 0, 1, 0.02, 0.2, 2], ["w", "ground springs ω₀", 0, 2, 0.1, 0.6, 1]],
      draw: function (k, v) { var N = 21, i, y0 = 34, K = v.k * PI, px, dx = (k.W - 28) / (N - 1); for (i = 0; i < N; i++) { var y = y0 - 16 * Math.cos(K * i), x = 14 + i * dx; if (i) k.line(px[0], px[1], x, y, DIM, 1); px = [x, y]; } for (i = 0; i < N; i++) k.circle(14 + i * dx, y0 - 16 * Math.cos(K * i), 3.5, INK); var ax = axes(k, 20, 74, k.W - 36, k.H - 112, [0, 1], [0, 3.8], { xl: "ka / π", yl: "frequency", xt: [0, 0.5, 1] }), g = function (q) { return Math.sqrt(v.w * v.w + 4 * Math.pow(Math.sin(q * PI / 2), 2)); }; k.plot(ax, function (q) { return clip(0, 3.8)(Math.sqrt(v.w * v.w + q * q * PI * PI)); }, [0, 1], DIM, 1.5); k.plot(ax, g, [0, 1], A, 2.5); k.circle(ax.X(v.k), ax.Y(g(v.k)), 6, A); },
      read: function (v) { var b = Math.sqrt(v.w * v.w + 4 * Math.pow(Math.sin(v.k * PI / 2), 2)), c = Math.sqrt(v.w * v.w + v.k * v.k * PI * PI); return "beads " + f(b) + " · smooth field " + f(c) + (v.k <= 0.2 ? " · nearly the same" : ""); } },
    /* 59 */
    bowl: { s: [["e", "squash ε", 0, 1, 0.05, 0.3, 2], ["t", "time", 0, 30, 0.5, 12, 1]],
      st: function (e, t) { var w = Math.sqrt(1 + e), x = Math.cos(w * t), y = 0.8 * Math.sin(t), u = -w * Math.sin(w * t), z = 0.8 * Math.cos(t); return { x: x, y: y, L: x * z - y * u, E: 0.5 * (u * u + z * z + (1 + e) * x * x + y * y) }; },
      draw: function (k, v) { var me = this, R = Math.min(k.W * 0.19, k.H * 0.34), x0 = R + 14, y0 = k.H * 0.45, c = k.ctx, i, s; c.strokeStyle = DIM; c.lineWidth = 1.2; c.beginPath(); for (i = 0; i <= 600; i++) { s = me.st(v.e, v.t * i / 600); c[i ? "lineTo" : "moveTo"](x0 + R * s.x, y0 - R * s.y); } c.stroke(); s = me.st(v.e, v.t); k.circle(x0, y0, 2.5, DIM); k.circle(x0 + R * s.x, y0 - R * s.y, 6, A); var ax = axes(k, 2 * R + 48, 22, k.W - 2 * R - 62, k.H - 62, [0, 30], [-1.2, 1.5], { zeroY: true, xl: "time", xt: [0, 15, 30] }); k.plot(ax, function (t) { return me.st(v.e, t).E; }, [0, 30], INK, 1.8); k.plot(ax, function (t) { return me.st(v.e, t).L; }, [0, 30], A, 2.2, 500); k.circle(ax.X(v.t), ax.Y(s.L), 5, A); },
      read: function (v) { var s = this.st(v.e, v.t); return "energy (white) " + f(s.E) + " · angular momentum (amber) " + f(s.L) + (v.e ? "" : " · both constant"); } },
    /* 60 */
    lightcone: { s: [["t", "time between the two events", 0.5, 8, 0.1, 4, 1], ["m", "mass", 0, 3, 0.1, 1, 1]],
      J: function (z) { var s = 0, n = 60, i; for (i = 0; i < n; i++) s += Math.cos(z * Math.sin((i + 0.5) / n * PI)); return s / n; },
      draw: function (k, v) { var me = this, ax = axes(k, 20, 20, k.W - 36, k.H - 60, [-10, 10], [-0.35, 0.62], { zeroY: true, xl: "distance between them", xt: [-10, -5, 0, 5, 10] }); k.ctx.fillStyle = "rgba(255,181,71,.09)"; k.ctx.fillRect(ax.X(-v.t), 20, ax.X(v.t) - ax.X(-v.t), k.H - 60); k.text("light can reach", ax.X(0), 34, { size: 12 }); k.line(ax.X(-10), ax.Y(0), ax.X(-v.t), ax.Y(0), A, 2.5); k.line(ax.X(v.t), ax.Y(0), ax.X(10), ax.Y(0), A, 2.5); [-1, 1].forEach(function (s) { k.line(ax.X(s * v.t), ax.Y(0), ax.X(s * v.t), ax.Y(0.5), A, 2.5); }); k.plot(ax, function (x) { return 0.5 * me.J(v.m * Math.sqrt(Math.max(0, v.t * v.t - x * x))); }, [-v.t, v.t], A, 2.5, 400); },
      read: function (v) { return "beyond " + f(v.t, 1) + ": exactly zero. No influence."; } },
    /* 61 */
    crowd: { s: [["n", "quanta N", 1, 20, 1, 6, 0]],
      B: function (n, j) { var b = 1, i; for (i = 0; i < j; i++) b = b * (n - i) / (i + 1); return b / Math.pow(2, n); },
      draw: function (k, v) { var n = v.n, w = (k.W - 40) / (n + 1), H = k.H - 74, j, m = Math.max(this.B(n, Math.floor(n / 2)), 1 / (n + 1)), y0 = k.H - 44, st = n > 10 ? 5 : n > 6 ? 2 : 1; for (j = 0; j <= n; j++) { var x = 20 + j * w; k.rr(x + w * 0.1, y0 - H * this.B(n, j) / m, w * 0.36, Math.max(1, H * this.B(n, j) / m), 2, DIM); k.rr(x + w * 0.52, y0 - H / (n + 1) / m, w * 0.36, H / (n + 1) / m, 2, A); if (j % st === 0) k.text(String(j), x + w / 2, y0 + 15, { size: 12 }); } k.line(16, y0, k.W - 16, y0, DIM, 1); k.text("number in the left box", k.W / 2, k.H - 10, { size: 12 }); },
      read: function (v) { return "all in one box: named " + f(200 * this.B(v.n, 0), 2) + "% · bosons " + f(200 / (v.n + 1), 0) + "%"; } },
    /* 62 */
    dyson: { s: [["t", "strength of the push θ", 0, 4, 0.1, 1.5, 1], ["n", "orders kept", 1, 14, 1, 3, 0]],
      sum: function (t, n) { var x = 1, y = 0, m = 1, i, P = [[0, 0], [1, 0]]; for (i = 1; i <= n; i++) { m *= t / i; x += m * [1, 0, -1, 0][i % 4]; y += m * [0, -1, 0, 1][i % 4]; P.push([x, y]); } return P; },
      draw: function (k, v) { var P = this.sum(v.t, v.n), big = 1.4, i; P.forEach(function (p) { big = Math.max(big, Math.abs(p[0]) + 0.3, Math.abs(p[1]) + 0.3); }); var R = Math.min(k.W, k.H) * 0.47 / big, X = function (x) { return k.W / 2 + R * x; }, Y = function (y) { return k.H / 2 - R * y; }, c = k.ctx; c.strokeStyle = DIM; c.lineWidth = 1.5; c.beginPath(); c.arc(X(0), Y(0), R, 0, 2 * PI); c.stroke(); k.circle(X(Math.cos(v.t)), Y(-Math.sin(v.t)), 6, INK); for (i = 1; i < P.length; i++) { k.line(X(P[i - 1][0]), Y(P[i - 1][1]), X(P[i][0]), Y(P[i][1]), A, 2.5); if (i < P.length - 1) k.circle(X(P[i][0]), Y(P[i][1]), 3, A); } k.circle(X(P[i - 1][0]), Y(P[i - 1][1]), 5.5, RED); },
      read: function (v) { var P = this.sum(v.t, v.n), q = P[P.length - 1], s = q[0] * q[0] + q[1] * q[1]; return "chances add to " + f(s, s > 100 ? 0 : 3) + (Math.abs(s - 1) < 0.002 ? " · on the circle" : " · should be 1"); } },
    /* 63 */
    pairings: { s: [["n", "number of fields", 2, 8, 2, 4, 0], ["i", "which pairing", 0, 1, 0.005, 0, 2]],
      count: function (n) { var c = 1; for (; n > 1; n -= 2) c *= n - 1; return c; },
      pick: function (n, q) { var L = [], out = [], i; for (i = 0; i < n; i++) L.push(i); while (L.length) { var a = L.shift(), m = L.length, r = q % m; q = Math.floor(q / m); out.push([a, L.splice(r, 1)[0]]); } return out; },
      ix: function (v) { var c = this.count(v.n); return Math.min(c - 1, Math.floor(v.i * c)); },
      draw: function (k, v) { var R = Math.min(k.W, k.H) * 0.36, P = function (i) { var a = -PI / 2 + 2 * PI * i / v.n; return [k.W / 2 + R * Math.cos(a), k.H / 2 + R * Math.sin(a)]; }, i; this.pick(v.n, this.ix(v)).forEach(function (p) { var a = P(p[0]), b = P(p[1]); k.line(a[0], a[1], b[0], b[1], A, 3); }); for (i = 0; i < v.n; i++) { var q = P(i); k.circle(q[0], q[1], 7, INK); k.text(String(i + 1), k.W / 2 + (q[0] - k.W / 2) * 1.17, k.H / 2 + (q[1] - k.H / 2) * 1.17 + 4, { size: 14 }); } },
      read: function (v) { return "pairing " + (this.ix(v) + 1) + " of " + this.count(v.n) + ": " + this.pick(v.n, this.ix(v)).map(function (p) { return "(" + (p[0] + 1) + (p[1] + 1) + ")"; }).join(""); } },
    /* 64 */
    exchange: { s: [["m", "messenger mass", 0.1, 3, 0.1, 1, 1]],
      draw: function (k, v) { var w = k.W / 2 - 30, a = axes(k, 18, 26, w, k.H - 70, [0, 5], [0, 1.05], { xl: "momentum passed", xt: [0, 5] }), b = axes(k, k.W / 2 + 16, 26, w, k.H - 70, [0, 5], [-2, 0], { xl: "distance", xt: [0, 5] }); k.text("amplitude", 20, 14, { size: 12, align: "left" }); k.text("potential", k.W / 2 + 18, 14, { size: 12, align: "left" }); k.plot(a, function (q) { return v.m * v.m / (q * q + v.m * v.m); }, [0, 5], A, 2.5); k.line(b.X(0), b.Y(0), b.X(5), b.Y(0), DIM, 1); k.plot(b, function (r) { return r < 0.05 ? NaN : clip(-2, 0)(-Math.exp(-v.m * r) / r); }, [0.05, 5], A, 2.5, 400); if (v.m <= 5) k.line(a.X(v.m), a.Y(0), a.X(v.m), a.Y(0.5), RED, 1.2, [4, 4]); if (1 / v.m <= 5) k.line(b.X(1 / v.m), b.Y(-2), b.X(1 / v.m), b.Y(0), RED, 1.2, [4, 4]); },
      read: function (v) { return "half strength at momentum " + f(v.m, 1) + " · range " + f(1 / v.m); } },
    /* 65 */
    twobody: { s: [["a", "mass 1 / M", 0, 1, 0.02, 0.6, 2], ["b", "mass 2 / M", 0, 1, 0.02, 0.1, 2]],
      p: function (a, b) { if (a + b >= 1) return 0; return Math.sqrt((1 - (a + b) * (a + b)) * (1 - (a - b) * (a - b))) / 2; },
      draw: function (k, v) { var p = this.p(v.a, v.b), y = k.H * 0.34, c = k.W / 2, L = (k.W / 2 - 40) * p / 0.5, me = this; k.circle(c, y, 5, DIM); if (p) { [[-1, v.a, A], [1, v.b, RED]].forEach(function (q) { var x = c + q[0] * L, r = 5 + 14 * q[1]; k.line(c, y, x, y, q[2], 2.5); k.circle(x, y, r, q[2]); }); } else k.text("too heavy: no decay", c, y - 24, { size: 14 }); var ax = axes(k, 26, k.H * 0.56, k.W - 46, k.H * 0.44 - 40, [0, 1], [0, 0.55], { xl: "mass 1 / M", yl: "room to go, p / M", xt: [0, 0.5, 1] }); k.plot(ax, function (a) { return me.p(a, v.b); }, [0, 1], A, 2.5, 400); k.circle(ax.X(v.a), ax.Y(p), 5, A); },
      read: function (v) { var p = this.p(v.a, v.b); return p ? "p = " + f(p, 3) + " M · speeds " + f(p / Math.sqrt(p * p + v.a * v.a)) + " c and " + f(p / Math.sqrt(p * p + v.b * v.b)) + " c" : "forbidden: the products weigh more than the parent"; } },
    /* 66 */
    casimir: { s: [["d", "gap", 10, 1000, 10, 200, 0, " nm"]],
      P: function (d) { return 1.300126e-3 * Math.pow(1000 / d, 4); },
      draw: function (k, v) { var me = this, g = 30 + 90 * v.d / 1000, x0 = 26, y0 = 26, H = k.H - 72, n, i; k.rr(x0 - 8, y0, 8, H, 1, DIM); k.rr(x0 + g, y0, 8, H, 1, DIM); for (n = 1; n <= 3; n++) { var yy = y0 + H * (n - 0.5) / 3, px = null; for (i = 0; i <= 40; i++) { var q = [x0 + g * i / 40, yy - H * 0.11 * Math.sin(n * PI * i / 40)]; if (px) k.line(px[0], px[1], q[0], q[1], A, 1.8); px = q; } } var ax = axes(k, 190, 26, k.W - 206, k.H - 72, [0, 1000], [-3, 6], { xl: "gap (nm)", xt: [0, 500, 1000] }); k.text("pressure", 192, 14, { size: 12, align: "left" }); k.line(ax.X(0), ax.Y(5.006), ax.X(1000), ax.Y(5.006), RED, 1.3, [3, 4]); k.text("air", ax.X(980), ax.Y(5.006) - 8, { color: RED, size: 12, align: "right" }); k.plot(ax, function (d) { return clip(-3, 6)(Math.log10(me.P(d))); }, [7, 1000], A, 2.5, 400); k.circle(ax.X(v.d), ax.Y(Math.log10(me.P(v.d))), 6, A); },
      read: function (v) { var p = this.P(v.d); return "ideal pressure " + (p >= 1000 ? f(p / 1000, 1) + " kPa" : p >= 1 ? f(p, 1) + " Pa" : f(p * 1000, 1) + " mPa"); } },
    /* 67 */
    muons: { s: [["t", "muon angle θ", 0, 180, 2, 50, 0, "°"]],
      draw: function (k, v) { var cx = k.W / 2, cy = k.H * 0.48, R = Math.min(k.W * 0.23, k.H * 0.21), c = k.ctx, P = function (g, col, w) { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); for (var i = 0; i <= 180; i++) { var a = 2 * PI * i / 180, r = R * g(Math.cos(a)); c[i ? "lineTo" : "moveTo"](cx + r * Math.cos(a), cy - r * Math.sin(a)); } c.stroke(); }; k.line(12, cy, k.W - 12, cy, DIM, 1, [4, 5]); k.text("beam", k.W - 14, cy + 16, { size: 12, align: "right" }); P(function (q) { return (1 + q) * (1 + q) / 2; }, RED, 1.5); P(function (q) { return (1 - q) * (1 - q) / 2; }, DIM, 1.5); P(function (q) { return 1 + q * q; }, A, 2.5); var a = v.t * PI / 180, r = R * 2.1; k.line(cx, cy, cx + r * Math.cos(a), cy - r * Math.sin(a), INK, 1.5); k.circle(cx + r * Math.cos(a), cy - r * Math.sin(a), 5, INK); },
      read: function (v) { var q = Math.cos(v.t * PI / 180), p = (1 + q) * (1 + q) / 2, m = (1 - q) * (1 - q) / 2; return "rate " + f(1 + q * q) + " · red dance " + f(100 * p / (p + m), 0) + "%, grey " + f(100 * m / (p + m), 0) + "%"; } },
    /* 68 */
    klein: { s: [["e", "photon energy (powers of ten, keV)", 0, 4, 0.05, 2.7, 2]],
      g: function (e, q) { var P = 1 / (1 + e * (1 - q)); return P * P * (P + 1 / P - 1 + q * q) / 2; },
      draw: function (k, v) { var me = this, e = Math.pow(10, v.e) / 510.999, cx = k.W * 0.5, cy = k.H * 0.5, R = Math.min(k.W * 0.42, k.H * 0.44), c = k.ctx; [[0, DIM, 1.5], [e, A, 2.5]].forEach(function (q) { c.strokeStyle = q[1]; c.lineWidth = q[2]; c.beginPath(); for (var i = 0; i <= 240; i++) { var a = 2 * PI * i / 240, r = R * me.g(q[0], Math.cos(a)); c[i ? "lineTo" : "moveTo"](cx + r * Math.cos(a), cy - r * Math.sin(a)); } c.stroke(); }); k.line(10, cy, cx - 6, cy, INK, 1.2, [5, 4]); k.text("light in", 12, cy - 10, { size: 12, align: "left" }); k.circle(cx, cy, 4, INK); k.circle(cx + R, cy, 5, RED); },
      read: function (v) { var e = Math.pow(10, v.e), E = e / 510.999; return (e < 1000 ? f(e, 0) + " keV" : f(e / 1000, 1) + " MeV") + " · backwards " + f(100 * this.g(E, -1), 1) + "% of straight ahead"; } },
    /* 69 */
    plateau: { s: [["L", "cutoff (powers of ten)", -1, 6, 0.1, 3, 1], ["m", "mass (powers of ten)", -1, 2, 0.1, 0, 1]],
      I: function (L, m) { var r = Math.pow(10, 2 * (L - m)); return 0.5 * (Math.log(1 + r) - r / (1 + r)); },
      draw: function (k, v) { var ax = axes(k, 20, 22, k.W - 36, k.H - 62, [-2, 6], [0, 1.15], { xl: "momentum k (powers of ten)", xt: [-2, 0, 2, 4, 6] }), g = function (x) { var r = Math.pow(10, 2 * (x - v.m)); return r * r / Math.pow(1 + r, 2); }, i, n = 160, c = k.ctx; c.fillStyle = "rgba(255,181,71,.18)"; c.beginPath(); c.moveTo(ax.X(-2), ax.Y(0)); for (i = 0; i <= n; i++) { var x = -2 + (v.L + 2) * i / n; c.lineTo(ax.X(x), ax.Y(g(x))); } c.lineTo(ax.X(v.L), ax.Y(0)); c.fill(); k.text("added by each factor of ten", 22, 12, { size: 12, align: "left" }); k.plot(ax, g, [-2, 6], A, 2.5, 300); k.line(ax.X(v.L), ax.Y(0), ax.X(v.L), ax.Y(1.1), RED, 1.5, [4, 4]); },
      read: function (v) { return "area = " + f(this.I(v.L, v.m)) + (v.L - v.m > 1 ? " · ln(Λ/m) − ½ = " + f((v.L - v.m) * Math.LN10 - 0.5) : ""); } },
    /* 70 */
    lowen: { s: [["n", "terms in the series", 1, 8, 1, 1, 0], ["q", "energy Q / M", 0, 1.6, 0.02, 0.3, 2]],
      S: function (q, n) { var s = 0, i; for (i = 0; i < n; i++) s += Math.pow(-q * q, i); return s; },
      draw: function (k, v) { var me = this, ax = axes(k, 20, 22, k.W - 36, k.H - 62, [0, 1.6], [-0.2, 1.5], { zeroY: true, xl: "Q / M", yl: "strength", xt: [0, 0.5, 1, 1.5] }); k.line(ax.X(1), ax.Y(-0.2), ax.X(1), ax.Y(1.5), DIM, 1, [3, 4]); k.plot(ax, function (q) { return clip(-0.2, 1.5)(me.S(q, v.n)); }, [0, 1.6], DIM, 2, 400); k.plot(ax, function (q) { return 1 / (1 + q * q); }, [0, 1.6], A, 2.5); k.circle(ax.X(v.q), ax.Y(1 / (1 + v.q * v.q)), 6, A); },
      read: function (v) { var a = 1 / (1 + v.q * v.q), e = Math.abs(this.S(v.q, v.n) / a - 1) * 100; return "true " + f(a, 3) + " · series is off by " + (e < 0.01 ? "less than 0.01" : e > 999 ? "over 1000" : f(e, e < 1 ? 2 : 0)) + "%"; } },
    /* 71 */
    rgflow: { s: [["d", "dimensions", 1, 2, 1, 2, 0], ["K", "starting coupling K", 0.05, 0.9, 0.005, 0.32, 3], ["n", "steps", 0, 12, 1, 5, 0]],
      g: function (d, K) { return 0.5 * Math.log(Math.cosh(2 * d * K)); },
      draw: function (k, v) { var me = this, S = Math.min(k.W - 50, k.H - 60), x0 = (k.W - S) / 2 + 8, ax = axes(k, x0, 18, S, S, [0, 1], [0, 1], { xl: "K now", yl: "K next", xt: [0, 0.5, 1], yt: [0.5, 1] }), K = v.K, y = 0, i; k.line(ax.X(0), ax.Y(0), ax.X(1), ax.Y(1), DIM, 1.2); k.plot(ax, function (q) { return clip(0, 1)(me.g(v.d, q)); }, [0, 1], INK, 1.8, 300); for (i = 0; i < v.n && K < 1; i++) { var N = Math.min(1, me.g(v.d, K)); k.line(ax.X(K), ax.Y(y), ax.X(K), ax.Y(N), A, 2); k.line(ax.X(K), ax.Y(N), ax.X(N), ax.Y(N), A, 2); y = N; K = N; } k.circle(ax.X(v.K), ax.Y(0), 5, A); if (v.d === 2) k.circle(ax.X(0.3047), ax.Y(0.3047), 5, RED); },
      read: function (v) { var K = v.K, i; for (i = 0; i < v.n; i++) K = Math.min(50, this.g(v.d, K)); return "after " + v.n + " steps K = " + (K >= 50 ? "very large" : f(K, 3)) + (v.d === 2 ? (Math.abs(v.K - 0.3047) < 0.003 ? " · near the tipping point" : v.K > 0.3047 ? " · heading for a magnet" : " · heading for disorder") : " · a chain always disorders"); } },
    /* 72 */
    muonring: { s: [["n", "turns around the ring", 0, 40, 0.1, 3.1, 1], ["a", "a (in units of 10⁻³)", 0, 2, 0.01, 1.17, 2]],
      draw: function (k, v) { var cx = k.W / 2, cy = k.H / 2, R = Math.min(k.W, k.H) * 0.33, th = 2 * PI * v.n, x = cx + R * Math.cos(th), y = cy - R * Math.sin(th), m = th + PI / 2, s = m + 2 * PI * v.n * v.a * 1e-3 * 29.3, L = R * 0.42, c = k.ctx; c.strokeStyle = DIM; c.lineWidth = 1.5; c.beginPath(); c.arc(cx, cy, R, 0, 2 * PI); c.stroke(); k.line(x, y, x + L * Math.cos(m), y - L * Math.sin(m), DIM, 2, [4, 4]); k.line(x, y, x + L * Math.cos(s), y - L * Math.sin(s), A, 3); k.circle(x + L * Math.cos(s), y - L * Math.sin(s), 4, A); k.circle(x, y, 7, INK); k.text("dashed: motion", cx, cy - 6, { size: 12 }); k.text("amber: spin", cx, cy + 12, { size: 12 }); },
      read: function (v) { var d = 360 * v.a * 1e-3 * 29.3; return "gains " + f(d, 1) + "° per turn · ahead by " + f((d * v.n) % 360, 0) + "°" + (v.a ? "" : " · g is exactly 2"); } },
    /* 73 */
    weights: { s: [["n", "combination", 1, 4, 1, 3, 0]],
      N: ["", "3: one quark", "3 ⊗ 3 = 6 + anti-3", "3 ⊗ anti-3 = 8 + 1", "3 ⊗ 3 ⊗ 3 = 10 + 8 + 8 + 1"],
      pts: function (n) { var q = [[1, 1], [-1, 1], [0, -2]], P = q, add = function (B) { var o = []; P.forEach(function (a) { B.forEach(function (b) { o.push([a[0] + b[0], a[1] + b[1]]); }); }); P = o; }; if (n === 2) add(q); if (n === 3) add(q.map(function (a) { return [-a[0], -a[1]]; })); if (n === 4) { add(q); add(q); } var M = {}; P.forEach(function (p) { M[p] = (M[p] || 0) + 1; }); return M; },
      draw: function (k, v) { var M = this.pts(v.n), S = Math.min(k.W / 7.4, k.H / 10.5 * 1.0), cx = k.W / 2, cy = k.H * (v.n === 4 ? 0.40 : v.n === 2 ? 0.40 : 0.5); k.line(16, cy, k.W - 16, cy, DIM, 0.8); k.line(cx, 10, cx, k.H - 10, DIM, 0.8); Object.keys(M).forEach(function (s) { var p = s.split(",").map(Number), x = cx + p[0] * S, y = cy - p[1] * S; k.circle(x, y, 12, M[s] > 1 ? RED : A); k.text(String(M[s]), x, y + 5, { size: 14, color: "#000" }); }); },
      read: function (v) { var M = this.pts(v.n), t = 0; Object.keys(M).forEach(function (s) { t += M[s]; }); return this.N[v.n] + " · " + t + " states"; } },
    /* 74 */
    linkloop: { s: [["a", "turn the zero at A", -2, 2, 0.1, 0, 1], ["c", "turn the zero at C", -2, 2, 0.1, 0, 1]],
      L: function (v) { return [0.4 - v.a, 0.7 + v.c, -0.3 - v.c, 0.2 + v.a]; },
      draw: function (k, v) { var S = Math.min(k.W * 0.5, k.H * 0.56), x = (k.W - S) / 2, y = (k.H - S) / 2, P = [[x, y + S], [x + S, y + S], [x + S, y], [x, y]], N = "ABCD", th = [v.a, 0, v.c, 0], L = this.L(v), i; for (i = 0; i < 4; i++) { var p = P[i], q = P[(i + 1) % 4], mx = (p[0] + q[0]) / 2, my = (p[1] + q[1]) / 2; k.line(p[0], p[1], q[0], q[1], A, 2.5); k.text((L[i] < 0 ? "−" : "") + Math.abs(L[i]).toFixed(1), mx + [0, 26, 0, -26][i], my + [22, 5, -12, 5][i], { size: 15, color: A }); } for (i = 0; i < 4; i++) { var c = P[i], b = PI / 4 + th[i]; k.circle(c[0], c[1], 13, "#000"); k.circle(c[0], c[1], 4, INK); k.line(c[0], c[1], c[0] + 15 * Math.cos(b), c[1] - 15 * Math.sin(b), INK, 2.5); k.text(N[i], c[0] + [-22, 22, 22, -22][i], c[1] + [18, 18, -10, -10][i], { size: 14 }); } k.text("sum = 1.0", k.W / 2, k.H / 2 + 5, { size: 16, color: RED }); },
      read: function (v) { var L = this.L(v); return "links " + L.map(function (q) { return f(q, 1); }).join(", ") + " · sum " + f(L[0] + L[1] + L[2] + L[3], 1); } },
    /* 75 */
    orders: { s: [["a", "size of each turn", 0, 90, 1, 50, 0, "°"]],
      rx: function (p, t) { var c = Math.cos(t), s = Math.sin(t); return [p[0], c * p[1] - s * p[2], s * p[1] + c * p[2]]; }, ry: function (p, t) { var c = Math.cos(t), s = Math.sin(t); return [c * p[0] + s * p[2], p[1], -s * p[0] + c * p[2]]; },
      draw: function (k, v) { var me = this, R = Math.min(k.W, k.H) * 0.4, cx = k.W / 2, cy = k.H / 2, t = v.a * PI / 180, c = k.ctx, P = function (p) { return [cx + R * (0.77 * p[0] - 0.64 * p[1]), cy - R * (0.8 * p[2] - 0.38 * p[0] - 0.46 * p[1])]; }; c.strokeStyle = DIM; c.lineWidth = 1.2; c.beginPath(); c.arc(cx, cy, R, 0, 2 * PI); c.stroke(); [["rx", "ry", A], ["ry", "rx", RED]].forEach(function (o) { var p = [0, 0, 1], i, u; c.strokeStyle = o[2]; c.lineWidth = 2.5; c.beginPath(); u = P(p); c.moveTo(u[0], u[1]); for (i = 1; i <= 30; i++) { u = P(me[o[0]](p, t * i / 30)); c.lineTo(u[0], u[1]); } p = me[o[0]](p, t); for (i = 1; i <= 30; i++) { u = P(me[o[1]](p, t * i / 30)); c.lineTo(u[0], u[1]); } c.stroke(); k.circle(u[0], u[1], 6, o[2]); }); var n = P([0, 0, 1]); k.circle(n[0], n[1], 5, INK); k.text("start", n[0], n[1] - 10, { size: 12 }); },
      read: function (v) { var t = v.a * PI / 180, p = this.ry(this.rx([0, 0, 1], t), t), q = this.rx(this.ry([0, 0, 1], t), t), d = Math.min(1, p[0] * q[0] + p[1] * q[1] + p[2] * q[2]); return "the ends are " + f(Math.acos(d) * 180 / PI, 1) + "° apart"; } },
    /* 76 */
    hat: { s: [["u", "shape μ²", -1, 1, 0.05, 1, 2], ["h", "tilt h", 0, 0.3, 0.01, 0, 2]],
      V: function (v, x) { return -0.5 * v.u * x * x + 0.25 * x * x * x * x - v.h * x; },
      min: function (v) { var b = 0, m = 1e9, x; for (x = 0; x <= 1.6; x += 0.0005) { var y = this.V(v, x); if (y < m - 1e-12) { m = y; b = x; } } return b; },
      draw: function (k, v) { var me = this, ax = axes(k, 18, 16, k.W - 32, k.H - 54, [-1.7, 1.7], [-0.65, 0.8], { zeroY: true, xl: "field σ", xt: [-1, 0, 1] }), b = me.min(v); k.plot(ax, function (x) { return clip(-0.65, 0.8)(me.V(v, x)); }, [-1.7, 1.7], A, 2.5, 300); k.circle(ax.X(b), ax.Y(me.V(v, b)) - 7, 7, INK); if (v.u > 0) k.circle(ax.X(0), ax.Y(0), 4, RED); },
      read: function (v) { var b = this.min(v), s = -v.u + 3 * b * b, p = Math.max(0, -v.u + b * b); return "outward mass² " + f(s) + " · sideways mass² " + f(p < 0.002 ? 0 : p) + (v.u > 0 && !v.h ? " · free" : ""); } },
    /* 77 */
    meissner: { s: [["n", "electrons (powers of ten, m⁻³)", 26, 29, 0.05, 28, 2]],
      lam: function (n) { return 5.3141e15 / Math.sqrt(Math.pow(10, n)); },
      draw: function (k, v) { var L = this.lam(v.n), ax = axes(k, 20, 22, k.W - 36, k.H - 62, [-100, 400], [0, 1.15], { xl: "depth into the metal (nm)", xt: [0, 200, 400] }), c = k.ctx; c.fillStyle = "rgba(255,255,255,.07)"; c.fillRect(ax.X(0), 22, ax.X(400) - ax.X(0), k.H - 62); k.text("magnetic field", 22, 12, { size: 12, align: "left" }); k.text("superconductor", ax.X(395), 38, { size: 12, align: "right" }); k.line(ax.X(-100), ax.Y(1), ax.X(0), ax.Y(1), A, 2.5); k.plot(ax, function (x) { return Math.exp(-x / L); }, [0, 400], A, 2.5, 300); if (L < 400) k.line(ax.X(L), ax.Y(0), ax.X(L), ax.Y(Math.exp(-1)), RED, 1.5, [4, 4]); },
      read: function (v) { var L = this.lam(v.n); return "skin " + f(L, L < 100 ? 1 : 0) + " nm · photon mass inside " + f(197.327 / L) + " eV"; } },
    /* 78 */
    colourforce: { s: [["n", "combination", 1, 4, 1, 1, 0], ["a", "strength αₛ", 0.1, 0.5, 0.05, 0.3, 2]],
      T: [0, -4 / 3, -2 / 3, 1 / 6, 1 / 3], N: ["", "quark–antiquark, singlet", "two quarks, family of 3", "quark–antiquark, octet", "two quarks, family of 6"], F: ["", "−4/3", "−2/3", "+1/6", "+1/3"],
      draw: function (k, v) { var me = this, ax = axes(k, 34, 22, k.W - 48, k.H - 62, [0, 0.4], [-1.5, 0.7], { zeroY: true, xl: "distance (fm)", yl: "energy (GeV)", xt: [0, 0.2, 0.4], yt: [-1, 0] }); [1, 2, 3, 4].forEach(function (i) { k.plot(ax, function (r) { return clip(-1.5, 0.7)(v.a * me.T[i] * 0.197327 / r); }, [0.01, 0.4], i === v.n ? A : DIM, i === v.n ? 3 : 1.3, 400); }); },
      read: function (v) { return this.N[v.n] + ": T₁·T₂ = " + this.F[v.n] + (this.T[v.n] < 0 ? " · attracts" : " · repels"); } },
    /* 79 */
    regge: { s: [["s", "string tension σ", 0.1, 0.3, 0.005, 0.13, 3, "GeV²"]],
      P: [["ρ", 0.775, 1], ["a₂", 1.319, 2], ["ρ₃", 1.686, 3], ["a₄", 1.967, 4]],
      draw: function (k, v) { var ax = axes(k, 34, 22, k.W - 48, k.H - 62, [0, 5], [0, 5], { xl: "mass² (GeV²)", yl: "spin", xt: [0, 1, 2, 3, 4], yt: [1, 2, 3, 4] }), a = 1 / (2 * PI * v.s); k.plot(ax, function (x) { var y = 1 + a * (x - 0.6006); return y > 5 || y < 0 ? NaN : y; }, [0, 5], A, 2.5, 300); this.P.forEach(function (p) { k.circle(ax.X(p[1] * p[1]), ax.Y(p[2]), 6, RED); k.text(p[0], ax.X(p[1] * p[1]) + 12, ax.Y(p[2]) + 14, { size: 14, align: "left" }); }); },
      read: function (v) { return "each unit of spin adds " + f(2 * PI * v.s) + " GeV² · " + f(v.s / 0.197327) + " GeV per fm"; } },
    /* 80 */
    partons: { s: [["E", "electron leaves with", 1, 9, 0.1, 5, 1, "GeV"], ["t", "at an angle of", 4, 60, 1, 14, 0, "°"]],
      x: function (v) { var s = Math.sin(v.t * PI / 360), Q = 40 * v.E * s * s, n = 10 - v.E; return [Q, Q / (2 * 0.93827 * n)]; },
      draw: function (k, v) { var X = this.x(v), x = X[1], cx = k.W * 0.5, cy = k.H * 0.4, R = Math.min(k.W, k.H) * 0.15, t = v.t * PI / 180, L = Math.min(k.W * 0.42, k.H * 0.36) * (0.45 + 0.55 * v.E / 9), c = k.ctx; c.strokeStyle = DIM; c.lineWidth = 1.5; c.beginPath(); c.arc(cx, cy, R, 0, 2 * PI); c.stroke(); k.circle(cx, cy, 6, RED); k.line(18, cy, cx - 8, cy, A, 2.5); k.line(cx + 8 * Math.cos(t), cy - 8 * Math.sin(t), cx + L * Math.cos(t), cy - L * Math.sin(t), A, 2.5); k.circle(cx + L * Math.cos(t), cy - L * Math.sin(t), 5, A); k.text("10 GeV", 20, cy - 10, { size: 13, align: "left" }); k.text("proton", cx, cy + R + 18, { size: 13 }); var w = k.W - 40, y = k.H * 0.8; k.rr(20, y, w, 16, 5, "rgba(255,255,255,.1)"); if (x <= 1) k.rr(20, y, Math.max(6, w * x), 16, 5, RED); k.text("share of the proton's momentum", 20, y - 10, { size: 13, align: "left" }); },
      read: function (v) { var X = this.x(v); return "Q² = " + f(X[0]) + " GeV² · " + (X[1] <= 1 ? "x = " + f(X[1]) : "not possible: x would be above 1"); } },
    /* 81 */
    zcoup: { s: [["s", "sin²θ", 0, 0.5, 0.001, 0.231, 3]],
      P: [["ν left", 0.5, 0], ["e left", -0.5, -1], ["e right", 0, -1], ["u left", 0.5, 2 / 3], ["u right", 0, 2 / 3], ["d left", -0.5, -1 / 3], ["d right", 0, -1 / 3]],
      draw: function (k, v) { var x0 = k.W * 0.6, S = k.W * 0.34 / 0.5, h = (k.H - 24) / 7; k.line(x0, 8, x0, k.H - 12, DIM, 1); this.P.forEach(function (p, i) { var c = p[1] - p[2] * v.s, y = 12 + i * h; k.text(p[0], 12, y + h * 0.55, { size: 14, align: "left" }); k.rr(c < 0 ? x0 + c * S : x0, y + h * 0.18, Math.max(1, Math.abs(c) * S), h * 0.52, 2, c < 0 ? RED : A); }); },
      read: function (v) { var a = -0.5 + v.s, b = v.s; return "electron: left " + f(a, 3) + ", right " + f(b, 3) + " · neutrino 0.500"; } },
    /* 82 */
    anomsum: { s: [["n", "number of colours", 1, 6, 1, 3, 0], ["a", "Y of the quark pair", 0, 0.6, 0.005, 0.3, 3]],
      draw: function (k, v) { var ax = axes(k, 34, 22, k.W - 48, k.H - 62, [0, 0.6], [-0.6, 1.5], { zeroY: true, xl: "Y of the quark pair", yl: "left over", xt: [0, 0.2, 0.4, 0.6], yt: [0, 1] }), y = v.n * v.a - 0.5; k.plot(ax, function (x) { var q = v.n * x - 0.5; return q > 1.5 ? NaN : q; }, [0, 0.6], A, 2.5, 300); var z = 0.5 / v.n; if (z <= 0.6) k.circle(ax.X(z), ax.Y(0), 5, INK); if (y <= 1.5) k.circle(ax.X(v.a), ax.Y(y), 7, RED); },
      read: function (v) { var y = v.n * v.a - 0.5; return "charges u " + f(v.a + 0.5, 3) + ", d " + f(v.a - 0.5, 3) + " · left over " + f(y, 3) + (Math.abs(y) < 0.0075 ? " · balanced" : " · not allowed"); } },
    /* 83 */
    cabibbo: { s: [["t", "tilt θ", 0, 45, 0.5, 13, 1, "°"]],
      draw: function (k, v) { var L = Math.min(k.W * 0.62, k.H * 0.72), x = (k.W - L) / 2, y = k.H * 0.86, t = v.t * PI / 180, C = Math.cos(t), S = Math.sin(t); k.line(x, y, x + L, y, DIM, 2); k.line(x, y, x, y - L, DIM, 2); k.text("d", x + L + 14, y + 5, { size: 16 }); k.text("s", x, y - L - 8, { size: 16 }); k.line(x, y, x + L * C, y - L * S, A, 3); k.line(x, y, x - L * S * 0.999, y - L * C, "rgba(255,255,255,.35)", 2); k.text("d′", x + L * C + 14, y - L * S - 4, { size: 16, color: A }); k.line(x + L * C, y - L * S, x + L * C, y, RED, 1.5, [4, 4]); k.line(x + L * C, y - L * S, x, y - L * S, RED, 1.5, [4, 4]); },
      read: function (v) { var S = Math.sin(v.t * PI / 180), q = S * S; return "from d " + f(100 * (1 - q), 1) + "% · from s " + f(100 * q, 1) + "%"; } },
    /* 84 */
    twopath: { s: [["d", "strong phase δ", 0, 180, 1, 60, 0, "°"], ["p", "weak phase φ", 0, 180, 1, 60, 0, "°"], ["r", "second path r", 0, 1, 0.05, 0.5, 2]],
      R: function (v) { var d = v.d * PI / 180, p = v.p * PI / 180; return [d + p, d - p].map(function (a) { return [1 + v.r * Math.cos(a), v.r * Math.sin(a)]; }); },
      draw: function (k, v) { var S = Math.min(k.W / 2.7, k.H / 2.5), x = (k.W - S * 2) / 2 + S * 0.0, y = k.H * 0.42, Z = this.R(v), C = [A, RED]; k.line(x, y, x + S, y, INK, 2.5); Z.forEach(function (z, i) { k.line(x + S, y, x + z[0] * S, y - z[1] * S, C[i], 1.5, [4, 4]); k.line(x, y, x + z[0] * S, y - z[1] * S, C[i], 2.5); k.circle(x + z[0] * S, y - z[1] * S, 5, C[i]); var w = k.W - 40, q = z[0] * z[0] + z[1] * z[1]; k.rr(20, k.H - 38 + i * 18, Math.max(2, w * q / 4), 12, 3, C[i]); }); },
      read: function (v) { var q = this.R(v).map(function (z) { return z[0] * z[0] + z[1] * z[1]; }), a = q[1] - q[0], s = q[0] + q[1]; return "rates " + f(q[0]) + " and " + f(q[1]) + " · asymmetry " + f(s ? 100 * a / s : 0, 1) + "%"; } },
    /* 85 */
    nuphase: { s: [["x", "distance ÷ energy", 0, 1000, 5, 250, 0, "km/GeV"], ["t", "mixing angle θ", 0, 45, 1, 38, 0, "°"]],
      g: function (v) { var s = Math.pow(Math.sin(v.t * PI / 180), 2), p = 2 * 1.26693 * 0.0025 * v.x; return [1 - s, s, p]; },
      draw: function (k, v) { var G = this.g(v), S = Math.min(k.W * 0.62, k.H * 0.75), x = k.W * 0.14, y = k.H * 0.36, x1 = x + G[0] * S, a = x1 + G[1] * S * Math.cos(G[2]), b = y + G[1] * S * Math.sin(G[2]), c = k.ctx, P = Math.pow(G[0] + G[1] * Math.cos(G[2]), 2) + Math.pow(G[1] * Math.sin(G[2]), 2); c.strokeStyle = DIM; c.lineWidth = 1; c.beginPath(); c.arc(x1, y, G[1] * S, 0, 2 * PI); c.stroke(); k.line(x, y, x1, y, INK, 3); k.line(x1, y, a, b, RED, 3); k.line(x, y, a, b, A, 3); k.circle(a, b, 5, A); k.text("mass 1", (x + x1) / 2, y - 10, { size: 13 }); k.text("sum", x + 4, y + 26, { size: 13, color: A, align: "left" }); k.rr(20, k.H - 26, k.W - 40, 14, 4, "rgba(255,255,255,.1)"); k.rr(20, k.H - 26, Math.max(4, (k.W - 40) * P), 14, 4, A); k.text("old flavour", 20, k.H - 34, { size: 13, align: "left" }); },
      read: function (v) { var G = this.g(v), P = Math.pow(G[0] + G[1] * Math.cos(G[2]), 2) + Math.pow(G[1] * Math.sin(G[2]), 2); return "still the old flavour: " + f(100 * P, 0) + "% · changed: " + f(100 * (1 - P), 0) + "%"; } },
    /* 86 */
    fodo: { s: [["f", "focal length ÷ spacing", 0.4, 3, 0.02, 1, 2]],
      ray: function (f0, x, s, n) { var o = [x], i; for (i = 0; i < n; i++) { s += (i % 2 ? 1 : -1) * x / f0; x += s; o.push(x); } return o; },
      draw: function (k, v) { var me = this, n = 12, w = (k.W - 20) / n, y = k.H / 2, Y = k.H * 0.15, c = k.ctx, i; for (i = 0; i < n; i++) k.line(10 + i * w, 14, 10 + i * w, k.H - 14, i % 2 ? RED : A, 1.2, [3, 5]); k.line(10, y, k.W - 10, y, DIM, 1); [[1, 0], [0.5, 0.3], [-0.6, 0.2], [0, 0.4]].forEach(function (q) { var r = me.ray(v.f, q[0], q[1], n); c.save(); c.beginPath(); c.rect(0, 4, k.W, k.H - 8); c.clip(); c.strokeStyle = INK; c.lineWidth = 1.6; c.beginPath(); r.forEach(function (x, j) { var X = 10 + j * w, Z = y - clip(-50, 50)(x) * Y; j ? c.lineTo(X, Z) : c.moveTo(X, Z); }); c.stroke(); c.restore(); }); },
      read: function (v) { return v.f < 0.5 ? "too strong: the beam is lost" : "stable · one swing takes " + f(4 * PI / Math.acos(1 - 1 / (2 * v.f * v.f)), 1) + " lenses"; } },
    /* 87 */
    shower: { s: [["e", "energy (doublings above 10 MeV)", 0, 14, 1, 5, 0]],
      draw: function (k, v) { var n = Math.min(v.e, 6), h = (k.H - 40) / 7, i, j; k.line(k.W / 2, 8, k.W / 2, 20, A, 3); for (i = 0; i < n; i++) for (j = 0; j < Math.pow(2, i); j++) { var x = k.W * (j + 0.5) / Math.pow(2, i), y = 20 + i * h, d = k.W / Math.pow(2, i + 2); k.line(x, y, x - d, y + h, A, Math.max(1, 3 - i * 0.4)); k.line(x, y, x + d, y + h, i % 2 ? A : RED, Math.max(1, 3 - i * 0.4)); } if (v.e > 6) k.text("… and " + (v.e - 6) + " more steps", k.W / 2, k.H - 6, { size: 14 }); },
      read: function (v) { var E = 0.01 * Math.pow(2, v.e); return (E < 1 ? f(E * 1000, 0) + " MeV" : f(E, 1) + " GeV") + " · " + Math.pow(2, v.e) + " particles · " + f(v.e * 0.89, 1) + " cm of crystal"; } },
    /* 88 */
    lookelse: { s: [["z", "size of the bump", 1, 6, 0.1, 3, 1, "σ"], ["n", "places searched (powers of ten)", 0, 4, 0.1, 2, 1]],
      p: function (z) { var t = 1 / (1 + 0.5 * z / Math.SQRT2), x = z / Math.SQRT2, y = t * Math.exp(-x * x - 1.26551223 + t * (1.00002368 + t * (0.37409196 + t * (0.09678418 + t * (-0.18628806 + t * (0.27886807 + t * (-1.13520398 + t * (1.48851587 + t * (-0.82215223 + t * 0.17087277))))))))); return y / 2; },
      g: function (v) { return -Math.expm1(Math.pow(10, v.n) * Math.log1p(-this.p(v.z))); },
      draw: function (k, v) { var me = this, ax = axes(k, 40, 22, k.W - 54, k.H - 62, [1, 6], [-9, 0.4], { xl: "size of the bump (σ)", yl: "chance from noise (powers of ten)", xt: [1, 2, 3, 4, 5, 6], yt: [0, -3, -6, -9] }), L = function (n) { return function (z) { return Math.log10(me.g({ z: z, n: n })); }; }; k.plot(ax, L(0), [1, 6], DIM, 1.5, 200); k.plot(ax, L(v.n), [1, 6], A, 2.5, 200); k.circle(ax.X(v.z), ax.Y(L(v.n)(v.z)), 6, RED); },
      read: function (v) { var g = this.g(v); return "one place: 1 in " + Math.round(1 / this.p(v.z)).toLocaleString("en-GB") + " · all places: " + (g > 0.1 ? f(100 * g, 0) + "%" : "1 in " + Math.round(1 / g).toLocaleString("en-GB")); } },
    /* 89 */
    diphoton: { s: [["a", "first photon", 20, 150, 1, 75, 0, "GeV"], ["b", "second photon", 20, 150, 1, 60, 0, "GeV"], ["t", "angle between them", 10, 180, 1, 120, 0, "°"]],
      m: function (v) { return Math.sqrt(2 * v.a * v.b * (1 - Math.cos(v.t * PI / 180))); },
      draw: function (k, v) { var S = Math.min(k.W * 0.42, k.H * 0.36) / 150, x = k.W / 2, y = k.H * 0.4, h = v.t * PI / 360, m = this.m(v), X = function (q) { return 20 + (k.W - 40) * q / 300; }; [[v.a, -h], [v.b, h]].forEach(function (q) { var ex = x + q[0] * S * Math.sin(q[1]) * 1.0, ey = y - q[0] * S * Math.cos(q[1]); k.line(x, y, ex, ey, A, 3); k.circle(ex, ey, 5, A); }); k.circle(x, y, 5, RED); var yy = k.H - 40; k.line(20, yy, k.W - 20, yy, DIM, 1.5); k.line(X(125.2), yy - 10, X(125.2), yy + 10, INK, 2); k.text("Higgs", X(125.2), yy + 26, { size: 13 }); k.circle(X(m), yy, 7, RED); k.text("mass", 20, yy - 12, { size: 13, align: "left" }); },
      read: function (v) { var m = this.m(v); return "mass " + f(m, 1) + " GeV" + (Math.abs(m - 125.2) < 2 ? " · could be a Higgs" : ""); } },
    /* 90 */
    extradim: { s: [["n", "extra directions", 1, 6, 1, 2, 0], ["m", "true strength at", 1, 20, 0.5, 1, 1, "TeV"]],
      R: function (v) { return Math.log10(1.97327e-19 / v.m) + (2 / v.n) * Math.log10(1.22e16 / v.m); },
      draw: function (k, v) { var R = this.R(v), ax = axes(k, 34, 22, k.W - 48, k.H - 62, [-16, 0], [0, 60], { xl: "distance (powers of ten, m)", yl: "strength of gravity (powers of ten)", xt: [-15, -10, -5, 0], yt: [0, 20, 40, 60] }), c = k.ctx; c.fillStyle = "rgba(255,255,255,.07)"; c.fillRect(ax.X(-4.28), 22, ax.X(0) - ax.X(-4.28), k.H - 62); k.text("tested", ax.X(-2.1), 40, { size: 12 }); k.plot(ax, function (x) { return -2 * x; }, [-16, 0], DIM, 1.5, 100); k.plot(ax, function (x) { var y = -2 * x + (x < R ? v.n * (R - x) : 0); return y > 60 ? NaN : y; }, [-16, 0], A, 2.5, 400); if (R > -16 && R < 0) k.circle(ax.X(R), ax.Y(-2 * R), 6, RED); },
      read: function (v) { var R = this.R(v), r = Math.pow(10, R), s = R > 9 ? "as large as the Solar System" : R > -4.28 ? f(r * 1000, 2) + " mm" : R > -9 ? f(r * 1e9, R > -7 ? 0 : 1) + " nm" : f(r * 1e15, 0) + " fm"; return "size " + s + (R > -4.28 ? " · ruled out by tests of gravity" : " · too small for tests of gravity"); } },
    /* 91 */
    expand: { s: [["l", "share of dark energy", 0, 0.95, 0.005, 0.685, 3]],
      a: function (l, t) { if (l < 0.001) { var q = 1 + 1.5 * t / 14.51; return q > 0 ? Math.pow(q, 2 / 3) : NaN; } var T = this.age(l) + t; return T > 0 ? Math.pow((1 - l) / l, 1 / 3) * Math.pow(Math.sinh(1.5 * Math.sqrt(l) * T / 14.51), 2 / 3) : NaN; },
      age: function (l) { return l < 0.001 ? 14.51 * 2 / 3 : 14.51 * 2 / 3 / Math.sqrt(l) * Math.asinh(Math.sqrt(l / (1 - l))); },
      draw: function (k, v) { var me = this, ax = axes(k, 34, 22, k.W - 48, k.H - 62, [-25, 20], [0, 3.2], { xl: "billions of years from now", yl: "size of space", xt: [-20, -10, 0, 10, 20], yt: [0, 1, 2, 3] }), g = function (l) { return function (t) { var a = me.a(l, t); return a > 3.2 ? NaN : a; }; }; k.plot(ax, g(0), [-9.67, 20], DIM, 1.5, 300); k.plot(ax, g(v.l), [-Math.min(25, me.age(v.l)) + 0.001, 20], A, 2.5, 400); k.circle(ax.X(0), ax.Y(1), 5, RED); k.text("today", ax.X(0) + 8, ax.Y(1) + 18, { size: 12, align: "left" }); },
      read: function (v) { var z = Math.pow(2 * v.l / (1 - v.l), 1 / 3) - 1; return "age " + f(this.age(v.l), 1) + " billion years · " + (z > 0 ? "speeding up since redshift " + f(z) : "still slowing down today"); } },
    /* 92 */
    vgr: { s: [["l", "angular momentum L", 3, 5, 0.01, 4, 2, "GM/c"]],
      V: function (l, r) { return (1 - 2 / r) * (1 + l * l / r / r); },
      draw: function (k, v) { var me = this, ax = axes(k, 40, 22, k.W - 54, k.H - 62, [2, 30], [0.8, 1.2], { xl: "distance r (GM/c²)", yl: "effective potential", xt: [2, 6, 10, 20, 30], yt: [0.9, 1, 1.1] }), D = v.l * v.l * v.l * v.l - 12 * v.l * v.l; k.plot(ax, function (r) { var y = me.V(v.l, r); return y > 1.2 || y < 0.8 ? NaN : y; }, [2.01, 30], A, 2.5, 500); if (D >= 0) { var q = Math.sqrt(D), o = (v.l * v.l + q) / 2, i = (v.l * v.l - q) / 2; k.circle(ax.X(o), ax.Y(me.V(v.l, o)) - 6, 6, INK); if (me.V(v.l, i) < 1.2) k.circle(ax.X(i), ax.Y(me.V(v.l, i)), 4, RED); } },
      read: function (v) { var D = Math.pow(v.l, 4) - 12 * v.l * v.l; if (D < 0) return "no hill, no valley: everything falls in"; var q = Math.sqrt(D); return "stable orbit at " + f((v.l * v.l + q) / 2, 1) + " · top of the hill at " + f((v.l * v.l - q) / 2, 1); } },
    /* 93 */
    growth: { s: [["n", "size n", 5, 100, 1, 40, 0]],
      L: function (n) { return [["n", Math.log10(n)], ["n²", 2 * Math.log10(n)], ["n³", 3 * Math.log10(n)], ["1.308ⁿ", n * Math.log10(1.308)], ["2ⁿ", n * Math.log10(2)]].map(function (q) { return [q[0], q[1] - 9]; }); },
      say: function (g) { var s = Math.pow(10, g), y = s / 3.156e7; return s < 1e-6 ? f(s * 1e9, 0) + " ns" : s < 1e-3 ? f(s * 1e6, 0) + " µs" : s < 1 ? f(s * 1e3, 0) + " ms" : s < 120 ? f(s, 0) + " s" : s < 7200 ? f(s / 60, 0) + " min" : s < 172800 ? f(s / 3600, 0) + " h" : y < 1 ? f(s / 86400, 0) + " days" : y < 1e4 ? f(y, 0) + " years" : "10^" + f(Math.log10(y), 0) + " years"; },
      draw: function (k, v) { var me = this, x0 = 62, w = k.W - x0 - 14, X = function (g) { return x0 + w * (g + 9) / 31; }, h = (k.H - 46) / 5; [[0, "1 s"], [7.5, "1 year"], [17.64, "age of universe"]].forEach(function (q, i) { k.line(X(q[0]), 22, X(q[0]), k.H - 20, DIM, 1, [3, 4]); k.text(q[1], i === 2 ? Math.min(X(q[0]), k.W - 48) : X(q[0]), i === 2 ? 14 : k.H - 5, { size: 11 }); });
        this.L(v.n).forEach(function (q, i) { var y = 24 + i * h, e = Math.max(X(q[1]), x0 + 2); k.rr(x0, y, e - x0, h * 0.55, 3, i > 2 ? RED : A); k.text(q[0], 30, y + h * 0.42, { size: 13, color: INK }); var s = me.say(q[1]), far = e > k.W * 0.62; k.text(s, far ? e - 8 : e + 8, y + h * 0.42, { size: 12, color: far ? "#14120f" : INK, align: far ? "right" : "left" }); }); },
      read: function (v) { return "2ⁿ steps at a billion per second: " + this.say(v.n * Math.log10(2) - 9); } },
    /* 94 */
    garbage: { s: [["g", "overlap of the garbage", 0, 1, 0.01, 0.6, 2], ["p", "phase between the paths", 0, 360, 5, 0, 0, "°"]],
      P: function (g, p) { return 0.5 * (1 + g * Math.cos(p * PI / 180)); },
      draw: function (k, v) { var me = this, ax = axes(k, 40, 22, k.W - 58, k.H - 62, [0, 360], [0, 1.05], { xl: "phase between the two paths (degrees)", yl: "chance to read 0", xt: [0, 90, 180, 270, 360], yt: [0, 0.5, 1] }); k.plot(ax, function (p) { return me.P(1, p); }, [0, 360], DIM, 1.5); k.plot(ax, function (p) { return me.P(v.g, p); }, [0, 360], A, 2.5); k.circle(ax.X(v.p), ax.Y(this.P(v.g, v.p)), 6, A); },
      read: function (v) { return "P(0) = " + f(this.P(v.g, v.p), 3) + (v.g === 0 ? " · only a coin flip is left" : v.g === 1 ? " · clean: full interference" : " · faint line: without garbage"); } },
    /* 95 */
    capacity: { s: [["p", "share of flipped bits", 0, 1, 0.01, 0.11, 2]],
      C: function (p) { return p <= 0 || p >= 1 ? 1 : 1 + p * Math.log2(p) + (1 - p) * Math.log2(1 - p); },
      draw: function (k, v) { var ax = axes(k, 40, 22, k.W - 58, k.H - 62, [0, 1], [0, 1.05], { xl: "share of flipped bits", yl: "useful bits per bit sent", xt: [0, 0.25, 0.5, 0.75, 1], yt: [0, 0.5, 1] }), c = this.C(v.p); k.plot(ax, this.C, [0, 1], A, 2.5, 300); k.line(ax.X(v.p), ax.Y(0), ax.X(v.p), ax.Y(c), DIM, 1.5, [3, 4]); k.circle(ax.X(v.p), ax.Y(c), 6, A); },
      read: function (v) { var c = this.C(v.p); return "capacity " + f(c, 3) + " · a megabit carries " + f(c * 1000, 0) + " useful kilobits"; } },
    /* 96 */
    guess: { s: [["t", "angle between the states", 0, 180, 2, 90, 0, "°"]],
      draw: function (k, v) { var R = Math.min(k.W * 0.36, k.H * 0.36), x = k.W / 2, y = k.H / 2, h = v.t * PI / 360; k.circle(x, y, R, null, DIM); k.line(x - R - 16, y, x + R + 16, y, DIM, 1.5, [5, 4]); k.text("say b", x - R + 6, y + 20, { size: 12, align: "left" }); k.text("say a", x + R - 6, y + 20, { size: 12, align: "right" }); [["a", 1, A], ["b", -1, INK]].forEach(function (q) { var ex = x + q[1] * R * Math.sin(h), ey = y - R * Math.cos(h); arrow(k, x, y, ex, ey, q[2], 2.5); k.line(ex, ey, ex, y, q[2], 1, [2, 4]); k.text(q[0], ex + q[1] * 12, ey - 8, { size: 15, color: q[2] }); }); },
      read: function (v) { var s = Math.sin(v.t * PI / 360); return "right in " + f(50 * (1 + s), 1) + "% of all cases · overlap |⟨a|b⟩|² = " + f(1 - s * s); } },
    /* 97 */
    rotor: { s: [["b", "tilt of the axis", 0, 180, 5, 60, 0, "°"], ["t", "turned by", 0, 360, 5, 140, 0, "°"]],
      at: function (b, t) { var nx = Math.sin(b), nz = Math.cos(b), c = Math.cos(t), s = Math.sin(t); return [nx * nz * (1 - c), -nx * s, c + nz * nz * (1 - c)]; },
      draw: function (k, v) { var me = this, R = Math.min(k.W * 0.34, k.H * 0.38), x = k.W / 2, y = k.H / 2, P = function (q) { return [x + R * (q[0] * 0.94 + q[1] * 0.34), y - R * (q[2] * 0.95 + q[1] * 0.2 - q[0] * 0.1)]; }, b = v.b * PI / 180, i, o, n; k.circle(x, y, R * 1.02, null, DIM); for (o = null, i = 0; i <= 72; i++) { n = P([Math.cos(i * PI / 36), Math.sin(i * PI / 36), 0]); if (o) k.line(o[0], o[1], n[0], n[1], "rgba(236,230,218,.2)", 1); o = n; }
        n = P([Math.sin(b) * 1.2, 0, Math.cos(b) * 1.2]); o = P([-Math.sin(b) * 1.2, 0, -Math.cos(b) * 1.2]); k.line(o[0], o[1], n[0], n[1], RED, 2, [6, 4]); k.text("axis", n[0] + 20, n[1] + 4, { size: 12, color: RED }); for (o = null, i = 0; i <= 72; i++) { n = P(me.at(b, i * PI / 36)); if (o) k.line(o[0], o[1], n[0], n[1], "rgba(255,181,71,.3)", 1.5); o = n; } for (o = null, i = 0; i <= 60; i++) { n = P(me.at(b, v.t * PI / 180 * i / 60)); if (o) k.line(o[0], o[1], n[0], n[1], A, 3); o = n; }
        k.circle(n[0], n[1], 6, A); k.text("0", P([0, 0, 1])[0] - 14, P([0, 0, 1])[1] - 6, { size: 14, color: INK }); k.text("1", P([0, 0, -1])[0] - 14, P([0, 0, -1])[1] + 14, { size: 14, color: INK }); },
      read: function (v) { var b = v.b * PI / 180; return "P(1) = " + f((1 - this.at(b, v.t * PI / 180)[2]) / 2, 3) + " · highest possible " + f(Math.pow(Math.sin(b), 2), 3); } },
    /* 98 */
    partial: { s: [["p", "chance that the first is 1", 0, 1, 0.01, 0.5, 2], ["a", "second, if the first is 0", 0, 360, 5, 0, 0, "°"], ["b", "second, if the first is 1", 0, 360, 5, 180, 0, "°"]],
      amp: function (v) { var c = Math.sqrt(1 - v.p), s = Math.sqrt(v.p), a = v.a * PI / 360, b = v.b * PI / 360; return [c * Math.cos(a), c * Math.sin(a), s * Math.cos(b), s * Math.sin(b)]; },
      draw: function (k, v) { var q = this.amp(v), w = k.W, R = Math.min(w * 0.13, k.H * 0.17); [["first = 0", v.a, 0.27, 1 - v.p], ["first = 1", v.b, 0.73, v.p]].forEach(function (u) { var y = k.H * (u[2]), x = w * 0.2, t = u[1] * PI / 180; k.circle(x, y, R, null, DIM); if (u[3] > 0) arrow(k, x, y, x + R * Math.sin(t), y - R * Math.cos(t), A, 2.5); k.text(u[0], x, y - R - 10, { size: 12, color: INK }); });
        q.forEach(function (m, i) { var h = k.H * 0.68 * m * m, x = w * (0.44 + i * 0.135), y = k.H - 32; k.rr(x, y - h, w * 0.09, Math.max(1, h), 3, i < 2 ? "rgba(255,181,71,.55)" : A); k.text(["00", "01", "10", "11"][i], x + w * 0.045, y + 18, { size: 13, color: INK }); k.text(f(m * m), x + w * 0.045, y - h - 8, { size: 12 }); }); },
      read: function (v) { var q = this.amp(v), c = 2 * Math.abs(q[0] * q[3] - q[1] * q[2]); return "2|ps − qr| = " + f(c) + (c < 0.005 ? " · independent" : c > 0.995 ? " · as entangled as possible" : " · entangled"); } },
    /* 99 */
    pairs: { s: [["a", "balance angle α", 0, 90, 1, 22, 0, "°"]],
      draw: function (k, v) { var ax = axes(k, 40, 22, k.W - 58, k.H - 62, [0, 90], [0, 3], { xl: "balance angle α (degrees)", yl: "best Bell value and agreement", xt: [0, 22.5, 45, 67.5, 90], yt: [0, 1, 2, 3] }), S = function (a) { return 2 * Math.sqrt(1 + Math.pow(Math.sin(a * PI / 90), 2)); }, E = function (a) { return Math.sin(a * PI / 90); }; k.line(ax.X(0), ax.Y(2), ax.X(90), ax.Y(2), RED, 1.5, [5, 4]); k.text("classical limit", ax.X(45), ax.Y(2) + 17, { size: 12, color: RED }); k.line(ax.X(0), ax.Y(1), ax.X(90), ax.Y(1), DIM, 1.5); k.plot(ax, E, [0, 90], INK, 2); k.plot(ax, S, [0, 90], A, 2.5); k.circle(ax.X(v.a), ax.Y(S(v.a)), 6, A); k.circle(ax.X(v.a), ax.Y(E(v.a)), 5, INK); },
      read: function (v) { var s = Math.sin(v.a * PI / 90); return "Bell value " + f(2 * Math.sqrt(1 + s * s), 3) + " (amber) · along z: 1 · along x: " + f(s) + " (white)"; } },
    /* 100 */
    fillcircle: { s: [["n", "number of turns", 1, 300, 1, 12, 0]],
      g: 2 * Math.acos(Math.pow(Math.cos(PI / 8), 2)),
      gap: function (n) { var a = [], i, m = 0; for (i = 0; i <= n; i++) a.push((i * this.g) % (2 * PI)); a.sort(function (x, y) { return x - y; }); for (i = 0; i <= n; i++) m = Math.max(m, i < n ? a[i + 1] - a[i] : a[0] + 2 * PI - a[n]); return m; },
      draw: function (k, v) { var R = Math.min(k.W, k.H) * 0.4, x = k.W / 2, y = k.H / 2, i, t; k.circle(x, y, R, null, "rgba(236,230,218,.2)"); for (i = 0; i <= v.n; i++) { t = i * this.g; k.line(x + R * 0.9 * Math.sin(t), y - R * 0.9 * Math.cos(t), x + R * Math.sin(t), y - R * Math.cos(t), i === v.n ? RED : A, i === v.n ? 3 : 1.3); } arrow(k, x, y, x + R * 0.84 * Math.sin(t), y - R * 0.84 * Math.cos(t), RED, 2); k.text("each turn: 62.8°", x, y + R * 0.45, { size: 12 }); },
      read: function (v) { return "largest gap: " + f(this.gap(v.n) * 180 / PI, 1) + "° · every angle is reached to within " + f(this.gap(v.n) * 90 / PI, 1) + "°"; } },
    /* 101 */
    gentle: { s: [["g", "strength of the question", 0, 1, 0.01, 0.3, 2]],
      draw: function (k, v) { var R = Math.min(k.W * 0.22, k.H * 0.36), x = k.W * 0.3, y = k.H * 0.47, q = Math.sqrt(1 - v.g * v.g), c = k.ctx; k.circle(x, y, R, null, DIM); c.beginPath(); c.ellipse(x, y, Math.max(1, R * q), R, 0, 0, 2 * PI); c.fillStyle = "rgba(255,181,71,.25)"; c.fill(); c.strokeStyle = A; c.lineWidth = 2; c.stroke(); k.text("states afterwards", x, k.H - 8, { size: 12 }); [["learned", v.g, A], ["link left", q, INK]].forEach(function (u, i) { var X = k.W * (0.66 + i * 0.2), h = 2 * R; k.rr(X - 14, y - R, 28, h, 4, "rgba(255,255,255,.06)"); k.rr(X - 14, y + R - h * u[1], 28, Math.max(1, h * u[1]), 4, u[2]); k.text(u[0], X, k.H - 8, { size: 12 }); k.text(f(u[1]), X, y - R - 8, { size: 12, color: INK }); }); },
      read: function (v) { return "learned " + f(v.g) + " · damage to the link " + f(100 * (1 - Math.sqrt(1 - v.g * v.g)), 1) + "%"; } },
    /* 102 */
    cloner: { s: [["m", "copies wanted", 1, 20, 1, 2, 0]],
      F: function (m) { return (2 * m + 1) / (3 * m); },
      draw: function (k, v) { var ax = axes(k, 40, 22, k.W - 56, k.H - 62, [0.5, 20.5], [0.4, 1.05], { xl: "number of copies", yl: "quality of each copy", xt: [1, 5, 10, 15, 20], yt: [0.5, 0.75, 1] }), i; k.line(ax.X(0.5), ax.Y(2 / 3), ax.X(20.5), ax.Y(2 / 3), RED, 1.5, [5, 4]); k.text("measure and make new ones", ax.X(12), ax.Y(2 / 3) + 18, { size: 12, color: RED }); for (i = 1; i <= 20; i++) k.circle(ax.X(i), ax.Y(this.F(i)), i === v.m ? 7 : 3, i === v.m ? A : DIM); },
      read: function (v) { return v.m === 1 ? "one: simply keep the original" : v.m + " copies, each with fidelity " + f(this.F(v.m), 3); } },
    /* 103 */
    teleport: { s: [["p", "quality of the pair", 0, 1, 0.01, 0.6, 2]],
      draw: function (k, v) { var ax = axes(k, 40, 22, k.W - 56, k.H - 62, [0, 1], [0.45, 1.03], { xl: "quality p of the shared pair", yl: "how well the state arrives", xt: [0, 0.333, 0.6, 1], yt: [0.5, 0.75, 1] }), F = function (p) { return (1 + p) / 2; }; k.line(ax.X(0), ax.Y(2 / 3), ax.X(1), ax.Y(2 / 3), RED, 1.5, [5, 4]); k.text("telephone only", ax.X(0.79), ax.Y(2 / 3) + 18, { size: 12, color: RED }); k.plot(ax, F, [0, 1], A, 2.5); k.circle(ax.X(v.p), ax.Y(F(v.p)), 6, A); },
      read: function (v) { return "fidelity " + f((1 + v.p) / 2, 3) + (v.p > 1 / 3 ? " · better than any phone call" : " · the pair is not entangled"); } },
    /* 104 */
    decay: { s: [["a", "T₁ (energy lost)", 10, 200, 5, 50, 0, "µs"], ["b", "Tφ (phase drifts)", 10, 400, 5, 80, 0, "µs"]],
      t2: function (v) { return 1 / (0.5 / v.a + 1 / v.b); },
      draw: function (k, v) { var T = this.t2(v), ax = axes(k, 40, 22, k.W - 56, k.H - 62, [0, 200], [0, 1.05], { xl: "time (µs)", yl: "what is left", xt: [0, 50, 100, 150, 200], yt: [0, 0.5, 1] }); k.plot(ax, function (t) { return Math.exp(-t / v.a); }, [0, 200], A, 2.5); k.plot(ax, function (t) { return Math.exp(-t / T); }, [0, 200], INK, 2.5); k.line(ax.X(0), ax.Y(Math.exp(-1)), ax.X(200), ax.Y(Math.exp(-1)), DIM, 1, [4, 4]); if (T < 200) k.circle(ax.X(T), ax.Y(Math.exp(-1)), 5, INK); k.circle(ax.X(v.a), ax.Y(Math.exp(-1)), 5, A); },
      read: function (v) { var T = this.t2(v); return "T₂ = " + f(T, 1) + " µs · limit 2T₁ = " + f(2 * v.a, 0) + " µs"; } },
    /* 105 */
    copies: { s: [["f", "fidelity of the two states", 0.5, 0.999, 0.001, 0.99, 3], ["n", "copies (powers of ten)", 0, 4, 0.02, 1, 2]],
      P: function (F, n) { return 0.5 * (1 + Math.sqrt(1 - Math.pow(F, n))); },
      draw: function (k, v) { var me = this, ax = axes(k, 40, 22, k.W - 56, k.H - 62, [0, 4], [0.48, 1.02], { xl: "copies (powers of ten)", yl: "chance to guess right", xt: [0, 1, 2, 3, 4], yt: [0.5, 0.75, 1] }); k.plot(ax, function (n) { return me.P(v.f, Math.pow(10, n)); }, [0, 4], A, 2.5, 300); k.circle(ax.X(v.n), ax.Y(this.P(v.f, Math.pow(10, v.n))), 6, A); },
      read: function (v) { var n = Math.round(Math.pow(10, v.n)); return n + (n === 1 ? " copy" : " copies") + ": right in " + f(100 * this.P(v.f, n), 1) + "% of cases"; } },
    /* 106 */
    distill: { s: [["f", "fidelity at the start", 0.3, 0.98, 0.01, 0.75, 2]],
      g: function (F) { var x = (1 - F) / 3; return (F * F + x * x) / (F * F + 2 * F * x + 5 * x * x); },
      draw: function (k, v) { var me = this, s = Math.min(k.W - 60, k.H - 62), x0 = (k.W - s) / 2 + 10, ax = axes(k, x0, 22, s, k.H - 62, [0.25, 1], [0.25, 1], { xl: "fidelity before", yl: "fidelity after one round", xt: [0.25, 0.5, 0.75, 1], yt: [0.5, 0.75, 1] }), F = v.f, i, n; k.line(ax.X(0.25), ax.Y(0.25), ax.X(1), ax.Y(1), DIM, 1.5); k.plot(ax, this.g, [0.25, 1], A, 2.5); for (i = 0; i < 12; i++) { n = me.g(F); k.line(ax.X(F), ax.Y(F), ax.X(F), ax.Y(n), INK, 1.5); k.line(ax.X(F), ax.Y(n), ax.X(n), ax.Y(n), INK, 1.5); F = n; } k.circle(ax.X(v.f), ax.Y(v.f), 5, INK); },
      read: function (v) { var F = v.f, o = [F], i; for (i = 0; i < 4; i++) { F = this.g(F); o.push(F); } return o.map(function (q) { return f(q); }).join(" → "); } },
    /* 107 */
    chshgame: { s: [["b", "Bob's angle β", 0, 90, 1, 30, 0, "°"]],
      P: function (b) { b *= PI / 180; return 0.5 + (Math.cos(b) + Math.sin(b)) / 4; },
      draw: function (k, v) { var me = this, R = Math.min(k.W * 0.15, k.H * 0.24), x = k.W * 0.19, y = k.H * 0.45, b = v.b * PI / 180; k.circle(x, y, R, null, DIM); [[0, INK, "A₀"], [PI / 2, INK, "A₁"], [b, A, "B₀"], [-b, A, "B₁"]].forEach(function (u) { arrow(k, x, y, x + R * Math.sin(u[0]), y - R * Math.cos(u[0]), u[1], 2); }); k.text("white: Alice", x, y + R + 20, { size: 12, color: INK }); k.text("amber: Bob", x, y + R + 37, { size: 12, color: A });
        var ax = axes(k, k.W * 0.47, 22, k.W * 0.49, k.H - 62, [0, 90], [0.7, 0.9], { xl: "angle β", yl: "chance to win", xt: [0, 45, 90], yt: [0.75, 0.85] }); k.line(ax.X(0), ax.Y(0.75), ax.X(90), ax.Y(0.75), RED, 1.5, [5, 4]); k.text("classical", ax.X(45), ax.Y(0.75) + 17, { size: 12, color: RED }); k.plot(ax, function (q) { return me.P(q); }, [0, 90], A, 2.5); k.circle(ax.X(v.b), ax.Y(this.P(v.b)), 6, A); },
      read: function (v) { return "wins " + f(100 * this.P(v.b), 1) + "% · classical limit 75% · quantum limit 85.4%"; } },
    /* 108 */
    tabsize: { s: [["n", "qubits", 1, 100, 1, 30, 0]],
      say: function (b) { var u = [[1e18, "EB"], [1e15, "PB"], [1e12, "TB"], [1e9, "GB"], [1e6, "MB"], [1e3, "kB"]], i; if (b >= 1e21) return "10^" + Math.floor(Math.log10(b)) + " bytes"; for (i = 0; i < u.length; i++) if (b >= u[i][0]) return f(b / u[i][0], b / u[i][0] < 10 ? 1 : 0) + " " + u[i][1]; return Math.ceil(b) + " bytes"; },
      draw: function (k, v) { var ax = axes(k, 40, 22, k.W - 56, k.H - 62, [1, 100], [0, 33], { xl: "number of qubits", yl: "memory (powers of ten, bytes)", xt: [1, 25, 50, 75, 100], yt: [0, 10, 20, 30] }), a = function (n) { return Math.log10(16) + n * Math.log10(2); }, b = function (n) { return Math.log10(Math.max(1, 2 * n * n / 8)); }; k.line(ax.X(1), ax.Y(16), ax.X(100), ax.Y(16), DIM, 1, [4, 4]); k.text("largest computers", ax.X(80), ax.Y(16) + 16, { size: 12 }); k.plot(ax, a, [1, 100], RED, 2.5); k.plot(ax, b, [1, 100], A, 2.5); k.circle(ax.X(v.n), ax.Y(a(v.n)), 5, RED); k.circle(ax.X(v.n), ax.Y(b(v.n)), 5, A); },
      read: function (v) { return "amplitudes: " + this.say(16 * Math.pow(2, v.n)) + " · rules: " + this.say(2 * v.n * v.n / 8); } },
    /* 109 */
    spiders: { s: [["a", "first phase", 0, 315, 45, 45, 0, "°"], ["b", "second phase", 0, 315, 45, 45, 0, "°"]],
      nm: function (d) { return { 0: "nothing", 45: "T", 90: "S", 135: "S and T", 180: "Z", 225: "Z and T", 270: "Z and S", 315: "T backwards" }[d]; },
      draw: function (k, v) { var w = k.W, y = [k.H * 0.28, k.H * 0.74], r = Math.min(24, w * 0.065), s = (v.a + v.b) % 360; k.line(w * 0.08, y[0], w * 0.92, y[0], INK, 2); k.line(w * 0.08, y[1], w * 0.92, y[1], INK, 2); [[w * 0.33, y[0], v.a], [w * 0.67, y[0], v.b], [w * 0.5, y[1], s]].forEach(function (u) { k.circle(u[0], u[1], r, A); k.text(u[2] + "°", u[0], u[1] + 4, { size: 12, color: "#14120f" }); }); arrow(k, w * 0.5, y[0] + r + 12, w * 0.5, y[1] - r - 12, DIM, 2); k.text("fuse", w * 0.5 + 24, (y[0] + y[1]) / 2 + 4, { size: 13 }); },
      read: function (v) { var s = (v.a + v.b) % 360, c = function (d) { return d / 45 % 2; }; return "result: " + this.nm(s) + " · expensive T gates " + (c(v.a) + c(v.b)) + " → " + c(s); } },
    /* 110 */
    signs: { s: [["m", "answers that are yes", 0, 16, 1, 4, 0]],
      draw: function (k, v) { var w = Math.min(28, (k.W - 40) / 16), x0 = (k.W - 16 * w) / 2, y = k.H * 0.36, a = 1 - v.m / 8, i, X; for (i = 0; i < 16; i++) { var up = (i * 7) % 16 >= v.m; k.rr(x0 + i * w + 2, up ? y - 44 : y, w - 4, 44, 3, up ? A : RED); } k.line(x0 - 6, y, k.W - x0 + 6, y, DIM, 1.5); X = function (q) { return k.W / 2 + q * k.W * 0.38; }; y = k.H * 0.76; k.line(X(-1), y, X(1), y, DIM, 2); [-1, 0, 1].forEach(function (q) { k.line(X(q), y - 6, X(q), y + 6, DIM, 1.5); k.text(String(q).replace("-", "−"), X(q), y + 24, { size: 12 }); }); k.circle(X(a), y, 7, A); k.text("average sign", k.W / 2, y - 18, { size: 13 }); },
      read: function (v) { var a = 1 - v.m / 8; return "average sign " + f(a, 3) + " · chance to read all zeros " + f(a * a, 3); } },
    /* 111 */
    simon: { s: [["n", "bits in the secret", 4, 60, 1, 20, 0]],
      draw: function (k, v) { var ax = axes(k, 40, 22, k.W - 56, k.H - 62, [4, 60], [0, 10], { xl: "bits in the secret", yl: "questions (powers of ten)", xt: [4, 20, 40, 60], yt: [0, 3, 6, 9] }), c = function (n) { return n / 2 * Math.log10(2) + 0.07; }, q = function (n) { return Math.log10(n + 1); }; k.plot(ax, c, [4, 60], RED, 2.5); k.plot(ax, q, [4, 60], A, 2.5); k.circle(ax.X(v.n), ax.Y(c(v.n)), 6, RED); k.circle(ax.X(v.n), ax.Y(q(v.n)), 6, A); },
      read: function (v) { return "for an even chance, classical: about " + Math.round(1.18 * Math.pow(2, v.n / 2)).toLocaleString("en-GB") + " · quantum: about " + (v.n + 1) + " runs"; } },
    /* 112 */
    qftpeaks: { s: [["r", "period r", 2, 16, 1, 5, 0], ["x", "start x₀", 0, 15, 1, 0, 0]],
      P: function (r, x0) { var N = 64, o = [], k, x, re, im, M = 0; x0 %= r; for (x = x0; x < N; x += r) M++; for (k = 0; k < N; k++) { re = im = 0; for (x = x0; x < N; x += r) { re += Math.cos(2 * PI * k * x / N); im += Math.sin(2 * PI * k * x / N); } o.push((re * re + im * im) / N / M); } return o; },
      draw: function (k, v) { var p = this.P(v.r, v.x), x0 = 16, w = (k.W - 32) / 64, y = [k.H * 0.28, k.H - 34], mx = Math.max.apply(null, p), i; k.text("before: the rhythm", k.W / 2, 16, { size: 12 }); for (i = 0; i < 64; i++) if (i % v.r === v.x % v.r) k.rr(x0 + i * w, y[0] - k.H * 0.15, Math.max(2, w * 0.7), k.H * 0.15, 1, INK); k.line(x0, y[0], k.W - x0, y[0], DIM, 1); k.text("after: the peaks", k.W / 2, k.H * 0.28 + 24, { size: 12 }); for (i = 0; i < 64; i++) { var h = k.H * 0.38 * p[i] / mx; k.rr(x0 + i * w, y[1] - h, Math.max(2, w * 0.7), Math.max(0.5, h), 1, A); } k.line(x0, y[1], k.W - x0, y[1], DIM, 1); [0, 16, 32, 48, 63].forEach(function (q) { k.text(q + "", x0 + (q + 0.4) * w, y[1] + 18, { size: 11 }); }); },
      read: function (v) { return "peaks every 64/" + v.r + " = " + f(64 / v.r, 64 % v.r ? 1 : 0) + " · the start changes nothing below"; } },
    /* 113 */
    hands: { s: [["p", "phase φ", 0, 0.999, 0.001, 0.3, 3]],
      draw: function (k, v) { var n = 5, w = k.W / n, R = w * 0.38, y = k.H * 0.42, i; for (i = 0; i < n; i++) { var x = w * (i + 0.5), a = 2 * PI * v.p * Math.pow(2, i), b = Math.floor(v.p * Math.pow(2, i + 1)) % 2; k.circle(x, y, R, null, DIM); arrow(k, x, y, x + R * 0.9 * Math.sin(a), y - R * 0.9 * Math.cos(a), A, 2.5); k.text("×" + Math.pow(2, i), x, y - R - 10, { size: 13 }); k.text(b + "", x, y + R + 28, { size: 20, color: INK }); } k.text("right half: 0 · left half: 1", k.W / 2, k.H - 10, { size: 12 }); },
      read: function (v) { var s = "", i, m = 0; for (i = 1; i <= 5; i++) { var b = Math.floor(v.p * Math.pow(2, i)) % 2; s += b; m += b / Math.pow(2, i); } return "φ = 0." + s + "… in bits, so between " + f(m, 3) + " and " + f(m + 1 / 32, 3); } },
    /* 114 */
    period: { s: [["a", "base a", 2, 20, 1, 2, 0]],
      g: function (a, b) { while (b) { var t = a % b; a = b; b = t; } return a; },
      r: function (a) { var y = a, r = 1; while (y !== 1) { y = y * a % 21; r++; } return r; },
      draw: function (k, v) { var ax = axes(k, 40, 22, k.W - 56, k.H - 62, [0, 18], [0, 21], { xl: "power x", yl: "remainder of aˣ", xt: [0, 6, 12, 18], yt: [0, 7, 14, 21] }), y = 1, x, o, r = this.g(v.a, 21) === 1 ? this.r(v.a) : 0; for (x = 0; x <= 18; x++) { if (o) k.line(o[0], o[1], ax.X(x), ax.Y(y), "rgba(255,181,71,.35)", 1.5); o = [ax.X(x), ax.Y(y)]; k.circle(o[0], o[1], r && x % r === 0 ? 6 : 4, r && x % r === 0 ? A : INK); y = y * v.a % 21; } },
      read: function (v) { var d = this.g(v.a, 21), r, h, i; if (d > 1) return v.a + " shares the factor " + d + " with 21: lucky, already done"; r = this.r(v.a); if (r % 2) return "period " + r + " is odd: try another base"; for (h = 1, i = 0; i < r / 2; i++) h = h * v.a % 21; if (h === 20) return "period " + r + ", but halfway you are at −1: try another base"; return "period " + r + " · factors gcd(" + (h - 1) + ", 21) = " + this.g(h - 1, 21) + " and gcd(" + (h + 1) + ", 21) = " + this.g(h + 1, 21); } },
    /* 115 */
    grover: { s: [["n", "rounds", 0, 8, 1, 1, 0]],
      a: function (n) { var o = 0.25, m = 0.25, i, s; for (i = 0; i < n; i++) { m = -m; s = (15 * o + m) / 16; o = 2 * s - o; m = 2 * s - m; } return [o, m]; },
      draw: function (k, v) { var q = this.a(v.n), w = (k.W - 30) / 16, y = k.H * 0.55, s = k.H * 0.44, i, av = (15 * q[0] - q[1]) / 16; k.line(12, y, k.W - 12, y, DIM, 1.5); for (i = 0; i < 16; i++) { var a = i === 10 ? q[1] : q[0], h = a * s; k.rr(15 + i * w + w * 0.15, h > 0 ? y - h : y, w * 0.7, Math.max(1, Math.abs(h)), 2, i === 10 ? A : "rgba(236,230,218,.55)"); } k.line(12, y - av * s, k.W - 12, y - av * s, RED, 1.5, [5, 4]); k.text("the next mirror line", k.W * 0.25, y - av * s - 8, { size: 12, color: RED }); k.text("marked", 15 + 10.5 * w, k.H - 8, { size: 12, color: A }); },
      read: function (v) { var p = Math.pow(this.a(v.n)[1], 2); return "chance to find the marked card: " + f(100 * p, 1) + "%" + (v.n === 3 ? " · best place to stop" : v.n > 3 ? " · too far" : ""); } },
    /* 116 */
    vernier: { s: [["k", "longest run (doublings)", 0, 6, 1, 2, 0]],
      L: function (K) { var th = Math.asin(Math.sqrt(0.3)), ks = [0], i; for (i = 0; i < K; i++) ks.push(Math.pow(2, i)); return function (a) { var t = Math.asin(Math.sqrt(a)), s = 0; ks.forEach(function (q) { var p = Math.pow(Math.sin((2 * q + 1) * th), 2), r = Math.min(1 - 1e-9, Math.max(1e-9, Math.pow(Math.sin((2 * q + 1) * t), 2))); s += 20 * (p * Math.log(r / p) + (1 - p) * Math.log((1 - r) / (1 - p))); }); return Math.exp(s); }; },
      draw: function (k, v) { var ax = axes(k, 20, 22, k.W - 36, k.H - 62, [0.0005, 0.9995], [0, 1.08], { xl: "possible share a (the true one is 0.30)", xt: [0.1, 0.3, 0.5, 0.7, 0.9] }), g = this.L(v.k); k.text("how well it fits all counts", 24, 14, { size: 12, align: "left" }); shade(k, ax, g, 0.001, 0.999); k.plot(ax, g, [0.001, 0.999], A, 2, 1600); },
      read: function (v) { var g = this.L(v.k), lo = 0.3, hi = 0.3; while (g(lo) > 0.6065 && lo > 0.001) lo -= 1e-5; while (g(hi) > 0.6065) hi += 1e-5; return "20 counts for each length · error about ±" + f((hi - lo) / 2, 4); } },
    /* 117 */
    columns: { s: [["t", "time", 0, 14, 0.1, 5, 1]],
      n: 18,
      Q: function (T) { var n = this.n, re = [], im = [], i, s, st = Math.max(1, Math.ceil(T / 0.05)), h = T / st, g = function (i) { return i === n / 2 - 1 ? 2 : Math.SQRT2; }; for (i = 0; i < n; i++) { re.push(i ? 0 : 1); im.push(0); } function D(x) { return x.map(function (_, i) { return (i ? g(i - 1) * x[i - 1] : 0) + (i < n - 1 ? g(i) * x[i + 1] : 0); }); } for (s = 0; s < st; s++) { var a = re.slice(), b = im.slice(), c = 1, j, u, w; for (j = 1; j <= 5; j++) { u = D(b); w = D(a).map(function (z) { return -z; }); c = h / j; a = u.map(function (z) { return z * c; }); b = w.map(function (z) { return z * c; }); re = re.map(function (z, i) { return z + a[i]; }); im = im.map(function (z, i) { return z + b[i]; }); } } return re.map(function (z, i) { return z * z + im[i] * im[i]; }); },
      C: function (T) { var n = this.n, p = [1], i, s, st = Math.ceil(T * 40), h = 1 / 40; for (i = 1; i < n; i++) p.push(0); for (s = 0; s < st; s++) { var o = p.slice(); for (i = 0; i < n; i++) { var up = i === n - 1 ? 0 : i < n / 2 - 1 ? 2 : i === n / 2 - 1 ? 2 : 1, dn = i === 0 ? 0 : i > n / 2 ? 2 : i === n / 2 ? 2 : 1; o[i] -= h * (up + dn) * p[i]; if (up) o[i + 1] += h * up * p[i]; if (dn) o[i - 1] += h * dn * p[i]; } p = o; } return p; },
      draw: function (k, v) { var q = this.Q(v.t), c = this.C(v.t), n = this.n, w = (k.W - 28) / n, i, y = k.H - 36, h = k.H - 66; for (i = 0; i < n; i++) { k.rr(14 + i * w + 1, y - h * Math.min(1, q[i]), w * 0.42, Math.max(1, h * Math.min(1, q[i])), 2, A); k.rr(14 + i * w + w * 0.46, y - h * Math.min(1, c[i]), w * 0.42, Math.max(1, h * Math.min(1, c[i])), 2, INK); } k.line(12, y, k.W - 12, y, DIM, 1); k.text("start", 26, y + 18, { size: 12 }); k.text("middle", k.W / 2, y + 18, { size: 12 }); k.text("goal", k.W - 26, y + 18, { size: 12 }); },
      read: function (v) { var n = this.n; return "at the goal: quantum " + f(100 * this.Q(v.t)[n - 1], 1) + "% · classical " + f(100 * this.C(v.t)[n - 1], 2) + "%"; } },
    /* 118 */
    zigzag: { s: [["r", "steps", 1, 30, 1, 4, 0]],
      rot: function (p, ax, a) { var c = Math.cos(a), s = Math.sin(a), x = p[0], y = p[1], z = p[2], d = (ax[0] * x + ax[1] * y + ax[2] * z) * (1 - c); return [x * c + (ax[1] * z - ax[2] * y) * s + ax[0] * d, y * c + (ax[2] * x - ax[0] * z) * s + ax[1] * d, z * c + (ax[0] * y - ax[1] * x) * s + ax[2] * d]; },
      end: function (r) { var p = [0, 0, 1], i; for (i = 0; i < r; i++) { p = this.rot(p, [0, 0, 1], 2 / r); p = this.rot(p, [1, 0, 0], 2 / r); } return p; },
      draw: function (k, v) { var me = this, R = Math.min(k.W * 0.42, k.H * 0.43), x = k.W / 2, y = k.H / 2, P = function (q) { return [x + R * (q[1] * 0.9 + q[0] * 0.42), y - R * (q[2] * 0.93 - q[0] * 0.3 + q[1] * 0.12)]; }, s = Math.SQRT1_2, i, j, p, o, n; k.circle(x, y, R * 1.01, null, DIM); for (o = null, i = 0; i <= 72; i++) { n = P([Math.cos(i * PI / 36), Math.sin(i * PI / 36), 0]); if (o) k.line(o[0], o[1], n[0], n[1], "rgba(236,230,218,.18)", 1); o = n; }
        for (o = null, i = 0; i <= 60; i++) { n = P(me.rot([0, 0, 1], [s, 0, s], 2 * Math.SQRT2 * i / 60)); if (o) k.line(o[0], o[1], n[0], n[1], INK, 2.5); o = n; } k.circle(o[0], o[1], 5, INK); p = [0, 0, 1]; o = P(p); for (i = 0; i < v.r; i++) [[0, 0, 1], [1, 0, 0]].forEach(function (a) { for (j = 0; j < 10; j++) { p = me.rot(p, a, 0.2 / v.r); n = P(p); k.line(o[0], o[1], n[0], n[1], A, 2); o = n; } }); k.circle(o[0], o[1], 5, A); },
      read: function (v) { var a = this.end(v.r), b = this.rot([0, 0, 1], [Math.SQRT1_2, 0, Math.SQRT1_2], 2 * Math.SQRT2), d = Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); return "distance between the two ends: " + f(d, 3); } },
    /* 119 */
    twotap: { s: [["p", "wait φ", 0, 180, 5, 45, 0, "°"]],
      P: function (x, p) { p *= PI / 180; var a = x * x, b = 1 - a; return a * a + b * b - 2 * a * b * Math.cos(2 * p); },
      draw: function (k, v) { var me = this, ax = axes(k, 40, 22, k.W - 56, k.H - 62, [-1, 1], [0, 1.05], { xl: "hidden number x", yl: "chance to come back", xt: [-1, -0.5, 0, 0.5, 1], yt: [0, 0.5, 1] }); k.plot(ax, function (x) { return me.P(x, 0); }, [-1, 1], DIM, 1.5); k.plot(ax, function (x) { return me.P(x, v.p); }, [-1, 1], A, 2.5); },
      read: function (v) { return "lowest value " + f(Math.pow(Math.sin(v.p * PI / 180), 2)) + (v.p === 90 ? " · the second turn undoes the first" : v.p % 180 === 0 ? " · this is T₂ squared" : " · faint line: no wait"); } },
    /* 120 */
    solve: { s: [["k", "condition number κ", 1, 10, 0.1, 2, 1], ["b", "direction of b", 0, 180, 5, 0, 0, "°"]],
      q: function (v) { var b = v.b * PI / 180 - PI / 4, u = Math.cos(b), w = Math.sin(b); return { x: [u / v.k, w], p: u * u / v.k / v.k + w * w }; },
      draw: function (k, v) { var q = this.q(v), R = Math.min(k.W * 0.4, k.H * 0.42), x = k.W / 2, y = k.H / 2, b = v.b * PI / 180, s = Math.SQRT1_2, X = (q.x[0] - q.x[1]) * s, Y = (q.x[0] + q.x[1]) * s; k.line(x - R * s, y + R * s, x + R * s, y - R * s, RED, 1.5, [5, 4]); k.line(x - R * s, y - R * s, x + R * s, y + R * s, DIM, 1.5, [5, 4]); k.text("stretched ×" + f(v.k, 1), x + R * s + 6, y - R * s - 8, { size: 12, color: RED }); k.text("×1", x + R * s + 12, y + R * s + 6, { size: 12 }); k.circle(x, y, R, null, "rgba(236,230,218,.15)"); arrow(k, x, y, x + R * Math.cos(b), y - R * Math.sin(b), INK, 2.5); k.text("b", x + (R + 13) * Math.cos(b), y - (R + 13) * Math.sin(b) + 5, { size: 15, color: INK }); arrow(k, x, y, x + R * X, y - R * Y, A, 3); k.text("x", x + R * X * 0.5 + 12, y - R * Y * 0.5 + 16, { size: 15, color: A }); },
      read: function (v) { return "chance that the helper says yes: " + f(100 * this.q(v).p, 1) + "% · worst case 1/κ² = " + f(100 / v.k / v.k, 1) + "%"; } },
    /* 121 */
    sampletree: { s: [["u", "random number", 0, 0.99, 0.01, 0.4, 2]],
      x: [3, 1, 0, 2, 5, 1, 4, 2],
      draw: function (k, v) { var L = [this.x.map(function (q) { return q * q; })], i, j, w = k.W / 8, h = (k.H - 40) / 3, X = function (l, i) { return w * Math.pow(2, l) * (i + 0.5); }, Y = function (l) { return k.H - 22 - l * h; }, on = {}, u, n = 0, sz = k.W < 420 ? 11 : 13; for (i = 0; i < 3; i++) { var o = []; for (j = 0; j < L[i].length; j += 2) o.push(L[i][j] + L[i][j + 1]); L.push(o); } u = v.u * L[3][0]; on["3,0"] = 1; for (i = 2; i >= 0; i--) { n *= 2; if (u >= L[i][n]) { u -= L[i][n]; n++; } on[i + "," + n] = 1; }
        for (i = 0; i < 3; i++) L[i].forEach(function (q, j) { var hit = on[i + "," + j]; k.line(X(i, j), Y(i), X(i + 1, j >> 1), Y(i + 1), hit ? A : "rgba(236,230,218,.2)", hit ? 3 : 1.5); }); L.forEach(function (r, i) { r.forEach(function (q, j) { var hit = on[i + "," + j]; k.circle(X(i, j), Y(i), k.W < 420 ? 14 : 17, hit ? A : "#26221d"); k.text(q + "", X(i, j), Y(i) + 4, { size: sz, color: hit ? "#14120f" : INK }); }); }); },
      read: function (v) { var c = 0, i, t = 60; for (i = 0; i < 8; i++) { c += this.x[i] * this.x[i]; if (v.u * t < c) break; } return "found place " + (i + 1) + " with the entry " + this.x[i] + " · its chance is " + this.x[i] * this.x[i] + "/60"; } },
    /* 122 */
    knob: { s: [["t", "knob θ", -90, 90, 1, 0, 0, "°"]],
      E: function (d) { d *= PI / 90; return -1.0411 - 0.7958 * Math.cos(d) + 0.1809 * Math.sin(d); },
      draw: function (k, v) { var me = this, ax = axes(k, 46, 22, k.W - 62, k.H - 62, [-135, 135], [-2, -0.1], { xl: "knob θ (degrees)", yl: "energy (hartree)", xt: [-90, 0, 90], yt: [-1.8, -1, -0.2] }), a = v.t - 45, b = v.t + 45; k.plot(ax, function (d) { return me.E(d); }, [-135, 135], A, 2.5); k.line(ax.X(a), ax.Y(me.E(a)), ax.X(b), ax.Y(me.E(b)), DIM, 1.5, [4, 4]); [a, b].forEach(function (d) { k.circle(ax.X(d), ax.Y(me.E(d)), 5, INK); }); k.circle(ax.X(v.t), ax.Y(me.E(v.t)), 7, A); },
      read: function (v) { return "energy " + f(this.E(v.t), 4) + " · slope " + f(this.E(v.t + 45) - this.E(v.t - 45), 3) + " per radian · lowest is −1.8572"; } },
    /* 123 */
    gorge: { s: [["n", "qubits", 1, 200, 1, 10, 0]],
      draw: function (k, v) { var ax = axes(k, 34, 22, k.W - 50, k.H - 62, [-180, 180], [0, 1.05], { xl: "all knobs together (degrees)", yl: "distance from the goal", xt: [-180, -90, 0, 90, 180], yt: [0, 1] }); k.plot(ax, function (d) { return 1 - Math.pow(Math.cos(d * PI / 360), 2 * v.n); }, [-180, 180], A, 2.5, 900); },
      read: function (v) { return "half-way width: ±" + f(2 * Math.acos(Math.pow(0.5, 1 / (2 * v.n))) * 180 / PI, 1) + "° · typical slope² " + (v.n < 9 ? f(0.125 * Math.pow(0.375, v.n - 1), 5) : "10^" + f(Math.log10(0.125) + (v.n - 1) * Math.log10(0.375), 0)); } },
    /* 124 */
    shadows: { s: [["n", "copies (powers of ten)", 1, 6, 0.05, 3.55, 2]],
      draw: function (k, v) { var N = Math.pow(10, v.n), w = (k.W - 60) / 6, i, y = k.H - 40, h = k.H - 74; k.line(46, y, k.W - 10, y, DIM, 1.5); k.line(46, y - h, k.W - 10, y - h, DIM, 1, [4, 4]); k.text("1", 34, y - h + 4, { size: 12 }); k.text("0", 34, y + 4, { size: 12 }); for (i = 1; i <= 6; i++) { var e = Math.min(1, Math.sqrt(Math.pow(3, i) / N)); k.rr(50 + (i - 1) * w, y - h * e, w * 0.7, Math.max(1, h * e), 3, e >= 1 ? RED : A); k.text(i + "", 50 + (i - 1) * w + w * 0.35, y + 18, { size: 13, color: INK }); } k.text("error, by number of qubits in the question", k.W / 2, 16, { size: 12 }); },
      read: function (v) { var N = Math.pow(10, v.n), e = function (q) { return f(Math.sqrt(Math.pow(3, q) / N), 3); }; return Math.round(N).toLocaleString("en-GB") + " copies · error for one qubit " + e(1) + ", for two " + e(2); } },
    /* 125 */
    crossing: { s: [["d", "link Δ", 0.1, 2, 0.05, 1, 2], ["v", "speed v", 0.1, 4, 0.1, 1, 1]],
      draw: function (k, v) { var ax = axes(k, 34, 22, k.W - 50, k.H - 62, [-4, 4], [-2.4, 2.4], { xl: "position on the path, v × t", yl: "energy", xt: [-4, -2, 0, 2, 4], yt: [-2, 0, 2], zeroY: true }), P = Math.exp(-PI * v.d * v.d / 2 / v.v), g = function (s) { return function (x) { return s * 0.5 * Math.sqrt(x * x + v.d * v.d); }; }; k.plot(ax, function (x) { return x / 2; }, [-4, 4], "rgba(236,230,218,.25)", 1); k.plot(ax, function (x) { return -x / 2; }, [-4, 4], "rgba(236,230,218,.25)", 1); k.plot(ax, g(1), [-4, 4], RED, 2); k.plot(ax, g(-1), [-4, 4], A, 2.5); k.circle(ax.X(3.6), ax.Y(g(1)(3.6)), 3 + 10 * Math.sqrt(P), RED); k.circle(ax.X(3.6), ax.Y(g(-1)(3.6)), 3 + 10 * Math.sqrt(1 - P), A); k.circle(ax.X(-3.6), ax.Y(g(-1)(3.6)), 13, A); },
      read: function (v) { var P = Math.exp(-PI * v.d * v.d / 2 / v.v); return "stays below: " + f(100 * (1 - P), 1) + "% · jumps up: " + f(100 * P, 1) + "%"; } },
    /* 126 */
    doublon: { s: [["u", "repulsion U", 0, 12, 0.5, 8, 1]],
      draw: function (k, v) { var ax = axes(k, 34, 22, k.W - 50, k.H - 62, [-180, 180], [-5, 13], { xl: "wave number K of the pair (degrees)", yl: "energy", xt: [-180, -90, 0, 90, 180], yt: [-4, 0, 4, 8, 12], zeroY: true }), c = k.ctx, d; c.fillStyle = "rgba(236,230,218,.18)"; c.beginPath(); for (d = -180; d <= 180; d += 4) c[d === -180 ? "moveTo" : "lineTo"](ax.X(d), ax.Y(4 * Math.cos(d * PI / 360))); for (d = 180; d >= -180; d -= 4) c.lineTo(ax.X(d), ax.Y(-4 * Math.cos(d * PI / 360))); c.fill(); if (v.u) k.plot(ax, function (d) { return Math.sqrt(v.u * v.u + 16 * Math.pow(Math.cos(d * PI / 360), 2)); }, [-180, 180], A, 3); k.text("two separate electrons", ax.X(0), ax.Y(0) - 8, { size: 12, color: INK }); },
      read: function (v) { return v.u ? "pair at rest: " + f(Math.sqrt(v.u * v.u + 16)) + " · above the band by " + f(Math.sqrt(v.u * v.u + 16) - 4) : "no repulsion, no pair"; } },
    /* 127 */
    porter: { s: [["f", "quality of the machine F", 0, 1, 0.01, 1, 2]],
      draw: function (k, v) { var ax = axes(k, 40, 22, k.W - 56, k.H - 62, [0, 7], [0, 1.03], { xl: "brightness x (average = 1)", yl: "share", xt: [0, 1, 2, 3, 4, 5, 6, 7], yt: [0, 0.5, 1] }), g = function (x) { return (v.f * x + 1 - v.f) * Math.exp(-x); }; k.plot(ax, function (x) { return Math.exp(-x); }, [0, 7], DIM, 2); shade(k, ax, g, 0, 7); k.plot(ax, g, [0, 7], A, 2.5); k.line(ax.X(1 + v.f), ax.Y(0), ax.X(1 + v.f), ax.Y(0.55), RED, 2, [5, 4]); k.text("average of the samples", ax.X(1 + v.f) + 6, ax.Y(0.57), { size: 12, color: RED, align: "left" }); },
      read: function (v) { return "average brightness " + f(1 + v.f) + " · score F = " + f(v.f) + " · grey: all outputs"; } },
    /* 128 */
    pathsum: { s: [["n", "Hadamards", 1, 6, 1, 3, 0], ["p", "phase gate between", 0, 180, 5, 45, 0, "°"]],
      paths: function (v) { var o = [], m, i, T = v.n; for (m = 0; m < Math.pow(2, T - 1); m++) { var a = 0, b = 0, c; for (i = 0; i < T; i++) { c = i < T - 1 ? (m >> i) & 1 : 0; if (b && c) a += PI; if (i < T - 1 && c) a += v.p * PI / 180; b = c; } o.push(a); } return o; },
      sum: function (v) { var s = Math.pow(2, -v.n / 2), x = 0, y = 0; this.paths(v).forEach(function (a) { x += s * Math.cos(a); y += s * Math.sin(a); }); return [x, y]; },
      draw: function (k, v) { var s = Math.pow(2, -v.n / 2), pts = [[0, 0]], mx = 0, x = 0, y = 0, lo = [0, 0], hi = [0, 0]; this.paths(v).forEach(function (a) { x += s * Math.cos(a); y += s * Math.sin(a); pts.push([x, y]); lo = [Math.min(lo[0], x), Math.min(lo[1], y)]; hi = [Math.max(hi[0], x), Math.max(hi[1], y)]; }); mx = Math.max((hi[0] - lo[0]) / (k.W - 80), (hi[1] - lo[1]) / (k.H - 80), 1 / 260); var X = function (p) { return k.W / 2 + (p[0] - (lo[0] + hi[0]) / 2) / mx; }, Y = function (p) { return k.H / 2 - (p[1] - (lo[1] + hi[1]) / 2) / mx; }, i; for (i = 1; i < pts.length; i++) arrow(k, X(pts[i - 1]), Y(pts[i - 1]), X(pts[i]), Y(pts[i]), "rgba(236,230,218,.6)", 1.5); if (Math.hypot(x, y) > 1e-6) arrow(k, X([0, 0]), Y([0, 0]), X([x, y]), Y([x, y]), A, 3.5); k.circle(X([0, 0]), Y([0, 0]), 4, INK); },
      read: function (v) { var q = this.sum(v); return this.paths(v).length + " path" + (v.n > 1 ? "s" : "") + " from 0 to 0 · chance " + f(q[0] * q[0] + q[1] * q[1], 3); } },
    /* 129 */
    clockwave: { s: [["t", "steps T", 2, 20, 1, 8, 0], ["j", "wave j", 0, 2, 1, 1, 0]],
      draw: function (k, v) { var n = v.t + 1, w = (k.W - 30) / n, y = k.H * 0.47, h = k.H * 0.34, i, X = function (i) { return 15 + (i + 0.5) * w; }, c = function (u) { return Math.cos(PI * v.j * (u + 0.5) / n); }; k.line(12, y, k.W - 12, y, DIM, 1.5); for (i = 0; i < n; i++) { var a = c(i) * h; k.rr(X(i) - w * 0.3, a > 0 ? y - a : y, w * 0.6, Math.max(1, Math.abs(a)), 2, v.j ? A : INK); k.circle(X(i), y, 2.5, INK); if (n < 13 || i % 5 === 0) k.text(i + "", X(i), k.H - 26, { size: 11 }); } k.text("tick of the clock", k.W / 2, k.H - 7, { size: 12 }); },
      read: function (v) { var E = 1 - Math.cos(PI * v.j / (v.t + 1)); return v.j ? "energy " + f(E, 4) + (v.j === 1 ? " · this is the gap" : "") : "energy 0: the history state"; } },
    /* 130 */
    ordegree: { s: [["n", "number of bits N", 4, 100, 1, 36, 0], ["d", "degree d", 1, 16, 1, 5, 0]],
      e: function (N, d) { return 1 / Math.cosh(d * Math.acosh(1 + 1 / (N - 1))); },
      draw: function (k, v) { var N = v.n, d = v.d, ax = axes(k, 40, 22, k.W - 56, k.H - 62, [0, N], [-0.15, 1.6], { xl: "number of ones w", yl: "polynomial", xt: [0, Math.round(N / 2), N], yt: [0, 1], zeroY: true }), T = function (x) { return Math.abs(x) <= 1 ? Math.cos(d * Math.acos(x)) : Math.cosh(d * Math.acosh(x)); }, p = function (w) { return 1 - T((N - w) / (N - 1)) / T(N / (N - 1)); }, i; k.line(ax.X(0), ax.Y(2 / 3), ax.X(N), ax.Y(2 / 3), RED, 1, [4, 4]); k.line(ax.X(0), ax.Y(4 / 3), ax.X(N), ax.Y(4 / 3), RED, 1, [4, 4]); k.plot(ax, p, [0, N], A, 2, 600); for (i = 0; i <= N; i++) k.circle(ax.X(i), ax.Y(p(i)), N > 50 ? 2 : 3, INK); },
      read: function (v) { var e = this.e(v.n, v.d), d = 1; while (this.e(v.n, d) > 1 / 3) d++; return "error " + f(e, 3) + (e <= 1 / 3 ? " · good enough" : " · too large") + " · needed: degree " + d + " ≈ " + f(d / Math.sqrt(v.n), 1) + " √N"; } },
    /* 131 */
    traps: { s: [["f", "share of traps", 0.05, 0.9, 0.01, 0.33, 2], ["k", "qubits spoiled", 0, 40, 1, 10, 0]],
      draw: function (k, v) { var ax = axes(k, 40, 22, k.W - 56, k.H - 62, [0, 40], [0, 1.05], { xl: "qubits spoiled by the server", yl: "chance to escape", xt: [0, 10, 20, 30, 40], yt: [0, 0.5, 1] }), i; for (i = 0; i <= 40; i++) k.circle(ax.X(i), ax.Y(Math.pow(1 - v.f, i)), i === v.k ? 7 : 3, i === v.k ? RED : A); },
      read: function (v) { var p = Math.pow(1 - v.f, v.k); return "chance to escape: " + (p > 0.001 ? f(100 * p, 1) + "%" : "less than one in " + Math.floor(Math.min(1e9, 1 / p)).toLocaleString("en-GB")); } },
    /* 132 */
    keyrate: { s: [["e", "share that Eve reads", 0, 1, 0.01, 0.2, 2]],
      h: function (q) { return q <= 0 || q >= 1 ? 0 : -(q * Math.log2(q) + (1 - q) * Math.log2(1 - q)); },
      draw: function (k, v) { var me = this, ax = axes(k, 40, 22, k.W - 56, k.H - 62, [0, 0.25], [0, 1.05], { xl: "error rate Q (percent)", yl: "share that stays secret", xt: [], yt: [0, 0.5, 1] }), q = v.e / 4, r = Math.max(0, 1 - 2 * me.h(q)); [0, 5, 11, 20, 25].forEach(function (x) { k.text(x + "", ax.X(x / 100), k.H - 22, { size: 11 }); }); k.line(ax.X(0.11), ax.Y(0), ax.X(0.11), ax.Y(1), RED, 1.5, [5, 4]); k.text("limit", ax.X(0.11) + 6, ax.Y(0.92), { size: 13, color: RED, align: "left" }); k.plot(ax, function (x) { return Math.max(0, 1 - 2 * me.h(x)); }, [0, 0.25], A, 2.5); k.circle(ax.X(q), ax.Y(r), 7, INK); },
      read: function (v) { var q = v.e / 4, r = 1 - 2 * this.h(q); return "errors " + f(100 * q, 1) + "% · " + (r > 0 ? "secret per bit " + f(r) : "too many: throw the key away"); } },
    /* 133 */
    lattice: { s: [["k", "tilt of the second arrow", 0, 12, 1, 0, 0], ["d", "height above the point", -0.4, 0.4, 0.05, 0.2, 2]],
      p: function (v) { var x = 0.1, y = 1 + v.d, c2 = Math.round(y), c1 = Math.round(x - v.k * y); return [x, y, c1 + v.k * c2, c2]; },
      draw: function (k, v) { var u = (k.W - 24) / 13, x0 = 12 + u * 3.5, y0 = k.H * 0.66, i, j, X = function (a) { return x0 + a * u; }, Y = function (b) { return y0 - b * u * 1.4; }, q = this.p(v); for (i = -3; i <= 9; i++) for (j = -1; j <= 3; j++) k.circle(X(i), Y(j), 2.5, DIM); arrow(k, X(0), Y(0), X(1), Y(0), A, 2.5); arrow(k, X(0), Y(0), X(Math.min(v.k, 9.3)), Y(v.k > 9.3 ? 9.3 / v.k : 1), A, 2.5); k.line(X(q[0]) - 6, Y(q[1]) - 6, X(q[0]) + 6, Y(q[1]) + 6, INK, 2.5); k.line(X(q[0]) - 6, Y(q[1]) + 6, X(q[0]) + 6, Y(q[1]) - 6, INK, 2.5); var ok = q[2] === 0 && q[3] === 1; k.circle(X(q[2]), Y(q[3]), 10, null, ok ? A : RED); },
      read: function (v) { var q = this.p(v), ok = q[2] === 0 && q[3] === 1; return ok ? "found the nearest point" : "wrong point, " + Math.abs(q[2]) + " to the " + (q[2] < 0 ? "left" : "right"); } },
    /* 134 */
    forge: { s: [["n", "qubits in the note", 1, 40, 1, 12, 0], ["t", "forgery number", 1, 100, 1, 1, 0]],
      bad: function (v, i) { var s = Math.sin((v.t * 127.1 + i * 311.7)) * 43758.5453; return s - Math.floor(s) < 0.25; },
      draw: function (k, v) { var c = 8, w = Math.min((k.W - 24) / c, (k.H - 20) / 5), x0 = (k.W - c * w) / 2, i, R = w * 0.38, rows = Math.ceil(v.n / c), y0 = (k.H - rows * w) / 2; for (i = 0; i < v.n; i++) { var x = x0 + (i % c + 0.5) * w, y = y0 + (Math.floor(i / c) + 0.5) * w, b = this.bad(v, i); k.rr(x - R, y - R, 2 * R, 2 * R, 5, b ? RED : "rgba(255,181,71,.75)"); if (b) { k.line(x - R / 2, y - R / 2, x + R / 2, y + R / 2, "#14120f", 2.5); k.line(x - R / 2, y + R / 2, x + R / 2, y - R / 2, "#14120f", 2.5); } } },
      read: function (v) { var i, b = 0, p = Math.pow(0.75, v.n); for (i = 0; i < v.n; i++) if (this.bad(v, i)) b++; return (b ? "found out at " + b + " place" + (b > 1 ? "s" : "") : "this one passes!") + " · chance to pass: " + (p > 0.001 ? f(100 * p, 1) + "%" : "1 in " + Math.round(1 / p).toLocaleString("en-GB")); } },
    /* 135 */
    addup: { s: [["e", "error angle per gate", 0.1, 5, 0.1, 1.1, 1, "°"], ["n", "gates", 1, 200, 1, 50, 0]],
      draw: function (k, v) { var e = v.e * PI / 180, ax = axes(k, 40, 22, k.W - 56, k.H - 62, [0, 200], [0, 1.03], { xl: "number of gates", yl: "chance of a wrong result", xt: [0, 50, 100, 150, 200], yt: [0, 0.5, 1] }), a = function (n) { return Math.pow(Math.sin(n * e / 2), 2); }, b = function (n) { return 0.5 * (1 - Math.pow(Math.cos(e), n)); }; k.plot(ax, a, [0, 200], RED, 2.5, 500); k.plot(ax, b, [0, 200], A, 2.5); k.circle(ax.X(v.n), ax.Y(a(v.n)), 6, RED); k.circle(ax.X(v.n), ax.Y(b(v.n)), 6, A); },
      read: function (v) { var e = v.e * PI / 180; return "one gate " + f(100 * Math.pow(Math.sin(e / 2), 2), 3) + "% · in step " + f(100 * Math.pow(Math.sin(v.n * e / 2), 2), 1) + "% · at random " + f(50 * (1 - Math.pow(Math.cos(e), v.n)), 2) + "%"; } },
    /* 136 */
    hamming: { s: [["e", "flipped place (0 = none)", 0, 7, 1, 5, 0]],
      draw: function (k, v) { var R = Math.min(k.W * 0.27, k.H * 0.3), cx = k.W / 2, cy = k.H * 0.52, d = R * 0.62, C = [[0, -d], [-d * 0.87, d * 0.5], [d * 0.87, d * 0.5]], w = [4, 2, 1], g = k.ctx; C.forEach(function (c, i) { var bad = v.e & w[i]; g.fillStyle = bad ? "rgba(224,114,90,.20)" : "rgba(255,181,71,.07)"; g.beginPath(); g.arc(cx + c[0], cy + c[1], R, 0, 7); g.fill(); k.circle(cx + c[0], cy + c[1], R, null, bad ? RED : DIM); }); for (var p = 1; p < 8; p++) { var x = 0, y = 0, n = 0; C.forEach(function (c, i) { if (p & w[i]) { x += c[0]; y += c[1]; n++; } }); var s = n === 1 ? 1.45 : n === 2 ? 0.98 : 0; k.circle(cx + x * s, cy + y * s, 14, p === v.e ? RED : "#26221d"); k.text(p + "", cx + x * s, cy + y * s + 5, { size: 14, color: p === v.e ? "#14120f" : INK }); } },
      read: function (v) { return v.e ? "failed questions: " + (v.e >> 2 & 1) + (v.e >> 1 & 1) + (v.e & 1) + " in binary = place " + v.e : "all questions are fine: no error"; } },
    /* 137 */
    heal: { s: [["t", "turn of qubit 1", 0, 180, 1, 40, 0, "°"]],
      draw: function (k, v) { var p = Math.pow(Math.sin(v.t * PI / 360), 2), y = [k.H * 0.12, k.H * 0.5, k.H * 0.86], xl = k.W * 0.27, xr = k.W * 0.73, box = function (x, y, s, c) { k.rr(x - k.W * 0.22, y - 17, k.W * 0.44, 34, 8, "#26221d", c); k.text(s, x, y + 5, { size: 13, color: INK }); }; k.line(k.W / 2, y[0], xl, y[1], A, 1 + 13 * (1 - p)); k.line(k.W / 2, y[0], xr, y[1], RED, 1 + 13 * p); k.line(xl, y[1], xl, y[2], A, 1 + 13 * (1 - p)); k.line(xr, y[1], xr, y[2], RED, 1 + 13 * p); box(k.W / 2, y[0], "a little turned", DIM); box(xl, y[1], "“all equal”", A); box(xr, y[1], "“1 differs”", RED); box(xl, y[2], "exactly healed", A); box(xr, y[2], "flip: healed", A); k.text(f(100 * (1 - p), 1) + "%", k.W * 0.2, k.H * 0.31, { size: 15, color: A }); k.text(f(100 * p, 1) + "%", k.W * 0.8, k.H * 0.31, { size: 15, color: RED }); },
      read: function (v) { return "either way the state is back, and nothing about it was learned"; } },
    /* 138 */
    fivecode: { s: [["q", "qubit", 1, 5, 1, 1, 0], ["e", "error: X, Y or Z", 1, 3, 1, 1, 0]],
      g: ["XZZXI", "IXZZX", "XIXZZ", "ZXIXZ"],
      hit: function (v, w) { var a = w[v.q - 1], b = "XYZ"[v.e - 1]; return a !== "I" && a !== b; },
      draw: function (k, v) { var me = this, w = (k.W - 70) / 5, h = (k.H - 50) / 5, i; for (i = 0; i < 5; i++) { k.circle(20 + w * (i + 0.5), 24, 15, i === v.q - 1 ? RED : "#26221d"); k.text(i === v.q - 1 ? "XYZ"[v.e - 1] : i + 1 + "", 20 + w * (i + 0.5), 29, { size: 14, color: i === v.q - 1 ? "#14120f" : INK }); } this.g.forEach(function (r, j) { var y = 62 + h * j, bad = me.hit(v, r); for (i = 0; i < 5; i++) { k.rr(20 + w * i + 3, y, w - 6, h - 8, 5, bad && i === v.q - 1 ? RED : "rgba(236,230,218,.08)"); k.text(r[i], 20 + w * (i + 0.5), y + h / 2 + 1, { size: 16, color: bad && i === v.q - 1 ? "#14120f" : r[i] === "I" ? DIM : INK }); } k.text(bad ? "−" : "+", k.W - 26, y + h / 2 + 3, { size: 22, color: bad ? RED : A }); }); },
      read: function (v) { var me = this; return "XYZ"[v.e - 1] + " on qubit " + v.q + " gives the pattern " + this.g.map(function (r) { return me.hit(v, r) ? "−" : "+"; }).join(" ") + " · no other single error does"; } },
    /* 139 */
    lambda: { s: [["p", "error rate p", 0.05, 2, 0.01, 0.3, 2, "%"]],
      draw: function (k, v) { var ax = axes(k, 46, 22, k.W - 62, k.H - 62, [3, 31], [-20, 1], { xl: "size of the net d", yl: "error (powers of ten)", xt: [3, 11, 21, 31], yt: [-20, -15, -10, -5, 0] }), d; for (d = 3; d <= 31; d += 2) { var y = -1 + (d + 1) / 2 * Math.log10(v.p); if (y >= -20) k.circle(ax.X(d), ax.Y(Math.min(1, y)), 5, v.p < 1 ? A : RED); } k.line(ax.X(3), ax.Y(-12), ax.X(31), ax.Y(-12), DIM, 1, [4, 4]); k.text("one in a trillion", ax.X(3) + 4, ax.Y(-12) - 6, { size: 12, align: "left" }); },
      read: function (v) { var L = 1 / v.p; if (v.p >= 1) return "at or above the limit: larger is not better"; var n = Math.ceil(11 / Math.log10(L) - 1e-9), d = 2 * n - 1; return "Λ = " + f(L, 1) + " · one in a trillion needs d = " + d + ": " + (2 * d * d - 1).toLocaleString("en-GB") + " qubits"; } },
    /* 140 */
    levels: { s: [["p", "error of the bricks", 0.05, 1.3, 0.01, 0.3, 2, "%"]],
      draw: function (k, v) { var i, w = (k.W - 50) / 6, y = k.H - 40, h = k.H - 74, l = Math.log10(v.p); k.text("zeros after the point, by level", k.W / 2, 16, { size: 12 }); for (i = 0; i < 6; i++) { var e = Math.max(0, 2 - Math.pow(2, i) * l), H = h * Math.min(1, e / 30); k.rr(28 + i * w, y - H, w * 0.7, Math.max(1, H), 3, v.p < 1 ? A : RED); k.text(e >= 100 ? Math.round(e) + "" : f(e, 1), 28 + i * w + w * 0.35, Math.max(y - H - 6, 34), { size: 12, color: e > 27 ? "#14120f" : INK }); k.text(i + "", 28 + i * w + w * 0.35, y + 18, { size: 13 }); } k.line(20, y, k.W - 14, y, DIM, 1.5); },
      read: function (v) { return v.p < 1 ? "below the limit of 1%: the zeros double with each level (beyond the first two)" : v.p > 1 ? "above the limit: more levels make it worse" : "exactly at the limit: nothing changes"; } },
    /* 141 */
    gkp: { s: [["s", "width of the teeth σ", 0.1, 0.8, 0.01, 0.3, 2]],
      draw: function (k, v) { var r = Math.sqrt(PI), ax = axes(k, 20, 22, k.W - 36, k.H - 62, [-2.5, 2.5], [0, 1.08], { xl: "position x (in units of √π)", xt: [-2, -1, 0, 1, 2] }), c = k.ctx, g = function (n) { return function (x) { return Math.exp(-Math.pow((x - n) * r / v.s, 2) / 2); }; }; c.fillStyle = "rgba(255,181,71,.10)"; [-2, 0, 2].forEach(function (n) { var a = Math.max(-2.5, n - 0.5), b = Math.min(2.5, n + 0.5); c.fillRect(ax.X(a), ax.Y(1.08), ax.X(b) - ax.X(a), ax.Y(0) - ax.Y(1.08)); }); [-1, 1].forEach(function (n) { k.plot(ax, g(n), [-2.5, 2.5], RED, 2, 400); }); [-2, 0, 2].forEach(function (n) { k.plot(ax, g(n), [-2.5, 2.5], A, 2, 400); }); },
      P: function (s) { var r = Math.sqrt(PI), q = 0, n = 4000, L = 8, i; for (i = 0; i < n; i++) { var x = (i + 0.5) / n * L; if (Math.round(x) % 2) q += Math.exp(-Math.pow(x * r / s, 2) / 2) * r / s / Math.sqrt(2 * PI) * L / n; } return 2 * q; },
      read: function (v) { var p = this.P(v.s); return "squeezing " + f(-10 * Math.log10(2 * v.s * v.s), 1).replace("-", "−") + " dB · chance of a flip " + (p > 1e-4 ? f(100 * p, 2) + "%" : "below 0.01%"); } },
    /* 142 */
    layouts: { s: [["n", "side of the square", 2, 32, 1, 10, 0]],
      draw: function (k, v) { var ax = axes(k, 46, 22, k.W - 62, k.H - 62, [4, 1024], [0, 350], { xl: "number of qubits", yl: "mean distance", xt: [4, 256, 512, 768, 1024], yt: [0, 100, 200, 300] }), n = v.n * v.n; k.plot(ax, function (x) { return (x + 1) / 3; }, [4, 1024], RED, 2.5); k.plot(ax, function (x) { return 2 / 3 * Math.sqrt(x); }, [4, 1024], A, 2.5); k.circle(ax.X(n), ax.Y((n + 1) / 3), 6, RED); k.circle(ax.X(n), ax.Y(2 / 3 * v.n), 6, A); k.text("line", ax.X(700), ax.Y(275), { size: 14, color: RED }); k.text("square", ax.X(800), ax.Y(34), { size: 14, color: A }); },
      read: function (v) { var n = v.n * v.n; return n + " qubits · line " + f((n + 1) / 3, 1) + " · square " + f(2 / 3 * v.n, 1); } },
    /* 143 */
    estimate: { s: [["p", "error rate p", 0.01, 0.6, 0.01, 0.1, 2, "%"], ["q", "good qubits", 50, 5000, 50, 1000, 0], ["n", "hard gates (powers of ten)", 6, 13, 0.1, 9, 1]],
      m: function (v) { var N = Math.pow(10, v.n), t = N * 1e-5, pl = 0.01 / (v.q * N * 10), k = Math.max(2, Math.ceil(Math.log10(pl / 0.1) / Math.log10(v.p) - 1e-9)), d = 2 * k - 1; return { t: t, pl: pl, d: d, q: v.q * 2 * (d + 1) * (d + 1) }; },
      draw: function (k, v) { var me = this, ax = axes(k, 46, 22, k.W - 62, k.H - 62, [0.01, 0.6], [4, 9], { xl: "error rate p (percent)", yl: "physical qubits (powers of ten)", xt: [0.1, 0.2, 0.3, 0.4, 0.5, 0.6], yt: [4, 5, 6, 7, 8, 9] }), g = function (p) { return Math.log10(me.m({ p: p, q: v.q, n: v.n }).q); }; k.plot(ax, g, [0.01, 0.6], A, 2.5, 300); k.circle(ax.X(v.p), ax.Y(g(v.p)), 7, INK); },
      read: function (v) { var r = this.m(v), t = r.t, s = t < 120 ? f(t, 0) + " s" : t < 7200 ? f(t / 60, 0) + " minutes" : t < 172800 ? f(t / 3600, 1) + " hours" : t < 6.3e7 ? f(t / 86400, 0) + " days" : f(t / 3.156e7, 1) + " years"; return "net d = " + r.d + " · " + (r.q < 1e6 ? Math.round(r.q / 1000) + " thousand" : f(r.q / 1e6, 1) + " million") + " qubits · " + s; } },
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
