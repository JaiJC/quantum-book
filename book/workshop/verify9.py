"""Independent checks for the long problems of chapters 49-57. Needs numpy, scipy."""
import numpy as np
from math import comb
from numpy import pi, sqrt, exp, sin, cos, tan, log, log2
from scipy.integrate import quad, solve_ivp
from scipy.linalg import expm, eigh_tridiagonal
from scipy.optimize import minimize_scalar, brentq
from scipy.special import k0
h=6.62607015e-34; hb=h/2/pi; e=1.602176634e-19; me=9.1093837e-31; mp=1.67262192e-27; mH=1.6735e-27; c=299792458.; kB=1.380649e-23; mu0=1.25663706e-6; al=1/137.035999
bad=0
def ck(n,g,w,t):
    global bad; ok=bool(np.all(abs(np.asarray(g)-np.asarray(w))<=t)); bad+=not ok; print('ok  ' if ok else 'FAIL',n,np.round(g,7) if np.ndim(g)==1 else '' if np.ndim(g) else f'{g:.7g}',w if np.ndim(w)<2 else '')
I2=np.eye(2); sx=np.array([[0,1],[1,0]],complex); sy=np.array([[0,-1j],[1j,0]]); sz=np.diag([1.,-1]).astype(complex)
k=np.kron; O=lambda *v:np.array(v,complex); z0,z1,pl,mi=O(1,0),O(0,1),O(1,1)/sqrt(2),O(1,-1)/sqrt(2); P=lambda v:np.outer(v,v.conj())
H2=lambda p:-p*log2(p)-(1-p)*log2(1-p)
# 49
ck('Tphi',1/(1/70-1/100),233.3,.1); p=.3; K0=np.diag([1,sqrt(1-p)]); K1=sqrt(p)*np.array([[0,1],[0,0]]); r=P(O(.6,.8)); r2=K0@r@K0.T+K1@r@K1.T
ck('damping',[r2[1,1].real,r2[0,1].real],[.64*.7,.48*sqrt(.7)],1e-12)
r=(P(z0)+P(pl))/2; w,v=np.linalg.eigh(r); ck('rho recipe',r,[[.75,.25],[.25,.25]],1e-12); ck('eig',w,[.146447,.853553],1e-6); ck('entropy',H2(w[1]),.6009,1e-4); ck('eigvec angle',abs(np.degrees(np.arctan(v[1,1]/v[0,1]).real)),22.5,1e-9)
s=minimize_scalar(lambda x:-x*x*exp(x)/(1+exp(x))**2,bounds=(1,4),method='bounded'); ck('Schottky',[s.x,-s.fun],[2.3994,.4392],1e-4)
ck('Helstrom',.5+.25*abs(np.linalg.eigvalsh(P(z0)-P(pl))).sum(),.853553,1e-6)
q=1/(1+1/sqrt(2)); E1=q*P(z1);E2=q*P(mi);E0=I2-E1-E2; ck('USD valid',np.linalg.eigvalsh(E0)[0],0,1e-12); ck('USD',.5*(pl.conj()@E1@pl+z0.conj()@E2@z0).real,1-1/sqrt(2),1e-12)
# 50
def conc(r):
    yy=k(sy,sy); l=np.sort(sqrt(abs(np.linalg.eigvals(r@yy@r.conj()@yy))))[::-1]; return max(0,l[0]-l[1:].sum())
W=(k(k(z0,z0),z1)+k(k(z0,z1),z0)+k(k(z1,z0),z0))/sqrt(3); R=P(W).reshape([2]*6); ab=np.einsum('abcdec->abde',R).reshape(4,4); ck('W pair',conc(ab),2/3,1e-6)
ra=np.einsum('abcdbc->ad',R); ck('monogamy',4*np.linalg.det(ra).real,8/9,1e-9)
sing=(k(z0,z1)-k(z1,z0))/sqrt(2)
for V in (.2,.5): M=V*P(sing)+(1-V)/4*np.eye(4); pt=M.reshape(2,2,2,2).transpose(0,3,2,1).reshape(4,4); ck('PPT',np.linalg.eigvalsh(pt)[0],(1-3*V)/4,1e-12)
F=np.diag([.5,1]); st=k(F,I2)@(sqrt(.8)*k(z0,z0)+sqrt(.2)*k(z1,z1)); ck('filter',np.vdot(st,st).real,.4,1e-12); ck('ebits',H2(.8),.7219,1e-4)
n=2000; lb=np.concatenate([[0],np.cumsum(np.log(np.arange(n,0,-1)/np.arange(1,n+1)))]); j=np.arange(n+1); ck('concentration',np.sum(exp(lb+j*log(.2)+(n-j)*log(.8))*lb)/log(2)/n,.7219,.005)
# 51
rng=np.random.default_rng(1); L=rng.normal(size=(1000000,3)); th=pi/4; ck('arrow model',np.mean(np.sign(L[:,2])*np.sign(L[:,2]*cos(th)+L[:,0]*sin(th))),.5,.003)
hs=(k(z0,z0)+k(z0,z1)+k(z1,z0))/sqrt(3); pr=lambda a,b:abs(np.vdot(k(a,b),hs))**2; ck('Hardy',[pr(mi,mi),pr(mi,z0),pr(z0,mi),pr(z1,z1)],[1/12,0,0,0],1e-12)
et=2/(1+sqrt(2)); ck('efficiency',[et,et**2*2*sqrt(2)+2*(1-et)**2],[.828427,2],1e-6); ck('game',cos(pi/8)**2,(4+2*sqrt(2))/8,1e-12)
# 52
ck('duality',sqrt(1-.36),.8,1e-12); ck('zurek 1g',hb**2/(1e-3*kB*300*1e-4)*1e41,2.685,.002)
N=60; a=np.diag(sqrt(np.arange(1,N)),1); coh=lambda A:expm(A*a.T-np.conj(A)*a)[:,0]; ck('cat overlap',abs(np.vdot(coh(1.2),coh(-1.2))),exp(-2*1.44),1e-6); ck('cat ms',130/8,16.25,1e-9)
s=solve_ivp(lambda t,y:[y[1],-1e3*y[1]-100*y[0]],(0,10),[1,0],method='LSODA',rtol=1e-9,atol=1e-12); ck('monitored flip',s.y[0,-1],exp(-100/1e3*10),2e-3); ck('chiral s',1e6/1e4,100,0)
# position decoherence heats: rho(x,x') gaussian
f=lambda x,y,Lt:exp(-(x*x+y*y)/4-Lt*(x-y)**2)/sqrt(2*pi); d=1e-3; xs=np.linspace(-8,8,1601); p2=lambda Lt:-np.sum((f(xs+d,xs,Lt)-2*f(xs,xs,Lt)+f(xs-d,xs,Lt))/d**2)*(xs[1]-xs[0]); ck('heating',p2(.3)-p2(0),.6,1e-4)
# 53
T=.9; ck('trace size',1/sqrt(2*sin(T)*tan(T/2)),1/(2*sin(T/2)),1e-12); x0,x1=.3,1.1; A=x0; B=(x1-x0*cos(T))/sin(T); act=quad(lambda t:.5*(-A*sin(t)+B*cos(t))**2-.5*(A*cos(t)+B*sin(t))**2,0,T)[0]; ck('osc action',act,((x0**2+x1**2)*cos(T)-2*x0*x1)/(2*sin(T)),1e-10)
keff=4*pi/780.24e-9; ck('atom g phase/1e6',keff*9.81*.01/1e6,1.580,.001); ck('atom g relative/1e-10',1e-3/(keff*9.81*.01)*1e10,6.33,.01)
ck('kink action',quad(lambda x:sqrt(2)*(1-x*x),-1,1)[0],16/(3*sqrt(8)),1e-12); ck('e^-S',exp(-32/3)*1e5,2.331,.002)
# instanton scaling: splitting of (x^2-a^2)^2 well as exp(-S0)
def spl(a_,n=8000):
    X=np.linspace(-a_-5,a_+5,n); d=X[1]-X[0]; w=eigh_tridiagonal(1/d**2+(X*X-a_*a_)**2,-.5/d**2*np.ones(n-1),select='i',select_range=(0,1))[0]; return w[1]-w[0]
S0=lambda a_:sqrt(2)*4*a_**3/3; om=lambda a_:sqrt(8)*a_; pred=lambda a_:2*om(a_)*sqrt(6*S0(a_)/pi)*exp(-S0(a_)); print('    instanton ratio',[spl(q)/pred(q) for q in (1.5,1.8,2.1)])
ck('thermal fuzz nm',hb/sqrt(12*mH*kB*300)*1e9,.01156,.00002); x=.5; ck('Wigner term',1/(2*np.sinh(x/2))*x,1-x*x/24,1e-4)
# 54
ck('bohm factor',sqrt(1+(hb*1e-13/(2*me*1e-18))**2),5.874,.002)
xi=[(k(z0,z1)+k(z1,z0)),(k(z0,mi)+k(z1,pl)),(k(pl,z1)+k(mi,z0)),(k(pl,mi)+k(mi,pl))]; B=np.array(xi)/sqrt(2); ck('PBR basis',B.conj()@B.T,np.eye(4),1e-12); ck('PBR zeros',[abs(np.vdot(b,s)) for b,s in zip(B,[k(z0,z0),k(z0,pl),k(pl,z0),k(pl,pl)])],[0]*4,1e-12)
ck('branches',[sqrt(.9*.1/100),sum(comb(100,j)*.9**j*.1**(100-j) for j in range(61))],[.03,0],1e-9); ck('count share <=60',sum(comb(100,j) for j in range(40,61))/2**100,.9648,.0001)
eg=3*hb**2/(4*mp*1e-14); ck('GRW hit 1e-28 J',eg*1e28,4.987,.002); ck('GRW W/kg e-17',eg*1e-16/mp*1e17,2.98,.01); ck('GRW mK',eg*1e-16*4.35e17/1.5/kB*1e3,1.047,.003)
# 55
ck('GZK 1e20',134.977*(2*938.272+134.977)*1e12/(4*6.34e-4)/1e20,1.071,.002); ck('2.7kT',2.701*kB*2.7255/e*1e4,6.34,.01)
mpi,mm=139.570,105.658; ck('pion decay',[(mpi**2+mm**2)/2/mpi,(mpi**2-mm**2)/2/mpi,(mpi-mm)**2/2/mpi],[109.778,29.792,4.120],.002)
ms=1600/386.159; ck('leak K0',quad(lambda u:exp(-ms*np.cosh(u)),0,8)[0],k0(ms),1e-10); ck('K0,asym',[k0(ms)*1e3,sqrt(pi/2/ms)*exp(-ms)*1e3],[9.49,9.77],.02)
Ec=(me*c)**2*c/(e*hb); ck('Schwinger 1e18',Ec/1e18,1.323,.001); ck('exponent 1e17',pi*Ec/1e17,41.6,.05); ck('barrier integral',2*quad(lambda x:sqrt(1-x*x),-1,1)[0],pi,1e-7)
# 56
mr=139.570*938.272/(139.570+938.272)*1e6; ck('pionic H keV',mr*al**2/2/1e3,3.235,.001); ck('Z limit',.5/al,68.5,.05)
def kg(Z,l,n): g=l+.5-sqrt((l+.5)**2-(Z*al)**2); return 1/sqrt(1+(Z*al/(n-g))**2)
ck('KG expansion',(kg(10,1,2)-1+(10*al)**2/8)/((10*al)**4),-(1/1.5-3/8)/16,2e-4)
kk,kq=sqrt(3),sqrt(1.25); ck('Klein R',((kk+kq)/(kk-kq))**2,21.5,.1); ck('NR',[sqrt(1.01)-1,.005-.0001/8],[.0049876,.0049875],1e-7)
lam=sqrt(me/(mu0*1e28*e*e)); ck('London nm, eV',[lam*1e9,hb*c/lam/e],[53.1,3.71],.05)
# 57
D=lambda n,j:1/sqrt(1+(al/(n-j-.5+sqrt((j+.5)**2-al*al)))**2); ck('Dirac GHz',(D(2,1.5)-D(2,.5))*510998.95*e/h/1e9,10.949,.01)
# K algebra on l=1 x s=1/2 plus l=0: sigma.r anticommutes with K -> eigenvalues of M^2
s2=lambda j:sqrt((j+.5)**2-al*al); ck('l eff',s2(.5)*(s2(.5)-1),s2(.5)**2-s2(.5),1e-15)
ck('graphene step 30',abs((exp(1j*pi/6)-1)/(exp(-1j*pi/6)+1))**2,[tan(pi/12)**2],1e-12); ck('tan2(15)',tan(pi/12)**2,.0718,.0001)
ck('zitter 1e20 Hz',2*me*c*c/h/1e20,2.471,.001); ck('zitter fm',hb/(2*me*c)*1e15,193.1,.05)
al1=k(sx,sx);be=k(sz,I2);p_=.7;Hd=al1*p_+be; E=sqrt(1+p_*p_); t=1.3; at=expm(1j*Hd*t)@al1@expm(-1j*Hd*t); ck('alpha(t)',at,p_*Hd/E**2+(al1-p_*Hd/E**2)@expm(-2j*Hd*t),1e-12)
g=[be,be@al1,be@k(sx,sy),be@k(sx,sz)]; C=1j*g[2]; ck('C',[abs(C@m.conj()@np.linalg.inv(C)+m).max() for m in g],[0]*4,1e-12)
ck('positronium',13.605693/2,6.803,.001)
print(bad,'failed')
