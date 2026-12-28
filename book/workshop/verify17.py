"""Independent checks of the long problems for chapters 128 to 137 (mostly by building the states, codes and random processes themselves)."""
import itertools
from math import *
import numpy as np

bad = 0
def ck(name, a, b, tol=1e-9):
    global bad
    ok = abs(a * 1. - b * 1.) <= tol; bad += not ok
    print("ok  " if ok else "FAIL", name, a, b)

rng = np.random.default_rng(128)
I = np.eye(2, dtype=complex); X = np.array([[0, 1], [1, 0]], complex); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1]).astype(complex)
Had = (X + Z) / sqrt(2); P = dict(I=I, X=X, Y=Y, Z=Z)
def kr(*a):
    r = np.eye(1)
    for m in a: r = np.kron(r, m)
    return r
nm = lambda a: np.linalg.norm(a, 2)
mp = np.linalg.matrix_power
h = lambda p: 0 if p in (0, 1) else -p * log2(p) - (1 - p) * log2(1 - p)
pw = lambda s: kr(*[P[c] for c in s])
CZ = np.diag([1, 1, 1, -1]).astype(complex); CX = kr(np.diag([1, 0]), I) + kr(np.diag([0, 1]), X)
ket = lambda s: np.eye(2**len(s))[int(s, 2)].astype(complex)
plus = np.array([1, 1]) / sqrt(2)

# 128: cut a small circuit, 3 + 3 qubits with two crossing CZ gates
def lay(n): return kr(*[np.linalg.qr(rng.standard_normal((2, 2)) + 1j * rng.standard_normal((2, 2)))[0] for _ in range(n)])
def czs(n, prs): return np.diag([(-1.)**sum((k >> (n - 1 - i)) & (k >> (n - 1 - j)) & 1 for i, j in prs) for k in range(2**n)])
L = [lay(3) for _ in range(3)]; R = [lay(3) for _ in range(3)]
full = kr(L[2], R[2]) @ czs(6, [(2, 3)]) @ kr(L[1], R[1]) @ czs(6, [(2, 3)]) @ kr(L[0], R[0]) @ ket("000000")
pr = [np.diag([1, 0]), np.diag([0, 1])]; tot = 0
for a, c in itertools.product((0, 1), repeat=2):
    l = L[2] @ kr(I, I, pr[c]) @ L[1] @ kr(I, I, pr[a]) @ L[0] @ ket("000"); r = R[2] @ kr(mp(Z, c), I, I) @ R[1] @ kr(mp(Z, a), I, I) @ R[0] @ ket("000"); tot = tot + kr(l, r)
ck("128 four small pairs give the circuit", np.linalg.norm(tot - full), 0, 1e-12); ck("128 two terms", np.linalg.matrix_rank(CZ.reshape(2, 2, 2, 2).transpose(0, 2, 1, 3).reshape(4, 4)), 2); ck("128 memory", 2**54 / 1e15, 18.0, .1)
w = np.exp(1j * pi / 4); T = np.diag([1, w]); Sg = np.diag([1, 1j]); a, b = (1 + w) / 2, (1 - w) / 2; ck("128 T from Z", nm(a * I + b * Z - T), 0); ck("128 size", abs(a) + abs(b), 1.307, 1e-3)
b = (1 - w) / (1 - 1j); a = (w - 1j) / (1 - 1j); ck("128 T from S", nm(a * I + b * Sg - T), 0); ck("128 size S", abs(a) + abs(b), 1.082, 1e-3); W2 = (abs(a) + abs(b))**2; ck("128 terms", W2**50 / .01 / 1e3, 274.5, .5); ck("128 doubling", log(2) / log(W2), 4.4, .05)
ideal = np.array([1.]); 
for _ in range(6): ideal = np.kron(ideal, np.array([1, w]) / sqrt(2))
errs = []
for _ in range(300):
    v = 0
    for _ in range(40):
        t = np.array([1.])
        for _ in range(6): t = np.kron(t, plus * a / abs(a) if rng.random() < .5 else np.array([1, 1j]) / sqrt(2) * b / abs(b))
        v = v + t * W2**3 / 40
    errs.append(np.linalg.norm(v - ideal)**2)
ck("128 sampled sum below the bound", np.mean(errs) <= W2**6 / 40 * 1.05, True)
v = np.array([1, 2**-20]) ; f = mp(np.diag([.5, 1]), 20) @ v; ck("128 filters", (f @ f) / (v @ v) * 1e12, 1.82, .01); ck("128 equal", f[0], f[1]); ck("128 Grover", pi / 4 * 2**15 / 1e3, 25.7, .05)
mj = lambda n: sum(comb(n, k) * 2**k for k in range(0, n // 2 + 1)) / 3**n
ck("128 249 runs", mj(249) * 1e8, 3, .1); ck("128 bound 208", mj(208) < 1e-5, True); ck("128 bound holds", all(mj(n) <= exp(-n / 18) for n in range(1, 300, 2)), True); ck("128 million calls", ceil(18 * log(1e8)), 332)
e = 1e-3; U = np.linalg.qr(np.column_stack([np.array([sqrt(1 - e), 0, 0, sqrt(e)]), rng.standard_normal((4, 3))]))[0]; U = U * np.sign(U[0, 0]); cp = kr(U.T, I) @ kr(I, CX) @ kr(U, I) @ ket("000"); ck("128 distance", np.linalg.norm(cp - ket("000")), sqrt(2 * e), 1e-9); ck("128 427", 18 * log(2e10), 426.95, .05)

# 129
def chain(T, end): H = np.diag([.5] + [1.] * (T - 1) + [.5 + end]) - .5 * np.eye(T + 1, k=1) - .5 * np.eye(T + 1, k=-1); return np.linalg.eigvalsh(H)
ck("129 wrong ending", chain(10, 1)[0] * 1e3, 10.18, .005); ck("129 formula", chain(37, 1)[0], 1 - cos(pi / 76)); ck("129 gap", chain(10, 0)[1], .0405, 1e-4); ck("129 T 1000", chain(1000, 1)[0] * 1e6, 1.23, .005)
wd = [format(k, "010b") for k in range(1024)]; ck("129 clock words", sum("01" not in x for x in wd), 11); ck("129 broken", "0101010101".count("01"), 5); ck("129 broken 2", "1110111111".count("01"), 1); ck("129 counter", bin(511 ^ 512).count("1"), 10)
def ss(i, j, n): return sum(kr(*[p / 2 if k in (i, j) else I for k in range(n)]) for p in (X, Y, Z))
tr = ss(0, 1, 3) + ss(1, 2, 3) + ss(0, 2, 3); ck("129 triple", np.linalg.eigvalsh(tr)[0], -.75)
n = 8; H = sum(ss(i, (i + 1) % n, n) + .5 * ss(i, (i + 2) % n, n) for i in range(n)); E = np.linalg.eigvalsh(H); ck("129 ring", E[0] / n, -.375); ck("129 two answers", E[1], E[0], 1e-9); ck("129 not three", E[2] - E[0] > .1, True)
sg = np.array([0, 1, -1, 0]) / sqrt(2); d = kr(*[sg.reshape(4, 1)] * 4)[:, 0]; ck("129 pairs are a ground state", np.linalg.norm(H @ d + 3 * d), 0, 1e-9); ck("129 long row", .25 - log(2), -.443, 1e-3)
En = lambda s: s[0] * s[1] - 2 * s[1] * s[2] + 1.5 * s[2] * s[3] + s[0] - .5 * s[1] + 2 * s[2] + s[3]; all4 = sorted(itertools.product((1, -1), repeat=4), key=En); ck("129 line", En(all4[0]), -5); ck("129 arrows", all4[0] == (-1, 1, 1, -1), True)
J = [3, 1, 2, 4, -1.5]; ck("129 ring of five", min(-sum(J[i] * s[i] * s[(i + 1) % 5] for i in range(5)) for s in itertools.product((1, -1), repeat=5)), -9.5)

# 130: run Grover with and without the prize and measure the distance
def grover(N, T, k=None):
    u = np.ones(N) / sqrt(N); v = u.copy(); wt = np.zeros(N); D = 0
    for _ in range(T):
        wt += v**2
        if k is not None: v[k] *= -1
        v = 2 * u * (u @ v) - v
    return v, wt
N = 400
for T_ in (1, 3, 6): ck("130 distance below 2T/sqrt N", np.linalg.norm(grover(N, T_, 7)[0] - grover(N, T_)[0]) <= 2 * T_ / sqrt(N) + 1e-12, True)
ck("130 one look", grover(100, 1, 3)[0][3]**2 * 100, 8.76, .005); ck("130 four boxes", grover(4, 1, 3)[0][3]**2, 1); ck("130 hundred looks", grover(10**6, 100, 3)[0][3]**2 * 100, 3.99, .005)
hit = 0
for _ in range(1): hit = sum((c := rng.integers(100, size=400000)) == 0) + sum(rng.integers(99, size=int((c != 0).sum())) == 0) * 1.
ck("130 look and guess", hit / 400000, .02, .002)
n = 3; yes = [x for x in itertools.product((0, 1), repeat=9) if all(sum(x[3 * i:3 * i + 3]) == 1 for i in range(3))]; no = [x for x in itertools.product((0, 1), repeat=9) if sorted(sum(x[3 * i:3 * i + 3]) for i in range(3)) == [0, 1, 1]]
hd = lambda x, y: sum(p != q for p, q in zip(x, y)); ck("130 yes neighbours", {sum(hd(x, y) == 1 for y in no) for x in yes} == {3}, True); ck("130 no neighbours", {sum(hd(x, y) == 1 for y in yes) for x in no} == {3}, True)
al = log2((1 + sqrt(33)) / 4); ck("130 game", 2**(20 * al) / 1e3, 34.5, .05); r = np.arange(1000, 20000.); c = r + pi / 4 * 1e6 / np.sqrt(r); ck("130 best r", r[c.argmin()], 5363, 2); ck("130 looks", c.min() / 1e3, 16.1, .05)
q = np.cumprod(1 - np.arange(1, 9000) / (1e6 - np.arange(1, 9000))); ck("130 birthday", (2 + q.sum() - 1) / sqrt(pi * 1e6 / 2), 1, .02)

# 131
def blind(psi, th, de, s):
    st = CZ @ kr(np.diag([1, np.exp(1j * th)]) @ psi if False else psi.reshape(2, 1), plus.reshape(2, 1))[:, 0]; st = kr(np.diag([1, np.exp(1j * th)]), I) @ st
    bra = np.array([1, (-1)**s * np.exp(-1j * de)]) / sqrt(2); o = bra @ st.reshape(2, 2); return o / np.linalg.norm(o), np.linalg.norm(o)**2
rad = pi / 180; psi = np.array([.6, .8j]); D = lambda f: np.diag([1, np.exp(-1j * f)]); ov = lambda a, b: abs(np.vdot(a, b))
for th, r_ in itertools.product(np.arange(8) * pi / 4, (0, 1)):
    for s in (0, 1):
        o, p = blind(psi, th, 45 * rad + th + r_ * pi, s); ck("131 blind step", ov(o, mp(X, s ^ r_) @ Had @ D(45 * rad) @ psi), 1); ck("131 result is random", p, .5)
o, _ = blind(plus.astype(complex), 0, 45 * rad, 0); ck("131 chance", abs(o[0])**2, .854, 1e-3); ck("131 sign of the next angle", nm(D(.7) @ X - np.exp(-.7j) * X @ D(-.7)), 0); ck("131 delta", (225 + 45 + 180) % 360, 90)
ax = lambda t: cos(t) * Z + sin(t) * X; com = lambda a, b: a @ b - b @ a
A0, A1, B0, B1 = ax(.3), ax(1.7), ax(.9), ax(2.2); Sq = kr(A0, B0 + B1) + kr(A1, B0 - B1); ck("131 square", nm(Sq @ Sq - 4 * np.eye(4) + kr(com(A0, A1), com(B0, B1))), 0); ck("131 commutator", nm(com(A0, A1)), 2 * abs(sin(1.4)))
g = np.linspace(0, pi, 181); best = max(np.linalg.eigvalsh(kr(ax(0), ax(b) + ax(c)) + kr(ax(73.74 * rad), ax(b) - ax(c)))[-1] for b in g[::3] for c in g[::3]); ck("131 angle needed", best, 2.80, 3e-3)
test = rng.random((4000, 1000)) < .5; sp = np.zeros(1000, bool); sp[:500] = True; fail = (test & sp & (rng.random((4000, 1000)) < .5)).sum(1) / test.sum(1); ck("131 failed tests", fail.mean(), .25, .002); ck("131 spoiled computations", (~test & sp).sum(1).mean() / 500, .5, .005)
tw = (ket("010") + ket("111")) / sqrt(2); pr_ = abs(kr(Had, Had, Had) @ tw)**2; ck("131 clues", sum(abs(pr_[[0, 2, 5, 7]] - .25)), 0)
def rounds():
    seen, k = set(), 0
    while len(seen) < 2: k += 1; seen |= {int(rng.choice([0, 2, 5, 7]))} - {0}
    return k
ck("131 rounds", np.mean([rounds() for _ in range(20000)]), 10 / 3, .05)

# 132
c = .88; e0, e1 = np.array([1, 0]), np.array([c, sqrt(1 - c * c)]); st = (kr(ket("0").reshape(2, 1), e0.reshape(2, 1)) + kr(ket("1").reshape(2, 1), e1.reshape(2, 1)))[:, 0] / sqrt(2)
mi = np.array([1, -1]) / sqrt(2); ck("132 errors", np.linalg.norm(mi @ st.reshape(2, 2))**2, .06); ev = np.linalg.eigvalsh((np.outer(e0, e0) + np.outer(e1, e1)) / 2); ck("132 her entropy", -sum(ev * np.log2(ev)), h(.06)); ck("132 rate", 1 - h(.01) - h(.06), .592, 1e-3)
F = lambda n: factorial(n); Po = lambda m, n: exp(-m) * m**n / F(n); click = lambda m: sum(Po(m, k) * (1 - .99**k) for k in range(1, 40)); mu, nu = .5, .1; Qm, Qn = click(mu), click(nu); ck("132 clicks", Qm * 1e3, 4.99, .003); Y1 = mu / (mu * nu - nu * nu) * (Qn * exp(nu) - nu**2 / mu**2 * Qm * exp(mu)); ck("132 bound", Y1 * 1e3, 9.70, .005); ck("132 below the truth", Y1 < .01, True)
p2 = lambda m: sum(Po(m, k) for k in range(2, 40)); ck("132 spy", p2(nu) * Qm / p2(mu) * 1e4, 2.59, .005); ck("132 rate 400 km", -1e9 * log1p(-1e-8) / log(2), 14.4, .05); ck("132 section", -1e9 * log2(.99) / 1e6, 14.5, .05); ck("132 1000 km", 1 / (1.44e-11 * 3.156e7), 2200, 30)
ck("132 parity", sum(comb(10, k) * .25**k * .75**(10 - k) for k in range(0, 11, 2)), .5005, 1e-4); qm = .03 + 5 * sqrt(.03 * .97 / 1000); ck("132 safe rate", qm, .057, 1e-4); ck("132 key", 4000 * (1 - 1.16 * h(.03) - h(.057)) - 66, 1770, 2)

# 133
def mul(a, b, q=97):
    r = [0] * 8
    for i, j in itertools.product(range(4), repeat=2): r[i + j] += a[i] * b[j]
    return [(r[i] - r[i + 4]) % q for i in range(4)]
add = lambda *v: [sum(t) % 97 for t in zip(*v)]; A, s = [10, 3, 50, 7], [1, 0, -1, 1]; ck("133 product", mul(A, s) == [57, 57, 33, 14], True); bb = add(mul(A, s), [0, 1, 0, -1]); ck("133 b", bb == [57, 58, 33, 13], True)
r = [0, 1, 1, 0]; u = add(mul(A, r), [1, 0, 0, -1]); v = add(mul(bb, r), [0, -1, 1, 0], [48, 0, 48, 48]); ck("133 unlock", add(v, [-t for t in mul(u, s)]) == [48, 1, 50, 49], True); ck("133 size", 3 * 256 * 12 / 8, 1152)
pts = [(i * 87 + j * 66, i * 38 + j * 29) for i in range(-60, 61) for j in range(-60, 61) if (i, j) != (0, 0)]; ck("133 shortest", min(hypot(*p) for p in pts), sqrt(13)); ck("133 area", abs(87 * 29 - 38 * 66), 15); ck("133 LLL", 1.022**1024 / 1e9, 4.8, .05); ck("133 typical", sqrt(1024 / (2 * pi * exp(1))) * sqrt(3329), 450, 5)
ck("133 checksum", len(np.base_repr(960, 16)), 3); ck("133 tree", 67 * 32 + 320, 2464); y = pi / 4 * 2.**64 / 1e6 / 3.156e7; ck("133 years", y / 1e3, 459, 1); ck("133 machines", y * y / 1e11, 2.11, .01)

# 134
K = [np.array([[3, 0], [0, 1], [0, 1], [1, 0]]) / sqrt(12), np.array([[0, 1], [1, 0], [1, 0], [0, 3]]) / sqrt(12)]; ck("134 a real machine", nm(sum(k.T @ k for k in K) - np.eye(2)), 0)
for v in (ket("0"), ket("1"), plus, mi):
    v = np.real(v); ck("134 both pass", sum((np.kron(v, v) @ k @ v)**2 for k in K), .75); ck("134 one passes", sum(np.linalg.norm(v @ (k @ v).reshape(2, 2))**2 for k in K), 5 / 6)
def zeno(note, N):
    c, sn = cos(pi / 2 / N), sin(pi / 2 / N); Rt = np.array([[c, -sn], [sn, c]]); t = np.array([1., 0]); ok = 1
    for _ in range(N): j = (np.real(CX) @ np.kron(Rt @ t, note)).reshape(2, 2) @ note; q = j @ j; ok *= q; t = j / sqrt(q)
    return ok, t[1]**2
o = zeno(np.array([1., 0]), 1000); ck("134 watched", 1 - o[0], pi**2 / 4000, 1e-5); ck("134 stays", o[1], 0, 1e-9); ck("134 minus stays", zeno(np.real(mi), 1000)[1], 0, 1e-4); o = zeno(np.real(plus), 1000); ck("134 plus turns", o[0] * o[1], 1); ck("134 visits", pi**2 / 4 / 1e-4 / 1e3, 24.7, .05)
fl = rng.random(2 * 10**6) < .7; x1, x2 = fl[::2], fl[1::2]; vn = lambda z: (z[: len(z) // 2 * 2:2] != z[1: len(z) // 2 * 2:2]).sum() / 2e6; eq = x1 == x2
ck("134 simple", vn(fl), .21, 1e-3); ck("134 first hidden coin", vn(eq), .122, 1e-3); ck("134 all three", vn(fl) + vn(eq) + vn(x1[eq]), .370, 2e-3)
gs = lambda S: .5 * (1 + sqrt(max(0, 2 - S * S / 4))); m_ = -log2(gs(2.7)); ck("134 bits", m_, .493, 1e-3); ck("134 gain", m_ - h(.01) - .02, .392, 1e-3); ck("134 ends", gs(2), 1); ck("134 ends 2", gs(2 * sqrt(2)), .5, 1e-6); ck("134 first experiment", -log2(gs(2.414)) * 3016, 610, 10)

# 135
t = 22.5e-6; ck("135 bell", np.cos(2 * pi * t * rng.normal(0, 1e4, 10**6)).mean(), exp(-1), 3e-3); tt = (np.arange(4000) + .5) / 4000; ar = lambda sg: (sg * 1e8 * tt * 50e-6).mean() * 50e-6 * 360
ck("135 one echo", abs(ar(np.where(tt < .5, 1, -1))), 22.5, .01); ck("135 none", ar(1), 45, .01); ck("135 two", ar(np.where((tt < .25) | (tt > .75), 1, -1)), 0, 1e-9)
p = .5**(1 / 400); ck("135 r", (1 - p) / 2 * 1e4, 8.66, .005); ck("135 gate", (1 - .9965 / .99827) / 2 * 1e4, 8.87, .01); ep = 2 * asin(sqrt(1.5e-3)); V = np.cos(ep / 2) * I - 1j * sin(ep / 2) * X; vs = rng.standard_normal((200000, 2)) + 1j * rng.standard_normal((200000, 2)); vs /= np.linalg.norm(vs, axis=1)[:, None]; ck("135 average", 1 - (abs((vs.conj() * (vs @ V.T)).sum(1))**2).mean(), 1e-3, 1e-5); ck("135 worst", sin(ep / 2) * 100, 3.87, .01)
an = 72 * rad; zz = np.diag(np.exp(-1j * an / 4 * np.array([1, -1, -1, 1]))); q = zz @ np.kron(plus, plus); rho = np.einsum('ab,cb->ac', q.reshape(2, 2), q.reshape(2, 2).conj()); ck("135 arrow", 2 * abs(rho[0, 1]), .809, 1e-3); hz = np.diag(np.exp(-1j * an / 8 * np.array([1, -1, -1, 1])))
ck("135 one turn", nm(kr(X, I) @ hz @ kr(X, I) @ hz - np.eye(4)), 0); ck("135 both turn", nm(kr(X, X) @ hz @ kr(X, X) @ hz - zz), 0); a_, b_ = np.array([1, 1, -1, -1]), np.array([1, -1, -1, 1]); ck("135 plan", abs(a_.sum()) + abs(b_.sum()) + abs(a_ @ b_), 0)
tr_ = rng.random(10**6) < .30526; ck("135 reading", np.where(tr_, rng.random(10**6) < .96, rng.random(10**6) < .01).mean(), .30, 2e-3); ck("135 twenty", .5 * (.99**20 + .96**20), .63, 1e-3); ck("135 factor", .95**-50, 13, .01); ck("135 shots", .95**-100, 169, .2); ck("135 hundred qubits", .95**-200 / 1e3, 28.6, .7)

# 136
ck("136 limit", 1 / (1 - h(.1)), 1.88, .005); ck("136 half", h(.11), .5, 1e-3); tail = lambda n, k: sum(exp(lgamma(n + 1) - lgamma(j + 1) - lgamma(n - j + 1) + j * log(.1) + (n - j) * log(.9)) for j in range(k + 1, n + 1)); ck("136 one in seven", tail(1000, 110), 1 / 7, .012); ck("136 one in two thousand", tail(10000, 1100) * 2000, 1, .2)
lines = {(a, b): [(a + b * x) % 7 for x in range(5)] for a in range(7) for b in range(7)}; ck("136 message", [k for k, v in lines.items() if v[1] == 5 and v[4] == 0] == [(2, 3)], True); ck("136 word", lines[2, 3] == [2, 5, 1, 4, 0], True); ck("136 distance", min(hd(a, b) for a, b in itertools.combinations(lines.values(), 2)), 4); ck("136 burst", max(len({(s_ + i) // 8 for i in range(121)}) for s_ in range(8)), 16); ck("136 burst 122", max(len({(s_ + i) // 8 for i in range(122)}) for s_ in range(8)), 17)
f = lambda x, e: e * (1 - (1 - x)**5)**2; ck("136 two rounds", f(f(.4, .4), .4), .306, 5e-4); x = y_ = .45; z_ = .4; k_ = 0
for _ in range(3000): x = f(x, .45)
while z_ > .01: z_ = f(z_, .4); k_ += 1
ck("136 rounds until it falls", k_, 17, 5); ck("136 stop", x, .355, 1e-3); ck("136 missing", .45 * (1 - (1 - x)**5)**3, .316, 1e-3); xs = np.linspace(.01, 1, 10**5); ck("136 edge", (xs / (1 - (1 - xs)**5)**2).min(), .429, 1e-3)
n = 60000; so = rng.permutation(np.repeat(np.arange(n), 3)).reshape(-1, 6)
for e, want in ((.40, 0), (.45, .316)):
    miss = rng.random(n) < e
    for _ in range(300): bd = miss[so]; one = bd.sum(1) == 1; got = so[one][bd[one]]; miss[got] = False
    ck("136 a real code", miss.mean(), want, .01)
G = [int(sum(1 << (7 - p) for p in q)) for q in ((4, 5, 6, 7), (2, 3, 6, 7), (1, 3, 5, 7))]; C = [w_ for w_ in range(128) if all(bin(w_ & g_).count("1") % 2 == 0 for g_ in G)]; wt = [bin(w_).count("1") for w_ in C]; ck("136 weights", [wt.count(k) for k in (0, 3, 4, 7)] == [1, 7, 7, 1], True); ck("136 unnoticed", sum(.01**k * .99**(7 - k) for k in wt if k) * 1e6, 6.79, .005); ck("136 questions are words", all(g_ in C for g_ in G), True)

# 137
anti = lambda a, b: sum(p != 'I' and q != 'I' and p != q for p, q in zip(a, b)) % 2
hm = ["IIIZZZZ", "IZZIIZZ", "ZIZIZIZ"]; st7 = hm + [g_.replace("Z", "X") for g_ in hm]; ck("137 commute", sum(anti(a, b) for a in st7 for b in st7), 0); ck("137 Y on 5", sum(anti(g_, "IIIIYII") for g_ in st7), 4)
def fails(p):
    t = 0
    for er in itertools.product("IXYZ", repeat=7):
        k = 7 - er.count("I")
        if k > 3: continue
        if er.count("X") + er.count("Y") > 1 or er.count("Z") + er.count("Y") > 1: t += (p / 3)**k * (1 - p)**(7 - k)
    return t
ck("137 seven", fails(.001) * 1e5, 1.63, .005)
wd8 = [w_ for w_ in C if bin(w_).count("1") in (0, 4)]; z0 = np.zeros(128); z0[wd8] = 1 / sqrt(8); z1 = z0[::-1].copy(); H7 = lambda v: np.array([v]).reshape([2] * 7)
def allH(v):
    v = v.reshape([2] * 7)
    for i in range(7): v = np.moveaxis(np.tensordot(np.real(Had), v, (1, i)), 0, i)
    return v.reshape(-1)
ck("137 Hadamard on all", np.linalg.norm(allH(z0) - (z0 + z1) / sqrt(2)) + np.linalg.norm(allH(z1) - (z0 - z1) / sqrt(2)), 0)
five = ["XZZXI", "IXZZX", "XIXZZ", "ZXIXZ"]; ck("137 five commute", sum(anti(a, b) for a in five for b in five), 0); sy = [tuple(anti(g_, "I" * i + c + "I" * (4 - i)) for g_ in five) for i in range(5) for c in "XYZ"]; ck("137 fifteen", len(set(sy) - {(0, 0, 0, 0)}), 15); ck("137 Y on 3", sum(anti(g_, "IIYII") for g_ in five), 3)
ck("137 room", min(n for n in range(1, 9) if 2 * (1 + 3 * n) <= 2**n), 5); ck("137 room two", min(n for n in range(3, 15) if 2 * (1 + 3 * n + 9 * n * (n - 1) // 2) <= 2**n), 10)
ac = un = 0
for er in itertools.product("IXYZ", repeat=4):
    if anti(er, "XXXX") or anti(er, "ZZZZ"): continue
    k = 4 - er.count("I"); q = (.01 / 3)**k * .99**(4 - k); ac += q; un += q * (er not in [tuple(c * 4) for c in "IXYZ"])
ck("137 slips through", un / ac * 1e4, 2.0, .06); ck("137 thrown away", 1 - ac, .04, .001)
pj = (np.eye(16) + pw("XXXX")) / 2 @ (np.eye(16) + pw("ZZZZ")) / 2; v = pj @ (rng.standard_normal(16) + 1j * rng.standard_normal(16)); v /= np.linalg.norm(v); ck("137 two qubits", np.trace(pj).real, 4)
V_ = np.linalg.qr(rng.standard_normal((2, 2)) + 1j * rng.standard_normal((2, 2)))[0]; dm = kr(I, V_, I, I) @ v
for sx, sz, fx in ((1, 1, "I"), (1, -1, "X"), (-1, 1, "Z"), (-1, -1, "Y")):
    o = (np.eye(16) + sx * pw("XXXX")) / 2 @ (np.eye(16) + sz * pw("ZZZZ")) / 2 @ dm; o = kr(I, P[fx], I, I) @ o; ck("137 lost and healed", abs(np.vdot(v, o)) / np.linalg.norm(o), 1)
g = .01; K0, K1 = np.diag([1, sqrt(1 - g)]), np.array([[0, sqrt(g)], [0, 0]]); l0 = np.real(ket("0000") + ket("1111")) / sqrt(2); l1 = np.real(ket("0011") + ket("1100")) / sqrt(2)
fall = lambda v, m: sum(np.linalg.norm(kr(*[(K0, K1)[c] for c in cs]) @ v)**2 for cs in itertools.product((0, 1), repeat=4) if sum(cs) == m); ck("137 one falls", (fall(l0, 1) + fall(l1, 1)) * 50, 2, .05); ck("137 two fall", (fall(l0, 2) + fall(l1, 2)) / 2 * 1e4, 2, .05)
f0, f1 = kr(K1, K0, K0, K0) @ l0, kr(K1, K0, K0, K0) @ l1; ck("137 first falls", f0 @ f0 * 100, .485, 1e-3); ck("137 first falls 1", f1 @ f1 * 100, .495, 1e-3); ck("137 places", abs(f0[7]) == np.linalg.norm(f0) and abs(f1[4]) == np.linalg.norm(f1), True)
print(bad, "failed")
