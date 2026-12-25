"""Independent checks of the long problems in chapters 58-67. Run: python3 book/workshop/verify10.py"""
import numpy as np
from numpy import pi, sqrt, exp, log, sin, cos, tan, tanh, arctan
from scipy.integrate import quad, solve_ivp
from scipy.linalg import expm, eigvalsh
from math import factorial
bad = 0
def ck(n, a, b, tol=1e-6):
    global bad
    ok = abs(a-b) <= tol*max(1e-300, abs(b)); bad += not ok
    print('ok ' if ok else 'BAD', n, a, b)
h=6.62607015e-34; hb=h/2/pi; c=299792458.; q=1.602176634e-19; me=9.1093837e-31; mp=1.67262192e-27; kB=1.380649e-23; al=1/137.035999; e0=8.8541878e-12; G=6.6743e-11
# 58
mu,T,A,f=.005,80,.002,440; v=sqrt(T/mu); ck('string power',.5*mu*(2*pi*f*A)**2*v,9.67,1e-3)
v1,v2=1,.5; r=(v2-v1)/(v2+v1); t=2*v2/(v1+v2); ck('joint energy',r*r+t*t*v1/v2,1); ck('R',r*r,1/9)
lam,w=.7,1.3; m=sqrt(2*lam)*w; K=lambda x:w*tanh(m*x/2); d=lambda x:w*m/2/np.cosh(m*x/2)**2
gr=quad(lambda x:.5*d(x)**2,-30,30)[0]; po=quad(lambda x:lam/4*(K(x)**2-w*w)**2,-30,30)[0]
ck('kink mass',gr+po,m**3/3/lam); ck('kink virial',gr,po)
x0=.4;e=1e-4; ck('kink eq',(K(x0+e)+K(x0-e)-2*K(x0))/e**2,lam*K(x0)*(K(x0)**2-w*w),1e-5)
S0=1361; ck('sun E0',sqrt(2*S0/e0/c),1013,1e-3); ck('sail mm/s2',2*S0/c/.01*1e3,.908,1e-3); Ms=1.98841e30; AU=1.495979e11
ck('sail balance g/m2',2*S0/c/(G*Ms/AU**2)*1e3,1.53,2e-3)
# 59
s=solve_ivp(lambda t,y:[y[1],2*2/y[0]**3],(0,1),[1,0],rtol=1e-11,atol=1e-12); ck('1/x2 potential',s.y[0,-1],sqrt(5),1e-8)
ck('w',(.1-1)/(.1+1),-.818,1e-3)
sp=np.array([[0,1],[0,0.]]); 
def merc(b,y): # Kepler K=m=1 with extra pull 3 b L^2/r^4, b=1/c^2
    x,z,u,w=y; r=np.hypot(x,z); L=x*w-z*u; f=-1/r**3-3*b*L*L/r**5; return [u,w,f*x,f*z]
ec=.2; L2=1-ec**2; b_=1e-5; s=solve_ivp(lambda t,y:merc(b_,y),(0,2*pi*1.2),[1-ec,0,0,sqrt((1+ec)/(1-ec))],rtol=1e-12,atol=1e-13,events=lambda t,y:y[0]*y[2]+y[1]*y[3]); y=s.y_events[0][-1]
ck('ellipse turns',np.arctan2(y[1],y[0]),6*pi*b_/L2,2e-3)
ck('mercury',6*pi*1476.6/(5.791e10*(1-.2056**2))*206264.8*415.2,43.0,2e-3)
# 60
ck('phi_R',quad(lambda k:k*exp(-k*k)/4/pi**2,0,20)[0],1/8/pi**2); ck('0.1125',1/sqrt(8*pi**2),.1125,1e-3)
R=30.; ck('massive',quad(lambda k:4*pi*k*k/(2*pi)**3*exp(-k*k*R*R)/2/sqrt(k*k+1),0,1)[0],1/(16*pi**1.5*R**3),2e-3)
N=160; a=np.diag(sqrt(np.arange(1,N)),1); w1,w2=1,4; X=(a+a.T)/sqrt(2*w1); P=-1j*sqrt(w1/2)*(a-a.T); b=sqrt(w2/2)*X+1j*P/sqrt(2*w2); ck('sudden n',(b.conj().T@b)[0,0].real,9/16)
ck('general',(w1-w2)**2/4/w1/w2,.5625)
# 61
x=2.; g=3*(sin(x)-x*cos(x))/x**3; ck('fermi hole',1-g*g,.573,1e-3)
ck('hole=1 electron',quad(lambda x:4*pi*x*x*(3*(sin(x)-x*cos(x))/x**3)**2/(6*pi**2),1e-6,4000,limit=8000)[0]*1,1,2e-3) # one spin: n=k^3/6pi^2
nb=.582; pn=lambda n:nb**n/(1+nb)**(n+1); ns=np.arange(400.); ck('thermal var',(pn(ns)*ns**2).sum()-nb**2,nb+nb**2); ck('P0',pn(0),.632,1e-3)
ck('g2',(pn(ns)*ns*(ns-1)).sum()/nb**2,2)
aa,n=5.3e-9,1e20; M=86.909*1.66053907e-27; ck('sound mm/s',hb/M*sqrt(4*pi*aa*n)*1e3,1.886,1e-3); ck('depletion %',8/3*sqrt(n*aa**3/pi)*100,.58,2e-3)
# Bogoliubov matrix
ep,gn=1.3,.8; ck('bogo',np.linalg.eigvals(np.array([[ep+gn,gn],[-gn,-ep-gn]])).max(),sqrt(ep*(ep+2*gn)))
k_=quad(lambda k:k*k*((k*k/2+1)/sqrt(k*k/2*(k*k/2+2))-1)/2/(2*pi**2),0,np.inf)[0]; ck('depl integral',k_,1/(3*pi**2))
b=np.array([[0,1],[0,0.]]); N=12; a=np.diag(sqrt(np.arange(1,N)),1); Q=np.kron(a.T,b); H=Q@Q.T+Q.T@Q; Hs=np.kron(a.T@a,np.eye(2))+np.kron(np.eye(N),b.T@b); ck('susy',abs((H-Hs)[:16,:16]).max()+1,1); ck('Q2',abs(Q@Q).max()+1,1)
# 62
ck('pulse nbar',2*pi*exp(-1),2.311,1e-3); ck('P0',exp(-2*pi*exp(-1)),.0991,1e-3)
N=60; a=np.diag(sqrt(np.arange(1,N)),1).astype(complex); y=np.zeros(N,complex); y[0]=1
s=solve_ivp(lambda t,y:-1j*(np.arange(N)*y+exp(-t*t/2)*((a+a.T)@y)),(-9,9),y,rtol=1e-9,atol=1e-11,method='DOP853'); ck('pulse sim',abs(s.y[0,-1])**2,exp(-2*pi*exp(-1)),1e-5)
GF=1.1663788e-5; ck('fermi limit GeV',sqrt(sqrt(2)*pi/GF),617,1e-3)
hc=197.3269804; m1=938.272
g_=.3; ig=lambda w:(1/(1-w*w-1j*g_*w)).imag; ck('causality',2/pi*quad(lambda w:ig(w)/w,1e-9,np.inf,limit=500)[0],1,1e-6); ck('H mean eV',27.2114/sqrt(4.5),12.83,1e-3)
pp=100.;E=sqrt(139.57**2+pp**2)+sqrt(1875.613**2+pp**2); ck('pion spin ratio',2/3*((E/2)**2-m1**2)/pp**2,11.35,1e-3)
# 63
df=lambda n:1 if n<1 else n*df(n-2)
g=.2; Z=quad(lambda x:exp(-x*x/2-g*x**4/24)/sqrt(2*pi),-12,12,epsabs=1e-14)[0]; s=0; L=[]
for n in range(20): s+=(-g/24)**n*df(4*n-1)/factorial(n); L.append(s-Z)
print('   Z',Z,'errors',['%.1e'%z for z in L], 'exp(-3/2g)',exp(-1.5/g)); ck('ratio',df(39)/df(35)/24/10*g,g*39*37/240)
ck('sirius m',1.21967*440e-9/(6.04e-3/3600*pi/180),18.3,3e-3)
Ts=np.array([1,1,.3]); ck('fano',(Ts*(1-Ts)).sum()/Ts.sum(),.0913,1e-3)
N=140; a=np.diag(sqrt(np.arange(1,N)),1); X=(a+a.T)/sqrt(2); H=np.diag(np.arange(N)+.5); X4=X@X@X@X; E0=lambda l:eigvalsh(H+l*X4)[0]
ck('E0(0.1)',E0(.1),.559146,1e-5); l=1e-3; ck('second order',(E0(l)-.5-.75*l)/l**2+0,-21/8,2e-2); ck('sum',.5+.075-.02625,.54875)
# 64
s_=4.;m=1.; th=pi/2; t_=u_=-s_/2; ck('identical',((1/(t_-1)+1/(u_-1))**2)/(1/(t_-1)**2+1/(u_-1)**2),2); t_=-s_/2*(1-cos(pi/3));u_=-s_-t_; ck('60deg',(1/(t_-1)+1/(u_-1))**2/(1/(t_-1)**2+1/(u_-1)**2),1.8,1e-2)
print('   60deg',(1/(t_-1)+1/(u_-1))**2/(1/(t_-1)**2+1/(u_-1)**2))
xs=np.linspace(0,1,2000001); ck('bubble im',(1-xs*(1-xs)*16<0).mean(),sqrt(1-4/16),1e-5); ck('trees',df(11),10395)
def tr(n): # phi^3 trees by recursion phi=J+phi^2/2
    a=[0,1]
    for k in range(2,n): a.append(sum(a[i]*a[k-i] for i in range(1,k))/2)
    return a[n-1]*factorial(n-1)
ck('tree recursion',tr(8),10395); ck('beam',1-.81,.19)
# 65
Qv=18575.; ck('tritium',105/48/Qv**3*1e13,3.41,1e-3); ck('beta int',quad(lambda t:sqrt(t)*(1-t)**2,0,1)[0],16/105)
ck('Z peak nb',12*pi/91.1876**2*.03363*.69911*3.8938e5,41.5,2e-3)
ck('LHC fixed eV',13600**2/2/.938272*1e9/1e16,9.86,1e-3); Lm=11245*2808*(1.15e11)**2/(4*pi*(16.7e-4)**2); ck('lumi',Lm/1e34,1.19,2e-3); ck('pileup',Lm*8e-26/(11245*2808),30.2,5e-3)
mM=.51099895;fv=1.7152;tau=878.4; sg=2*pi**2/(mM**5*fv*tau/6.582119569e-22)*(hc*1e-13)**2; ck('ibd 1e-44',sg*1e44,9.6,1e-2); Ee=15-1.293; s15=sg*Ee*sqrt(Ee**2-mM**2); print('   sigma15',s15)
fl=5e52/(15*1.602176634e-6)/(4*pi*(1.543e23)**2); Np=2.14e9*6.02214e23*2/18.015; print('   fluence',fl,'Np',Np,'events',fl*Np*s15)
# 66
om=2*pi*c/1064e-9; ck('torque',2/om*1e15,1.13,2e-3); ck('squeeze dB',-10*np.log10(.8*.1+.2),5.53,1e-3)
ck('lamb MHz',al**5*510998.95/(6*pi)*log(510998.95/(17.8*13.6057))*q/h/1e6,1038,2e-3)
# coherent sum: Welton pieces
psi=1/(8*pi); dr2=2*al/pi*log(510998.95/(17.8*13.6057))*al**2; ck('welton',2*pi*al/3*psi*dr2*(510998.95*al)*q/h/1e6/1,1038,2e-3); print('   jitter fm',sqrt(dr2)*52917.7)
d=128*sqrt(2)/243*5.29177e-11*q; w0=.75*13.598*q/hb; ck('2p life ns',1e9/(w0**3*d*d/(3*pi*e0*hb*c**3)),1.596,3e-3)
ck('purcell',3*1e4/(4*pi**2)/1,760,1e-2)
# 67
ck('pions',quad(lambda z:(1-z*z)/8*2*pi,-1,1)[0],pi/3); ck('soft n',2*al/pi*(log(100/(.51099895e-3)**2)-1)*log(1e6),1.204,2e-3); ck('P0',exp(-1.204),.30,1e-2)
ck('t>1 nb',4*pi*al**2*3.8938e5,260.6,1e-3); ck('para ns',2*hb/(al**5*me*c*c)*1e9,.1245,1e-3)
ck('ortho ns',9*pi*hb/(2*(pi**2-9)*al**6*me*c*c)*1e9,138.7,2e-3)
ck('0 deg ratio',(1+1/5)**2/(1+1/25),1.38,5e-3); ck('water ly',1/(6.69e22*1.8e-41)/9.46e17,.88,5e-3); ck('three terms',1-.2/8+35/384*.04-Z,.000731,2e-3)
ck('stark lamb kV/cm',4.372e-6/(sqrt(3)*5.29177e-11)/1e5,.477,1e-2)
print(bad,'failed')
