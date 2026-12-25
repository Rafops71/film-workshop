"""comp.py plates out frames...  lay the sharp screen into the laptop pictures"""
import sys,cv2,numpy as np,os
from campath import corners
P,O=sys.argv[1:3]; os.makedirs(O,exist_ok=True); W,H=1280,720
for f in map(int,sys.argv[3:]):
    b=cv2.imread(f'{P}/{f:04d}.jpg').astype(np.float32); b=cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC)
    s=cv2.imread(f'scr/{f:04d}.jpg').astype(np.float32); c=corners(f/24,W,H); k=max(1.,1280/np.linalg.norm(c[1]-c[0]))
    if k>1.15: s=cv2.GaussianBlur(s,(0,0),.42*(k*k-1)**.5)
    M=cv2.getPerspectiveTransform(np.float32([(0,0),(1280,0),(1280,800),(0,800)]),c); w=cv2.warpPerspective(s,M,(W,H),flags=cv2.INTER_CUBIC)
    m=cv2.warpPerspective(np.pad(np.ones((796,1276,1),np.float32),((2,2),(2,2),(0,0))),M,(W,H))[...,None]
    y,x=np.mgrid[0:H,0:W]; v=1-.16*(((x/W-.5)**2+(y/H-.5)**2)*2)[...,None]
    cv2.imwrite(f'{O}/{f:04d}.jpg',np.clip((b*(1-m)+m*(w*.975+b*.35))*v,0,255),[1,94])
