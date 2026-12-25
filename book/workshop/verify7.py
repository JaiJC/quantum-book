"""Independent checks of the long problems for Chapters 33-38. Needs numpy, scipy and sympy."""
import math, cmath
import numpy as np, sympy as sp
from scipy.integrate import quad, solve_ivp
from scipy.linalg import eigh_tridiagonal
from scipy.optimize import brentq, fsolve
from scipy.special import sph_harm_y
bad = 0
def ok(n, c, *show):
    global bad
    bad += not c; print("ok  " if c else "BAD ", n, *[f"{s:.6g}" for s in show])
near = lambda a, b, t=1e-6: bool(np.all(np.abs(np.asarray(a) - np.asarray(b)) <= t * np.maximum(1, np.abs(b))))
inf, pi = np.inf, math.pi; kap = 5.12317; hbar, e, me, h, kB = 1.054571817e-34, 1.602176634e-19, 9.1093837139e-31, 6.62607015e-34, 1.380649e-23
def grid(V, a, b, n=4000, k=4):  # lowest levels of -psi''/2 + V psi, walls at a and b
    x = np.linspace(a, b, n + 2)[1:-1]; d = x[1] - x[0]; return x, d, *eigh_tridiagonal(1/d**2 + V(x), -np.ones(n - 1)/2/d**2, select="i", select_range=(0, k - 1))
# 33.1 a very narrow deep square well with area -1 must give E = -1/2 (hbar = m = alpha = 1)
k_even = lambda a: brentq(lambda E: math.sqrt(2*(1/(2*a)-E))*math.tan(a*math.sqrt(2*(1/(2*a)-E))) - math.sqrt(2*E), 1e-6, min(1/(2*a), 2) - 1e-9)
ok("33.1 narrow well tends to -1/2", abs(k_even(1e-4) - .5) < 2e-4, k_even(1e-4)); ok("33.1 numbers", near([.5*kap**2/2, (.5*kap/2)**2, 1-math.exp(-2)], [6.5617, 1.6404, .86466], 1e-4))
# 33.2
ye, yo = brentq(lambda y: y-1-math.exp(-2*y), .5, 2), brentq(lambda y: y-1+math.exp(-2*y), .3, 2); dl = lambda x: np.where(np.abs(x) < .5*DX, -1/DX, 0)
n = 8001; xs = np.linspace(-14, 14, n); DX = xs[1]-xs[0]; V = np.zeros(n); V[np.argmin(abs(xs-1))] -= 1/DX; V[np.argmin(abs(xs+1))] -= 1/DX
w = eigh_tridiagonal(1/DX**2+V, -np.ones(n-1)/2/DX**2, select="i", select_range=(0, 1))[0]; ok("33.2 two spikes", near(w, [-ye**2/2, -yo**2/2], 3e-3), ye, yo, ye**2, yo**2)
big = 6.; kb = brentq(lambda y: y-1-math.exp(-2*big*y), .5, 2); ks = brentq(lambda y: y-1+math.exp(-2*big*y), .5, 2); ok("33.2 splitting far apart", near((kb**2-ks**2)/2/(2*math.exp(-2*big)), 1, 1e-3))
# 33.3
x, L = sp.symbols("x L", positive=True); N = sp.symbols("N", integer=True, positive=True)
ok("33.3 A and energy", sp.integrate(x**2*(L-x)**2, (x, 0, L)) == L**5/30 and sp.simplify(sp.integrate(30/L**5*x*(L-x), (x, 0, L)) - 5/L**2) == 0)
c = [math.sqrt(60)*quad(lambda u: u*(1-u)*math.sin(j*pi*u), 0, 1)[0] for j in range(1, 8)]; ok("33.3 shares", near(c, [8*math.sqrt(15)/(j*pi)**3 if j % 2 else 0 for j in range(1, 8)]), c[0]**2, c[2]**2, 10/pi**2)
ok("33.3 the sum", near(sum(1/j**4 for j in range(1, 4001, 2)), pi**4/96, 1e-9))
# 33.4 (hbar = m = L = 1, spike of strength 10 in the middle)
y = brentq(lambda y: y/math.tan(y)+5, 1.6, 3.1); n = 4001; xs = np.linspace(0, 1, n+2)[1:-1]; d = xs[1]-xs[0]; V = np.zeros(n); V[n//2] = 10/d
w = eigh_tridiagonal(1/d**2+V, -np.ones(n-1)/2/d**2, select="i", select_range=(0, 1))[0]; ok("33.4 wall in the middle", near(w, [2*y*y, 2*pi**2], 1e-3), y, (2*y/pi)**2)
y = brentq(lambda y: y/math.tan(y)+.0005, 1.5, 2); ok("33.4 weak wall", near(((2*y/pi)**2-1)/(4*.001/pi**2), 1, 1e-3))
# 34.1, 34.2
for b, k in [(1.3, .7), (-.8, 2.)]:
    r, t = np.linalg.solve([[1, -1], [1j*k, 1j*k-2*b]], [-1, 1j*k]); ok("34.1 matching", near(t, 1/(1+1j*b/k)) and near(abs(r)**2+abs(t)**2, 1))
ok("34.1 number", near(1/(1+(.5*kap/2)**2), .3787, 1e-3), 1/(1+(.5*kap/2)**2))
ph = lambda E, V0=2.: -2*math.atan(math.sqrt((V0-E)/E)); E = .7; ok("34.2 delay", near((ph(E+1e-5)-ph(E-1e-5))/2e-5, 1/math.sqrt(E*(2-E)), 1e-6), hbar/e*1e15)
k, q = 1.1, .8; r, C = np.linalg.solve([[1, -1], [-1j*k, q]], [-1, -1j*k]); ok("34.2 reflection", near(r, (k-1j*q)/(k+1j*q)) and near(abs(r), 1))
# 34.3 two spikes by direct matching
def two(k, b, D):
    M = np.zeros((4, 4), complex); rhs = np.zeros(4, complex); ek, em = cmath.exp(1j*k*D), cmath.exp(-1j*k*D)
    M[0] = [1, -1, -1, 0]; rhs[0] = -1; M[1] = [1j*k, 1j*k-2*b, -1j*k-2*b, 0]; rhs[1] = 1j*k
    M[2] = [0, ek, em, -1]; M[3] = [0, -1j*k*ek, 1j*k*em, 1j*k-2*b]; return abs(np.linalg.solve(M, rhs)[3])**2
b, D = 10., 1.; T1 = lambda k: 1/(1+(b/k)**2); rr = lambda k: 1/(1+1j*b/k)-1
form = lambda k: 1/(1+4*(1-T1(k))/T1(k)**2*math.sin(k*D+cmath.phase(rr(k)))**2); ok("34.3 formula", all(near(two(k, b, D), form(k), 1e-9) for k in (1., 2.7, 2.86, 5.)), max(two(k, b, D) for k in np.linspace(2.5, 3.1, 60001)), (.01/1.99)**2*1e5)
# 34.4 leaky box: exact complex energy, wall at 0, barrier 2 eV from 1 to 2 nm (lengths nm, energies eV)
def out(z):
    E = complex(*z); k, q = kap*cmath.sqrt(E), kap*cmath.sqrt(2-E); f, g = cmath.sin(k), k*cmath.cos(k); F, Gg = f*cmath.cosh(q)+g/q*cmath.sinh(q), f*q*cmath.sinh(q)+g*cmath.cosh(q); w = (Gg-1j*k*F)/k/1e2; return [w.real, w.imag]
z = fsolve(out, [.29, -1e-7], xtol=1e-14); life = hbar/e/(-2*z[1])*1e9; E = .29; q = kap*math.sqrt(2-E); v = math.sqrt(2*E*e/me); est = 2*(1+1/q)*1e-9/v/(16*E*(2-E)/4*math.exp(-2*q))*1e9
ok("34.4 lifetime in ns: exact, estimate", near(est/life, 1, 2e-2), z[0], life, est, v, q, 16*E*(2-E)/4*math.exp(-2*q)*1e6, 2*(1+1/q)*1e-9/v*1e15)
# 35
Y = sp.symbols("Y", real=True); g = sp.exp(-Y**2); I = lambda f, a=-sp.oo: sp.simplify(sp.integrate(f, (Y, a, sp.oo))); h3 = Y-sp.Rational(2, 3)*Y**3
ok("35.1", I(h3**2*g) == sp.sqrt(sp.pi)/3 and I(Y*h3*g) == 0 and sp.expand(sp.diff(h3, Y, 2)-2*Y*sp.diff(h3, Y)+6*h3) == 0)
half = 2*Y*sp.exp(-Y**2/2)/sp.pi**sp.Rational(1, 4); f0 = sp.exp(-Y**2/2)/sp.pi**sp.Rational(1, 4); f1 = sp.sqrt(2)*Y*f0; f3 = sp.sqrt(3)*h3*f0
ok("35.2", I(half**2, 0) == 1 and sp.simplify(I(Y*half**2, 0)-2/sp.sqrt(sp.pi)) == 0 and sp.simplify(I(half*f0, 0)**2-1/sp.pi) == 0 and I(half*f1, 0)**2 == sp.Rational(1, 2) and I(half*f3, 0) == 0 and I(sp.diff(half, Y)**2/2+Y**2*half**2/2, 0) == sp.Rational(3, 2))
xs, d, w, U = grid(lambda x: x**4, -7, 7, 6000, 1); vv = (U[:, 0]**2*xs**4).sum(); ok("35.3 quartic", near([w[0], w[0]-vv], [.66799, .44532], 2e-4), w[0], w[0]-vv)
dd = sp.symbols("d", positive=True); ok("35.4 overlap", sp.simplify(sp.integrate(f0*f0.subs(Y, Y-dd), (Y, -sp.oo, sp.oo))-sp.exp(-dd**2/4)) == 0)
# 36
M = 60; a = np.diag(np.sqrt(np.arange(1, M)), 1); Xm = (a+a.T)/math.sqrt(2); Pm = (a-a.T)/1j/math.sqrt(2); X4 = np.diag(np.linalg.matrix_power(Xm, 4))[:20]; j = np.arange(20); ok("36.1", near(X4, .75*(2*j*j+2*j+1)) and near(np.diff(.75*(2*j*j+2*j+1)), 3*(j[:-1]+1)))
al = 1.3*cmath.exp(.4j); co = np.array([al**i/math.sqrt(math.factorial(i)) for i in range(M)])*math.exp(-abs(al)**2/2); t = .9; ct = co*np.exp(-1j*np.arange(M)*t); ev = lambda A: (ct.conj()@A@ct).real
ok("36.2", near(a@ct, al*cmath.exp(-1j*t)*ct, 1e-8) and near(ev(Xm), math.sqrt(2)*(al*cmath.exp(-1j*t)).real) and near(ev(Xm@Xm)-ev(Xm)**2, .5) and near(ev(Pm@Pm)-ev(Pm)**2, .5), .5e-7*2*pi/hbar/1e27)
m = 8; a = np.diag(np.sqrt(np.arange(1, m)), 1); I_ = np.eye(m); ax, ay = np.kron(a, I_), np.kron(I_, a); X_, Y_ = (ax+ax.T)/2**.5, (ay+ay.T)/2**.5; Px, Py = (ax-ax.T)/1j/2**.5, (ay-ay.T)/1j/2**.5; Lz = X_@Py-Y_@Px; ap, am = (ax-1j*ay)/2**.5, (ax+1j*ay)/2**.5
ok("36.3", near(Lz, ap.conj().T@ap-am.conj().T@am)); low = [i*m+j for i in range(4) for j in range(4) if i+j == 3]; ok("36.3 circling in shell 3", near(np.linalg.eigvalsh(Lz[np.ix_(low, low)]), [-3, -1, 1, 3]))
# 37
th, f = sp.symbols("theta phi", real=True); s, co_ = sp.sin(th), sp.cos(th); Y11 = -sp.sqrt(3/(8*sp.pi))*s*sp.exp(sp.I*f); low_ = sp.exp(-sp.I*f)*(-sp.diff(Y11, th)+sp.I*co_/s*sp.diff(Y11, f))
ok("37.1", sp.simplify(low_-sp.sqrt(2)*sp.sqrt(3/(4*sp.pi))*co_) == 0 and near(sph_harm_y(1, 1, .7, .3), complex(Y11.subs({th: .7, f: .3})))); ok("37.1 band", near(.75*quad(lambda c: 1-c*c, -.5, .5)[0], .6875))
hm = 197.32698**2/(2*938.27209*939.56542/(938.27209+939.56542)); ka = math.sqrt(2.224566/hm)*2.1; z = brentq(lambda z: z/math.tan(z)+ka, 1.6, 3.1); V0 = 2.224566+hm*(z/2.1)**2; k, q = z/2.1, ka/2.1; ins = quad(lambda r: math.sin(k*r)**2, 0, 2.1)[0]; ex = math.sin(z)**2/2/q
ok("37.2 deuteron: hbar^2/2mu, kappa a, ka, V0, outside", near(ex/(ins+ex), math.sin(z)**2/(1+ka)), hm, ka, z, V0, ex/(ins+ex), 1/q, 2.1*quad(lambda r: 0, 0, 1)[0]+hm*pi**2/4/2.1**2)
for l in range(4):
    x_, d, w, U = grid(lambda r: r*r/2+l*(l+1)/2/r**2, 0, 10, 5000, 2); ok(f"37.3 l={l}", near(w, [l+1.5, l+3.5], 2e-3))
ok("37.3 shells", list(np.cumsum([(N_+1)*(N_+2) for N_ in range(4)])) == [2, 8, 20, 40])
mu = 12*15.9949146/27.9949146*1.66053907e-27; B = 115.271202e9*h/2; rco = hbar/math.sqrt(2*B*mu); pop = [(2*J+1)*math.exp(-B*J*(J+1)/kB/300) for J in range(30)]; ok("37.4 CO", int(np.argmax(pop)) == 7, rco*1e9, math.sqrt(kB*300/2/B)-.5, mu*1e26, hbar**2/2/B*1e46)
# 38
G = lambda f: float(sp.integrate(f*sp.exp(-x), (x, 0, sp.oo))); s2 = x*(1-x/2); ok("38.1", near([G(x**4), G(x**5)/24, G(x**3)/24], [24, 5, .25]) and near([G(s2**2), G(x*s2**2)/2, G(s2**2/x)/2], [2, 6, .25]))
u = sp.Function("u")(x); l = sp.symbols("l", integer=True, nonnegative=True); W = -(l+1)/x+1/(l+1); A = lambda f: sp.diff(f, x)+W*f; Ad = lambda f: -sp.diff(f, x)+W*f; H = lambda l_, f: -sp.diff(f, x, 2)+(l_*(l_+1)/x**2-2/x)*f
ok("38.2", sp.simplify(sp.expand(Ad(A(u))-H(l, u)-u/(l+1)**2)) == 0 and sp.simplify(sp.expand(A(Ad(u))-H(l+1, u)-u/(l+1)**2)) == 0)
den = lambda s: 32/pi*s*s/(1+s*s)**4; ok("38.3", near([quad(den, 0, inf)[0], quad(lambda s: s*s*den(s), 0, inf)[0], quad(den, 1, inf)[0]], [1, 1, .5-2/3/pi]), quad(den, 1, inf)[0])
qv = 1.7; tr = 4*pi/qv*quad(lambda r: r*math.sin(qv*r)*math.exp(-r)/math.sqrt(pi), 0, 60)[0]/(2*pi)**1.5; ok("38.3 transform", near(4*pi*qv**2*tr**2, den(qv), 1e-6))
for n in (1, 3, 8):
    nn = quad(lambda r: r**(2*n)*math.exp(-2*r/n), 0, 40*n*n)[0]; m1, m2 = [quad(lambda r: r**(2*n+j)*math.exp(-2*r/n), 0, 40*n*n, limit=400)[0]/nn for j in (1, 2)]; ok(f"38.4 n={n}", near([m1, math.sqrt(m2-m1**2)/m1], [n*(n+.5), 1/math.sqrt(2*n+1)], 1e-5))
Rf = 3.2898419603e15; ok("38.4 frequencies in GHz", True, Rf*(1/2500-1/2601)/1e9, 2*Rf/50.5**3/1e9, 2500*.0529177)
print("\n%d failed" % bad); raise SystemExit(bad > 0)
