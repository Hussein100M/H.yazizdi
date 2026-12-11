import cv2, numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from refine import grabcut_refine
S=sys.argv[1]
def P(pts,s=1.0): return np.array([[int(x/s),int(y/s)] for x,y in pts],np.int32)
def poly(shape,polys):
    m=np.zeros(shape[:2],np.uint8)
    for p in polys: cv2.fillPoly(m,[p],255)
    return m>0
def fill_holes(m):
    h,w=m.shape; inv=(~m).astype(np.uint8)*255
    ff=inv.copy(); msk=np.zeros((h+2,w+2),np.uint8)
    for x in range(w):
        for y in (0,h-1):
            if ff[y,x]==255: cv2.floodFill(ff,msk,(x,y),128)
    for y in range(h):
        for x in (0,w-1):
            if ff[y,x]==255: cv2.floodFill(ff,msk,(x,y),128)
    return m|(ff==255)
def biggest(m,minfrac=0.005):
    n,lab,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8)); out=np.zeros_like(m)
    for i in range(1,n):
        if st[i,4]>minfrac*m.size: out|=lab==i
    return out
def lab_of(im):
    l=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32); return l[...,0]*100/255,l[...,1]-128,l[...,2]-128
def localstd(L,k=7):
    mu=cv2.blur(L,(k,k)); return np.sqrt(np.maximum(cv2.blur(L*L,(k,k))-mu*mu,0))
def openm(m,k): return cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((k,k),np.uint8))>0
def closem(m,k): return cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((k,k),np.uint8))>0
res={}; pres={}
# ---------------- green ----------------
im=cv2.imread(f"{S}/work/green.png"); L,a,b=lab_of(im)
region=poly(im.shape,[P([(0,700),(100,673),(250,650),(350,634),(440,634),(500,652),(600,695),(650,716),(690,736),(745,734),(800,712),(860,692),(920,656),(1000,640),(1200,630),
   (1200,1500),(1100,1435),(1000,1372),(900,1300),(800,1240),(790,1180),(540,1205),(520,1240),(400,1305),(250,1390),(150,1450),(0,1535)])])
fab=(L>3)&(L<80)&(a>-16)&(a<3)&(b>-3)&(b<13)
# wider outline for the back top (curtain side) and the base bottom (floor side); only dark fabric counts in the extra band
wide=poly(im.shape,[P([(0,700),(100,673),(250,650),(350,630),(440,628),(500,638),(600,664),(650,688),(690,710),(745,720),(800,708),(860,688),(920,656),(1000,640),(1200,630),
   (1200,1518),(1100,1452),(1000,1388),(900,1316),(800,1250),(790,1180),(540,1205),(520,1240),(400,1320),(250,1407),(150,1468),(0,1555)])])
fab&=region|(L<60)
region=wide
band=np.zeros(im.shape[:2],bool); band[:720,880:]=True      # back top under the blue mirror panel
fab&=~band|((b>3.5)&(L<78))
m=region&fab
m=closem(openm(m,3),7); m=biggest(m); m=fill_holes(m)&region
gpolys=[[(0,748),(196,730),(268,960),(203,994),(0,1006)],
        [(300,652),(528,652),(536,888),(396,878),(384,702),(300,702)],
        [(908,684),(1156,700),(1154,748),(1043,744),(1039,930),(868,930),(890,800)]]
cfg=(L>68)&(b>3); cbg=(a<-2.8)&(b<4.5)&(L<55)
mu_=cv2.blur(L,(7,7)); gsd=np.sqrt(np.maximum(cv2.blur(L*L,(7,7))-mu_*mu_,0))
cream_px=np.zeros(im.shape[:2],bool)
for pts in gpolys:
    pm=poly(im.shape,[P(pts)])
    gc=grabcut_refine(im,pm,cfg,cbg,ring=14)
    near=cv2.dilate(gc.astype(np.uint8),np.ones((9,9),np.uint8))>0
    smooth=(gsd<2.8)&(b>5)&pm          # shaded satin: smooth and warmer than the chenille
    one=gc|openm(near&pm&(L>58)&(b>2)&(a>-2.5),3)|openm(near&smooth,3)
    cream_px|=fill_holes(closem(one,5))
cream_px=openm(cream_px,3)
table=poly(im.shape,[P([(600,850),(745,850),(760,925),(800,960),(800,1060),(720,1075),(705,1140),(795,1140),(795,1372),(533,1372),(533,1140),(635,1140),(640,1075),(555,1060),(550,960),(600,925)])])
tab_px=table&((a>0.5)|(L>62)|(b>12))
tab_px=closem(openm(tab_px,3),11)&table
items=poly(im.shape,[P([(598,848),(748,848),(752,1010),(598,1010)])])
ell=np.zeros(im.shape[:2],np.uint8); cv2.ellipse(ell,(675,995),(122,72),0,0,360,255,-1)
post=poly(im.shape,[P([(636,1060),(706,1060),(712,1145),(630,1145)])])
it=items&((L>56)|(a<-7)|(a>0.5)); it=fill_holes(closem(it,11))&items
tab_px|=it|(ell>0)|post
misc=(L>82)|(np.hypot(a,b)>22)   # white tag, gold, etc.
res["green"]=m&~cream_px&~tab_px&~misc
pres["green"]=cream_px&~tab_px
# ---------------- beige ----------------
im=cv2.imread(f"{S}/work/beige.png"); L,a,b=lab_of(im); sd=localstd(L)
s=0.8333
sofa=poly(im.shape,[P([(218,95),(740,90),(745,100),(752,92),(900,90),(900,716),(55,716),(50,470),(58,462),(72,458),(71,265),(92,245),(200,245),(218,255)],s)])
pill=poly(im.shape,[P([(220,222),(260,233),(300,248),(345,275),(372,282),(395,255),(425,225),(450,208),(472,204),(530,218),(560,224),(600,270),(645,240),(697,202),(700,215),(765,240),(830,268),(870,240),(903,203),(952,330),(1003,462),(870,492),(745,527),(740,503),(680,500),(600,503),(540,508),(482,518),(470,500),(400,507),(300,518),(250,528),(240,300)]),
                    P([(1012,287),(1080,282),(1080,502),(1022,500)])])
ch=np.hypot(a-4.3,b-10.5)
fab=(ch<12)&(L>15)
m=sofa&fab&~pill
m=biggest(closem(m,5)); m=fill_holes(m)&sofa&~pill
mu=cv2.blur(L,(7,7)); sdv=np.sqrt(np.maximum(cv2.blur(L*L,(7,7))-mu*mu,0))
bpolys=[[(220,222),(300,240),(380,232),(450,206),(478,205),(492,505),(252,530),(238,300)],
        [(472,204),(560,224),(600,268),(645,240),(697,202),(742,505),(600,503),(482,518)],
        [(697,202),(765,240),(830,268),(870,240),(905,202),(955,330),(1005,462),(870,492),(745,528)],
        [(1012,287),(1080,282),(1080,502),(1022,500)]]
pfg=(ch>9)|(sdv>7); pbg=(ch<6.5)&(sdv<2.6)&(L>12)
pil=np.zeros(im.shape[:2],bool)
yy=np.arange(im.shape[0])[:,None]
seat=openm((yy>470)&(ch<7.5)&(sdv<3.5)&(L>55),3)        # the lit seat strip in front of the pillows
for pts in bpolys: pil|=grabcut_refine(im,poly(im.shape,[P(pts)]),pfg,pbg,ring=12,bg_sure=seat)
pil=fill_holes(closem(pil,5))   # also the shaded seams where two pillows overlap
# pillow bottom = its dark contact-shadow line: per column, cut the pillow 2 px below the darkest pixel of its lowest 16 px
Ls=cv2.GaussianBlur(L,(0,0),1.2); cut=np.zeros_like(pil)
for x in range(pil.shape[1]):
    ys=np.nonzero(pil[:,x])[0]
    if len(ys)==0 or ys.max()<470: continue
    y1=ys.max(); y0=max(y1-16,0); yd=y0+int(np.argmin(Ls[y0:y1+1,x]))
    if Ls[y1,x]-Ls[yd,x]>12: cut[yd+2:y1+1,x]=True
pil&=~cut
sofa_all=sofa&(ch<14)&(L>12)
sofa_all=fill_holes(biggest(closem(sofa_all|pil,5)))&sofa
grown=sofa_all&~pil
logo=closem(sofa&(np.hypot(a-4.3,b-10.5)>16),3)&~pil
res["beige"]=grown&~logo
pres["beige"]=pil      # not clipped to the sofa outline: the left pillow pokes out over the arm
# ---------------- cream ----------------
im=cv2.imread(f"{S}/work/cream.png"); L,a,b=lab_of(im)
s=0.6
sofa=poly(im.shape,[P([(28,95),(115,92),(180,105),(320,110),(560,120),(600,135),(700,140),(840,155),(880,160),(880,520),(720,522),(715,532),(300,535),(335,565),(385,628),(28,628)],s)])
ch=np.hypot(a-0.5,b-9.5)
fab=(ch<11)&(L>25)
m=biggest(closem(sofa&fab,5)); m=fill_holes(m)&sofa
other=sofa&((ch>14)|(L<22)); other=closem(openm(other,3),5)
res["cream"]=m&~other
# the plain wall above the channelled back has the same colour as the fabric but no texture: remove it
mu9=cv2.blur(L,(9,9)); sd9=np.sqrt(np.maximum(cv2.blur(L*L,(9,9))-mu9*mu9,0))
yy=np.arange(im.shape[0])[:,None]
smooth=openm((sd9<0.9)&(yy<380),5)
n_,lab_,st_,_=cv2.connectedComponentsWithStats(smooth.astype(np.uint8)); wall=np.zeros_like(smooth)
for i in range(1,n_):
    if st_[i,1]<200 and st_[i,4]>2000: wall|=lab_==i           # big smooth areas reaching the top = wall
wall=cv2.dilate(wall.astype(np.uint8),np.ones((3,3),np.uint8))>0
res["cream"]&=~wall
opoly=poly(im.shape,[P([(47,270),(150,232),(205,228),(228,300),(232,520),(215,565),(47,585)]),
                     P([(1345,320),(1440,340),(1470,355),(1470,560),(1425,556),(1395,470)]),
                     P([(47,820),(135,832),(200,872),(270,920),(335,958),(372,1050),(47,1050)])])
org=np.zeros(im.shape[:2],bool)
for pp in [[(47,270),(150,232),(205,228),(228,300),(232,520),(215,565),(47,585)],[(1345,320),(1440,340),(1470,355),(1470,560),(1425,556),(1395,470)],[(47,820),(135,832),(200,872),(270,920),(335,958),(372,1050),(47,1050)]]:
    org|=grabcut_refine(im,poly(im.shape,[P(pp)]),(a>14)&(b>14),(ch<8)&(L>40),ring=10)
org&=sofa
pres["cream"]=org
res["cream"]=res["cream"]&~org
for n,m in pres.items():
    cv2.imwrite(f"{S}/work/{n}_pmask.png",(m*255).astype(np.uint8))
    im=cv2.imread(f"{S}/work/{n}.png"); ov=im.copy(); ov[m]=(0.45*ov[m]+[140,0,140]).astype(np.uint8)
    sc=900/max(im.shape[:2]); cv2.imwrite(f"{S}/work/{n}_pov.jpg",cv2.resize(ov,None,fx=sc,fy=sc))
for n,m in res.items():
    cv2.imwrite(f"{S}/work/{n}_mask.png",(m*255).astype(np.uint8))
    im=cv2.imread(f"{S}/work/{n}.png"); ov=im.copy(); ov[m]=(0.45*ov[m]+[0,0,140]).astype(np.uint8)
    sc=900/max(im.shape[:2]); cv2.imwrite(f"{S}/work/{n}_ov.jpg",cv2.resize(ov,None,fx=sc,fy=sc))
print("ok")
