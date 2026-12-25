"""Independent checks of the derivations in the Part Five workshops (182-207). Needs numpy, scipy and sympy."""
import math, itertools
import numpy as np, sympy as sp
from scipy.integrate import quad, dblquad
from scipy.linalg import expm
from scipy import stats
from scipy.optimize import brentq
bad = 0
def ok(n, c):
    global bad
    bad += not c; print("ok  " if c else "BAD ", n)
near = lambda a, b, t=1e-6: bool(np.all(np.abs(np.asarray(a) - np.asarray(b)) <= t * np.maximum(1, np.abs(b))))
rng = np.random.default_rng(7); C = math.comb
I2, X, Y, Z = np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])
def kron(*m):
    o = np.eye(1)
    for q in m: o = np.kron(o, q)
    return o
# 182
ok("182 crossing", near(1e-3*2**26.575, 1e5, 2e-3) and near(1e-3*1.5**45.43, 1e5, 2e-3) and 2000 < 1e5/(1e-3*1.5**26.575) < 2200)
# 183
ok("183 counts", near(C(76, 57)*C(76, 56)/1e35, 4.17, 1e-3) and near(2*4**54/math.pi/54/(C(54, 27)**2), 1, .01)); ok("183 flat spectrum", near(-sum([1/4096*math.log2(1/4096)]*4096), 12))
# 184
r, a = sp.symbols("r a", positive=True); g = (2*a/sp.pi)**sp.Rational(3, 4)*sp.exp(-a*r**2); w = 4*sp.pi*r**2
T = sp.simplify(sp.integrate(w*sp.diff(g, r)**2/2, (r, 0, sp.oo))); V = sp.simplify(sp.integrate(-w*g**2/r, (r, 0, sp.oo)))
ok("184 kinetic and attraction", sp.simplify(T-3*a/2) == 0 and sp.simplify(V+2*sp.sqrt(2*a/sp.pi)) == 0); ok("184 best width", near(float((T+V).subs(a, 8/(9*sp.pi))), -4/3/math.pi) and near(float(sp.diff(T+V, a).subs(a, 8/(9*sp.pi))), 0))
R = 1.4; ov = quad(lambda x: math.sqrt(2*.283/math.pi)*math.exp(-.283*((x-R/2)**2+(x+R/2)**2)), -30, 30)[0]; ok("184 overlap", near(ov, math.exp(-.283*R*R/2)))
G = np.zeros((2,)*4)  # all 16 integrals (ij|kl) from the four kinds
for i, j, k, l in itertools.product(range(2), repeat=4): G[i, j, k, l] = .7746 if i == j == k == l else .5697 if i == j and k == l else .2970 if i != j and k != l else .4441
S = .6593; s = np.ones(2)/math.sqrt(2+2*S); u = np.array([1, -1])/math.sqrt(2-2*S); four = lambda *v: np.einsum("ijkl,i,j,k,l", G, *v); h = np.array([[-1.1204, -.9584], [-.9584, -1.1204]])
J, K, Ju = four(s, s, s, s), four(s, u, s, u), four(u, u, u, u); ok("184 J, K and E", near([J, K, 2*s@h@s+J+1/R], [.6746, .1812, -1.1167], 1e-4))
# 185: Fock-space check of the pair count and of the occupations
def ladder(n):
    sm = np.array([[0, 1], [0, 0]]); return [kron(*([Z]*j+[sm]+[I2]*(n-j-1))) for j in range(n)]
A = ladder(4); ok("185, 186 anticommutators", all(near(A[i]@A[j].T+A[j].T@A[i], np.eye(16)*(i == j)) and near(A[i]@A[j]+A[j]@A[i], 0) for i in range(4) for j in range(4)))
U_, t_ = 4., 1.; n = [q.T@q for q in A]; hop = lambda i, j: A[i].T@A[j]+A[j].T@A[i]; Ht = -t_*(hop(0, 1)+hop(2, 3))+U_*(n[0]@n[2]+n[1]@n[3])  # 0,1 up; 2,3 down
e, v = np.linalg.eigh(Ht+100*(sum(n)-2*np.eye(16))@(sum(n)-2*np.eye(16))); p = v[:, 0]; gu = (A[0]+A[1])/math.sqrt(2); ng = 2*p@gu.T@gu@p; ok("185 occupation of g", near(ng, 1+4/math.sqrt(32)))
P = 190; ok("185 pairs", P*(P+1)//2 == 18145 and 2*(45*46//2)+100*101//2 == 7120)
# 186
ok("186 hop between neighbours", near(hop(1, 2), kron(I2, X, X, I2)/2+(kron(I2, Y, Y, I2)/2).real)); ok("186 distant hop", near(hop(0, 3), (kron(X, Z, Z, X)+kron(Y, Z, Z, Y)).real/2))
# 187
E1, E2, K_ = -1.1167, .4607, .1812; th = np.linspace(0, math.pi, 200001); M, D = (E1+E2)/2, (E2-E1)/2; ok("187 one wave", near((E1*np.cos(th)**2+E2*np.sin(th)**2+2*K_*np.sin(th)*np.cos(th)).min(), M-math.hypot(D, K_)))
low = lambda m: quad(lambda x: x*m*stats.norm.pdf(x)*stats.norm.sf(x)**(m-1), -12, 12)[0]; ok("187 the winner's curse", near([low(2), low(10), low(100)], [-1/math.sqrt(math.pi), -1.5388, -2.5076], 1e-4))
# 188
x_ = -.3; W = np.diag([1, -1])@np.array([[x_, math.sqrt(1-x_*x_)], [math.sqrt(1-x_*x_), -x_]]); ok("188 two mirrors turn by arccos", near(sorted(np.angle(np.linalg.eigvals(W))), [-math.acos(x_), math.acos(x_)])); ok("188 overlaps", near([.95**40, 1/.95**200], [.1285, 28528], 1e-3))
# 189
def dist(T_, p_, Q=2142): return next(d for d in range(3, 99, 2) if Q*T_*d*.1*(100*p_)**((d+1)/2) < .01)
ok("189 distances", [dist(5.3e9, 1e-3), dist(5.3e9, 1e-4), dist(1e14, 1e-3)] == [31, 15, 39])
# 190
def spins(s_):
    m = np.arange(s_, -s_-1, -1); Sp = np.diag(np.sqrt(s_*(s_+1)-m[1:]*(m[1:]+1)), 1); return (Sp+Sp.T)/2, (Sp-Sp.T)/2j, np.diag(m)
q = spins(2.5); ev = np.linalg.eigvalsh(sum(np.kron(o, o) for o in q)); lv = np.unique(np.round(ev-ev.min(), 6)); ok("190 ladder of two irons", near(lv, [S_*(S_+1)/2 for S_ in range(6)])); ok("190 ammonia", near([92200/198.7, -92.2+.1987*723, 8.314e-3*723*math.log(4e4)], [464, 51.5, 63.7], 1e-3))
# 191, 192
ok("191 levels", near([1/(.9/11+.1), 2*math.exp(-1.5/.616), 2*math.exp(.5/.616)], [5.5, .175, 4.5], 1e-2)); ok("192 errors", near([math.sqrt(1.47), math.sqrt(1.38)], [1.212, 1.175], 1e-3) and near(stats.norm.cdf(1/(1.2*math.sqrt(2))), .722, 1e-3))
# 193
def walks(n):
    def go(p, left):
        return 1 if not left else sum(go(p+[q], left-1) for q in ((p[-1][0]+dx, p[-1][1]+dy) for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1))) if q not in p)
    return go([(0, 0)], n)
ok("193 walks", [walks(k_) for k_ in (3, 8, 9)] == [36, 5916, 16268])
def best(seq):
    o = 0
    def go(p):
        nonlocal o
        if len(p) == len(seq): o = max(o, sum(seq[i] == seq[j] == "H" and abs(p[i][0]-p[j][0])+abs(p[i][1]-p[j][1]) == 1 for i in range(len(p)) for j in range(i+3, len(p)))); return
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            if (z := (p[-1][0]+dx, p[-1][1]+dy)) not in p: go(p+[z])
    go([(0, 0), (1, 0)]); return o
ok("193 best fold has 4 contacts", best("HPHPPHHPHH") == 4)
# 194
D_, e_ = 1., 3.; H = .5*np.array([[-e_, -D_], [-D_, e_]]); ok("194 tilted wells", all(near(abs(expm(-1j*H*t)[1, 0])**2, D_**2/(D_**2+e_**2)*math.sin(math.sqrt(D_**2+e_**2)*t/2)**2) for t in (.3, 1.7, 4.))); ok("194 squares in bits", all(sum(4**k*(x>>k&1) for k in range(6))+2*sum(2**(j+k)*(x>>j&1)*(x>>k&1) for k in range(6) for j in range(k)) == x*x for x in range(64)))
# 195, 196
ok("195 kicks", near(np.cos(rng.normal(0, .4, (200000, 10)).sum(1)).mean(), math.exp(-.8), 6e-3))
B = rng.normal(size=(400000, 3)); om = np.linalg.norm(B, axis=1); c2 = (B[:, 2]/om)**2; ok("196 Kubo-Toyabe", all(near((c2+(1-c2)*np.cos(om*t)).mean(), 1/3+2/3*(1-t*t)*math.exp(-t*t/2), 5e-3) for t in (.7, math.sqrt(3), 4.)))
sg = [X, Y, Z]; Ps = np.outer([0, 1, -1, 0], [0, 1, -1, 0])/2; acc = 0; B1, B2 = rng.normal(size=(2, 4000, 3)); t = 1.1
for b1, b2 in zip(B1, B2):
    f = lambda b: math.cos(np.linalg.norm(b)*t/2)*I2-1j*math.sin(np.linalg.norm(b)*t/2)*sum(b[i]*sg[i] for i in range(3))/np.linalg.norm(b)
    U = np.kron(f(b1), f(b2)); acc += np.trace(Ps@U@Ps@U.conj().T).real
KT = lambda t: 1/3+2/3*(1-t*t)*math.exp(-t*t/2); ok("196 singlet share", near(acc/4000, .25+.75*KT(t)**2, 2e-2))
n_ = 4096; d_ = rng.uniform(-1, 1, n_); est = [];
for _ in range(300): v_ = rng.normal(size=n_)+1j*rng.normal(size=n_); est.append((abs(v_)**2*d_).sum()/(abs(v_)**2).sum())
ok("196 one random state", near(np.mean(est), d_.mean(), 2e-3) and np.std(est) < 1/math.sqrt(n_))
# 197
Nf = 80; aa = np.diag(np.sqrt(np.arange(1, Nf)), 1); sh = expm(aa.T-aa)[:, 0]**2; ok("197 shifted spring", near(sh[:8], [math.exp(-1)/math.factorial(k) for k in range(8)]))
kq = lambda G_: sum(math.exp(-1)/math.factorial(k)*math.exp(-(G_+.4+.18*k)**2/(1.6*.02568)) for k in range(31)); km = lambda G_: math.exp(-(G_+.58)**2/(4*.58*.02568)); ok("197 doors", near([kq(-1.12), km(-1.12)], [.053, .0075], 2e-3) and 2.5e4 < kq(-1.6)/km(-1.6) < 3.5e4 and 100 < km(-1.6)/km(-1.78))
# 198
g_ = 1/80-1/200; ok("198 shaking", near([g_, .5/g_, math.exp(-.5/g_/100), (1/72-1/200)/g_], [.0075, 66.67, .513, 1.185], 1e-3))
# 199
E = lambda b, P_: -3*b[0]-7*b[1]-4*b[2]+P_*(sum(b)-1)**2; low3 = lambda P_: min(itertools.product((0, 1), repeat=3), key=lambda b: E(b, P_)); ok("199 the limit is P = 4", low3(4.1) == (0, 1, 0) and low3(3.9) == (0, 1, 1)); ok("199 written out", all(near((sum(b)-1)**2, 1-sum(b)+2*(b[0]*b[1]+b[0]*b[2]+b[1]*b[2])) for b in itertools.product((0, 1), repeat=3)))
# 200
ok("200 range", near([brentq(lambda p_: stats.binom.sf(1, 15, p_)-.025, 1e-6, .5), brentq(lambda p_: stats.binom.cdf(2, 15, p_)-.025, .01, .99)], [.0166, .4046], 1e-3)); ok("200 size", near((1.96+.8416)**2*(.09+.1275)/.0025, 683, 1e-3))
# 201
Gn, L_, c_ = 200000, 100, 3.; st = np.sort(rng.integers(0, Gn, int(c_*Gn/L_))); cov = np.zeros(Gn+L_); np.add.at(cov, st, 1); np.add.at(cov, st+L_, -1); ok("201 holes and islands", near((np.cumsum(cov)[L_:Gn] == 0).mean(), math.exp(-3), 8e-3) and near((np.diff(st) > L_).mean(), math.exp(-3), 1e-2))
# 202, 203
Rr = np.linspace(.01, 20, 200001); ok("202 best light", near(Rr[np.argmax(Rr/(Rr+1)**2)], 1, 1e-3) and near([1e-7*1e-8/.055**2*1e15, 50e-6/331e-15/1e6], [330.6, 151], 2e-3)); ok("203 loss", near(-10*math.log10(.8*.1+.2), 5.528, 1e-3))
# 204
H = rng.normal(size=(60, 60)); H = H+H.T; low4 = [np.linalg.eigvalsh(H[:k, :k])[0] for k in range(1, 61)]; ok("204 more arrangements never raise the energy", all(b <= a+1e-12 for a, b in zip(low4, low4[1:]))); ok("204 one more", near(np.linalg.eigvalsh([[0, .05], [.05, 1]])[0], -.002494, 1e-6))
# 205, 206
ok("205 borders", near([16*2**30/1e9, 16*2**50/1e15, 2*math.log(100)/.001/50, math.log2(4e6/89000)], [17.2, 18.0, 184.2, 5.49], 3e-3)); ok("206 catching up", near(10*1.4**7.228, 80*1.05**7.228, 1e-3))
# 207
gx, gz, g0 = .1812, -.7887, -.3280; ev, vv = np.linalg.eigh(g0*I2+gz*Z+gx*X); ok("207 one qubit", near([ev[0], vv[0, 0]**2], [-1.1373, .987], 5e-4))
print("\n%d failed" % bad); raise SystemExit(bad > 0)
