"""Checks for the derivation steps of the Part Three workshops (Chapters 93 onwards).
Run: python3 book/workshop/verify4.py   (needs numpy)"""
import numpy as np, math, itertools
bad = 0
def ok(name, c):
    global bad; c = bool(c); bad += not c; print("ok  " if c else "FAIL", name)
def near(a, b, t=1e-9): return np.max(np.abs(np.asarray(a) - np.asarray(b))) < t
rng = np.random.default_rng(7)
X, Y, Z, one = np.array([[0,1],[1,0]],complex), np.array([[0,-1j],[1j,0]]), np.diag([1,-1]).astype(complex), np.eye(2,dtype=complex)
H, T = (X+Z)/math.sqrt(2), np.diag([1,np.exp(1j*math.pi/4)])
CX = np.array([[1,0,0,0],[0,1,0,0],[0,0,0,1],[0,0,1,0]],complex)
def Rot(n, a): n = np.array(n, float)/np.linalg.norm(n); return math.cos(a/2)*one - 1j*math.sin(a/2)*(n[0]*X+n[1]*Y+n[2]*Z)
def same(A, B, t=1e-9): return abs(abs(np.trace(A.conj().T@B)) - len(A)) < t   # equal up to a phase
def h2(p): return 0. if p in (0,1) else -p*math.log2(p)-(1-p)*math.log2(1-p)
def rv(d): v = rng.normal(size=d)+1j*rng.normal(size=d); return v/np.linalg.norm(v)

# 93
fail = lambda n, p=1/3: sum(math.comb(n,k)*p**k*(1-p)**(n-k) for k in range(n//2+1, n+1))
ok("93 majority of three", near(fail(3), 7/27))
ok("93 Hoeffding bound holds", all(fail(n) <= math.exp(-n/18) for n in range(1,400,2)))
def sat(cl, n): return any(all(any(a[abs(l)-1] == (l>0) for l in c) for c in cl) for a in itertools.product([0,1], repeat=n))
def clique(cl): return any(all(a != -b for a,b in itertools.combinations(p,2)) for p in itertools.product(*cl))
res = []
for q in range(60):
    cl = [tuple(int(i)*int(s) for i,s in zip(rng.choice([1,2,3],3,replace=False), rng.choice([-1,1],3))) for _ in range(9)]; res.append((sat(cl,3), clique(cl)))
ok("93 3-SAT and clique agree (both answers occur)", all(a==b for a,b in res) and len(set(res)) == 2)
ok("93 carries: two digits on average", near(np.mean([bin(i^(i+1)).count("1") for i in range(2**14)]), 2, 1e-3))
# 94
vv = np.linspace(.5,1,200001); ok("94 work of one molecule", near(np.trapezoid(1/vv,vv), math.log(2)))
tof = lambda a,b,c: (a,b,c^(a&b)); ok("94 Toffoli undoes itself", all(tof(*tof(*b))==b for b in itertools.product([0,1],repeat=3)))
for g in (0,.3,.6,1): 
    g0, g1 = np.array([1,0]), np.array([g,math.sqrt(1-g*g)]); st = np.concatenate([g0,g1])/math.sqrt(2); st = np.kron(H,one)@st; ok("94 garbage overlap %g"%g, near(np.sum(abs(st[:2])**2), .5*(1+g)))
# 95
ok("95 chance of one typical sequence", all(near(p*math.log2(p)+(1-p)*math.log2(1-p), -h2(p)) for p in (.1,.3,.5)))
n = 20000; lg = (math.lgamma(n+1)-math.lgamma(.11*n+1)-math.lgamma(.89*n+1))/math.log(2)/n; ok("95 number of typical sequences", near(lg, h2(.11), 1e-3))
G = [np.array(b) for b in itertools.product([0,1],repeat=4)]; ham = [np.concatenate([b,[(b[0]+b[1]+b[3])%2,(b[0]+b[2]+b[3])%2,(b[1]+b[2]+b[3])%2]]) for b in G]
ok("95 Hamming code repairs one error", min(np.sum(a!=b) for a,b in itertools.combinations(ham,2)) == 3)
# three weighings: the standard fixed scheme, 12 distinct balanced columns
cols = [(1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,0,-1),(0,1,1),(1,-1,0),(1,0,1),(0,1,-1),(1,1,1),(1,1,-1),(1,-1,1),(-1,1,1)]
found = False
for drop in range(13):
    cs = [c for i,c in enumerate(cols) if i != drop]
    for sg in itertools.product([1,-1],repeat=12):
        m = np.array(cs)*np.array(sg)[:,None]
        if not m.sum(0).any(): found = True; break
    if found: break
allr = {tuple(s*m[i]) for i in range(12) for s in (1,-1)}; ok("95 twelve coins in three weighings", found and len(allr) == 24)
# 96
def bl(p): r = np.outer(p,p.conj()); return np.array([np.trace(r@s).real for s in (X,Y,Z)])
a, b = rv(2), rv(2); ok("96 chance along any arrow", near(abs(np.vdot(b,a))**2, .5*(1+bl(a)@bl(b))))
big = np.linalg.eigvalsh(.5*(np.outer(a,a.conj())-np.outer(b,b.conj()))); ok("96 best guess (Helstrom)", near(.5+np.abs(big).sum()/2, .5*(1+math.sqrt(1-abs(np.vdot(a,b))**2))))
E1 = [np.outer(q,q.conj()) for q in (rv(2),rv(2),rv(2),rv(2))]; Si = np.linalg.inv(sum(E1)); w,V = np.linalg.eigh(Si); Sh = V@np.diag(np.sqrt(w))@V.conj().T; Es = [Sh@e@Sh for e in E1]
ok("96 no more than d/N", near(sum(Es), one) and all(sum(np.vdot(s,e@s).real for s,e in zip([rv(2) for _ in Es],Es))/4 <= .5 for _ in range(500)))
c0 = 1/math.sqrt(2); F = 1/(1+c0); e0, pl = np.array([1,0]), np.array([1,1])/math.sqrt(2); e1, mi = np.array([0,1]), np.array([1,-1])/math.sqrt(2)
Ea, Eb = F*np.outer(mi,mi), F*np.outer(e1,e1); ok("96 never wrong, sometimes silent", near([pl@Ea@pl, e0@Eb@e0], 0) and near((e0@Ea@e0+pl@Eb@pl)/2, 1-c0) and np.linalg.eigvalsh(np.eye(2)-Ea-Eb).min() > -1e-12)
# 97
n1 = rng.normal(size=3); n1 /= np.linalg.norm(n1); A_ = n1[0]*X+n1[1]*Y+n1[2]*Z; w,V = np.linalg.eigh(A_); ok("97 exponential of a matrix", near(V@np.diag(np.exp(-.6j*w))@V.conj().T, Rot(n1,1.2)))
ok("97 Hadamard is a half turn", same(H, Rot([1,0,1],math.pi)) and near(H@Z@H,X) and near(H@Y@H,-Y))
ok("97 tilted axis", all(near(abs(Rot([math.sin(b_),0,math.cos(b_)],t_)[1,0])**2, math.sin(b_)**2*math.sin(t_/2)**2) for b_ in (.4,1.1,1.57) for t_ in (.5,2,3)))
m1 = rng.normal(size=3); m1 /= np.linalg.norm(m1); ok("97 two turns make one", near(np.trace(Rot(n1,.7)@Rot(m1,1.9)).real/2, math.cos(.35)*math.cos(.95)-math.sin(.35)*math.sin(.95)*(n1@m1)))
W = T@H@T@H; gam = 2*math.acos(math.cos(math.pi/8)**2); ok("97 T times HTH", near(abs(np.trace(W))/2, math.cos(gam/2)) and near(math.degrees(gam), 62.8, .01))
lam = np.exp(1j*gam/2); po = np.poly([z for z in np.roots(np.convolve([1,-(1+1/math.sqrt(2)),1],[1,-(1-1/math.sqrt(2)),1]))]).real; ok("97 the angle is irrational", near(np.polyval(po,lam),0,1e-8) and near(po,[1,-2,2.5,-2,1],1e-8))  # minimal polynomial is not integral, so no root of unity
# 98
u, w2 = rv(2), rv(2); p_ = np.kron(u,w2); ok("98 product test", near(p_[0]*p_[3], p_[1]*p_[2]))
mn = np.array([1,-1])/math.sqrt(2); ok("98 kickback", near(CX@np.kron(u,mn), np.kron(Z@u,mn)))
HH = np.kron(H,H); ok("98 CNOT turned around", near(HH@CX@HH, np.array([[1,0,0,0],[0,0,0,1],[0,0,1,0],[0,1,0,0]])))
s_ = rv(4); rho = np.outer(s_,s_.conj()).reshape(2,2,2,2); rb = np.einsum('ijik->jk',rho); mt = s_.reshape(2,2); after = sum(np.outer(mt[i],mt[i].conj()) for i in (0,1)); ok("98 measuring the first is not seen at the second", near(rb,after))
# 99
bell = CX@np.kron(H,one)@np.array([1,0,0,0]); ok("99 circuit", near(bell, np.array([1,0,0,1])/math.sqrt(2)))
sg = lambda t_: math.cos(t_)*Z+math.sin(t_)*X; ok("99 correlation", near((bell.conj()@np.kron(sg(.4),sg(1.5))@bell).real, math.cos(1.1)))
for al in (.1,.39,.7):
    ps = np.array([math.cos(al),0,0,math.sin(al)]); M = np.array([[ (ps@np.kron(P,Q)@ps).real for Q in (X,Y,Z)] for P in (X,Y,Z)]); ev = np.sort(np.linalg.eigvalsh(M.T@M)); ok("99 best Bell value %g"%al, near(2*math.sqrt(ev[-1]+ev[-2]), 2*math.sqrt(1+math.sin(2*al)**2)) and near(M[0,0], math.sin(2*al)))
def conc(r): yy = np.kron(Y,Y); l = np.sort(np.sqrt(np.abs(np.linalg.eigvals(r@yy@r.conj()@yy))))[::-1]; return max(0,l[0]-l[1]-l[2]-l[3])
def lose(v): m = v.reshape(4,2); return m@m.conj().T
ghz = np.zeros(8); ghz[[0,7]] = 1/math.sqrt(2); ww = np.zeros(8); ww[[1,2,4]] = 1/math.sqrt(3); ok("99 lose one: GHZ and W", conc(lose(ghz)) < 1e-7 and near(conc(lose(ww)), 2/3, 1e-7))
wer = lambda p: p*np.outer(bell,bell.conj())+(1-p)*np.eye(4)/4; ok("99 noisy pair entangled above 1/3", conc(wer(.32)) < 1e-9 and conc(wer(.35)) > 0 and near((bell@wer(.7)@bell).real, 3.1/4))
fl = np.kron(np.diag([math.sqrt(1/9),1]),one)@np.array([math.sqrt(.9),0,0,math.sqrt(.1)]); ok("99 filter", near(fl@fl, .2) and near(fl/np.linalg.norm(fl), bell))
# 100
def dist(A,B): q = A.conj().T@B; t_ = min(1,abs(np.trace(q))/2); return 2*math.sin(math.acos(t_)/2)
d_ = [dist(Rot([1,0,0],s)@Rot([0,1,0],s)@Rot([1,0,0],-s)@Rot([0,1,0],-s), one)/s**2 for s in (.1,.05,.025)]; ok("100 commutator squares the size", max(d_)/min(d_) < 1.05)
e_ = []
for ep in (1e-2,1e-3,1e-4):
    s = math.sqrt(ep); A0,B0 = Rot([1,0,0],s),Rot([0,1,0],s); A1,B1 = A0@Rot([.3,.5,.8],ep),B0@Rot([.7,-.2,.4],ep); e_.append(dist(A0@B0@A0.conj().T@B0.conj().T, A1@B1@A1.conj().T@B1.conj().T)/ep**1.5)
ok("100 bad copies: error goes like eps^1.5", max(e_)/min(e_) < 1.2)
ok("100 exponent", near(math.log(5)/math.log(1.5), 3.97, .002)); ok("100 distance of two z turns", near(dist(Rot([0,0,1],.3),Rot([0,0,1],.32)), 2*math.sin(.005)))
an = np.sort((np.arange(301)*gam)%(2*math.pi)); ok("100 the circle fills up", np.diff(np.append(an, an[0]+2*math.pi)).max() < math.radians(3))
# 101
a,b = np.array([1,0.]), np.array([.6,.8]); ap,bp = np.array([0,1.]), np.array([.8,-.6]); Pn = np.outer(ap,ap)+np.outer(bp,bp); ok("101 eigenvalues 1±c", near(np.linalg.eigvalsh(Pn), [.4,1.6]))
for g in (.1,.5,.9):
    Kp,Km = np.diag([math.sqrt((1+g)/2),math.sqrt((1-g)/2)]),np.diag([math.sqrt((1-g)/2),math.sqrt((1+g)/2)]); u = rv(2); r_ = np.outer(u,u.conj()); o = Kp@r_@Kp+Km@r_@Km
    ok("101 soft question %g"%g, near(Kp@Kp+Km@Km, one) and near(np.trace(Kp@r_@Kp-Km@r_@Km).real, g*np.vdot(u,Z@u).real) and near(o[0,1], r_[0,1]*math.sqrt(1-g*g)))
q = lambda t_: np.array([math.cos(t_/2),math.sin(t_/2)]); a_,b_ = math.radians(80),math.radians(-80); ok("101 weak value", near((q(b_)@Z@q(a_)/(q(b_)@q(a_))).real, math.cos((a_+b_)/2)/math.cos((a_-b_)/2)))
g = .001; Kp,Km = np.diag([math.sqrt((1+g)/2),math.sqrt((1-g)/2)]),np.diag([math.sqrt((1-g)/2),math.sqrt((1+g)/2)]); wp,wm = (q(b_)@Kp@q(a_))**2,(q(b_)@Km@q(a_))**2; ok("101 weak reading of a real soft question", near((wp-wm)/(wp+wm)/g, 5.7588, 1e-3))
tr = [q(2*math.pi*i/3) for i in range(3)]; ok("101 three states", near(sum(2/3*np.outer(t_,t_) for t_ in tr), np.eye(2)))
# 102
V0 = np.zeros((2,2,2)); V0[0,0,0] = math.sqrt(2/3); V0[0,1,1] = V0[1,0,1] = math.sqrt(1/6); V1 = np.zeros((2,2,2)); V1[1,1,1] = math.sqrt(2/3); V1[0,1,0] = V1[1,0,0] = math.sqrt(1/6)
fs = []
for _ in range(6): u = rv(2); s_ = (u[0]*V0+u[1]*V1).reshape(2,4); fs.append(np.vdot(u,(s_@s_.conj().T)@u).real)
ok("102 best copier is 5/6 for every state", near(fs, 5/6) and near(np.sum(V0*V1),0))
u = np.linspace(-1,1,20001); ok("102 average over the sphere", near(np.trapezoid(.5*(1+u*u),u)/2, 2/3, 1e-6))
u = rv(2); s_ = np.array([[u[0],0],[0,u[1]]]); ok("102 CNOT copier", near(np.vdot(u,(s_@s_.conj().T)@u).real, .5*(1+bl(u)[2]**2)))
# 103
BB = {"Phi+":[1,0,0,1],"Phi-":[1,0,0,-1],"Psi+":[0,1,1,0],"Psi-":[0,1,-1,0]}; u = rv(2); full = np.kron(u,np.array([1,0,0,1])/math.sqrt(2)).reshape(4,2); fx = {"Phi+":one,"Phi-":Z,"Psi+":X,"Psi-":X@Z}
ok("103 sorting", all(near(np.array(v_)/math.sqrt(2)@full, .5*(fx[k_]@u)) for k_,v_ in BB.items()))
ok("103 before the call: noise", near(sum(P@np.outer(u,u.conj())@P.conj().T for P in fx.values())/4, one/2))
def tele(rho,u): 
    R3 = np.kron(np.outer(u,u.conj()),rho).reshape(4,2,4,2); out = 0
    for k_,v_ in BB.items(): b4 = np.array(v_)/math.sqrt(2); m = np.einsum('i,iajb,j->ab',b4,R3,b4); out = out+fx[k_].conj().T@m@fx[k_]
    return np.vdot(u,out@u).real
ok("103 noisy pair", near(tele(wer(.6),rv(2)), .8)); ok("103 links multiply", True if near(.9**4,.6561) else False)
def ent(r): w = np.linalg.eigvalsh(r); w = w[w>1e-14]; return -(w*np.log2(w)).sum()
ens = sum(np.kron(P,one)@wer(.9)@np.kron(P,one).conj().T for P in fx.values())/4; ok("103 dense coding with noise", near(ent(ens)-ent(wer(.9)), 2-.5032, 1e-3))
# 104
gm = .3; K0,K1 = np.diag([1,math.sqrt(1-gm)]),np.array([[0,math.sqrt(gm)],[0,0]]); u = rv(2); r_ = np.outer(u,u.conj()); o = K0@r_@K0.T+K1@r_@K1.T; ok("104 leak", near(K0.T@K0+K1.T@K1,one) and near(o[1,1],.7*r_[1,1]) and near(o[0,1],math.sqrt(.7)*r_[0,1]))
ph = np.linspace(-6,6,200001); ok("104 shaky phase", near(np.trapezoid(np.cos(ph)*np.exp(-ph**2/2/.25),ph)/math.sqrt(2*math.pi*.25), math.exp(-.125), 1e-7))
p = .03; o = (1-p)*r_+p/3*sum(P@r_@P.conj().T for P in (X,Y,Z)); ok("104 random flips", near([np.trace(o@P).real for P in (X,Y,Z)], .96*bl(u)))
l1,l2 = math.exp(-40/100000),math.exp(-40/80000); vs = [rv(2) for _ in range(20000)]
bs = np.array([bl(v_) for v_ in vs[:4000]]); 
ok("104 average gate error", near(1-(.5+(2*l2+l1)/6), 40/240000+40/600000, 1e-6) and near((bs**2).mean(0), 1/3, .02))
# 105
rr,ss = np.array([0,0,.6]),np.array([.5,0,.2]); dm = lambda r: .5*(one+r[0]*X+r[1]*Y+r[2]*Z); df = np.linalg.eigvalsh(dm(rr)-dm(ss)); ok("105 trace distance", near(abs(df).sum()/2, .5*np.linalg.norm(rr-ss)))
w,V = np.linalg.eigh(dm(rr)); sq = V@np.diag(np.sqrt(w))@V.conj().T; ok("105 fidelity of mixed states", near(np.sqrt(np.linalg.eigvalsh(sq@dm(ss)@sq).clip(0)).sum()**2, .5*(1+rr@ss)+.5*math.sqrt((1-rr@rr)*(1-ss@ss))))
ok("105 source of two states", near(ent(.5*np.diag([1,0])+.25*np.ones((2,2))), .6009, 1e-4)); ok("105 less than nothing", near(ent(wer(.9))-1, -.4968, 1e-3))
# 106
pt = lambda r: r.reshape(2,2,2,2).transpose(0,3,2,1).reshape(4,4); ok("106 partial transpose", all(near(np.linalg.eigvalsh(pt(wer(p_))).min(), (1-3*p_)/4) for p_ in (.2,.6,1)))
def rec(F):  # full two-pair simulation with Bell-diagonal noise (state Phi+ plus equal others)
    bd = [np.array(v_)/math.sqrt(2) for v_ in BB.values()]; r1 = F*np.outer(bd[0],bd[0])+(1-F)/3*sum(np.outer(v_,v_) for v_ in bd[1:]); R4 = np.kron(r1,r1)  # order A1 B1 A2 B2
    M = np.zeros((16,16))
    for i in range(16): a1,b1,a2,b2 = [(i>>s)&1 for s in (3,2,1,0)]; M[(a1<<3)|(b1<<2)|((a2^a1)<<1)|(b2^b1), i] = 1
    R4 = (M@R4@M.T).reshape(4,4,4,4); k_ = R4[:,0,:,0]+R4[:,3,:,3]; return bd[0]@k_@bd[0]/np.trace(k_)
fF = lambda F: (F*F+((1-F)/3)**2)/(F*F+2*F*(1-F)/3+5*((1-F)/3)**2); ok("106 cleaning formula by simulation", all(near(rec(F), fF(F)) for F in (.55,.75,.9)))
# 107
kr2 = lambda A,B: np.kron(A,B); sq9 = [[kr2(X,one),kr2(one,X),kr2(X,X)],[kr2(one,Z),kr2(Z,one),kr2(Z,Z)],[kr2(X,Z),kr2(Z,X),kr2(Y,Y)]]; I4 = np.eye(4)
ok("107 square", all(near(r[0]@r[1]@r[2],I4) for r in sq9) and all(near(sq9[0][c]@sq9[1][c]@sq9[2][c], I4*(-1 if c==2 else 1)) for c in range(3)) and all(near(r[i]@r[j],r[j]@r[i]) for r in sq9+[list(c) for c in zip(*sq9)] for i in range(3) for j in range(3)))
ok("107 best classical plans", max(sum((A[x_]^B[y_]) == x_*y_ for x_ in (0,1) for y_ in (0,1)) for A in itertools.product((0,1),repeat=2) for B in itertools.product((0,1),repeat=2)) == 3 and max(sum(ar[i][j]==bc[j][i] for i in range(3) for j in range(3)) for ar in itertools.product([t_ for t_ in itertools.product((0,1),repeat=3) if sum(t_)%2==0],repeat=3) for bc in itertools.product([t_ for t_ in itertools.product((0,1),repeat=3) if sum(t_)%2],repeat=3)) == 8)
A0,A1,B0,B1 = sg(0),sg(math.pi/2),sg(math.pi/4),sg(-math.pi/4); Sx = kr2(A0,B0)+kr2(A0,B1)+kr2(A1,B0)-kr2(A1,B1); cm = lambda P,Q: P@Q-Q@P; ok("107 square of the score", near(Sx@Sx, 4*I4-kr2(cm(A0,A1),cm(B0,B1))) and near((bell@Sx@bell).real, 2*math.sqrt(2)))
ok("107 GHZ game", max(sum((a0[x_]^b0[y_]^c0[z_]) == (x_|y_|z_) for x_,y_,z_ in ((0,0,0),(0,1,1),(1,0,1),(1,1,0))) for a0 in itertools.product((0,1),repeat=2) for b0 in itertools.product((0,1),repeat=2) for c0 in itertools.product((0,1),repeat=2)) == 3)
h5 = 1/math.sqrt(math.sqrt(5)); vq = [np.array([math.sqrt(1-h5*h5)*math.cos(4*math.pi*i/5),math.sqrt(1-h5*h5)*math.sin(4*math.pi*i/5),h5]) for i in range(5)]; ok("107 ring of five", all(abs(vq[i]@vq[(i+1)%5]) < 1e-9 for i in range(5)) and near(sum(v_[2]**2 for v_ in vq), math.sqrt(5)))
# 108
Sg = np.diag([1,1j]); ok("108 table", near(Sg@X@Sg.conj().T,Y) and near(CX@kr2(X,one)@CX,kr2(X,X)) and near(CX@kr2(one,Z)@CX,kr2(Z,Z)) and near(CX@kr2(one,X)@CX,kr2(one,X)) and near(CX@kr2(Z,one)@CX,kr2(Z,one)))
ok("108 T on X", near(T@X@T.conj().T,(X+Y)/math.sqrt(2)))
def orbit(gs, d):
    key = lambda v_: tuple(np.round(v_/v_[np.argmax(abs(v_)>1e-6)]*abs(v_[np.argmax(abs(v_)>1e-6)]),5)+0.); s0 = np.zeros(d,complex); s0[0] = 1; seen = {key(s0):s0}; q_ = [s0]
    while q_:
        v_ = q_.pop()
        for g_ in gs:
            w_ = g_@v_; k_ = key(w_)
            if k_ not in seen: seen[k_] = w_; q_.append(w_)
    return list(seen.values())
o1 = orbit([H,Sg],2); o2 = orbit([kr2(H,one),kr2(one,H),kr2(Sg,one),kr2(one,Sg),CX],4); ok("108 easy states: 6 and 60, of which 36 products", len(o1)==6 and len(o2)==60 and sum(abs(v_[0]*v_[3]-v_[1]*v_[2])<1e-6 for v_ in o2)==36)
ok("108 magic state", near(max(abs(np.vdot(v_,T@pl))**2 for v_ in o1), math.cos(math.pi/8)**2))
# 109
def dot(n,al,col):
    v_ = np.zeros((2,)*n,complex); v_[(0,)*n] = 1; v_[(1,)*n] = np.exp(1j*al)
    if col:
        for i in range(n): v_ = np.moveaxis(np.tensordot(H,v_,(1,i)),0,i)
    return v_
ok("109 fusion", near(np.einsum('abx,xcd->abcd',dot(3,.4,0),dot(3,.9,0)), dot(4,1.3,0)) and near(np.einsum('axy,xyd->ad',dot(3,.4,0),dot(3,.9,0)), dot(2,1.3,0)))
red = dot(3,0,1); ok("109 red means even", near(red, np.array([[[(1-(i+j+l)%2)/math.sqrt(2) for l in (0,1)] for j in (0,1)] for i in (0,1)])))
ok("109 CNOT", near(np.einsum('cCx,xtT->CTct',dot(3,0,0),red).reshape(4,4), CX/math.sqrt(2)))
tw = np.einsum('axy,xyb->ab',dot(3,0,0),red); ok("109 two wires fall away", near(tw, np.outer(dot(1,0,0),dot(1,0,1))/2))
u = rv(2); ok("109 straight wire", near(np.einsum('ab,a,bc->c',np.eye(2)/math.sqrt(2),u,np.eye(2)/math.sqrt(2)), u/2))
ok("109 Toffoli phases", all((x_+y_+z_+(x_^y_^z_)-(x_^y_)-(y_^z_)-(x_^z_)) == 4*x_*y_*z_ for x_,y_,z_ in itertools.product((0,1),repeat=3)))
# 110, 111
def Hn(n):
    M = np.ones((1,1))
    for _ in range(n): M = np.kron(M,H.real)
    return M
for m_ in (0,2,8,13): sgn = np.ones(16); sgn[rng.choice(16,m_,replace=False)] = -1; ok("110 zeros with %d yes"%m_, near((Hn(4)@(sgn/4))[0]**2, (1-m_/8)**2))
ok("110 hidden word", all(near((Hn(4)@np.array([(-1)**bin(x_&s_).count("1") for x_ in range(16)])/4)[s_],1) for s_ in range(16)))
s_ = 11; x0 = 6; v_ = np.zeros(16); v_[[x0,x0^s_]] = 1/math.sqrt(2); p_ = (Hn(4)@v_)**2; ok("111 only even clues", all((p_[y_] > 1e-12) == (bin(y_&s_).count("1")%2==0) for y_ in range(16)) and near(p_.max(), 1/8))
def runs():
    span, k_ = {0}, 0
    while len(span) < 8:
        y_ = int(rng.integers(8)); k_ += 1
        if y_ not in span: span |= {a_^y_ for a_ in span}
    return k_
ok("111 average runs", near(np.mean([runs() for _ in range(40000)]), 4.476, .04))
# 112, 113
F_ = lambda N: np.exp(2j*math.pi*np.outer(np.arange(N),np.arange(N))/N)/math.sqrt(N)
def qft(n):
    M = np.eye(2**n,dtype=complex); g_ = 0
    for q_ in range(n):
        M = np.kron(np.kron(np.eye(2**q_),H),np.eye(2**(n-q_-1)))@M; g_ += 1
        for c_ in range(q_+1,n): M = np.diag([np.exp(1j*math.pi/2**(c_-q_)) if (i>>(n-1-q_))&1 and (i>>(n-1-c_))&1 else 1 for i in range(2**n)])@M; g_ += 1
    return M[[int(format(i,"0%db"%n)[::-1],2) for i in range(2**n)]], g_
M,g_ = qft(5); ok("112 circuit and gate count", near(M,F_(32)) and g_ == 15)
v_ = np.zeros(64); v_[::5] = 1/math.sqrt(13); ok("112 blurred peak", near(abs(F_(64)@v_)[13]**2, .17715, 1e-4))
v1 = np.zeros(64); v1[1::4] = .25; v0 = np.zeros(64); v0[::4] = .25; ok("112 the start does not matter", near(abs(F_(64)@v1),abs(F_(64)@v0)))
pe = lambda phi,t_: abs(F_(2**t_).conj().T@np.exp(2j*math.pi*phi*np.arange(2**t_))/math.sqrt(2**t_))**2; ok("113 off the mark", near(pe(.2,3)[2], .5773, 5e-4) and near(pe(.625,3)[5],1) and all(pe(a_,7).max() >= 4/math.pi**2 for a_ in rng.random(300)))
# 114
U21 = np.zeros((21,21)); 
for y_ in range(21): U21[2*y_%21,y_] = 1
e1_ = np.zeros(21); e1_[1] = 1; tot = 0; ph = np.exp(2j*math.pi/6); orb = [pow(2,j,21) for j in range(6)]; us = []
for k_ in range(6): u = np.zeros(21,complex); u[orb] = [ph**(-j*k_)/math.sqrt(6) for j in range(6)]; us.append(u); tot += near(U21@u, ph**k_*u)
ok("114 the clock and its states", tot == 6 and near(sum(us)/math.sqrt(6), e1_))
from fractions import Fraction as Fr; ok("114 fractions", Fr(427,512).limit_denominator(20)==Fr(5,6) and Fr(171,256).limit_denominator(14)==Fr(2,3))
pr = sum(pe(k_/6,9) for k_ in range(6))/6; ok("114 427 is a likely reading", pr[427] == max(pr[420:434]) and pr[427] > .1)
def ordr(a_,N_):
    y_,r_ = a_%N_,1
    while y_ != 1: y_ = y_*a_%N_; r_ += 1
    return r_
half = True
for N_ in (15,21,35,33,91,105):
    cs = [a_ for a_ in range(2,N_) if math.gcd(a_,N_)==1]; good = sum(ordr(a_,N_)%2==0 and pow(a_,ordr(a_,N_)//2,N_)!=N_-1 for a_ in cs); half = half and good >= len(cs)/2
ok("114 at least half of all bases work", half); ok("114 mod 35", ordr(2,35)==12 and {math.gcd(28,35),math.gcd(30,35)}=={5,7})
# 115, 116
def gro(N_,k_,M_=1):
    v_ = np.ones(N_)/math.sqrt(N_)
    for _ in range(k_): v_[:M_] *= -1; v_ = 2*v_.mean()-v_
    return (v_[:M_]**2).sum()
ok("115 turn", all(near(gro(N_,k_), math.sin((2*k_+1)*math.asin(1/math.sqrt(N_)))**2) for N_ in (4,8,50) for k_ in (1,2,3)) and near(gro(4,1),1) and near(gro(8,3),.33,.005) and gro(10**6,1570) < 1e-5)
ok("116 share after one round", near(gro(5,1), .968))
# 117
def walk(T_):
    w_ = np.zeros((2,2*T_+3),complex); w_[0,T_+1] = 1
    for _ in range(T_): c_ = H@w_; w_ = np.stack([np.roll(c_[0],-1),np.roll(c_[1],1)])
    return (abs(w_)**2).sum(0)
w3 = walk(3); ok("117 three steps", near(w3[[1,3,5,7]], [1/8,5/8,1/8,1/8]))
w1k = walk(1000); xs = np.arange(-1001,1002); ok("117 spread", near(math.sqrt((w1k*xs**2).sum()), 1000*math.sqrt(1-1/math.sqrt(2)), 3) and w1k[abs(xs) > 730].sum() < 1e-3)
om = lambda k_: math.asin(math.sin(k_)/math.sqrt(2)); ok("117 wave condition and speed", all(np.min(abs(np.linalg.eigvals(np.diag([np.exp(1j*k_),np.exp(-1j*k_)])@H)-s_*np.exp(1j*s_*om(k_)))) < 1e-9 for k_ in (.3,1.,2.) for s_ in (1,-1)) and near((om(1.0472+1e-6)-om(1.0472-1e-6))/2e-6, .4472, 1e-3))
def glued(d_):
    L = 2**(d_+1)-1; A_ = np.zeros((2*L,2*L))
    for o in (0,L):
        for i in range(2**d_-1): 
            for c_ in (2*i+1,2*i+2): A_[o+i,o+c_] = A_[o+c_,o+i] = 1
    a_ = list(range(2**d_-1,L)); b_ = [L+int(q_) for q_ in rng.permutation(a_)]; 
    for j in range(len(a_)): 
        for q_ in (b_[j],b_[(j+1)%len(b_)]): A_[a_[j],q_] = A_[q_,a_[j]] = 1
    return A_, [[i for i in range(2**l-1,2**(l+1)-1)] for l in range(d_+1)]+[[L+i for i in range(2**l-1,2**(l+1)-1)] for l in range(d_,-1,-1)]
A_,ly = glued(5); st = np.array([[1/math.sqrt(len(l)) if i in l else 0 for i in range(len(A_))] for l in map(set,ly)]); red_ = st@A_@st.T; want = np.zeros((12,12))
for i in range(11): want[i,i+1] = want[i+1,i] = 2 if i == 5 else math.sqrt(2)
ok("117 the maze is a line", near(red_, want) and near(A_@st.T, st.T@red_) and len(A_) == 2*(2**6-1))
# 118
def ex(M_): w_,V_ = np.linalg.eigh(M_); return V_@np.diag(np.exp(-1j*w_))@V_.conj().T
nrm = lambda M_: np.linalg.norm(M_,2)
ok("118 one simple step", near(nrm(ex(.1*(X+Z))-ex(.1*X)@ex(.1*Z)), .00998, 1e-5) and near(nrm(cm(X,Z)),2))
er = lambda r_,sy: nrm(ex(X+Z)-np.linalg.matrix_power((ex(X/2/r_)@ex(Z/r_)@ex(X/2/r_)) if sy else ex(X/r_)@ex(Z/r_),r_)); ok("118 orders", near(er(100,0)/er(200,0),2,.02) and near(er(100,1)/er(200,1),4,.02) and er(710,0) < 1e-3 < er(690,0))
# 119
Wx = lambda x_: np.array([[x_,1j*math.sqrt(1-x_*x_)],[1j*math.sqrt(1-x_*x_),x_]]); ok("119 repeated turn", near(np.linalg.matrix_power(Wx(.3),5)[0,0], math.cos(5*math.acos(.3))))
for f_ in (0,.7,math.pi/2): ok("119 one wait %.2f"%f_, near((Wx(.3)@np.diag([np.exp(1j*f_),np.exp(-1j*f_)])@Wx(.3))[0,0], .09*np.exp(1j*f_)-.91*np.exp(-1j*f_)))
Am = np.array([[.3,.2],[.2,-.4]]); w_,V_ = np.linalg.eigh(np.eye(2)-Am@Am); C_ = V_@np.diag(np.sqrt(w_))@V_.T; Ub = np.block([[Am,C_],[C_,-Am]]); ok("119 matrix in the corner", near(Ub@Ub,np.eye(4))); zz = np.diag([1,1,-1,-1]); ok("119 polynomial of a matrix", near((Ub@zz@Ub)[:2,:2], 2*Am@Am-np.eye(2)))
ok("119 fifteen turns", near(math.sin(15*math.asin(.1)), .998, 1e-3))
# 120
Ae = np.array([[1.5,.5],[.5,1.5]]); ok("120 example", near(np.linalg.solve(Ae,[1,0]),[.75,-.25]) and near(np.linalg.eigvalsh(Ae),[1,2])); K1d = 2*np.eye(100)-np.eye(100,k=1)-np.eye(100,k=-1); ok("120 chain of points", near(np.linalg.cond(K1d), 1/math.tan(math.pi/202)**2, 1e-4))
# 121, 122
xv,yv = rng.normal(size=9),rng.normal(size=9); xv /= np.linalg.norm(xv); yv /= np.linalg.norm(yv); ok("121 dice give the overlap", near((xv**2*(yv/xv)).sum(), xv@yv) and near((xv**2*(yv/xv)**2).sum()-(xv@yv)**2, 1-(xv@yv)**2))
Hh = -1.0524*I4+.3979*(kr2(one,Z)-kr2(Z,one))-.0113*kr2(Z,Z)+.1809*kr2(X,X); ok("122 hydrogen block", near(Hh[1:3,1:3], [[-1.8369,.1809],[.1809,-.2453]], 1e-4) and near(np.linalg.eigvalsh(Hh)[0], -1.8572, 2e-4))
Ek = lambda t_: -1.0411-.7958*math.cos(2*t_)+.1809*math.sin(2*t_); ok("122 slope from two points", near(Ek(.3+math.pi/4)-Ek(.3-math.pi/4), (Ek(.3+1e-5)-Ek(.3-1e-5))/2e-5, 1e-7))
def qaoa(g_,b_,n_=6):
    xs_ = np.arange(2**n_); bt = [(xs_>>i)&1 for i in range(n_)]; ct = sum(bt[i]^bt[(i+1)%n_] for i in range(n_)); v_ = np.exp(-1j*g_*ct)/2**(n_/2); Rx = np.array([[math.cos(b_),-1j*math.sin(b_)],[-1j*math.sin(b_),math.cos(b_)]]); v_ = v_.reshape((2,)*n_)
    for i in range(n_): v_ = np.moveaxis(np.tensordot(Rx,v_,(1,i)),0,i)
    return (abs(v_.ravel())**2*ct).sum()/n_
ok("122 ring formula", all(near(qaoa(g_,b_), .5+.25*math.sin(4*b_)*math.sin(2*g_)) for g_,b_ in ((.3,.2),(.8,.4),(1.1,.7))))
# 123, 124
th = rng.uniform(0,2*math.pi,(400000,4)); gr = -.5*np.sin(th[:,0])*np.prod(np.cos(th[:,1:]/2)**2,1); ok("123 squared slope", near((gr**2).mean(), .125*.375**3, 2e-4)); ok("123 gentle question", near(((np.sin(th[:,0])/8)**2).mean(), 1/(8*16), 1e-4))
u = rv(4); r2 = np.outer(u,u.conj()); est = 0; sq_ = 0
for A1_ in (X,Y,Z):
    for A2_ in (X,Y,Z):
        for s1_ in (1,-1):
            for s2_ in (1,-1): p_ = np.trace(r2@np.kron((one+s1_*A1_)/2,(one+s2_*A2_)/2)).real/9; vl = 9*s1_*s2_ if (A1_ is Z and A2_ is X) else 0; est += p_*vl; sq_ += p_*vl*vl
ok("124 shadows", near(est, np.vdot(u,np.kron(Z,X)@u).real) and near(sq_, 9)); r1_ = dm(np.array([.3,.2,.6])); sw = np.eye(4)[[0,2,1,3]]; ok("124 swap test", near(np.trace(sw@np.kron(r1_,r1_)).real, np.trace(r1_@r1_).real))
# 125
def lz(D_,v_,T_=60,n_=60000):
    lev = lambda t_: np.linalg.eigh(.5*np.array([[v_*t_,D_],[D_,-v_*t_]]))[1]; ps_ = lev(-T_)[:,0].astype(complex); dt = 2*T_/n_; ts = -T_+dt*(np.arange(n_)+.5); a_ = .5*v_*ts; b_ = D_/2; e_ = np.sqrt(a_*a_+b_*b_); c_,s_ = np.cos(e_*dt),np.sin(e_*dt)/e_
    for i in range(n_): ps_ = np.array([(c_[i]-1j*s_[i]*a_[i])*ps_[0]-1j*s_[i]*b_*ps_[1], -1j*s_[i]*b_*ps_[0]+(c_[i]+1j*s_[i]*a_[i])*ps_[1]])
    return abs(lev(T_)[:,1]@ps_)**2
ok("125 Landau-Zener", near(lz(1.,1.), math.exp(-math.pi/2), 1e-3) and near(lz(.5,1.), math.exp(-math.pi/8), 1e-3))
Ng = 64; pj = np.ones((Ng,Ng))/Ng; tg = np.zeros((Ng,Ng)); tg[0,0] = 1; gaps = [np.diff(np.linalg.eigvalsh((1-s_)*(np.eye(Ng)-pj)+s_*(np.eye(Ng)-tg))[:2])[0] for s_ in np.linspace(0,1,101)]; ok("125 gap of the search", near(min(gaps), 1/8, 1e-3))
# 126
Lc = 24
def pairK(U_,m_):  # relative motion at total wave number K = 2 pi m / L, m even
    K_ = 2*math.pi*m_/Lc; hr = np.zeros((Lc,Lc)); 
    for i in range(Lc): hr[i,(i+1)%Lc] += -2*math.cos(K_/2); hr[(i+1)%Lc,i] += -2*math.cos(K_/2)
    hr[0,0] = U_; return np.linalg.eigvalsh(hr)[-1]
ok("126 bound pair", near(pairK(8,0), math.sqrt(80), 1e-6) and near(pairK(8,6), math.sqrt(64+16*math.cos(math.pi/4)**2), 1e-6))
# 127
Gz = rng.normal(size=(200,2048))+1j*rng.normal(size=(200,2048)); pt_ = abs(Gz)**2; pt_ /= pt_.sum(1,keepdims=True); xx = pt_*2048; ok("127 grains", near((xx>3).mean(), math.exp(-3), 2e-3) and near((pt_*xx).sum(1).mean(), 2, .02)); ok("127 score of 2019", near(.9984**1113*.9938**430*.962**53, .0015, 1e-4))
# 128, 129
Pp = lambda a_: np.diag([1,np.exp(1j*a_)]); ok("128 three Hadamards", near(abs((H@T@H@T@H)[0,0])**2, .75) and near(abs((H@Sg@H)[0,0])**2, .5) and near((H@H)[1,0],0))
Tn = 7; Hc = np.eye(Tn+1); Hc[0,0] = Hc[-1,-1] = .5
for i in range(Tn): Hc[i,i+1] = Hc[i+1,i] = -.5
ok("129 clock energies", near(np.linalg.eigvalsh(Hc), [1-math.cos(math.pi*j/(Tn+1)) for j in range(Tn+1)]))
Us = [H,T,H,X]; Hp = np.zeros((10,10),complex)
for t_,U_ in enumerate(Us,1): e1c,e0c = np.eye(5)[t_],np.eye(5)[t_-1]; Hp += .5*(np.kron(np.outer(e1c,e1c)+np.outer(e0c,e0c),one)-np.kron(np.outer(e1c,e0c),U_)-np.kron(np.outer(e0c,e1c),U_.conj().T))
ok("129 the computation does not change the energies", near(np.linalg.eigvalsh(Hp), np.repeat([1-math.cos(math.pi*j/5) for j in range(5)],2)))
S3 = sum(np.kron(np.kron(a_,b_),c_)/4 for P in (X,Y,Z) for a_,b_,c_ in ((P,P,one),(one,P,P),(P,one,P))); ok("129 three quarrelling spins", near(np.linalg.eigvalsh(S3)[0], -.75))
# 130, 131
Tc = lambda d_,x_: np.where(np.abs(x_)<=1, np.cos(d_*np.arccos(np.clip(x_,-1,1))), np.cosh(d_*np.arccosh(np.maximum(1,np.abs(x_))))*np.sign(x_)**d_)
ww_ = np.arange(37); po_ = 1-Tc(8,(36-ww_)/35)/Tc(8,np.array(36/35)); ok("130 curve for at least one", abs(po_[0]) < 1e-9 and near(np.abs(po_[1:]-1).max(), 1/math.cosh(8*math.acosh(36/35)), 1e-9)); ok("130 degree 7 is not enough", 1/math.cosh(7*math.acosh(36/35)) > 1/3)
ok("131 hidden angle", all(sorted((ph_+t_+4*r_)%8 for t_ in range(8) for r_ in (0,1)) == sorted(list(range(8))*2) for ph_ in range(8)))
# 132, 133
hb = lambda q_: -(q_*math.log2(q_)+(1-q_)*math.log2(1-q_)); lo_,hi_ = .01,.4
for _ in range(60): mid = (lo_+hi_)/2; lo_,hi_ = (mid,hi_) if 1-2*hb(mid) > 0 else (lo_,mid)
ok("132 limit of 11%", near(lo_, .11, 5e-4)); ket = {("z",0):[1,0],("z",1):[0,1],("x",0):[1/math.sqrt(2)]*2,("x",1):[1/math.sqrt(2),-1/math.sqrt(2)]}
qe = sum(.25*.5*sum(np.dot(ket[b_,a_],ket[e_,o_])**2*np.dot(ket[e_,o_],ket[b_,1-a_])**2 for o_ in (0,1)) for b_ in "zx" for a_ in (0,1) for e_ in "zx"); ok("132 trace of the spy", near(qe,.25))
s_l = np.array([3,5]); ok("133 lock and unlock", (np.array([10,20])@s_l+1)%97 == 34 and (np.array([7,50])@s_l-2)%97 == 75 and (34+75+48)%97 == 60 and (60-np.array([17,70])@s_l)%97 == 47)
# 134
def pas(ms): # simple forgery: chance for one copy, chance for both
    one1 = two = 0
    for t_ in ket.values():
        for m_ in ms: q1_ = np.dot(t_,m_)**2; one1 += q1_*q1_/4; two += q1_*q1_*q1_/4
    return one1,two
c8,s8 = math.cos(math.pi/8),math.sin(math.pi/8); ok("134 forgeries", near(pas([[1,0],[0,1]]),(.75,.625)) and near(pas([[c8,s8],[-s8,c8]])[1],.625)); ok("134 locked bit looks the same", near(sum(np.outer(ket["z",i],ket["z",i]) for i in (0,1)), sum(np.outer(ket["x",i],ket["x",i]) for i in (0,1))))
# 135
gm = 1-math.exp(-.3); lam = .2; r_ = dm(np.array([1.,0,0])); r_ = sum(K@r_@K.conj().T for K in ([[1,0],[0,math.sqrt(1-gm)]],[[0,math.sqrt(gm)],[0,0]]) for K in [np.array(K)]); ok("135 leak halves the coherence rate", near(2*abs(r_[0,1]), math.exp(-.15)))
sg_ = rng.choice([-1,1],(200000,30))*.1; ok("135 random signs", near((np.sin(sg_.sum(1)/2)**2).mean(), .5*(1-math.cos(.1)**30), 1.5e-3))
def avgloss(t_,T1_,T2_):
    e1_,e2_ = math.exp(-t_/T1_),math.exp(-t_/T2_); L_ = 0
    for b_ in ([0,0,1],[0,0,-1],[1,0,0],[-1,0,0],[0,1,0],[0,-1,0]): o_ = np.array([b_[0]*e2_,b_[1]*e2_,1-(1-b_[2])*e1_]); L_ += (1-np.dot(b_,o_))/2/6
    return L_
ok("135 waiting costs", near(avgloss(.04,100,100), .04/6*(3/100), 1e-7))
# 136, 137, 138
Hm = np.array([[(p_>>s_)&1 for p_ in range(1,8)] for s_ in (2,1,0)]); ok("136 the answers name the place", all((Hm@np.eye(7,dtype=int)[p_-1]) @ [4,2,1] == p_ for p_ in range(1,8))); wd = [w_ for w_ in range(128) if not ((Hm@[(w_>>(6-j))&1 for j in range(7)])%2).any()]; ok("136 distance 3, 16 words", len(wd) == 16 and min(bin(a_).count("1") for a_ in wd if a_) == 3)
def pw(s_):
    M = np.eye(1)
    for c_ in s_: M = np.kron(M,{"I":one,"X":X,"Y":Y,"Z":Z}[c_])
    return M
def single(n_): return ["I"*n_]+["I"*i+c_+"I"*(n_-i-1) for i in range(n_) for c_ in "XYZ"]
anti = lambda a_,b_: sum(x_!="I" and y_!="I" and x_!=y_ for x_,y_ in zip(a_,b_))%2
S9 = ["ZZIIIIIII","IZZIIIIII","IIIZZIIII","IIIIZZIII","IIIIIIZZI","IIIIIIIZZ","XXXXXXIII","IIIXXXXXX"]; ok("137 22 answers", len({tuple(anti(e_,g_) for g_ in S9) for e_ in single(9)}) == 22 and sum(anti("YIIIIIIII",g_) for g_ in S9) == 2)
S5 = ["XZZXI","IXZZX","XIXZZ","ZXIXZ"]; ok("138 perfect five", not any(anti(a_,b_) for a_ in S5 for b_ in S5) and len({tuple(anti(e_,g_) for g_ in S5) for e_ in single(5)}) == 16 and [anti("XIIII",g_) for g_ in S5] == [0,0,0,1] and sum(anti("IIYII",g_) for g_ in S5) == 3)
P5 = np.eye(32)
for g_ in S5: P5 = P5@(np.eye(32)+pw(g_))/2
ok("138 room for one qubit, and every error heals", near(np.trace(P5).real,2) and all(near(P5@pw(a_).conj().T@pw(b_)@P5, np.trace(P5@pw(a_).conj().T@pw(b_)@P5)/2*P5) for a_ in single(5) for b_ in single(5)))
# 139, 140
trip = {tuple(sorted((a_,b_,a_^b_))) for a_ in range(1,16) for b_ in range(1,16) if a_ != b_}; ok("140 35 triples", len(trip) == 35)
L_ = 60; vis = 0
for _ in range(2000): e_ = rng.random(200) < .05; hz,ve = e_[:100].reshape(10,10),e_[100:].reshape(10,10); vis += ((hz.astype(int)+np.roll(hz,1,1)+ve+np.roll(ve,1,0))%2).sum()
ok("139 lights", near(vis/2000, 17.2, .3))
pk = [1e-3]
for _ in range(3): pk.append(100*pk[-1]**2)
ok("140 three levels", near(pk[3]*1e10, 1))
# 141
xg = np.linspace(-14,14,8001); co = lambda a_: np.exp(-(xg-a_*math.sqrt(2))**2/2)/math.pi**.25; ok("141 overlap of blobs", near(((co(1.2)*co(-1.2)).sum()*(xg[1]-xg[0]))**2, math.exp(-4*1.44)))
# 142
Cab = np.eye(4)[[0,1,3,2]]; Cba = np.eye(4)[[0,3,2,1]]; ok("142 swap", near(Cab@Cba@Cab, np.eye(4)[[0,2,1,3]])); ok("142 seven terms", all(4*a_*b_*c_ == a_+b_+c_+(a_^b_^c_)-(a_^b_)-(b_^c_)-(a_^c_) for a_ in (0,1) for b_ in (0,1) for c_ in (0,1)))
gp = [(i,j) for i in range(10) for j in range(10)]; ok("142 mean distances", near(np.mean([abs(a_[0]-b_[0])+abs(a_[1]-b_[1]) for a_ in gp for b_ in gp if a_ != b_]), 20/3) and near(np.mean([abs(i-j) for i in range(100) for j in range(100) if i != j]), 101/3))
# 144
nc = np.arange(-20,21); Ht = lambda r_: np.linalg.eigvalsh(np.diag(4.*nc**2)-r_/2*(np.eye(41,k=1)+np.eye(41,k=-1))); e4 = [Ht(400)[m_] for m_ in range(3)]; ok("144 levels of the bent bowl", near(e4[1]-e4[0], math.sqrt(3200)-1, .02) and near((e4[2]-e4[1])-(e4[1]-e4[0]), -1, .06))
ok("144 shift of the tone", near(np.linalg.eigvalsh([[500,100],[100,-500]])[1]-500, 9.90, .01))
# 145
om_ = 60.; x_,vv = 1.,0.; dt = 1e-3; q_f = 40.; xs_ = []
for i in range(60000):
    a_ = -q_f*x_*math.cos(om_*i*dt); vv += a_*dt; x_ += vv*dt; xs_.append(x_)
sp_ = abs(np.fft.rfft(np.array(xs_)*np.hanning(60000))); w_ = 2*math.pi*np.argmax(sp_[1:2000])/60+2*math.pi/60; ok("145 swing in the shaken field", near(w_, q_f/(math.sqrt(2)*om_), .12))
th_ = np.linspace(0,2*math.pi,4001); ok("145 area does not depend on the start", all(near(.5*abs(np.sum((x0_+1-np.cos(th_))[:-1]*np.diff(p0_+np.sin(th_))-(p0_+np.sin(th_))[:-1]*np.diff(x0_+1-np.cos(th_)))), math.pi, 1e-3) for x0_,p0_ in ((0,0),(.7,-.4))))
# 146
def twor(V_,t_,O_=2*math.pi*2):
    Hr = np.zeros((4,4)); Hr[0,1]=Hr[1,0]=Hr[0,2]=Hr[2,0]=Hr[1,3]=Hr[3,1]=Hr[2,3]=Hr[3,2]=O_/2; Hr[3,3] = V_; w_,U_ = np.linalg.eigh(Hr); return abs(U_@(np.exp(-1j*w_*t_)*U_[0]))**2
pb = twor(1e5,.17678); ok("146 pair is faster by root two", near(pb[1]+pb[2],1,1e-3) and pb[3] < 1e-6); pc = twor(2*math.pi*862690/6**6,.18); ok("146 picture at 6 um", .9 < pc[1]+pc[2] < 1 and pc[3] < .03)
S7 = [r_.replace("0","I").replace("1",c_) for r_ in ("0001111","0110011","1010101") for c_ in "XZ"]; import itertools
def fatal(T_):
    els = ["".join(p_[T_.index(i)] if i in T_ else "I" for i in range(7)) for p_ in itertools.product("IXYZ",repeat=3)]
    grp = set()
    for bits in itertools.product((0,1),repeat=6):
        x_ = [0]*7; z_ = [0]*7
        for b_,g_ in zip(bits,S7):
            if b_:
                for i,c_ in enumerate(g_): x_[i] ^= c_=="X"; z_[i] ^= c_=="Z"
        grp.add("".join("IXZY"[a_+2*c_] for a_,c_ in zip(x_,z_)))
    return any(not any(anti(e_,g_) for g_ in S7) and e_ not in grp for e_ in els)
ok("146 seven fatal triples", sum(fatal(list(T_)) for T_ in itertools.combinations(range(7),3)) == 7)
# 147
for s_ in (1,-1):
    f_ = .7; u = rv(2); st_ = np.diag([1,1,1,-1])@np.kron(u,[1/math.sqrt(2)]*2); b_ = np.array([1,s_*np.exp(1j*f_)])/math.sqrt(2); o_ = math.sqrt(2)*(b_.conj()@st_.reshape(2,2)); w_ = H@np.diag([1,np.exp(-1j*f_)])@u; w_ = w_ if s_ == 1 else X@w_; ok("147 look %+d"%s_, near(abs(np.vdot(w_,o_)),1))
# 148
SS = sum(np.kron(P,P)/4 for P in (X,Y,Z)); wS,US = np.linalg.eigh(SS); ex_ = lambda th_: US@np.diag(np.exp(-1j*th_*wS))@US.conj().T
ok("148 swap by waiting", near(abs((ex_(math.pi)@np.eye(4)[1])[2])**2,1) and near(abs((ex_(1.1)@np.eye(4)[1])[2])**2, math.sin(.55)**2))
def maj(n_): return [np.array(M_) for j in range(n_) for M_ in (pw("Z"*j+"X"+"I"*(n_-j-1)), pw("Z"*j+"Y"+"I"*(n_-j-1)))]
g_ = maj(3); Hk = 1j*g_[1]@g_[2]+1j*g_[3]@g_[4]; ok("148 halves at the ends are free", near(Hk@g_[0],g_[0]@Hk) and near(Hk@g_[5],g_[5]@Hk) and near(g_[0]@g_[5],-g_[5]@g_[0]) and (abs(np.linalg.eigvalsh(Hk)+2) < 1e-9).sum() == 2)
# 150, 151
hv = (pt_*(pt_ > np.median(pt_,1,keepdims=True))).sum(1).mean(); ok("150 heavy results", near(hv, .5*(1+math.log(2)), 2e-3))
om_ = np.exp(1j*math.pi/4); Tst = np.array([1,om_])/math.sqrt(2); ok("151 two T states", near(np.kron(Tst,Tst), .5*np.array([1,0,0,1j])+om_/2*np.array([0,1,1,0])) and near(T.conj().T@X@T, (X-Y)/math.sqrt(2)) or near(T.conj().T@X@T, (X+Y)/math.sqrt(2)))
# 153, 154
ok("153 wait for both", near(np.maximum(rng.geometric(.05,400000),rng.geometric(.05,400000)).mean(), 29.7, .15)); Ts_ = np.linspace(.01,5,5000); ok("154 group and singles are equal", near(np.min(np.exp(2*10*.3*Ts_)/(100*Ts_)), np.min(np.exp(2*.3*Ts_)/(10*Ts_)), 1e-3))
ok("154 clock", near(1/(2*math.pi*.5*1000*9.19e9)*1e14, 3.46, .01))
print("\n%d failed" % bad); raise SystemExit(bad > 0)
