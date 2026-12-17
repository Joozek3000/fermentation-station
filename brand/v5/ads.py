# py ads.py [names...] [--motion]   Renders the campaign: Chrome draws the layers (ads.html), this adds the vibrating rings around them.
# v5: the v4 campaign with the v5 jar (cutouts/ from cutouts.py), a second headline per jar, photo ads and banners. The rings grow from each ad's own shapes.
# Every ad comes as feed, story and three banners in ads/. --motion renders the jar ads' stories as 6-second loops in ads/motion/ instead (needs ffmpeg).
import sys, os, math, subprocess, tempfile, pathlib
import numpy as np
from PIL import Image
HERE=pathlib.Path(__file__).resolve().parent
CH=next(p for p in(r"C:\Program Files\Google\Chrome\Application\chrome.exe",r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe") if os.path.exists(p))
K=['kimchi','carrots','kombucha','kraut','pickles','kvas']
JARS=K+[k+'-2' for k in K]
PHOTOS=['serve-'+k for k in K+['kitchen']]+['scene-'+s for s in('kombucha','kvas','fridge','kimchi')]
PAL={'kimchi':('#E5231B','#FF9EC4'),'carrots':('#F55A00','#8ADAF9'),'kombucha':('#2457F0','#FFD93B'),'kraut':('#CBE63B','#0D5A34'),'pickles':('#0B5D3B','#FF8FBF'),'kvas':('#7B0B45','#FF5A1F'),'night':('#1A0B10','#FFD93B')}
FMT={'feed':(1080,1350,None),'story':(1080,1920,None),'wide':(1200,628,None),'mrec':(900,750,(300,250)),'leader':(1456,180,(728,90))}   # drawn at, shipped at
FIRST,STEP=22,37
rgb=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def colors(n):                        # whose colors an ad wears, as in ads.html
    k=n.split('-')[1] if n.startswith(('serve-','scene-')) else n.split('-')[0]
    return PAL[{'kitchen':'kimchi','fridge':'night'}.get(k,k)]
def shot(tmp,n,f,extra=''):
    W,H,_=FMT[f]; out=os.path.join(tmp,f"{n}-{f}-{extra or 'all'}.png").replace('=','')
    subprocess.run([CH,"--headless=new","--disable-gpu",f"--user-data-dir={tmp}/prof","--allow-file-access-from-files","--hide-scrollbars","--default-background-color=00000000",f"--window-size={W},{H}","--virtual-time-budget=8000",f"--screenshot={out}",f"{(HERE/'ads.html').as_uri()}?ad={n}&f={f}"+(f"&{extra}" if extra else "")],stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL,timeout=90)
    return Image.open(out).convert('RGBA')
def distance(b):                      # exact distance to the nearest True pixel: columns first, then rows
    H,W=b.shape; g=np.full((H,W),1e4)
    g[0][b[0]]=0
    for y in range(1,H): g[y]=np.where(b[y],0,g[y-1]+1)
    for y in range(H-2,-1,-1): g[y]=np.minimum(g[y],g[y+1]+1)
    x=np.arange(W); q=(x[:,None]-x[None,:])**2
    return np.sqrt(np.stack([(q+g[y][None,:]**2).min(1) for y in range(H)]))
def field(tmp,n,f):                   # distance from the shapes, worked out at half size
    W,H,_=FMT[f]; m=shot(tmp,n,f,'mask=1').convert("L").resize((W//2,H//2),Image.BOX)
    d=distance(np.asarray(m)<128)*2
    return np.asarray(Image.fromarray(d.astype("float32")).resize((W,H),Image.BICUBIC))
def rings(d,n,phase=0):               # triangle wave: smooth ring edges; phase moves them outward, one ring pair per 2
    t=(d-FIRST)/STEP; a=np.clip((.5-np.abs(((t-phase)%2)-.5))*STEP+.5,0,1)*(t>-.02); c0,c1=map(rgb,colors(n))
    return Image.fromarray((c0+(c1-c0)*a[...,None]).astype("uint8")).convert("RGBA")

def still(tmp,n):
    for f,(W,H,out) in FMT.items():
        im=rings(field(tmp,n,f),n); im.alpha_composite(shot(tmp,n,f)); im=im.convert("RGB")
        (im.resize(out,Image.LANCZOS) if out else im).save(HERE/f"ads/{n}-{f}.png"); print(n,f,flush=True)

def motion(tmp,n,f='story',sec=6,fps=30,cycles=3,turn=2.0):
    W,H,_=FMT[f]; d=field(tmp,n,f); top=shot(tmp,n,f,'nojar=1'); jar=shot(tmp,n,f,'onlyjar=1')
    x0,y0,x1,y1=jar.getbbox(); c=((x0+x1)/2,(y0+y1)/2); N=sec*fps
    (HERE/'ads/motion').mkdir(exist_ok=True)
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-',
        '-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-movflags','+faststart',str(HERE/f'ads/motion/{n}-{f}.mp4')],stdin=subprocess.PIPE)
    for i in range(N):                # whole cycles of rings and two wobbles per loop, so it loops without a seam
        im=rings(d,n,2*cycles*i/N); im.alpha_composite(jar.rotate(turn*math.sin(4*math.pi*i/N),Image.BICUBIC,center=c)); im.alpha_composite(top)
        ff.stdin.write(im.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait(): sys.exit(f'ffmpeg failed on {n}')
    print(n,f,'motion',flush=True)

if __name__=='__main__':
    args=[a for a in sys.argv[1:] if not a.startswith('--')]; mo='--motion' in sys.argv
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for n in args or (JARS if mo else JARS+PHOTOS):
            if n.startswith('scene-') and not (HERE/f"scenes/{n[6:]}.jpg").exists(): print(n,'skipped: no scenes/'+n[6:]+'.jpg yet'); continue
            motion(tmp,n) if mo else still(tmp,n)
