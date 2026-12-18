# py ads.py [names...] [--motion]   Renders the campaign: Chrome draws the layers (ads.html), this adds the vibrating rings around them.
# v5: the v4 campaign with the v5 jar (cutouts/ from cutouts.py), a second headline per jar, photo ads and banners. The rings grow from each ad's own shapes.
# Every ad comes as feed, story and three banners in ads/. --motion renders the jar ads' stories as 6-second loops in ads/motion/ instead (needs ffmpeg).
# --reel renders the two title cards as loops and cuts them and the jar loops into a 30-second story, ads/motion/reel-30s.mp4.
# --poster renders the jar ads as A2 print PDFs in ads/print/: 3 mm bleed, 300 dpi, CMYK through Windows' SWOP profile (swap in the printer's own profile if it sends one).
import sys, os, math, subprocess, tempfile, pathlib
import numpy as np
from PIL import Image, ImageCms
HERE=pathlib.Path(__file__).resolve().parent
CH=next(p for p in(r"C:\Program Files\Google\Chrome\Application\chrome.exe",r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe") if os.path.exists(p))
K=['kimchi','carrots','kombucha','kraut','pickles','kvas']
JARS=K+[k+'-2' for k in K]
PHOTOS=['serve-'+k for k in K+['kitchen']]+['scene-'+s for s in('kombucha','kvas','fridge','kimchi')]
PAL={'kimchi':('#E5231B','#FF9EC4'),'carrots':('#F55A00','#8ADAF9'),'kombucha':('#2457F0','#FFD93B'),'kraut':('#CBE63B','#0D5A34'),'pickles':('#0B5D3B','#FF8FBF'),'kvas':('#7B0B45','#FF5A1F'),'night':('#1A0B10','#FFD93B')}
FMT={'feed':(1080,1350,None),'story':(1080,1920,None),'wide':(1200,628,None),'mrec':(900,750,(300,250)),'leader':(1456,180,(728,90)),'poster':(1080,1521,None)}   # drawn at, shipped at
FIRST,STEP=22,37
rgb=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def colors(n):                        # whose colors an ad wears, as in ads.html
    if n.startswith('card-'): return PAL['night']
    k=n.split('-')[1] if n.startswith(('serve-','scene-')) else n.split('-')[0]
    return PAL[{'kitchen':'kimchi','fridge':'night'}.get(k,k)]
def shot(tmp,n,f,extra='',scale=1):
    W,H,_=FMT[f]; out=os.path.join(tmp,f"{n}-{f}-{extra or 'all'}-{scale}.png").replace('=','')
    subprocess.run([CH,"--headless=new","--disable-gpu",f"--user-data-dir={tmp}/prof","--allow-file-access-from-files","--hide-scrollbars","--default-background-color=00000000",f"--force-device-scale-factor={scale}",f"--window-size={W},{H}","--virtual-time-budget=8000",f"--screenshot={out}",f"{(HERE/'ads.html').as_uri()}?ad={n}&f={f}"+(f"&{extra}" if extra else "")],stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL,timeout=90)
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
def rings(d,n,phase=0,s=1):           # triangle wave: smooth ring edges; phase moves them outward, one ring pair per 2. s: pixels per layout pixel
    t=(d-FIRST*s)/(STEP*s); a=np.clip((.5-np.abs(((t-phase)%2)-.5))*STEP*s+.5,0,1)*(t>-.02); c0,c1=map(rgb,colors(n))
    return Image.fromarray((c0+(c1-c0)*a[...,None]).astype("uint8")).convert("RGBA")

def still(tmp,n):
    for f,(W,H,out) in FMT.items():
        if f=='poster': continue
        im=rings(field(tmp,n,f),n); im.alpha_composite(shot(tmp,n,f)); im=im.convert("RGB")
        (im.resize(out,Image.LANCZOS) if out else im).save(HERE/f"ads/{n}-{f}.png"); print(n,f,flush=True)

SWOP=r'C:\Windows\System32\spool\drivers\color\RSWOP.icm'
def poster(tmp,n,PW=5032,PH=7087,mm=(426,600),bleed=3):
    W,H,_=FMT['poster']; s=PW/W; d=np.asarray(Image.fromarray(field(tmp,n,'poster')).resize((PW,PH),Image.BICUBIC))*s
    top=shot(tmp,n,'poster',scale=round(s,6)).resize((PW,PH),Image.LANCZOS); im=Image.new('RGB',(PW,PH))
    for y in range(0,PH,1024):        # in strips: the whole poster at once needs gigabytes
        st=rings(d[y:y+1024],n,0,s); st.alpha_composite(top.crop((0,y,PW,y+st.height))); im.paste(st.convert('RGB'),(0,y))
    (HERE/'ads/print').mkdir(exist_ok=True); im.resize((1080,1520),Image.LANCZOS).save(HERE/f'ads/print/{n}-a2.jpg',quality=90)
    cmyk=ImageCms.profileToProfile(im,ImageCms.createProfile('sRGB'),SWOP,renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC,outputMode='CMYK',flags=ImageCms.Flags.BLACKPOINTCOMPENSATION)
    pdf=HERE/f'ads/print/{n}-a2.pdf'; cmyk.save(pdf,'PDF',resolution=PW/(mm[0]/25.4),quality=95)
    from pypdf import PdfReader, PdfWriter; from pypdf.generic import RectangleObject as R   # mark the trim, so the printer knows where the 3 mm bleed starts
    w=PdfWriter(clone_from=PdfReader(pdf)); pg=w.pages[0]; b=bleed*72/25.4; x1,y1=float(pg.mediabox.right),float(pg.mediabox.top)
    pg.bleedbox=R([0,0,x1,y1]); pg.trimbox=R([b,b,x1-b,y1-b]); w.write(pdf)
    print(n,'poster',f'{x1*25.4/72:.1f}x{y1*25.4/72:.1f} mm',flush=True)

def motion(tmp,n,f='story',sec=6,fps=30,cycles=3,turn=2.0):
    W,H,_=FMT[f]; d=field(tmp,n,f); top=shot(tmp,n,f,'nojar=1'); jar=shot(tmp,n,f,'onlyjar=1')
    x0,y0,x1,y1=jar.getbbox() or (0,0,W,H); c=((x0+x1)/2,(y0+y1)/2); N=sec*fps      # the title cards have no jar
    (HERE/'ads/motion').mkdir(exist_ok=True)
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-',
        '-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-movflags','+faststart',str(HERE/f'ads/motion/{n}-{f}.mp4')],stdin=subprocess.PIPE)
    for i in range(N):                # whole cycles of rings and two wobbles per loop, so it loops without a seam
        im=rings(d,n,2*cycles*i/N); im.alpha_composite(jar.rotate(turn*math.sin(4*math.pi*i/N),Image.BICUBIC,center=c)); im.alpha_composite(top)
        ff.stdin.write(im.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait(): sys.exit(f'ffmpeg failed on {n}')
    print(n,f,'motion',flush=True)

def reel(tmp):                        # the opening card, each jar's loop for 4 s, the end card: 30 s, cuts only, no sound
    for n in ('card-open','card-end'): motion(tmp,n)
    parts=[('card-open',3)]+[(k,4) for k in K]+[('card-end',3)]
    ins=sum((['-t',str(s),'-i',str(HERE/f'ads/motion/{n}-story.mp4')] for n,s in parts),[])
    fc=''.join(f'[{i}:v]setpts=PTS-STARTPTS[v{i}];' for i in range(len(parts)))+''.join(f'[v{i}]' for i in range(len(parts)))+f'concat=n={len(parts)}:v=1:a=0[v]'
    subprocess.run(['ffmpeg','-y','-loglevel','error',*ins,'-filter_complex',fc,'-map','[v]','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-r','30',
                    '-movflags','+faststart',str(HERE/'ads/motion/reel-30s.mp4')],check=True)
    print('reel-30s',flush=True)

if __name__=='__main__':
    args=[a for a in sys.argv[1:] if not a.startswith('--')]; mo='--motion' in sys.argv
    if '--reel' in sys.argv:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp: reel(tmp)
        sys.exit()
    if '--poster' in sys.argv:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            for n in args or K: poster(tmp,n)
        sys.exit()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for n in args or (JARS if mo else JARS+PHOTOS):
            if n.startswith('scene-') and not (HERE/f"scenes/{n[6:]}.jpg").exists(): print(n,'skipped: no scenes/'+n[6:]+'.jpg yet'); continue
            motion(tmp,n) if mo else still(tmp,n)
