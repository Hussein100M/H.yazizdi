import cv2, numpy as np, sys, base64, json
S,OUT=sys.argv[1],sys.argv[2]
def uri(ext,buf): return f"data:image/{ext};base64,"+base64.b64encode(buf.tobytes()).decode()
items={k:(f"{S}/work/{k}.png",f"{S}/work/{k}_mask.png",w) for k,w in [("green",900),("beige",900),("cream",1200)]}
def maskuri(path,w,h,blur):
    m=cv2.GaussianBlur(cv2.imread(path,0).astype(np.float32)/255,(0,0),blur)
    m=(cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)*255).round().astype(np.uint8)
    return uri('png',cv2.imencode(".png",m,[cv2.IMWRITE_PNG_COMPRESSION,9])[1])
for k,(ip,mp,w) in items.items():
    im=cv2.imread(ip); h=round(im.shape[0]*w/im.shape[1])
    if mp:
        m=cv2.imread(mp,0).astype(np.float32)/255
        m=cv2.GaussianBlur(m,(0,0),1.6)
    else:
        m=np.ones(im.shape[:2],np.float32)
    im2=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
    m2=(cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)*255).round().astype(np.uint8)
    _,ij=cv2.imencode(".jpg",im2,[cv2.IMWRITE_JPEG_QUALITY,84])
    _,mpng=cv2.imencode(".png",m2,[cv2.IMWRITE_PNG_COMPRESSION,9])
    js=f"(window.ASSETS=window.ASSETS||{{}})[{json.dumps(k)}]={{w:{w},h:{h},img:{json.dumps(uri('jpeg',ij))},mask:{json.dumps(uri('png',mpng))},pmask:{json.dumps(maskuri(f"{S}/work/{k}_pmask.png",w,h,1.2))}}};\n"
    open(f"{OUT}/{k}.js","w").write(js)
    print(k,w,h,len(js)//1024,"KB")
