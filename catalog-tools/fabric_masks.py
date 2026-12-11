import cv2, numpy as np, sys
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
region=poly(im.shape,[P([(0,700),(100,673),(250,650),(350,634),(440,634),(500,652),(600,695),(650,716),(690,736),(745,734),(800,712),(860,692),(920,664),(1000,656),(1200,652),
   (1200,1500),(1100,1435),(1000,1372),(900,1300),(800,1240),(790,1180),(540,1205),(520,1240),(400,1305),(250,1390),(150,1450),(0,1535)])])
fab=(L>3)&(L<80)&(a>-16)&(a<3)&(b>-3)&(b<13)
m=region&fab
m=closem(openm(m,3),7); m=biggest(m); m=fill_holes(m)&region
creams=poly(im.shape,[P([(0,752),(192,732),(262,958),(200,990),(0,1002)]),P([(298,652),(527,652),(534,888),(392,878),(380,702),(303,702)]),P([(912,690),(960,704),(1030,712),(1100,716),(1150,714),(1152,747),(1042,744),(1037,928),(870,928),(893,800)])])
cr=creams&((L>62)|((L>46)&(a>-2.0))|((L>28)&(b>6.2)))
cr=closem(openm(cr,3),9)
cr=fill_holes(cr)&creams
cream_px=biggest(cr,0.001)
mid=poly(im.shape,[P([(399,650),(530,650),(536,890),(399,880)])])
cm=(cream_px&mid).astype(np.uint8)
cm=cv2.morphologyEx(cm,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)))>0
cm=fill_holes(cm)&mid
cream_px|=cm
table=poly(im.shape,[P([(600,850),(745,850),(760,925),(800,960),(800,1060),(720,1075),(705,1140),(795,1140),(795,1372),(533,1372),(533,1140),(635,1140),(640,1075),(555,1060),(550,960),(600,925)])])
tab_px=table&((a>0.5)|(L>62)|(b>12)|(L<9))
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
sofa=poly(im.shape,[P([(218,95),(740,90),(745,100),(752,92),(900,90),(900,716),(55,716),(50,470),(58,455),(70,265),(90,245),(200,245),(218,255)],s)])
pill=poly(im.shape,[P([(220,222),(260,233),(300,248),(345,275),(372,282),(395,255),(425,225),(450,208),(472,204),(530,218),(560,224),(600,270),(645,240),(697,202),(700,215),(765,240),(830,268),(870,240),(903,203),(952,330),(1003,462),(870,492),(745,527),(740,503),(680,500),(600,503),(540,508),(482,518),(470,500),(400,507),(300,518),(250,528),(240,300)]),
                    P([(1012,287),(1080,282),(1080,502),(1022,500)])])
ch=np.hypot(a-4.3,b-10.5)
fab=(ch<12)&(L>15)
m=sofa&fab&~pill
m=biggest(closem(m,5)); m=fill_holes(m)&sofa&~pill
# reclaim plain sofa fabric inside the pillow outlines (gaps between pillows)
like=pill&(ch<7)&(sd<3.2)&(L>30)
like=openm(like,5)
grown=m.copy()
for _ in range(40):
    nxt=grown|(cv2.dilate(grown.astype(np.uint8),np.ones((3,3),np.uint8))>0)&like
    if (nxt==grown).all(): break
    grown=nxt
logo=sofa&(np.hypot(a-4.3,b-10.5)>16)
logo=closem(logo,3)
res["beige"]=grown&~logo
pres["beige"]=pill&~grown&sofa
# ---------------- cream ----------------
im=cv2.imread(f"{S}/work/cream.png"); L,a,b=lab_of(im)
s=0.6
sofa=poly(im.shape,[P([(28,95),(115,92),(180,105),(320,110),(560,120),(600,135),(700,140),(840,155),(880,160),(880,508),(720,508),(715,518),(250,522),(240,470),(290,520),(335,565),(385,628),(28,628)],s)])
ch=np.hypot(a-0.5,b-9.5)
fab=(ch<11)&(L>25)
m=biggest(closem(sofa&fab,5)); m=fill_holes(m)&sofa
other=sofa&((ch>14)|(L<22)); other=closem(openm(other,3),5)
res["cream"]=m&~other
opoly=poly(im.shape,[P([(47,270),(150,232),(205,228),(228,300),(232,520),(215,565),(47,585)]),
                     P([(1345,320),(1440,340),(1470,355),(1470,560),(1425,556),(1395,470)]),
                     P([(47,820),(135,832),(200,872),(270,920),(335,958),(372,1050),(47,1050)])])
org=opoly&~((ch<12)&(L>38))&(L>4)
org=fill_holes(closem(openm(org,3),7))&opoly
pres["cream"]=org&~res["cream"]
for n,m in pres.items():
    cv2.imwrite(f"{S}/work/{n}_pmask.png",(m*255).astype(np.uint8))
    im=cv2.imread(f"{S}/work/{n}.png"); ov=im.copy(); ov[m]=(0.45*ov[m]+[140,0,140]).astype(np.uint8)
    sc=900/max(im.shape[:2]); cv2.imwrite(f"{S}/work/{n}_pov.jpg",cv2.resize(ov,None,fx=sc,fy=sc))
for n,m in res.items():
    cv2.imwrite(f"{S}/work/{n}_mask.png",(m*255).astype(np.uint8))
    im=cv2.imread(f"{S}/work/{n}.png"); ov=im.copy(); ov[m]=(0.45*ov[m]+[0,0,140]).astype(np.uint8)
    sc=900/max(im.shape[:2]); cv2.imwrite(f"{S}/work/{n}_ov.jpg",cv2.resize(ov,None,fx=sc,fy=sc))
print("ok")
