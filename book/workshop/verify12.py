"""Independent checks of the long problems in chapters 78-87. Run: python3 book/workshop/verify12.py"""
import itertools
import numpy as np
from numpy import pi, sqrt, exp, log, sin, cos, tan, arccos, arctan, degrees, radians
from scipy.integrate import quad
from scipy.linalg import eigh_tridiagonal, expm
from scipy.optimize import brentq
bad = 0
def ck(n, a, b, tol=2e-3):
    global bad
    ok = abs(a-b) <= tol*max(1e-300, abs(b)); bad += not ok
    print('ok ' if ok else 'BAD', n, a, b)
h=6.62607015e-34; hb=h/2/pi; c=299792458.; q=1.602176634e-19; kB=1.380649e-23; al=1/137.036; hc=.1973269804; GF=1.1663788e-5; hbG=6.582119569e-25; me=.51099895e-3; mm=.1056583755; mt=1.77693; mp=.93827209
# 78 log potential H=-(1/m)u''+C ln r (two quarks of mass m, reduced mass m/2)
def lev(m,V,R=40.,n=6000):
    r=np.linspace(R/n,R,n); d=r[1]-r[0]; return eigh_tridiagonal(2/m/d**2+V(r),-np.ones(n-1)/m/d**2,select='i',select_range=(0,1))[0]
a=lev(1.,np.log); b=lev(3.,np.log,25.); ck('log spacing mass independent',a[1]-a[0],b[1]-b[0]); D=a[1]-a[0]; print('   2S-1S per C',D,'C GeV',.5892/D,.5630/D)
C=.5892/D; print('   v2 charm',C/2/1.5,'bottom',.563/D/2/4.7)
a=lev(1.,lambda r:r,30.); b=lev(3.,lambda r:r,30.); ck('linear m^-1/3',(b[1]-b[0])/(a[1]-a[0]),3**(-1/3))
s=[sin(radians(x)) for x in (150,120,90)]; print('   jets x',[2*x/sum(s) for x in s])
# colour counting by characters of SU(3): integrate over maximal torus
n=48; t=2*pi*np.arange(n)/n; A,B=np.meshgrid(t,t); z=[np.exp(1j*A),np.exp(1j*B),np.exp(-1j*(A+B))]; H=abs((z[0]-z[1])*(z[1]-z[2])*(z[0]-z[2]))**2/6/n**2
chi=sum(z); ad=abs(chi)**2-1; I=lambda f:(f*H).sum().real
for nm,f,v in (('norm',1+0*chi,1),('qqbar',abs(chi)**2,1),('qqq',chi**3,1),('qqbarqqbar',abs(chi)**4,2),('gg',ad**2,1),('ggg',ad**3,2),('gggg',ad**4,8),('g',ad+0*chi,0)): ck('singlets '+nm,I(f)+1,v+1,1e-9)
# 79
x=brentq(lambda x:tan(x)-x/(1-x),2.0,2.1); ck('bag root',x,2.0428); R=4*x*hc/.938; print('   bag R fm',R,'B^1/4 MeV',(3*x/(4*pi))**.25*hc/R*1e3)
sg=.18; print('   hagedorn GeV',sqrt(3*sg/2/pi),'luscher MeV at .5fm',pi/12*hc/.5*1e3,'sigma r',sg/hc*.5)
ck('zeta string',sum((k*exp(-.002*k)) for k in range(1,20000))-1/.002**2,-1/12,1e-3)
print('   top x2',2**(2/27)); 
Rt=(1-.1782-.1739)/.1782; d=Rt/3/1.0198-1; a=brentq(lambda a:a+5.2*a*a+26.4*a**3-d,0,.3); print('   Rtau',Rt,'d',d,'alpha_s',a*pi); i=1/(a*pi)+25/3/2/pi*log(4.18/1.777)+23/3/2/pi*log(91.19/4.18); print('   as(MZ) 1loop',1/i)
def L3(mt_): # run one-loop alpha from high scale to 3 flavour Lambda
    i=60.; Q=1e15
    for m,nf in ((mt_,6),(4.18,5),(1.27,4)): i-=(11-2*nf/3)/2/pi*log(Q/m); Q=m
    return Q*exp(-2*pi*i/9)
ck('Lambda vs mtop',L3(345.)/L3(172.5),2**(2/27),1e-6)
# 80
ck('56',sum(1 for _ in itertools.combinations_with_replacement(range(6),3)),56); ck('20',sum(1 for _ in itertools.combinations(range(6),3)),20)
print('   MV2-MP2',.77526**2-.13804**2,.89555**2-.49761**2,2.00685**2-1.86484**2,5.32475**2-5.27972**2)
print('   D,B splittings',2006.85-1864.84,5324.75-5279.72)
u,dn=np.array([1,0]),np.array([0,1])
# proton spin-flavour state: brute force
fl={'u':0,'d':1}; psi=np.zeros((2,)*6)
def add(c_,f,s_): psi[tuple(fl[x] for x in f)+tuple(s_)]+=c_
for pos in range(3):
    f=['u']*3; f[pos]='d'; o=[i for i in range(3) if i!=pos]
    s_=[0,0,0]; s_[pos]=1; add(2,f,s_)
    for k in o: s_=[0,0,0]; s_[k]=1; add(-1,f,s_)
psi/=sqrt((psi**2).sum())
def ev(flv):
    t=0
    for ix in np.ndindex(psi.shape):
        for k in range(3):
            if ix[k]==flv: t+=psi[ix]**2*(1-2*ix[3+k])
    return t
ck('Delta u',ev(0),4/3,1e-9); ck('Delta d',ev(1),-1/3,1e-9)
du=(1.2754+.585+0)/2; print('   F,D: from a8=.585 & Sigma=.33: du,dd,ds',(.33*2+.585+3*1.2754)/6,(.33*2+.585-3*1.2754)/6,(.33-.585)/3)
print('   eu,ed from .18,.12:',(9*(4*.18-.12)/15),9*(4*.12-.18)/15)
# 81
tm=hbG*192*pi**3/(GF**2*mm**5); print('   tau_mu us',tm*1e6); corr=1-8*(me/mm)**2-al/2/pi*(pi**2-25/4); print('   corrected',tm/corr*1e6)
print('   tau fs',2.1969811e-6*(mm/mt)**5*.1782*1e15)
W=1.29333236/.51099895; f0=quad(lambda e:e*sqrt(e*e-1)*(W-e)**2,1,W)[0]; print('   f0',f0,'W',W)
K=2*pi**3*hbG/(GF**2*me**5); tn=K/(1.6887*1.0390*.97367**2*(1+3*1.2754**2)); print('   neutron s',tn,'K',K,'simple',K/(f0*.97367**2*(1+3*1.2754**2)))
ck('y int',quad(lambda y:(1-y)**2,0,1)[0],1/3)
s2=.2231; gL2=lambda s:.5-s+5/9*s*s; gR2=lambda s:5/9*s*s
Rn=(gL2(s2)+gR2(s2)/3)/(1+0); r=1/3.; ck('PW',((gL2(s2)+gR2(s2)*r)-(gL2(s2)*r+gR2(s2)))/(1-r),.5-s2)
print('   QW Cs',55*(1-4*.2387)-78)
# 82
def rho(ms):
    a=sum((T*(T+1)-Y*Y)*v*v*(1 if cx else 1) for T,Y,v,cx in ms); b=sum(2*Y*Y*v*v for T,Y,v,cx in ms); return a/b
print('   rho doublet, triplet Y1, septet',rho([(.5,.5,1,1)]),rho([(1,1,1,1)]),rho([(3,2,1,1)])); tv=lambda v:(1+2*v*v/246.22**2)/(1+4*v*v/246.22**2)
print('   seesaw M',(174.1e9)**2/.05/1e9,'sphaleron log10',-4*pi/(.652**2/4/pi)/log(10))
# 83
gm=1.5196e12; print('   b life ps',2.197e-6*(mm/4.7)**5/(9*.0411**2*.5)*1e12)
print('   Vtd/Vts',1.206*sqrt(.5069/17.766*5.36693/5.27972),'periods Bs in 1.52ps',17.766*1.52/2/pi,'fs per osc',2*pi/17.766*1e3)
s12,s23,s13,dl=.22501,.04183,.003732,1.147
c12,c23,c13=[sqrt(1-x*x) for x in (s12,s23,s13)]; e=np.exp(1j*dl)
V=np.array([[c12*c13,s12*c13,s13/e],[-s12*c23-c12*s23*s13*e,c12*c23-s12*s23*s13*e,s23*c13],[s12*s23-c12*c23*s13*e,-c12*s23-s12*c23*s13*e,c23*c13]])
Js=[abs((V[:,i]*V[:,j].conj())[0].conjugate()*(V[:,i]*V[:,j].conj())[1]).real*0+abs(((V[0,i]*V[0,j].conj()).conj()*(V[1,i]*V[1,j].conj())).imag) for i,j in ((0,1),(0,2),(1,2))]
ck('areas',Js[0],Js[1],1e-9); ck('areas2',Js[1],Js[2],1e-9); print('   J',Js[0]); T=[abs(V[k,0]*V[k,2]) for k in range(3)]; print('   sides bd',T); print('   sides ds',[abs(V[k,0]*V[k,1]) for k in range(3)],'thinness',2*Js[0]/2/abs(V[0,0]*V[0,1]))
al_,be,ga=[np.degrees(np.angle(-x)) for x in ((V[2,0]*V[2,2].conj())/(V[0,0]*V[0,2].conj()),(V[1,0]*V[1,2].conj())/(V[2,0]*V[2,2].conj()),(V[0,0]*V[0,2].conj())/(V[1,0]*V[1,2].conj()))]; print('   angles',al_,be,ga)
M=np.array([[0,.0],[0,0]]); md,ms=4.70,93.5; a_=sqrt(md*ms); w,U=np.linalg.eigh(np.array([[0,a_],[a_,ms-md]])); ck('fritzsch tan',abs(U[0,1]/U[1,1]),sqrt(md/ms),1e-9); print('   masses',w,'sin',abs(U[0,1]),'tan',sqrt(md/ms),'root u/c',sqrt(2.16/1273))
# 84
g=10.75; T=.020; mN=.939; MP=1.2209e19; s_=2*pi**2/45*g*T**3; H=1.66*sqrt(g)*T*T/MP
sv=1/.13957**2 # hbar c^2 units
Tf=brentq(lambda T:4*(mN*T/2/pi)**1.5*exp(-mN/T)/1*sv-1.66*sqrt(g)*T*T/MP,.01,.04); n=4*(mN*Tf/2/pi)**1.5*exp(-mN/Tf); print('   Tf MeV',Tf*1e3,'n/ngamma',n/(2*1.2020569/pi**2*Tf**3))
print('   edm uHz',4*1.8e-26*1.1e4/(h/q)*1e6,'theta',1.8e-26/2.4e-16)
ck('golden peak',pi/2/.507,3.098); print('   golden err 1e4 evts D=.55:',sqrt(2/1e4)/.55,'at least N for .05',2/(.55*.05)**2)
# regeneration
print('   KS regen after 2ns intensity ratio etc r=.03 ->',.03**2)
# 85
nu=17.4e9/(205e6*q)*6; print('   antinu/s',nu,'flux at 1.65km /cm2',nu/4/pi/1.65e5**2)
ph=1.267*2.5e-3*1.65/.004; print('   far P loss',.0851*sin(ph)**2,'near .5km',.0851*sin(1.267*2.5e-3*.5/.004)**2)
Vc=7.63e-14; V_=Vc*4.5*.5; dm=2.5e-3; s2t=.0851; c2=sqrt(1-s2t); print('   V earth',V_,'ER GeV',dm*c2/2/V_/1e9)
# check effective mixing by diagonalisation
def eff(E): 
    th=.5*np.arcsin(sqrt(s2t)); D_=dm/4/E; Hm=D_*np.array([[-cos(2*th),sin(2*th)],[sin(2*th),cos(2*th)]])+np.diag([V_/2,-V_/2]); w,U=np.linalg.eigh(Hm); return 4*U[0,0]**2*U[1,0]**2
E=3e9; A_=2*E*V_/dm; ck('matter mixing',eff(E),s2t/(s2t+(c2-A_)**2),1e-9); print('   sin2 at 3GeV nu, anti',s2t/(s2t+(c2-A_)**2),s2t/(s2t+(c2+A_)**2)); ck('res',eff(dm*c2/2/V_),1,1e-6)
NA=6.02214076e23; print('   0nubb /yr 100kg',log(2)*1e5/75.92*NA/1e26)
m1,m2,m3=sqrt(2.45e-3),sqrt(2.45e-3+7.5e-5),0; s12_=.308;s13_=.022; hi=(1-s13_)*(m1*(1-s12_)+m2*s12_); lo=(1-s13_)*(m1*(1-s12_)-m2*s12_); print('   mbb IO meV',hi*1e3,lo*1e3); m2=sqrt(7.5e-5);m3=sqrt(2.5e-3);print('   NO max/min',(1-s13_)*s12_*m2*1e3+s13_*m3*1e3,(1-s13_)*s12_*m2*1e3-s13_*m3*1e3)
Q=18574.; f=lambda d_:quad(lambda e:(e+511e3)*sqrt(e*(e+2*511e3))*(Q-e)**2/sqrt(1-exp(-2*pi*2*al*(e+511e3)/sqrt(e*(e+2*511e3))))**0*(2*pi*2*al*(e+511e3)/sqrt(e*(e+2*511e3)))/(1-exp(-2*pi*2*al*(e+511e3)/sqrt(e*(e+2*511e3)))),Q-d_,Q)[0]; print('   last eV',f(1.)/f(Q-1e-6))
ck('endpoint',quad(lambda e:e*sqrt(e*e-.45**2),.45,30)[0]-30**3/3,-.5*.45**2*30,1e-3)
# 86
for r in (.5,1.9,2.1):
    F=np.array([[1,0],[-r,1]]);Dd=np.array([[1,0],[r,1]]);O=np.array([[1,1],[0,1]]); M=F@O@Dd@O; ck('fodo trace %.1f'%r,np.trace(M)/2+5,1-r*r/2+5,1e-9); print('   growth',abs(np.linalg.eigvals(M)).max())
print('   LHC f=',53.45/2/sin(pi/4)); eta=3.225e-4-(.938/7000)**2; print('   fs Hz',11245*sqrt(35640*eta*16e6/(2*pi*7e12)))
# tracking of phase
E0=7e12; phi,dE=.05,0.; tr=[]; 
for k in range(3000): dE+=-16e6*sin(phi); phi+=2*pi*35640*eta*dE/E0; tr.append(phi)
zc=[i for i in range(1,3000) if tr[i-1]>0>=tr[i]]; ck('sync turns',(zc[-1]-zc[0])/(len(zc)-1),1/sqrt(35640*eta*16e6/(2*pi*7e12)),2e-3)
gam=14e9/.51099895e6; K=2.; print('   undulator A',.04/2/gam**2*(1+K*K/2)*1e10,'gamma',gam)
eps=3.75e-6/(7000/.93827); print('   sigma um',sqrt(eps*.55)*1e6,'at 23 m mm',sqrt(eps*.55*(1+(23/.55)**2))*1e3)
# 87
be=lambda p,m:p/sqrt(p*p+m*m); nR=1.0014; print('   thr GeV pi K',.13957/sqrt(nR**2-1),.49368/sqrt(nR**2-1)); 
for m in (.13957,.49368): print('   theta mrad p=30',1e3*arccos(1/nR/be(30,m)))
print('   photons/cm',2*pi*al*(1/300e-7-1/600e-7)*sin(arccos(1/1.33))**2)
print('   MS mrad',13.6/1000*sqrt(.02)*1e3)
print('   pile',8e-26*2e34/(2736*11245)); 
print(bad,'failed')
