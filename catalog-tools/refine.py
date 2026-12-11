import cv2, numpy as np
def grabcut_refine(im, poly, fg_hint=None, bg_hint=None, ring=18, iters=6, bg_sure=None):
    """poly: bool mask roughly around the object(s). Returns a bool mask snapped to colour edges."""
    k=np.ones((3,3),np.uint8)
    outer=cv2.dilate(poly.astype(np.uint8),k,iterations=ring)>0
    inner=cv2.erode(poly.astype(np.uint8),k,iterations=ring)>0
    gc=np.full(poly.shape,cv2.GC_BGD,np.uint8)
    gc[outer]=cv2.GC_PR_BGD; gc[poly]=cv2.GC_PR_FGD
    if fg_hint is not None: gc[poly&fg_hint]=cv2.GC_FGD
    gc[inner&(gc!=cv2.GC_FGD)]=cv2.GC_PR_FGD
    if bg_hint is not None: gc[outer&bg_hint&~inner]=cv2.GC_BGD
    if bg_sure is not None: gc[bg_sure&~(poly&fg_hint if fg_hint is not None else np.zeros_like(poly))]=cv2.GC_BGD   # known background even inside poly
    ys,xs=np.where(outer); y0,y1,x0,x1=max(ys.min()-2,0),ys.max()+3,max(xs.min()-2,0),xs.max()+3
    sub=gc[y0:y1,x0:x1].copy(); bg=np.zeros((1,65),np.float64); fg=np.zeros((1,65),np.float64)
    cv2.grabCut(np.ascontiguousarray(im[y0:y1,x0:x1]),sub,None,bg,fg,iters,cv2.GC_INIT_WITH_MASK)
    out=np.zeros(poly.shape,bool); out[y0:y1,x0:x1]=(sub==cv2.GC_FGD)|(sub==cv2.GC_PR_FGD)
    return out&outer
