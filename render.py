#!/usr/bin/env python3
"""Render an original terminal holiday postcard from local JSON. No network calls."""
import argparse, json, math, random, shutil, subprocess, sys, unicodedata
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

STYLES=('classic-santa','bridge-fireworks','electric-sleigh')
SIZE={'phone':(720,1280,880),'wide':(1280,720,494),'print':(1800,1200,850)}
CREAM='#f2ead8'; GOLD='#fbcf84'; MINT='#9bdcb7'; DIM='#7089a4'; MUTED='#8fa3b6'

def validate(src):
    schema={'opening','note','greeting','wish','signature'}
    if not isinstance(src,dict) or set(src)-schema: raise ValueError('Use opening, note, greeting, wish and signature only.')
    if not isinstance(src.get('note'),list) or not 1<=len(src['note'])<=4: raise ValueError('note must be an array of one to four lines.')
    def safe(txt, label):
        if not isinstance(txt,str) or len(txt)>160 or any(unicodedata.category(q) in ('Cc','Cs','Cf') for q in txt):
            raise ValueError(f'{label}: use up to 160 printable characters, without line breaks.')
        return txt
    out={k:safe(src.get(k,''),k) for k in schema-{'note'}}; out['note']=[safe(t,'note') for t in src['note']]
    if not all(t.strip() for t in out['note']):raise ValueError('Note lines cannot be blank.')
    return out

@lru_cache(maxsize=None)
def font(n):
    try: return ImageFont.truetype('DejaVuSansMono.ttf',n)
    except OSError:
        try: return ImageFont.truetype('LiberationMono-Regular.ttf',n)
        except OSError:return ImageFont.load_default(size=n)

def mix(a,b,v): return tuple(int(x+(y-x)*v) for x,y in zip(a,b))
def clamp(o):return max(0.,min(1.,o))
def ease(o):o=clamp(o);return o*o*(3-2*o)

def split(txt, f, maximum):
    cut=[]
    while f.getlength(txt)>maximum:
        at=max((k for k in range(1,len(txt)) if f.getlength(txt[:k])<=maximum),default=0)
        if not at:raise ValueError('Text cannot fit. Shorten the longest line.')
        pos=txt.rfind(' ',1,at+1)
        if pos<0:raise ValueError('A word is too wide. Shorten it or use spaces.')
        cut.append(txt[:pos]);txt=txt[pos+1:]
    return (*cut,txt)

class Card:
    def __init__(self,style,fmt,text):
        self.style=style;self.fmt=fmt;self.text=text;self.w,self.h,self.s=SIZE[fmt]
        self.unit=1.38 if fmt=='print' else 1;self.f=font(round((22 if fmt=='phone' else 17)*self.unit));self.step=round((34 if fmt=='phone' else 22)*self.unit)
        self.a=32 if fmt=='phone' else round(54*self.unit);self.tx=self.a+round(52*self.unit);self.bar=round((40 if fmt=='phone' else 29)*self.unit)
        self.mid=self.s+self.bar+round(24*self.unit);self.main=[]; self.open=[]
        for z in ('opening','note','greeting','wish','signature'):
            for line in (text[z] if z=='note' else [text[z]]):
                if line:
                    record=(z,split(line,self.f,self.w-self.tx-self.a-12))
                    (self.open if z=='opening' else self.main).append(record)
        for rows in (self.open,self.main):
            if self.mid+(sum(len(v) for _,v in rows)-1)*self.step+round(17*self.unit)>self.h:
                raise ValueError(f'{fmt}: text has too many wrapped lines. Shorten a note or omit the optional wish.')
        self.base=self.plate();self.tree=self.tree_layer();self.flight=self.flyer(); self.sky=self.stars()
        total=sum(len(' '.join(v)) for _,v in self.main)+len(self.main)*9
        self.done=max(15,8.4+total/25)
        self.end=max(24,math.ceil(self.done+6))
        if self.end>42:raise ValueError('Text needs more than 42 seconds. Shorten the note.')

    def stars(self):
        r=random.Random(3256);return [(r.uniform(.015,.985),r.uniform(.08,.70),r.randrange(18,91),r.uniform(0,6.3)) for _ in range(200)]

    def plate(self):
        w,s=self.w,self.s; im=Image.new('RGB',(w,s));d=ImageDraw.Draw(im); sky=(4,8,18); low=(11,29,45); h=round(s*.78)
        for y in range(s):
            c=mix(sky,low,math.exp(-abs(y-h)/(s*.085))*.84);d.line((0,y,w,y),fill=c)
        r=random.Random(137)
        for j in range(2350):
            x=r.randrange(w);y=r.randrange(h,s);scale=(1-(y-h)/(s-h))**1.2;v=r.uniform(.10,1)*scale
            tint=(90,137,162) if j%4 else (215,173,118);d.line((x,y,x+r.randrange(1,5),y),fill=mix((6,15,22),tint,v*.72))
        d.line((0,h,w,h),fill='#415263',width=2); p1,p2=int(w*.20),int(w*.80); t=h-s*.09
        if self.style!='classic-santa':
            for x in (p1,p2):
                d.line((x,h+5,x,t),fill='#5d7387',width=2);d.ellipse((x-2,t-2,x+2,t+2),fill=GOLD)
            points=[]
            for k in range(101):
                q=k/100; x=p1+(p2-p1)*q;y=t+4*q*(1-q)*(h-t)*.83;points.append((x,y));
                if k%4==0: d.line((x,y,x,h),fill='#203a50')
            d.line(points,fill='#688497',width=2)
            d.line(((0,h),(p1,t)),fill='#344b62');d.line(((p2,t),(w,h)),fill='#344b62')
        return im

    def tree_layer(self):
        w,s=self.w,self.s; im=Image.new('RGBA',(w,s));d=ImageDraw.Draw(im);r=random.Random(468)
        y0=int(s*.19); end=int(s*.775); size=round(self.unit*(14 if self.fmt=='phone' else 10)); fonttree=font(size); dy=round(size*.77); dx=round(size*.72)
        for row,y in enumerate(range(y0,end,dy)):
            q=(y-y0)/(end-y0); half=min(w*.32,s*.32)*q*(.72+.28*((row%11)/10)); start=int(w/2-half)
            for x in range(start,int(w/2+half),dx):
                if r.random()<.09:continue
                m=r.random();g=('#589e6a','#76b482','#2e8159','#398e62')[r.randrange(4)]; f=GOLD if m<.075 else '#d86269' if m<.12 else '#84b3dd' if m<.153 else g
                d.text((x,y),r.choice('*+·x%#'),font=fonttree,fill=f,anchor='mm')
        sy=y0-size*1.1
        for k in range(10):
            a=math.pi*k/5-math.pi/2;rad=(size*1.55 if k%2==0 else size*.67);p=(w/2+math.cos(a)*rad,sy+math.sin(a)*rad)
            if k==0:pts=[p]
            else:pts.append(p)
        d.polygon(pts,fill=GOLD);return im

    def flyer(self):
        # Original shapes, drawn locally. Convert filled silhouettes into terminal glyphs.
        im=Image.new('RGB',(290,130));d=ImageDraw.Draw(im)
        if self.style=='electric-sleigh':
            d.polygon([(17,75),(55,67),(91,34),(179,31),(229,62),(267,72),(280,94),(17,96)],fill='#d44b59');d.polygon([(79,65),(101,41),(176,40),(208,63)],fill='#73bdcb');d.line((31,103,269,103),width=4,fill='#81eedb');
            for x in (65,235):d.ellipse((x-18,78,x+18,113),fill='#859eb7');d.ellipse((x-9,87,x+9,105),fill='#30465f')
        else:
            d.polygon([(15,66),(79,92),(155,80),(166,63),(153,108),(45,120),(20,104)],fill='#cc4d52');d.line([(14,117),(44,125),(150,114),(168,103)],fill='#f7b658',width=4)
            d.ellipse((37,38,97,88),fill='#e15c55');d.polygon([(45,46),(58,15),(94,35),(96,48)],fill='#e15c55');d.line((48,47,98,47),fill='#f3e4cf',width=5);d.ellipse((62,45,96,73),fill='#f3e4cf');d.line((83,66,221,55),fill='#edb676',width=2)
            d.ellipse((202,51,265,76),fill='#bf855d');d.ellipse((244,35,278,55),fill='#d09365');d.line([(254,38),(244,22),(253,13),(244,7)],fill='#efbd84',width=3);d.line([(261,36),(273,24),(272,12),(285,18)],fill='#efbd84',width=3)
            d.line([(222,69),(207,93),(189,91)],fill='#d2976f',width=5);d.line([(246,68),(250,88),(268,80)],fill='#d2976f',width=5);d.ellipse((274,41,282,49),fill='#d65852')
        render=Image.new('RGBA',im.size);d=ImageDraw.Draw(render);m=font(9)
        for y in range(4,128,5):
            for x in range(4,287,5):
                c=im.getpixel((x,y));
                if max(c)>0:d.text((x,y),('x','+','#','·')[(x*5+y*3)%4],font=m,fill=c,anchor='mm')
        factor=(.93 if self.fmt=='phone' else 1.07)*self.unit;return render.resize((round(render.width*factor),round(render.height*factor)),Image.Resampling.LANCZOS)

    def burst(self,d,t,origin,span,scale,seed):
        p=(t-origin)/span
        if not 0<=p<1:return
        r=random.Random(seed);w,s=self.w,self.s;x=w*(.5 if seed==1 else (r.uniform(.14,.24) if seed%2 else r.uniform(.76,.86)));y=s*(.32 if seed==1 else r.uniform(.22,.43));rad=min(w,s)*scale
        if p<.12:
            y=s*.75+(y-s*.75)*(p/.12);d.line((x,y+16,x,y),fill=GOLD,width=2);return
        q=(p-.12)/.88; opacity=(1-q)**.43*ease(q/.045)
        for j in range(480 if seed==1 else 125):
            ang=r.uniform(0,2*math.pi);radius=r.uniform(.44,1)*rad;flicker=.77+.23*math.sin(j*7.05+t*19);rr=radius*ease(q/.72);tail=(11 if seed==1 else 4.6)*opacity;xx=x+math.cos(ang)*rr; yy=y+math.sin(ang)*rr+q*q*35*scale/.28
            g=mix((20,24,29), (255,220,159) if j%8 else (153,219,233),clamp(opacity*flicker));d.line((xx-tail*math.cos(ang),yy-tail*math.sin(ang),xx,yy),fill=g,width=1 if j%7 else 2)
            if j%8==0:d.point((round(xx),round(yy)),fill=mix(g,(255,241,209),.30))
        for j in range(280 if seed==1 else 42):
            height=r.random();xx=x+r.uniform(-1,1)*rad*(.3+.48*height);yy=s*(.785+.19*height);a=(1-height)**1.57*opacity*r.uniform(.20,.70)
            d.line((xx,yy,xx+r.uniform(1,10),yy),fill=mix((10,21,31),(231,185,117),a))

    def frame(self,t,last=False):
        w,h,s=self.w,self.h,self.s; im=Image.new('RGB',(w,h),'#0a121d');im.paste(self.base);d=ImageDraw.Draw(im)
        for x,y,c,p in self.sky:
            v=round(c*(.69+.31*math.cos(t*1.8+p)));d.point((round(x*w),round(y*s)),fill=(v,v,min(255,v+16)))
        if t<5:
            q=t/5.; x=-self.flight.width*.85+q*(w+self.flight.width*1.1);y=s*.37-24*math.sin(q*math.pi); im.paste(self.flight,(round(x),round(y)),self.flight)
            if self.style=='electric-sleigh':
                for k in range(12):
                    x1=x+40-k*10; yy=y+self.flight.height*.82+math.sin(t*9+k*.5)*2;d.line((x1-9,yy,x1+2,yy),fill=mix((4,13,22),(103,227,208),(.8-.059*k)*ease(q/.12)))
        if self.style!='classic-santa': self.burst(d,t,5.1,4,.31,1)
        if self.style=='bridge-fireworks':
            for j,start in enumerate((15.9,17.6,19.2,21.0,22.9,24.6,26.4,28.2,30.1,32,34,36,38,40)):
                self.burst(d,t,start,2.25,.097,71+j)
        grow=4.86 if self.style=='classic-santa' else 7.2
        if t>grow:
            cut=max(0,round(s*(.80-.70*ease((t-grow)/4.2))));piece=self.tree.crop((0,cut,w,s));im.paste(piece,(0,cut),piece)
            for j in range(3):
                a=t*.85+j*2*math.pi/3; x=w*.5+math.cos(a)*min(w*.24,s*.29);y=s*(.79+.038*math.sin(a));sc=ease((t-9.5)/1.2)*self.unit; self.gift(d,x,y,sc,j)
        m=self.a; d.text((m,round(19*self.unit)),'YEAR-END POSTCARD',font=font(round(15*self.unit)),fill=MUTED);
        if self.fmt!='print':d.text((w-m,round(19*self.unit)),f'{t:05.2f}s',font=font(round(15*self.unit)),fill=GOLD,anchor='rt')
        self.panel(d,t,last);return im

    def gift(self,d,x,y,sc,j):
        if sc<=0:return
        c=('#b95352','#5287b7','#cfa45e')[j];q=round((21 if self.fmt=='phone' else 16)*sc)
        d.rounded_rectangle((x-q,y-q/2,x+q,y+q),radius=round(q*.10),fill=c);d.rectangle((x-3*sc,y-q/2,x+3*sc,y+q),fill=GOLD);d.line((x-q,y,x+q,y),fill=GOLD,width=max(1,round(3*sc)));d.arc((x-q*.52,y-q*.83,x,y-q*.39),0,360,fill=GOLD,width=2);d.arc((x,y-q*.83,x+q*.52,y-q*.39),0,360,fill=GOLD,width=2)

    def panel(self,d,t,last):
        m=self.a;d.rectangle((0,self.s,self.w,self.s+self.bar),fill='#101e2f');d.line((0,self.s,self.w,self.s),fill='#375069',width=2)
        d.ellipse((m,self.s+self.bar/2-3,m+6,self.s+self.bar/2+3),fill=MINT);d.text((m+16,self.s+self.bar/2),'one_last_thing.py',font=font(round(15*self.unit)),fill=CREAM,anchor='lm')
        cin=last or t>=self.done;d.text((self.w-m,self.s+self.bar/2),'RENDER COMPLETE' if cin else 'WRITING...',font=font(round(12*self.unit)),fill=MINT,anchor='rm')
        opening=t<8.4 and not last;rows=self.open if opening else self.main;y=self.mid; dose=(t-.16)*26 if opening else (t-8.4)*25;cursor=None
        for j,(key,wrapped) in enumerate(rows,1):
            color=GOLD if key=='greeting' else MINT if key=='wish' else MUTED if key=='signature' else CREAM
            d.text((m,y),f'{j:02}',font=font(round(13*self.unit)),fill=DIM,anchor='lm');d.text((m+28*self.unit,y),'*' if key=='greeting' else '>',font=font(round(14*self.unit)),fill=GOLD if color==GOLD else MINT,anchor='lm')
            for line in wrapped:
                visible=line if cin else line[:max(0,int(dose))];d.text((self.tx,y),visible,font=self.f,fill=color,anchor='lm');
                if visible:cursor=(self.tx+self.f.getlength(visible)+4,y)
                dose-=len(line)+1;y+=self.step
            dose-=8
        if cursor and not cin and int(t*4)%2==0:
            x,y=cursor;d.rectangle((x,y-6*self.unit,x+3*self.unit,y+7*self.unit),fill=MINT)

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--style',choices=STYLES,required=True);parser.add_argument('--format',choices=SIZE,required=True);parser.add_argument('--text',type=Path,required=True);parser.add_argument('--out',type=Path,required=True);parser.add_argument('--still',type=float,help='Render a PNG at this second instead of an MP4; print always renders a final PNG.');parser.add_argument('--fps',type=int,choices=(24,30),default=30)
    args=parser.parse_args(); out=args.out
    try:
        card=Card(args.style,args.format,validate(json.loads(args.text.read_text(encoding='utf8'))));out.parent.mkdir(parents=True,exist_ok=True)
        if args.format=='print' or args.still is not None:
            t=card.end-1/args.fps if args.format=='print' else args.still
            if out.suffix.lower()!='.png' or not math.isfinite(t) or not 0<=t<card.end:raise ValueError('Use .png and a still timestamp in the clip range.')
            card.frame(t,last=args.format=='print').save(out,dpi=(300,300) if args.format=='print' else None);return
        if out.suffix.lower()!='.mp4' or not shutil.which('ffmpeg'):raise ValueError('Video export requires FFmpeg and an .mp4 output path.')
        cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{card.w}x{card.h}','-r',str(args.fps),'-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
            for f in range(args.fps*card.end):p.stdin.write(card.frame(f/args.fps).tobytes())
            p.stdin.close()
            if p.wait()!=0:raise ValueError('FFmpeg export failed.')
        print(f'{out}: {card.w}×{card.h}, {card.end}s. Full note held {card.end-card.done:.1f}s.')
    except (OSError,ValueError) as err:parser.exit(2,f'Cannot render: {err}\n')

if __name__=='__main__':main()
