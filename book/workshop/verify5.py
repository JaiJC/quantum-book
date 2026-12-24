"""Independent checks of the derivations in the Part Four workshops (156-181). Needs numpy, scipy and sympy."""
import math, itertools
import numpy as np, sympy as sp
from scipy.integrate import quad, solve_ivp
from scipy.linalg import expm
from scipy import stats
bad = 0
def ok(n, c):
    global bad
    bad += not c; print("ok  " if c else "BAD ", n)
near = lambda a, b, t=1e-6: bool(np.all(np.abs(np.asarray(a) - np.asarray(b)) <= t * np.maximum(1, np.abs(b))))
h, hb, kB, e, me, mp, c, NA, e0, G = 6.62607015e-34, 1.054571817e-34, 1.380649e-23, 1.602176634e-19, 9.1093837e-31, 1.67262192e-27, 299792458., 6.02214076e23, 8.8541878e-12, 6.6743e-11
x, k, w, t = sp.symbols("x k w t", positive=True)
# 156
lam = lambda I: math.sqrt(78.4*e0*kB*298.15/(2*1000*I*NA*e*e))*1e9
ok("156 screening length", near(lam(1), .304, 2e-3) and near(lam(.15), .785, 3e-3))
q = sp.symbols("q"); ok("156 attraction is -kappa^2/8", sp.series((sp.sqrt(1+q)+sp.sqrt(1-q))/2-1, q, 0, 3).removeO() == -q**2/8)
# 157
s = solve_ivp(lambda _, y: [50*2*(1-y[0])-(30+70)*y[0]], (0, 5), [0], rtol=1e-9).y[0, -1]; ok("157 steady state", near(s, 2/(2+2), 1e-6))
ok("157 flux over the top", near(quad(lambda p: p*math.exp(-p*p/2), 0, 40)[0], 1)); ok("157 diffusion", near(4*math.pi*1e-9*1e-9*NA*1000/1e9, 7.57, 1e-3))
# 158
for U_, t_ in ((1., .4), (10., 1.), (3., 2.)):
    E, V = np.linalg.eigh([[0, 2*t_], [2*t_, U_]]); r = math.sqrt(U_**2+16*t_**2); ok("158 two configurations", near(E[0], (U_-r)/2) and near(V[1, 0]**2, .5*(1-U_/r)))
H2 = np.zeros((4, 4)); H2[0, 0] = H2[3, 3] = 10  # Hubbard dimer: |20>,|ud>,|du>,|02>
for a_ in (0, 3):
    for b_ in (1, 2): H2[a_, b_] = H2[b_, a_] = -1
ok("158 the hop adds up to 2t", near(np.linalg.eigvalsh(H2)[0], (10-math.sqrt(116))/2))
al, be, S_ = -1., -.9, .6; from scipy.linalg import eigh; ok("158 overlap", near(eigh([[al, be], [be, al]], [[1, S_], [S_, 1]], eigvals_only=True), [(al+be)/(1+S_), (al-be)/(1-S_)]))
# 159
kF = 1.7; ok("159 filled ball", near(3/(5*2)*kF**2*kF**3/(3*math.pi**2), .3*(3*math.pi**2)**(2/3)*(kF**3/(3*math.pi**2))**(5/3)))
I_ = quad(lambda r: 4*math.pi*r*r*(math.exp(-2*r)/math.pi)**(5/3), 0, 40)[0]; ok("159 hydrogen", near(I_, .1007, 1e-3) and near(.3*(3*math.pi**2)**(2/3)*I_*2**(2/3), .459, 2e-3))
# 160
sg = 1.7; ok("160 bell curve", near(-math.log(quad(lambda u: math.exp(-u-(u-3)**2/2/sg**2)/sg/math.sqrt(2*math.pi), -40, 40)[0]), 3-sg**2/2)); ok("160 debye times field", near(3.33564e-30*1e8*NA/1000, .2009, 1e-3))
# 161: full density matrix against the rate and the trapped share
def eta(V, D, g):
    def f(_, y): p1, p2, cr, ci, s_ = y; return [-2*V*ci-.1*p1, 2*V*ci-1.1*p2, -g*cr+D*ci-.55*cr-.05*cr, -g*ci-D*cr+V*(p1-p2)-.55*ci-.05*ci, p2]
    return solve_ivp(f, (0, 200), [1, 0, 0, 0, 0], rtol=1e-8, atol=1e-10).y[4, -1]
ok("161 trapped share", near(eta(.5, 4, 4), .336, 3e-3) and near(eta(.5, 4, .01), .141, 5e-3)); ok("161 signs", near((-1j*(np.array([[2., .5], [.5, -2.]])@np.array([[.7, .1+.2j], [.1-.2j, .3]])-np.array([[.7, .1+.2j], [.1-.2j, .3]])@np.array([[2., .5], [.5, -2.]])))[0], [-2*.5*.2, -1j*4*(.1+.2j)+1j*.5*.4]))
g_ = np.linspace(.1, 40, 40000); ok("161 best noise", near(g_[np.argmax(g_/(g_**2+16))], 4, 1e-3))
# 162
kap = math.sqrt(2*mp*.5*e)/hb; ok("162 proton", near(2*kap*.5e-10, 15.52, 2e-3)); ok("162 parabola", near(2*quad(lambda z: math.sqrt(max(0, 2*(1.3-z*z/2))), -math.sqrt(2.6), math.sqrt(2.6))[0], 2*math.pi*1.3, 1e-5)); ok("162 crossover", near(1000*1.4388/2/math.pi, 229, 1e-3))
# 163: thermal average over the trembling coordinate gives the Marcus factor
L_, dG, kT = .8, -.4, .02568; sd = math.sqrt(kT/2/L_); xs = (L_+dG)/2/L_; ok("163 bell curve at the crossing", near(math.exp(-xs*xs/2/sd**2)/sd/math.sqrt(2*math.pi)/(2*L_), math.exp(-(L_+dG)**2/4/L_/kT)/math.sqrt(4*math.pi*L_*kT)))
# 164
al_ = mp*2*math.pi*c*290000/2/hb*1e-20; ok("164 alpha", near(al_, 43.3, 2e-3) and near(al_*math.sqrt(2), 61.2, 2e-3)); s_ = 1+2*43.3*.01
ok("164 breathing", near(quad(lambda d: math.exp(-43.3*d*d-(d-.7)**2/.02)/math.sqrt(2*math.pi)/.1, -1, 2.5)[0], math.exp(-43.3*.49/s_)/math.sqrt(s_), 1e-8)); ok("164 overlap squared", near(quad(lambda z: math.exp(-z*z/2-(z-1.2)**2/2)/math.sqrt(math.pi), -20, 20)[0]**2, math.exp(-1.2**2/2)))
# 165
mu = lambda m: 12*m/(12+m); rh, rt = math.sqrt(mu(2.0141)/mu(1.00783)), math.sqrt(mu(3.01605)/mu(1.00783)); ok("165 twins", near(2900/rh, 2128, 1e-3) and near(2900/rt, 1801, 1e-3))
u = 1000*1.4388/298; Q = quad(lambda y: math.exp(y)/(1+math.exp(2*math.pi*y/u)), -300, 300, points=[0], limit=400)[0]; ok("165 tunnelling factor", near(Q, u/2/math.sin(u/2), 1e-6)); ok("165 rule of three", near((1-3**-.5)/(2**-.5-3**-.5), 3.257, 1e-3))
# 166
E, V = np.linalg.eigh([[100., 100.], [100., -100.]]); ok("166 levels, shares, light", near(E[1]-E[0], 282.84, 1e-4) and near(min(V[:, 0]**2), .1464, 1e-3) and near(V[:, 1].sum()**2, 1.7071, 1e-4)); ok("166 debye squared per nm3", near(3.33564e-30**2/(4*math.pi*e0*1e-27)/(h*c*100), 5.034, 1e-3))
# 167
ok("167 line shape", near(quad(lambda z: math.exp(-z/2)*math.cos(1.3*z), 0, 80, limit=300)[0], 2/(1+1.3**2*4))); ok("167 choir", near(quad(lambda z: math.exp(-z*z/2/.49)/.7/math.sqrt(2*math.pi)*math.cos((3+z)*2), -8, 8, limit=300)[0], math.exp(-.49*4/2)*math.cos(6), 1e-8))
# 168: three-spin model and the trace rule
X, Y, Z, I2 = np.array([[0, 1], [1, 0]], complex), np.array([[0, -1j], [1j, 0]]), np.diag([1., -1.]).astype(complex), np.eye(2); kr = lambda *a: __import__("functools").reduce(np.kron, a)
sing = np.array([0, 1, -1, 0])/math.sqrt(2); PS = np.kron(np.outer(sing, sing), I2)
def phi(th, kk=1., w0=2*math.pi*1.4, a_=2*math.pi*28.):
    n = math.sin(th)*X+math.cos(th)*Z; Hm = w0/2*(kr(n, I2, I2)+kr(I2, n, I2))+a_/4*kr(Z, I2, Z); E, V = np.linalg.eigh(Hm); M = V.conj().T@PS@V; return float((abs(M)**2*kk**2/(kk**2+(E[:, None]-E)**2)).sum()/2)
ok("168 compass", near([phi(math.radians(a_)) for a_ in (0, 30, 60, 90)], [.500, .437, .315, .256], 2e-3)); ok("168 exact values quoted beside the pencil rule", near([phi(math.pi/2), phi(math.pi/2, 10)], [.256, .399], 1e-3) and near(phi(math.pi/2, .1, a_=2*math.pi*2800), .25, 1e-3))
rng = np.random.default_rng(1)
def rot(v): U = expm(-.5j*(v[0]*X+v[1]*Y+v[2]*Z)); return U, np.array([[.5*np.trace(a_@U@b_@U.conj().T).real for b_ in (X, Y, Z)] for a_ in (X, Y, Z)])
for _ in range(5): (U1, R1), (U2, R2) = rot(rng.normal(size=3)*2), rot(rng.normal(size=3)*2); ok("168 trace rule", near(abs(sing@np.kron(U1, U2)@sing)**2, .25*(1+np.trace(R1.T@R2))))
# 169
z = np.exp(2j*math.pi*rng.random((200000, 20))).mean(1); ok("169 Rayleigh", near((abs(z) > .5).mean(), .0053, 5e-4)); z = rng.normal(size=(400000, 2))/math.sqrt(400); ok("169 Rayleigh rule for many", near((np.hypot(*z.T) > .1).mean(), math.exp(-2), 3e-3)); L0 = math.radians(50); d_ = 1e-5; I0 = lambda q: math.atan(2*math.tan(q)); ok("169 slope of the dip", near((I0(L0+d_)-I0(L0-d_))/2/d_, .7245, 1e-3)); ok("169 radio", near(1e6/(2*math.pi*280), 568, 2e-3))
# 170
ok("170 one quantum", near(quad(lambda y: math.sqrt(2)*y*math.exp(-y*y/2-(y-.6)**2/2)/math.sqrt(math.pi), -20, 20)[0]**2, .18*math.exp(-.18))); ok("170 bottles", near(stats.binom.sf(7, 12, 1/3), .01876, 1e-3))
# 171
kp, km = 1.1, 85.5; ok("171 coming and going", near(solve_ivp(lambda _, y: kp*(1-y)-km*y, (0, .02), [0], rtol=1e-9).y[0, -1], kp/(kp+km)*(1-math.exp(-.02*(kp+km))), 1e-6)); ok("171 caught", near(1/(1+85.5), .01156, 1e-3))
# 172
ok("172 thresholds", near([stats.poisson.sf(5, 6), stats.poisson.sf(1, 2), stats.poisson.sf(1, .3125), stats.poisson.sf(5, 12)], [.5543, .5940, .0397, .98], 1e-3) and near(stats.poisson.sf(5, .3125)*1e6, 1, .05))
# 173
ok("173 waves", near([h/math.sqrt(2*math.pi*m_*kB*310)*1e9 for m_ in (me, 38.964*1.66054e-27)], [4.23, .0159], 2e-3))
# 174
ok("174 droplet and protein", near(5*hb*1e-6/(6*G*4.189e-15**2), .075, 1e-3) and near(5*hb*2.5e-9/(6*G*1.83e-22**2)/.025/1e12, 3.93, 1e-2))
def pj(d, r_): A_ = np.linalg.qr(rng.normal(size=(d, r_))+1j*rng.normal(size=(d, r_)))[0]; return A_@A_.conj().T
for _ in range(4): A_, B_ = pj(5, 2), pj(5, 3); O_ = np.eye(5); f = lambda P, Q_: P@Q_@P+(O_-P)@(O_-Q_)@(O_-P); ok("174 equal answers", near(f(A_, B_), f(B_, A_)) and not near(A_@B_@A_, B_@A_@B_, 1e-3))
n_ = 40; a1 = rng.normal(size=(400000, 3)); a1 *= (rng.random(400000)**(1/3)/np.linalg.norm(a1, axis=1))[:, None]; ok("174 ball in two places", near(.5*np.mean(1/np.linalg.norm(a1[::2]-a1[1::2], axis=1)), .6, 4e-3))
# 175
ok("175 difference", near((.749-.231)/math.sqrt((.749*.251+.231*.769)/20), 3.83, 2e-3))
# 176, 177
ok("176 best time", near(sp.solve(sp.diff(sp.sqrt(x)*sp.exp(-x), x), x)[0], .5)); ok("176 fields", near([1e-7*2*9.274e-24/1e-24*1e6, 1e-7*2*1.4106e-26/1.25e-25*1e9], [1.855, 22.57], 1e-3)); ok("177 majority", near(math.tanh(h*42.58e6*3/2/kB/310), 9.9e-6, 1e-7) and near(h*42.58e6*3/2/kB/310*1e6, 9.89, 1e-3))
# 178, 179
ok("178 right order", near(stats.norm.cdf(.5), .691, 1e-3) and near(stats.norm.cdf(2), .977, 1e-3) and near(3**100/1e13/3.156e7/1e27, 1.63, 3e-3))
r = solve_ivp(lambda _, y: [y[0]*(1-y[1]), y[1]*(1-y[0])], (0, 5), [1.05, .95], rtol=1e-10, dense_output=True).sol; T_ = 3.; d_ = 1e-4; lr = lambda q: math.log(r(q)[0]/r(q)[1]); ok("179 the ratio grows with the lead", near((lr(T_+d_)-lr(T_-d_))/2/d_, r(T_)[0]-r(T_)[1], 1e-5)); ok("179 hills", near([math.exp(30)/1e13, math.exp(50)/1e13/3.156e7, math.exp(60)/1e13/3.156e7/1e3], [1.07, 16.4, 362], 5e-3))
# 180, 181
ok("180 power", near(stats.norm.cdf(math.sqrt(100/2)*.4-1.96), .8, 1e-2)); Hb = lambda q: -(q*math.log2(q)+(1-q)*math.log2(1-q)); J = np.array([[.6*.8, .6*.2], [.4*.1, .4*.9]]); mi = (J*np.log2(J/J.sum(1, keepdims=True)/J.sum(0))).sum(); ok("181 bits learned", near(mi, Hb(.52)-.6*Hb(.8)-.4*Hb(.1)))
print("\n%d failed" % bad); raise SystemExit(bad > 0)
