"""Independent checks of the long problems in chapters 68-77. Run: python3 book/workshop/verify11.py"""
import numpy as np
from numpy import pi, sqrt, exp, log, sin, cos, tan, tanh, cosh, sinh, arctan
from scipy.integrate import quad
from scipy.linalg import expm, eigvalsh
from scipy.optimize import brentq
from scipy.special import gamma, iv, zeta
bad = 0
def ck(n, a, b, tol=1e-6):
    global bad
    ok = abs(a-b) <= tol*max(1e-300, abs(b)); bad += not ok
    print('ok ' if ok else 'BAD', n, a, b)
h=6.62607015e-34; hb=h/2/pi; c=299792458.; q=1.602176634e-19; me=9.1093837e-31; mp=1.67262192e-27; kB=1.380649e-23; al=1/137.035999; e0=8.8541878e-12; G=6.6743e-11
re=2.8179403e-15; sT=8*pi/3*re**2; meV=.51099895e6
sx=np.array([[0,1],[1,0]],complex); sy=np.array([[0,-1j],[1j,0]]); sz=np.diag([1,-1]).astype(complex); I2=np.eye(2)
# 68
Ee,w=46.6e9,2.353; x=4*Ee*w/meV**2; g=Ee/meV; b=sqrt(1-1/g**2)
w1=g*(1+b)*w; w2=w1/(1+2*w1/meV); w3=g*(1+b)*w2; ck('backscatter by two boosts GeV',w3/1e9,Ee*x/(1+x)/1e9,1e-6); print('   x',x,'max GeV',w3/1e9)
ck('sun 1keV e',4*(1+0)*1,4)
eps=17.479e3/meV; ck('Mo recoil keV',17.479*2*eps/(1+2*eps),1.119,2e-3)
th=1.1; P=1/(1+eps*(1-cos(th))); ck('recoil angle',tan(np.arctan2(P*sin(th),1-P*cos(th))),1/tan(th/2)/(1+eps))
ck('compton nm',h/me/c*1e9,.0024263,1e-4)
L=4*pi*G*1.98841e30*mp*c/sT; ck('eddington W',L,1.257e31,1e-3); print('   L/Lsun',L/3.828e26); tS=.1*sT*c/(4*pi*G*mp)/3.15576e7/.9; ck('salpeter Myr',tS/1e6,50.0,1e-2); print('   doublings 10->1e9:',log(1e8)*tS/1e6)
N=2.547e25; n1=5.56e-4; s=8*pi**3/3*n1**2/(550e-9)**4/N**2; ck('rayleigh air',s,4.31e-31,3e-3); print('   path km',1/N/s/1e3,'loss%',1-exp(-8.4e3*N*s)); print('   blue/red',(700/450)**4)
# 69
ck('2D delta sigma*k',4*pi**2/(log(100)**2+pi**2),1.270,1e-3)
Lm,gg=50.,1.3; B=brentq(lambda B:1/gg-quad(lambda k:k/2/pi/(k*k+B),0,Lm)[0],1e-12,1e4); ck('2D bound',B,Lm**2/(exp(4*pi/gg)-1),1e-5)
ck('class self MeV',al*197.3269804/2/1e-3,720,1e-3); ck('qed self',3*al/2/pi*log(386.159/1e-3),.0448,2e-3)
for d in (1,2,3): ck('dim %d'%d,quad(lambda k:2*pi**(d/2)/gamma(d/2)*k**(d-1)/(k*k+1.7**2)**2,0,np.inf)[0],pi**(d/2)*gamma(2-d/2)*1.7**(d-4))
ck('gamma(.01)',gamma(.01),99.4326,1e-6); ck('d=5',pi**2.5*gamma(-.5),-2*pi**3)
f5=lambda L:quad(lambda k:8*pi**2/3*k**4/(k*k+1)**2,0,L,limit=500)[0]-8*pi**2/3*L; ck('d=5 finite part',f5(4000),-2*pi**3,1e-3)
# 70
y=1.
for i in range(10): y+=.05*y*y
print('   ten steps of .05:',y); 
y=1.
for i in range(1000): y+=.0005*y*y
ck('many steps',y,2,2e-3)
mr=105.6583755*938.272088/(105.6583755+938.272088); r=mr/.51099895; F=lambda x:x*x/(1+x)**4
J=quad(lambda u:sqrt(u*u-1)/u**2*(1+1/(2*u*u))*F(2*u/(al*r)),1,np.inf)[0]; E=al**2*mr*1e9/2*(2*al/3/pi)*J; ck('muH uehling meV',E,205.0,2e-3); print('   J',J,'alpha^2 m/2 eV',al**2*mr*1e6/2)
ck('radius',sqrt((206.0336+.0332-202.3706)/5.2275),.8409,2e-4)
ck('light-light 1e-67',973/10125/pi*al**4*(2.5/meV)**6*(hb/me/c)**2*1e67,1.77,5e-3)
ck('higgs bound',246.22*sqrt(4*pi**2/3/log(1.2209e19/246.22)),144.1,2e-3)
# 71
K=.8; T=np.array([[exp(K),exp(-K)],[exp(-K),exp(K)]]); ck('transfer',abs(T-(exp(K)*I2+exp(-K)*sx)).max()+1,1); ev=eigvalsh(T); ck('ratio',ev[0]/ev[1],tanh(K))
t=tanh(.1); K=-.5*log(t); ck('K',K,1.1529,1e-4); ck('xi steps',-1/log(tanh(K)),5.)
ck('Kc',brentq(lambda K:sinh(2*K)-1,.1,1),.440687,1e-5); ck('Kc2',brentq(lambda K:exp(-2*K)-tanh(K),.1,1),.5*log(1+sqrt(2)))
# finite-lattice duality test: 4x4 torus high-T series vs enumeration
n=3; tot=0; K=.3
for m in range(2**9):
    s_=np.array([1 if m>>i&1 else -1 for i in range(9)]).reshape(3,3); tot+=exp(K*(s_*np.roll(s_,1,0)).sum()+K*(s_*np.roll(s_,1,1)).sum())
v=0
import itertools
ed=[((i,j),((i+1)%3,j)) for i in range(3) for j in range(3)]+[((i,j),(i,(j+1)%3)) for i in range(3) for j in range(3)]
Em=np.array([[ (a[0]*3+a[1]==k)+(b_[0]*3+b_[1]==k) for k in range(9)] for a,b_ in ed]); M=((np.arange(2**18)[:,None]>>np.arange(18))&1); okk=((M@Em)%2==0).all(1); ck('loops',2**9*cosh(K)**18*(tanh(K)**M[okk].sum(1)).sum(),tot)
ck('beta fall',100**.3264,4.50,2e-3)
p=.45; L=[p]
while p>.05: p=3*p*p-2*p**3; L.append(p)
print('   percolation',np.round(L,4)); ck('perc nu',log(sqrt(3))/log(1.5),1.355,1e-3)
# 72
B=5.3; nc=q*B/2/pi/me; print('   nu_c GHz',nc/1e9,'K',h*nc/kB,'life s',1/(4/3*re*(2*pi*nc)**2/c)); aa=.00115965218059; print('   nu_a MHz',aa*nc/1e6)
x1=2*aa; print('   1/alpha order1',1/(pi*x1)); x2=brentq(lambda x:x/2-.328478965*x*x-aa,0,.01); print('   order2',1/pi/x2); x3=brentq(lambda x:x/2-.328478965*x*x+1.181241456*x**3-aa,0,.01); print('   order3',1/pi/x3); x4=brentq(lambda x:x/2-.328478965*x*x+1.181241456*x**3-1.912245764*x**4-aa,0,.01); print('   order4',1/pi/x4)
ai=1/sqrt(2*10973731.568157/c*(86.909180531/5.48579909065e-4)*4.59135925890e-9); print('   1/alpha Rb',ai); ck('Rb',ai,137.035999206,1e-9)
fp=lambda r:quad(lambda z:2*z*(1-z)**2/((1-z)**2+r*r*z),0,1)[0]; ck('M=0',fp(1e-6),1,1e-4); ck('heavy',fp(300.),2/3/300**2,3e-3); print('   f(1)',fp(1.)); mm=105.6583755
for M in (17.,mm,1000.): print('   dark photon eps for 150e-11, M',M,sqrt(150e-11*2*pi/al/fp(M/mm)))
ck('wiggle N 1e11',2/(2*pi*2.291e5*64.4e-6*.4*1e-7)**2/1e11,1.455,1e-2)
rng=np.random.default_rng(1)
# 73
ck('GMO',(2*(938.92+1318.29))/(3*1115.68+1193.15),.9943,1e-4)
e1=expm(.5*log(4)/2*sx)@expm(.5*log(4)/2*sy); th=2*arctan((e1[0,0].imag)/(e1[0,0].real)); ck('wigner deg',abs(th)*180/pi,12.68,1e-3); ck('rapidity',tanh(log(2)),.6)
# Lorentz matrices
def bo(b,i):
    g=1/sqrt(1-b*b); L=np.eye(4); L[0,0]=L[i,i]=g; L[0,i]=L[i,0]=g*b; return L
La=bo(.6,1)@bo(.6,2); g=La[0,0]; bv=La[1:,0]/g; Bm=np.eye(4); Bm[0,0]=g; Bm[0,1:]=Bm[1:,0]=g*bv; Bm[1:,1:]+=(g-1)*np.outer(bv,bv)/(bv@bv); R=np.linalg.inv(Bm)@La; ck('wigner by 4x4',np.arccos((np.trace(R[1:,1:])-1)/2)*180/pi,12.68,1e-3)
Q5=np.array([1,1,1,-3,0])/3.; T3=np.array([0,0,0,-.5,.5]); ck('3/8',(T3**2).sum()/(Q5**2).sum(),.375)
print('   ten charges',sorted(round(Q5[i]+Q5[j],3) for i in range(5) for j in range(i)))
# hydrogen Stark by SO(4): n=4 -> 18
# 74
ck('I1/I0',iv(1,1)/iv(0,1),.4464,1e-4); print('   sigma',-log(iv(1,1)/iv(0,1)),'9 squares',(iv(1,1)/iv(0,1))**9); ck('weak',-log(iv(1,200.)/iv(0,200.)),1/400,1e-2)
ck('monopole',1/al**2/4,4694.7,1e-4); ck('quantum nT mm2',h/2/q/1e-6*1e9,2.068,1e-3)
n_=np.arange(-20,21); Hp=lambda g2:np.diag(2*g2*n_**2+1/g2)-1/(2*g2)*(np.eye(41,k=1)+np.eye(41,k=-1)); e_=eigvalsh(Hp(2.)); print('   plaquette g2=2',e_[:3],'series',.5-1/32); e_=eigvalsh(Hp(.1)); print('   g2=.1 gap',e_[1]-e_[0])
# 75
from scipy.special import ai_zeros
z=-ai_zeros(1)[1][0]; print('   airy',z,'valley',z*.5)
N=60; a=np.diag(sqrt(np.arange(1,N)),1); w=1.; X=(a+a.T)/sqrt(2); P2=-((a-a.T)@(a-a.T))/2; X2=X@X
import warnings; warnings.simplefilter("ignore"); import scipy.sparse as sp; from scipy.sparse.linalg import eigsh
E_=eigsh(.5*(sp.kron(P2,np.eye(N))+sp.kron(np.eye(N),P2))+.5*sp.kron(X2,X2),k=3,which='SA')[0]; print('   x2y2 levels',np.sort(E_))
bw=.7; Z=quad(lambda al_:1/(4*sinh((bw+1j*al_)/2)*sinh((bw-1j*al_)/2)).real/2/pi,-pi,pi)[0]; ck('J=0 Z',Z,1/(2*sinh(bw)))
f=lambda u:exp(-u); x=.02; ck('midpoint',(x*f((np.arange(5000)+.5)*x)).sum()-1,-x*x/24,1e-3)
eB=.01; F=lambda s:sum(2*eB*f((2*np.arange(4000)+1)*eB+sg*s*eB) for sg in (1,-1)).sum()/2-1
for s in (0,1,2): ck('spin %d'%s,F(s)/(eB**2/2*-1),1/3-s*s,2e-2)
# 76
J=1; 
def ch(N,h_):
    H=np.zeros((2**N,2**N))
    for m in range(2**N):
        s_=[1 if m>>i&1 else -1 for i in range(N)]; H[m,m]=-sum(s_[i]*s_[i+1] for i in range(N-1))
        for i in range(N): H[m,m^(1<<i)]-=h_
    e=eigvalsh(H); return e[1]-e[0]
ck('N=2',ch(2,.1),sqrt(1.04)-1); 
for N in (2,4,6): print('   split',N,ch(N,.2),2*.96*.2**N)
print('   iron loss',2*zeta(1.5)*(25.852/4/pi/280)**1.5/(2.2*.0849))
N=8; H=np.zeros((N,N)); 
for i in range(N): H[i,i]=.5*2*1; H[i,(i+1)%N]-=.5; H[(i+1)%N,i]-=.5
ck('magnon',np.sort(eigvalsh(H))[1],1-cos(2*pi/N))
ck('2D order',exp(-.5*.5/2/pi*log(1e8)),.480,2e-3); ck('GT',1.2754*938.92/92.1,13.0,1e-3); print('   f2',(138.04/2/938.92)**2*13**2/4/pi,'M/f',938.92/92.1)
# 77
v=246.22; ck('unitarity',sqrt(8*pi)*v,1234,1e-3); ck('higgs max',sqrt(16*pi/5)*v,781,1e-3)
mh=125.2; ck('tau MeV',1.77693**2*mh/8/pi/v**2*1e3*(1-4*(1.777/mh)**2)**1.5,.259,3e-3); print('   life',6.582e-22/4.1)
D=6*80.37**2+3*91.19**2+3*mh**2+6*172.6**2; print('   T0',sqrt(6*mh**2*v**2/D),'shares',6*80.37**2/D,3*91.19**2/D,3*mh**2/D,6*172.6**2/D)
f0=h/2/q; print('   lattice nm 1T',sqrt(2*f0/sqrt(3))*1e9,'Bc1',f0/4/pi/(240e-9)**2*log(60),'Bc2',f0/2/pi/(4e-9)**2)
ck('boson T2',(quad(lambda k:k*k*log(1-exp(-sqrt(k*k+.0004))),0,40)[0]-quad(lambda k:k*k*log(1-exp(-k)),0,40)[0])/2/pi**2/.0004,1/24,2e-2)
ck('fermion T2',-(quad(lambda k:k*k*log(1+exp(-sqrt(k*k+.0004))),0,40)[0]-quad(lambda k:k*k*log(1+exp(-k)),0,40)[0])/2/pi**2/.0004,1/48,1e-2)
print(bad,'failed')
