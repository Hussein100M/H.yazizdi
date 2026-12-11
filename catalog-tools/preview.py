"""Render a product with given sofa/pillow colors using the same math as the page, for edge review.
usage: preview.py WORK NAME SOFA_HEX PILLOW_HEX OUT [--guided]"""
import cv2, numpy as np, sys
def guided(I, p, r, eps):
    mean=lambda x: cv2.boxFilter(x,-1,(2*r+1,2*r+1))
    mI,mp=mean(I),mean(p); cov=mean(I*p)-mI*mp; var=mean(I*I)-mI*mI
    a=cov/(var+eps); b=mp-a*mI
    return np.clip(mean(a)*I+mean(b),0,1)
def soft(work,name,kind,guide):
    m=cv2.imread(f"{work}/{name}_{kind}.png",0).astype(np.float32)/255
    if guide:
        I=cv2.cvtColor(cv2.imread(f"{work}/{name}.png"),cv2.COLOR_BGR2GRAY).astype(np.float32)/255
        g=guided(I,m,4,2e-3)
        band=cv2.dilate((m>0.5).astype(np.uint8),np.ones((9,9)))-cv2.erode((m>0.5).astype(np.uint8),np.ones((9,9)))
        m=np.where(band>0,g,m); m=cv2.GaussianBlur(m,(0,0),0.8)
    else:
        m=cv2.GaussianBlur(m,(0,0),1.6 if kind=="mask" else 1.2)
    return m
def lab(im):
    l=cv2.cvtColor(im.astype(np.float32)/255,cv2.COLOR_BGR2LAB); return l
def paint(im,m,hexc,k,chroma):
    L=lab(im); sel=m>0.5
    Lm,am,bm=[L[...,c][sel].mean() for c in range(3)]
    t=lab(np.array([[[int(hexc[5:7],16),int(hexc[3:5],16),int(hexc[1:3],16)]]],np.uint8))[0,0]
    Lt,at,bt=t; kk=(0.9 if Lt<Lm else 0.75)*k*(0.75+0.5*Lt/100)
    Lsrc=L[...,0]; Lb=cv2.GaussianBlur(Lsrc,(0,0),6)
    w=np.clip((Lm-Lb)/Lm*1.6,0,1); base=(Lt+(Lb-Lm)*kk)*(1-w)+(Lt*Lb/Lm)*w
    out=np.dstack([np.clip(base+(Lsrc-Lb)*kk,0,100),at+(L[...,1]-am)*chroma,bt+(L[...,2]-bm)*chroma]).astype(np.float32)
    rgb=np.clip(cv2.cvtColor(out,cv2.COLOR_LAB2BGR),0,1)*255
    return im*(1-m[...,None])+rgb*m[...,None]
if __name__=="__main__":
    work,name,sh,ph,out=sys.argv[1:6]; g="--guided" in sys.argv
    im=cv2.imread(f"{work}/{name}.png").astype(np.float32)
    im=paint(im,soft(work,name,"mask",g),sh,1.0,0.4)
    im=paint(im,soft(work,name,"pmask",g),ph,1.0,0.15)
    cv2.imwrite(out,np.clip(im,0,255).astype(np.uint8))
