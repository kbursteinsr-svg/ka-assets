# KB story maker: photo or carousel -> 1080x1920 story video with music. usage: story.py jobs.json outdir musicdir
# jobs.json: [{"name":"st_<row ids joined by _>","brand":"<page name without (Instagram)>","m":["<image url>",...],"ad":true|false}]
# musicdir holds synth.mp3, disco.mp3, warm.mp3 (instrumental, 15 s or longer). Then host the mp4 and add " story=<mp4 url>" to the
# row's program field in the posting queue. The poster skips the story when that is missing.
import cv2,numpy as np,json,sys,os,subprocess,math,urllib.request,hashlib,glob
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30
F=[f for f in glob.glob('/usr/share/fonts/**/*',recursive=True)+glob.glob(os.path.expanduser('~/.fonts/**/*'),recursive=True) if 'ontserrat' in f and f.endswith(('.ttf','.otf'))]
def font(sz,w='ExtraBold'):
    c=[f for f in F if w in f and 'Italic' not in f] or F
    return ImageFont.truetype(c[0],sz)
BED={'Kris Anthony':'synth','Top Tech Drops':'synth','Local Lift':'synth','Build It Right':'disco','Global Business Vault':'synth','The Q Salon for Men':'disco','Vintage Vault':'disco','Plant Daddy Fl':'disco','Family Legacy Made Simple':'warm'}
def get(u):
    p='/tmp/im_'+hashlib.md5(u.encode()).hexdigest()
    if not os.path.exists(p):
        q=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}); open(p,'wb').write(urllib.request.urlopen(q,timeout=40).read())
    im=cv2.imdecode(np.fromfile(p,np.uint8),cv2.IMREAD_COLOR); assert im is not None,u
    return im
BX,BY,BW,BH=60,340,960,1140   # card box, inside the app's clear area
def slide(im):
    h,w=im.shape[:2]
    # drifting blurred background, 8% oversize
    s=max(W*1.1/w,H*1.1/h)/4; b=cv2.resize(im,(max(1,int(w*s)+1),max(1,int(h*s)+1)),interpolation=cv2.INTER_AREA)
    b=cv2.GaussianBlur(b,(0,0),17); b=cv2.resize(b,None,fx=4,fy=4,interpolation=cv2.INTER_LINEAR)
    y0=(b.shape[0]-int(H*1.1))//2; x0=(b.shape[1]-int(W*1.1))//2
    b=b[max(0,y0):max(0,y0)+int(H*1.1),max(0,x0):max(0,x0)+int(W*1.1)]
    hs=cv2.cvtColor(b,cv2.COLOR_BGR2HSV); hs[...,1]=cv2.convertScaleAbs(hs[...,1],alpha=1.9); b=cv2.cvtColor(hs,cv2.COLOR_HSV2BGR)
    lum=max(1.0,float(cv2.cvtColor(b,cv2.COLOR_BGR2GRAY).mean())); b=cv2.convertScaleAbs(b,alpha=min(1.15,66/lum),beta=6)  # every background lands dark enough for white text
    k=min(BW/w,BH/h); cw,ch=int(w*k),int(h*k)
    c=cv2.resize(im,(cw,ch),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
    # full-canvas card layer with rounded corners + soft shadow
    m=Image.new('L',(cw*2,ch*2),0); ImageDraw.Draw(m).rounded_rectangle([0,0,cw*2-1,ch*2-1],68,fill=255); m=np.array(m.resize((cw,ch),Image.LANCZOS))
    x=(W-cw)//2; y=BY+(BH-ch)//2
    A=np.zeros((H,W),np.uint8); A[y:y+ch,x:x+cw]=m
    C=np.zeros((H,W,3),np.uint8); C[y:y+ch,x:x+cw]=cv2.multiply(c,cv2.merge([m]*3),scale=1/255)
    sh=np.zeros((H//4,W//4),np.uint8); cv2.rectangle(sh,(x//4,(y+26)//4),((x+cw)//4,(y+ch+26)//4),150,-1); sh=cv2.resize(cv2.GaussianBlur(sh,(0,0),10),(W,H))
    return dict(bg=b,C=C,A=A,S=255-sh,y=y,ch=ch,x=x,cw=cw)
def ease(p): p=min(1,max(0,p)); return 1-(1-p)**3
def overlay(n,cur,ad,bot,album):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    f=font(32); t='NEW POST'; w=d.textlength(t,font=f); tw=w+86
    x=(W-tw)/2; y=262
    d.rounded_rectangle([x,y,x+tw,y+58],29,fill=(255,255,255,240)); d.ellipse([x+26,y+22,x+40,y+36],fill=(226,59,59,255)); d.text((x+54,y+29),t,font=f,fill=(14,18,30,255),anchor='lm')
    if ad:
        f2=font(30); w2=d.textlength('#ad',font=f2); d.rounded_rectangle([W-60-w2-40,y+3,W-60,y+55],26,fill=(0,0,0,150)); d.text((W-80-w2,y+29),'#ad',font=f2,fill=(255,255,255,255),anchor='lm')
    yy=bot+34
    if album:
        gap=26; tot=(n-1)*gap+44; x=(W-tot)/2
        for i in range(n):
            ww=44 if i==cur else 14; d.rounded_rectangle([x,yy,x+ww,yy+12],6,fill=(255,255,255,255 if i==cur else 120)); x+=ww+12
        yy+=30
    t='Swipe through it on our page' if album else 'See the full post on our page'
    d.text((W/2,yy+22),t,font=font(36,'Bold'),fill=(255,255,255,255),anchor='mm')
    a=np.array(im); al=a[...,3]; rgb=cv2.cvtColor(a,cv2.COLOR_RGBA2BGR); al3=cv2.merge([al]*3)
    return cv2.multiply(rgb,al3,scale=1/255),255-al3
def sweep_layer():
    g=np.zeros((H,W*2),np.uint8); xx,yy=np.meshgrid(np.arange(W*2),np.arange(H)); d=np.abs((xx-W)+(yy-H/2)*.35); return np.clip(24*np.exp(-(d/46)**2),0,255).astype(np.uint8)
SW=sweep_layer()
def render(job,out,mus):
    pics=[get(u) for u in job['m'][:5]]; S=[slide(p) for p in pics]; n=len(S); album=len(job['m'])>1
    per=3.0 if album else 12.0; D=per*n; N=int(D*FPS)
    top=max(s['y']+s['ch'] for s in S); OV=[overlay(n,i,job['ad'],top,album) for i in range(n)]
    bed=f"{mus}/{BED.get(job['brand'],'synth')}.mp3"
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',bed,'-map','0:v','-map','1:a','-t',str(D),'-af',f'loudnorm=I=-15:TP=-1.5:LRA=9,afade=t=out:st={D-1.2}:d=1.2,aresample=48000','-c:v','libx264','-preset','veryfast','-crf','19','-profile:v','high','-pix_fmt','yuv420p','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','160k','-ac','2','-movflags','+faststart',out],stdin=subprocess.PIPE)
    def back(i,T):
        s=S[i]; ox=int(W*.05*(1+math.sin(T*.35))); oy=int(H*.05*(1+math.cos(T*.3))); return cv2.multiply(s['bg'][oy:oy+H,ox:ox+W],cv2.merge([s['S']]*3),scale=1/255)
    def card(bg,i,t,dx,first):
        s=S[i]; z=(1.0 if first else .965+.035*ease(t/.45))+.022*min(1,t/per)
        cy=s['y']+s['ch']/2; M=np.float32([[z,0,W/2*(1-z)+dx],[0,z,cy*(1-z)+4*math.sin(t*1.3)]])
        C=cv2.warpAffine(s['C'],M,(W,H),flags=cv2.INTER_LINEAR); A=cv2.warpAffine(s['A'],M,(W,H),flags=cv2.INTER_LINEAR)
        q=(t-(.5 if album else .9))%(3 if album else 4.5)
        if 0<q<1.0 and t>.4:
            xo=max(0,min(W,int(W*1.75-q*W*1.9))); g=cv2.multiply(SW[:,xo:xo+W],A,scale=1/255); C=cv2.add(C,cv2.merge([g]*3))
        return cv2.add(cv2.multiply(bg,cv2.merge([255-A]*3),scale=1/255),C)
    X=.33
    for fr in range(N):
        T=fr/FPS; i=min(n-1,int(T/per)); t=T-i*per; f=back(i,T)
        if album and i>0 and t<X:
            e=ease(t/X); f=cv2.addWeighted(back(i-1,T),1-e,f,e,0)
            f=card(f,i-1,per+t,-W*e,i==1); f=card(f,i,t,W*(1-e),False)
        else: f=card(f,i,t,0,i==0)
        rgb,ia=OV[i]; f=cv2.add(cv2.multiply(f,ia,scale=1/255),rgb)
        p.stdin.write(f.tobytes())
    p.stdin.close(); assert p.wait()==0
if __name__=='__main__':
    J=json.load(open(sys.argv[1])); o=sys.argv[2]; os.makedirs(o,exist_ok=True)
    for j in J:
        f=f"{o}/{j['name']}.mp4"
        if os.path.exists(f+'.ok'): continue
        try: render(j,f,sys.argv[3]); open(f+'.ok','w').write('1'); print('ok',j['name'],flush=True)
        except Exception as e: print('FAIL',j['name'],repr(e)[:200],flush=True)
