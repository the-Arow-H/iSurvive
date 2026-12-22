
import math, zipfile, io, os
z = type('Z', (), {'read': staticmethod(lambda n: open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', n), 'rb').read())})()  # reads data/WMM2025COF/*.txt|COF relative to this file
cof = z.read('WMM2025COF/WMM.COF').decode().splitlines()
hdr = cof[0].split(); epoch=float(hdr[0]); print("model", hdr)
N=12
g=[[0.0]*(N+1) for _ in range(N+1)]; h=[[0.0]*(N+1) for _ in range(N+1)]
gd=[[0.0]*(N+1) for _ in range(N+1)]; hd=[[0.0]*(N+1) for _ in range(N+1)]
for ln in cof[1:]:
    p=ln.split()
    if len(p)<6: continue
    n,m=int(p[0]),int(p[1])
    g[n][m],h[n][m],gd[n][m],hd[n][m]=map(float,p[2:6])
a=6371.2; A=6378.137; f=1/298.257223563; e2=f*(2-f)
def field(lat,lon,hkm,year):
    dt=year-epoch
    phi=math.radians(lat); lam=math.radians(lon)
    Rc=A/math.sqrt(1-e2*math.sin(phi)**2)
    p=(Rc+hkm)*math.cos(phi); zz=(Rc*(1-e2)+hkm)*math.sin(phi)
    r=math.hypot(p,zz); phic=math.asin(zz/r)
    ct,st=math.sin(phic),math.cos(phic)  # ct=cos(theta)=sin(phic), st=sin(theta)
    # Schmidt semi-normalised Legendre
    P=[[0.0]*(N+2) for _ in range(N+2)]; dP=[[0.0]*(N+2) for _ in range(N+2)]
    P[0][0]=1.0
    for n in range(1,N+1):
        for m in range(0,n+1):
            if n==m:
                P[n][m]=st*P[n-1][m-1]; dP[n][m]=st*dP[n-1][m-1]+ct*P[n-1][m-1]
            elif n==1 and m==0:
                P[n][m]=ct*P[n-1][m]; dP[n][m]=ct*dP[n-1][m]-st*P[n-1][m]
            else:
                K=((n-1)**2-m*m)/((2*n-1)*(2*n-3))
                P[n][m]=ct*P[n-1][m]-(K*P[n-2][m] if n>=2 else 0)
                dP[n][m]=ct*dP[n-1][m]-st*P[n-1][m]-(K*dP[n-2][m] if n>=2 else 0)
    # Schmidt normalization
    S=[[0.0]*(N+2) for _ in range(N+2)]
    S[0][0]=1.0
    for n in range(1,N+1):
        S[n][0]=S[n-1][0]*(2*n-1)/n
        for m in range(1,n+1):
            S[n][m]=S[n][m-1]*math.sqrt(((n-m+1)*(1 if m>1 else 2))/(n+m))
    Br=Bt=Bp=0.0
    for n in range(1,N+1):
        rr=(a/r)**(n+2)
        for m in range(0,n+1):
            gg=g[n][m]+dt*gd[n][m]; hh=h[n][m]+dt*hd[n][m]
            cm,sm=math.cos(m*lam),math.sin(m*lam)
            Pn=S[n][m]*P[n][m]; dPn=S[n][m]*dP[n][m]
            Br+=rr*(n+1)*(gg*cm+hh*sm)*Pn
            Bt+=-rr*(gg*cm+hh*sm)*dPn   # B_theta = -dV/dtheta /r... sign handled by dP wrt theta
            Bp+= rr*m*(gg*sm-hh*cm)*Pn/st if abs(st)>1e-10 else 0
    # convert: X north = -Btheta ; Y east = Bphi ; sign conventions: Bt computed as dV/dtheta-based already giving -dV/dtheta => X=-Bt
    X=-Bt; Y=Bp; Z=-Br
    # rotate to geodetic
    psi=phic-phi
    Xg=X*math.cos(psi)-Z*math.sin(psi); Zg=X*math.sin(psi)+Z*math.cos(psi)
    D=math.degrees(math.atan2(Y,Xg)); H=math.hypot(Xg,Y); I=math.degrees(math.atan2(Zg,H))
    return D,I,Xg,Y,Zg
# validate vs test values
for ln in z.read('WMM2025COF/WMM2025_TEST_VALUES.txt').decode().splitlines():
    if ln.startswith('#') or not ln.strip(): continue
    q=list(map(float,ln.split()))
    D,I,X,Y,Zv=field(q[2],q[3],q[1],q[0])
    print("test",q[0],q[1],q[2],q[3],"exp D %.2f I %.2f X %.1f Y %.1f Z %.1f"%(q[10],q[9],q[4],q[5],q[6]),"| got D %.2f I %.2f X %.1f Y %.1f Z %.1f"%(D,I,X,Y,Zv))




print("---- declination + dip + H, savanna/monsoon hubs (WMM2025), epoch 2026.97")
pts={
"Hagatna GU 13.475,144.751 elev 0.01km":(13.475,144.751,0.01),
"Saipan MP (Garapan) 15.213,145.719 elev 0.01km":(15.213,145.719,0.01),
"Cruz Bay St John VI 18.331,-64.794 elev 0.01km":(18.331,-64.794,0.01),
"Kailua-Kona HI 19.640,-155.996 elev 0.01km":(19.640,-155.996,0.01),
"Nairobi KE -1.286,36.817 elev 1.66km":(-1.286,36.817,1.66),
"Darwin AU -12.463,130.845 elev 0.03km":(-12.463,130.845,0.03),
"Nagpur IN 21.146,79.088 elev 0.31km":(21.146,79.088,0.31),
"Brasilia BR -15.794,-47.882 elev 1.17km":(-15.794,-47.882,1.17),
}
res={}
for k,(la,lo,hk) in pts.items():
    D,I,X,Y,Zv=field(la,lo,hk,2026.97)
    H=math.hypot(X,Y)
    D5,_,_,_,_=field(la,lo,hk,2025.0); D9,_,_,_,_=field(la,lo,hk,2029.99)
    hemi="NORTH-type (north end dips down)" if I>0 else "SOUTH-type (south end dips down)"
    res[k]=(la,lo)
    print("%-50s D= %+7.2f deg (%s) I= %6.2f deg H=%7.0f nT F=%7.0f nT drift %+.3f deg/yr | %s" % (k,D,"E" if D>=0 else "W",I,H,math.sqrt(H*H+Zv*Zv),(D9-D5)/4.99,hemi))
print("---- dip equator (I=0) latitude on each hub meridian")
for k,(la,lo) in res.items():
    prev=None; found=None
    for lat10 in range(-500,501,2):
        lat=lat10/10
        D,I,*_ = field(lat,lo,0.0,2026.97)
        if prev is not None and (prev[1]<0)!=(I<0):
            found=(lat+prev[0])/2; break
        prev=(lat,I)
    print("%-50s lon %+8.3f dip equator lat ~ %s" % (k.split(' ')[0]+' '+k.split(' ')[1], lo, "%.1f"%found if found is not None else "none in +-50"))
print("---- subsolar zenith passages (sun declination = latitude), approx Spencer-style declination, +-1-2 days")
import datetime
def decl(n):
    g=2*math.pi/365*(n-1)
    return math.degrees(0.006918-0.399912*math.cos(g)+0.070257*math.sin(g)-0.006758*math.cos(2*g)+0.000907*math.sin(2*g)-0.002697*math.cos(3*g)+0.00148*math.sin(3*g))
for k,(la,lo) in res.items():
    ds=[]
    for n in range(1,365):
        a,b=decl(n)-la,decl(n+1)-la
        if a==0 or (a<0)!=(b<0):
            ds.append(datetime.date(2026,1,1)+datetime.timedelta(days=n-1+(abs(a)/(abs(a)+abs(b)))))
    dstr=", ".join(d.strftime("%b %d") for d in ds) if ds else "never (|lat|>23.44)"
    print("%-50s zenith passages: %s | noon sun alt Jun21 %.1f deg, Dec21 %.1f deg" % (k, dstr, 90-abs(la-23.44), 90-abs(la+23.44)))

