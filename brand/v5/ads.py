# py ads.py [names...]   Renders the campaign: Chrome draws the layers, this adds the vibrating rings around them.
# v5: the v4 campaign with the v5 jar (cutouts/ from cutouts.py); the rings grow from each cutout's own outline.
import sys, os, subprocess, tempfile, pathlib
import numpy as np
from PIL import Image
HERE=pathlib.Path(__file__).resolve().parent
CH=next(p for p in(r"C:\Program Files\Google\Chrome\Application\chrome.exe",r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe") if os.path.exists(p))
PAL={'kimchi':('#E5231B','#FF9EC4'),'carrots':('#F55A00','#8ADAF9'),'kombucha':('#2457F0','#FFD93B'),'kraut':('#CBE63B','#0D5A34'),'pickles':('#0B5D3B','#FF8FBF'),'kvas':('#7B0B45','#FF5A1F')}
rgb=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def shot(tmp,k,f,h,mask):
    out=os.path.join(tmp,f"{k}{f}{mask}.png")
    subprocess.run([CH,"--headless=new","--disable-gpu",f"--user-data-dir={tmp}/prof","--allow-file-access-from-files","--hide-scrollbars","--default-background-color=00000000",f"--window-size=1080,{h}","--virtual-time-budget=8000",f"--screenshot={out}",f"{(HERE/'ads.html').as_uri()}?ad={k}&f={f}"+("&mask=1" if mask else "")],stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL,timeout=90)
    return Image.open(out)
def distance(b):                      # exact distance to the nearest True pixel: columns first, then rows
    H,W=b.shape; g=np.full((H,W),1e4)
    g[0][b[0]]=0
    for y in range(1,H): g[y]=np.where(b[y],0,g[y-1]+1)
    for y in range(H-2,-1,-1): g[y]=np.minimum(g[y],g[y+1]+1)
    x=np.arange(W); q=(x[:,None]-x[None,:])**2
    return np.sqrt(np.stack([(q+g[y][None,:]**2).min(1) for y in range(H)]))
FIRST,STEP=22,37
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    for k in sys.argv[1:] or PAL:
        for f,h in(('feed',1350),('story',1920)):
            m=shot(tmp,k,f,h,1).convert("L").resize((540,h//2),Image.BOX); d=distance(np.asarray(m)<128)*2
            d=np.asarray(Image.fromarray(d.astype("float32")).resize((1080,h),Image.BICUBIC))
            t=(d-FIRST)/STEP; w=np.abs((t%2)-1)                      # triangle wave: smooth ring edges
            a=np.clip((.5-np.abs((t%2)-.5))*STEP+.5,0,1)*(t>-.02); c0,c1=map(rgb,PAL[k])
            im=Image.fromarray((c0+(c1-c0)*a[...,None]).astype("uint8")).convert("RGBA"); im.alpha_composite(shot(tmp,k,f,h,0).convert("RGBA"))
            im.convert("RGB").save(HERE/f"ads/{k}-{f}.png"); print(k,f,flush=True)
