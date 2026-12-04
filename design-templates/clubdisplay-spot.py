"""32-second vertical product spot using only the actual demo screenshots rendered from the repository."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import subprocess, wave, math

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'exports';OUT.mkdir(exist_ok=True)
W,H,FPS=1080,1920,25
DUR=32
FONT=Path('/usr/share/fonts/truetype/dejavu')
B=str(FONT/'DejaVuSans-Bold.ttf');R=str(FONT/'DejaVuSans.ttf')
WHITE=(244,250,253);MUTED=(184,209,221);CYAN=(109,222,230);BG=(9,24,39)
ASSETS=ROOT/'public/assets'
logo=Image.open(ROOT/'brand-assets/clubdisplay/TENNILO_ClubDisplay_Hauptlogo_Dark.png').convert('RGBA')
scenes=[
(0,6,'start','DIGITALER VEREINSALLTAG',['Dein Club.','Alles im Blick.'],['Eine digitale Vereinstafel.','Für deinen Tennisverein.'],'TENNILO-Demo (lokaler Build) · Beispieldaten'),
(6,13,'courts','PLUS · PLÄTZE',['Wer spielt','wo?'],['Live-Belegung und Buchungen','bei kompatibler Schnittstelle.'],'Platzbuchung · Simulation'),
(13,19,'teams','SPIELBETRIEB',['Punktspiele.','Auf einen Blick.'],['Kommende Begegnungen,','Mannschaften und Ergebnisse.'],'Punktspiele · Beispieldaten'),
(19,25,'news','VEREINSLEBEN',['Mehr als','eine Anzeigetafel.'],['News, Termine und Informationen','für den ganzen Verein.'],'Vereinsinformationen · Demo'),
(25,32,'start','TENNILO CLUBDISPLAY',['Euer Verein.','Euer Display.'],['Jetzt die kostenlose Demo','entdecken.'],'tennilo.de/clubdisplay/')
]
shots={s[2]:Image.open(ASSETS/f'clubdisplay-demo-{s[2]}.jpg').convert('RGB') for s in scenes}
def font(sz,bold=True):return ImageFont.truetype(B if bold else R,sz)
def fit(text,maxwidth,start,bold=True):
    size=start
    while size>12 and font(size,bold).getlength(text)>maxwidth:size-=1
    return font(size,bold)
def ease(x):
    x=max(0,min(1,x));return x*x*(3-2*x)
def label(draw,xy,s,maxw,sz,color,bold=True):
    draw.text(xy,s,font=fit(s,maxw,sz,bold),fill=color)
# Moving detail crop retains real screen pixels, with restrained UI frame.
yy,xx=np.mgrid[0:H,0:W]
def bg(index):
    gx=0.85 if index%2==0 else .18
    g=np.exp(-(((xx/W-gx)/.78)**2+((yy/H-.54)/.49)**2)*2)
    base=np.array(BG)[None,None,:]+g[:,:,None]*np.array([12,36,47])[None,None,:]
    return Image.fromarray(base.astype('uint8'),'RGB')
bgs=[bg(i) for i in range(len(scenes))]
def logo_on(im,x,y,w,h):
    l=logo.copy();l.thumbnail((w,h),Image.Resampling.LANCZOS);im.paste(l,(x,y+(h-l.height)//2),l)
def frame(i):
    t=i/FPS
    k=next((j for j,s in enumerate(scenes) if s[0]<=t<s[1]),len(scenes)-1)
    start,end,key,eyebrow,head,sub,cap=scenes[k]
    elapsed=t-start;progress=elapsed/(end-start)
    im=bgs[k].copy();d=ImageDraw.Draw(im)
    d.rectangle((76,192,1004,194),fill=(43,93,112))
    logo_on(im,76,216,510,140)
    d=ImageDraw.Draw(im)
    # Underline and vertical rhythm; text settles into place in 0.35 seconds.
    shift=int((1-ease(elapsed/.38))*34)
    label(d,(76+shift,394),eyebrow,928,28,CYAN)
    y=452
    for line in head:
        label(d,(76+shift,y),line,928,91,WHITE)
        y+=104
    y=680
    for line in sub:
        label(d,(76,y),line,928,37,MUTED,False);y+=52
    # Close-up moves slowly, but never invents or changes data.
    raw=shots[key]
    zoom=1+(.09 if k not in (0,4) else .045)*ease(progress)
    iw,ih=raw.size;cw,ch=iw/zoom,ih/zoom
    pan=(0.5+0.18*math.sin(progress*math.pi)) if k%2 else (.50-.14*math.sin(progress*math.pi))
    crop=raw.crop((int((iw-cw)*pan),int((ih-ch)*.5),int((iw-cw)*pan+cw),int((ih-ch)*.5+ch)))
    sw,sh=932,524
    image=crop.resize((sw,sh),Image.Resampling.BICUBIC)
    image_y=873+int(22*(1-ease(elapsed/.65)))
    d.rounded_rectangle((64,image_y-12,1016,image_y+sh+12),radius=17,fill=(25,58,77),outline=(87,143,158),width=2)
    im.paste(image,(74,image_y))
    d=ImageDraw.Draw(im)
    label(d,(76,1440),cap,928,26,MUTED,False)
    d.rectangle((76,1510,1004,1513),fill=(50,101,119))
    if k==4:
        d.rounded_rectangle((76,1555,1004,1663),radius=14,fill=CYAN)
        label(d,(120,1584),'Jetzt Demo öffnen',840,46,BG)
    else:
        label(d,(76,1564),'tennilo.de/clubdisplay',928,36,WHITE)
    for n in range(5):
        d.rounded_rectangle((76+n*190,1704,246+n*190,1711),radius=3,fill=CYAN if n==k else (42,87,104))
    # Brief editorial dip, no spinning or slide transitions.
    alpha=max(0,1-elapsed/.18,1-(end-t)/.18)
    if alpha>0:im=Image.blend(im,Image.new('RGB',(W,H),BG),alpha*.85)
    return im

def music(path):
    # Original, generated warm instrumental bed: soft keys, bass and restrained pulse.
    sr=44100;n=int(sr*DUR);out=np.zeros(n,dtype=np.float32);rng=np.random.default_rng(42)
    def note(at,duration,hz,vol,kind):
        a=int(at*sr);length=min(int(duration*sr),n-a)
        if length<=0:return
        t=np.arange(length)/sr
        if kind=='keys':
            env=np.minimum(t/.035,1)*np.exp(-t/1.05)*np.minimum((duration-t)/.12,1)
            sig=np.sin(2*np.pi*hz*t)+.18*np.sin(4*np.pi*hz*t)+.07*np.sin(6*np.pi*hz*t)
        elif kind=='bass':
            env=np.minimum(t/.035,1)*np.minimum((duration-t)/.10,1)*np.exp(-t/.85)
            sig=np.sin(2*np.pi*hz*t)+.12*np.sin(4*np.pi*hz*t)
        elif kind=='kick':
            env=np.exp(-t*16);sig=np.sin(2*np.pi*(45*t+4*(1-np.exp(-t*24))))
        else:
            env=np.exp(-t*65);noise=rng.standard_normal(length);sig=np.convolve(noise,[.25,.5,.25],'same')*.25
        out[a:a+length]+=np.asarray(vol*sig*env,dtype=np.float32)
    beat=.5;chords=[[45,57,60,64,67],[41,53,57,60,64],[48,55,60,64,67],[43,55,59,62,69]]
    hz=lambda m:440*2**((m-69)/12)
    for bar in range(16):
        t=bar*2;ch=chords[bar%4]
        for j,m in enumerate(ch[1:]):note(t+.03*j,1.8,hz(m),.027,'keys')
        note(t+.75,1.0,hz(ch[2]+12),.018,'keys')
        for b in (0,2):note(t+b*beat,.75,hz(ch[0]),.055,'bass')
        for b in range(4):
            if b in (0,2):note(t+b*beat,.22,55,.035,'kick')
            note(t+b*beat+.25,.08,0,.022,'hat')
    fade=np.minimum(np.arange(n)/(sr*.65),1)*np.minimum(np.arange(n)[::-1]/(sr*1.1),1)
    out=np.clip(out*fade,-1,1)
    with wave.open(str(path),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes((out*32767).astype('<i2').tobytes())

audio=OUT/'bed.wav';music(audio)
path=OUT/'TENNILO-ClubDisplay-Spot-32s.mp4'
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i',str(audio),'-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','-t',str(DUR),str(path)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
    for i in range(DUR*FPS):
        im=frame(i);p.stdin.write(im.tobytes())
        if i in (75,225,400,550,700):im.save(OUT/f'spot-preview-{i:03}.jpg',quality=90)
finally:
    p.stdin.close()
if p.wait()!=0:raise RuntimeError('ffmpeg encoding failed')
audio.unlink()
subprocess.run(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_name,width,height','-of','json',str(path)],check=True)
