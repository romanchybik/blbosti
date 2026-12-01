import cv2, numpy as np
SP='/tmp/claude-0/-home-user-blbosti/9a52803a-581f-571d-9b03-40ec31cb26a1/scratchpad'
im=cv2.imread('src/varianta-2.jpg'); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(int)
b,gr,r=[im[...,i].astype(int) for i in range(3)]
h,w=g.shape
mask=np.zeros((h,w),np.uint8)
txt=(g<200)|((r-b>45)&(g<215))
region=np.zeros((h,w),bool)
region[140:1420, 20:1004]=True
region[140:430, 0:128]=False      # réva vlevo
region[1300:1536, 0:200]=False    # stromky
region[0:140,:]=False
mask[region & txt]=255
mask[778:1030, 690:840]=255       # sklenka
mask=cv2.dilate(mask,np.ones((3,3),np.uint8),iterations=3)
cv2.imwrite(f'{SP}/mask2.png',mask)
clean=cv2.inpaint(im,mask,9,cv2.INPAINT_TELEA)
clean[840:1050,520:1010]=np.median(clean[600:800,300:700].reshape(-1,3),axis=0).astype(np.uint8)
cv2.imwrite(f'{SP}/clean2-full.jpg',clean)
# vyhlazení střední části do papíru
sm=np.zeros((h,w),np.float32)
sm[150:1300, 60:1000]=1
sm[0:440, 0:135]=0          # réva
sm[0:275, 640:1024]=0       # krajina vpravo nahoře
sm=cv2.GaussianBlur(sm,(0,0),25)
base=cv2.GaussianBlur(clean,(0,0),40).astype(np.float32)
rng=np.random.default_rng(1)
grain=rng.normal(0,2.2,(h,w,1)).astype(np.float32)
grain=cv2.GaussianBlur(grain,(0,0),0.8)[...,None] if grain.ndim==2 else cv2.GaussianBlur(grain[...,0],(0,0),0.8)[...,None]
paper=np.clip(base+grain,0,255)
out=(clean.astype(np.float32)*(1-sm[...,None])+paper*sm[...,None]).clip(0,255).astype(np.uint8)
cv2.imwrite(f'{SP}/clean2-smooth.jpg',out)
out[140:152,400:630]=im[140:152,400:630]  # linka pod VINO MATEY z originálu
cv2.imwrite(f'{SP}/clean2-smooth.jpg',out)
S=600/1024
cv2.imwrite('images/varianta-2b-hlavicka.jpg',cv2.resize(out[0:226],(600,round(226*S)),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,85])
cv2.imwrite('images/varianta-2b-pata.jpg',cv2.resize(out[1318:1536],(600,round(218*S)),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,85])
# řezy: hlavička 0..226, pozadí 226..1318, pata 1318..1536
cv2.imwrite('images/varianta-2-pozadi.jpg',cv2.resize(out[226:1318],(600,round(1092*600/1024)),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,80])
print('bottom edge color', out[1300:1318, 300:700].reshape(-1,3).mean(0)[::-1].round())
# dofade do přesné barvy pozadí
BG=np.array([231,242,252],np.float32)  # BGR #FCF2E7
def fade_edge(path, top=0, bottom=0):
    a=cv2.imread(path).astype(np.float32); hh=a.shape[0]; al=np.ones(hh,np.float32)
    if bottom: al[hh-bottom:]=np.linspace(1,0,bottom)**1.2
    if top: al[:top]=np.linspace(0,1,top)**1.2
    a=a*al[:,None,None]+BG*(1-al[:,None,None]); cv2.imwrite(path,a.clip(0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,85])
fade_edge('images/varianta-2-pozadi.jpg', bottom=260)
fade_edge('images/varianta-2b-pata.jpg', top=40)
