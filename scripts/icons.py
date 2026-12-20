"""Draw original silver/crimson control sprites in the existing AIMP frame order."""
from pathlib import Path
import zlib
from PIL import Image, ImageDraw, ImageFilter
from project import resources, texture

OUT = Path('assets/buttons')
OUT.mkdir(parents=True, exist_ok=True)
SILVER = '#DDD5CC'
RED = '#D03846'
DIM = '#51494A'


def glyph(kind, size, color, active=False):
    s = 4
    im = Image.new('RGBA', (size[0]*s, size[1]*s))
    d = ImageDraw.Draw(im)
    cx, cy = im.width/2, im.height/2
    r = min(size)*s*.26
    width = max(s, round(r*.12))
    def line(points):
        d.line([(cx+x*r, cy+y*r) for x,y in points], fill=color, width=width, joint='curve')
    def polygon(points):
        d.polygon([(cx+x*r,cy+y*r) for x,y in points], fill=color)
    def box(x0,y0,x1,y1):
        d.rectangle((cx+x0*r,cy+y0*r,cx+x1*r,cy+y1*r),outline=color,width=width)
    if kind in ('play','pause'):
        radius=min(cx,cy)-s
        d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),fill=color)
        color='#f2ebe3'
        if kind=='play':polygon([(-.35,-.65),(.7,0),(-.35,.65)])
        else:
            polygon([(-.55,-.65),(-.2,-.65),(-.2,.65),(-.55,.65)])
            polygon([(.2,-.65),(.55,-.65),(.55,.65),(.2,.65)])
    elif kind in ('next','prev'):
        sign=1 if kind=='next' else -1
        polygon([(-.7*sign,-.8),(.45*sign,0),(-.7*sign,.8)])
        line([(.8*sign,-.8),(.8*sign,.8)])
    elif kind=='close':
        line([(-.7,-.7),(.7,.7)]);line([(-.7,.7),(.7,-.7)])
    elif kind=='max':
        box(-.8,-.8,.8,.8);line([(-.8,-.35),(.8,-.35)])
    elif kind=='min':line([(-.8,.45),(.8,.45)])
    elif kind=='shuffle':
        line([(-1,-.65),(-.55,-.65),(.55,.65),(1,.65)])
        line([(-1,.65),(-.55,.65),(.55,-.65),(1,-.65)])
        line([(.55,-1),(1,-.65),(.55,-.3)])
        line([(.55,.3),(1,.65),(.55,1)])
    elif kind=='repeat':
        line([(-.85,.1),(-.85,-.55),(.8,-.55),(.4,-.95)])
        line([(.8,-.55),(.4,-.15)])
        line([(.85,-.1),(.85,.55),(-.8,.55),(-.4,.95)])
        line([(-.8,.55),(-.4,.15)])
    elif kind=='cover':
        box(-1,-.8,1,.8);line([(-1,.5),(-.4,-.1),(.05,.3),(.55,-.4),(1,.1)])
    elif kind=='list':
        for y in [-.7,0,.7]:line([(-1,y),(-.7,y)]);line([(-.4,y),(1,y)])
    elif kind=='settings':
        d.regular_polygon((cx,cy,r),8,rotation=22.5,outline=color,width=width)
        d.ellipse((cx-r*.35,cy-r*.35,cx+r*.35,cy+r*.35),outline=color,width=width)
    elif kind=='music':
        line([(-.55,.5),(-.55,-.8),(.75,-1),(.75,.3)])
        d.ellipse((cx-r,cy+r*.2,cx-r*.4,cy+r*.8),fill=color)
        d.ellipse((cx+r*.3,cy,cx+r*.9,cy+r*.6),fill=color)
    elif kind=='spectrum':
        for x,h in [(-.9,.4),(-.45,1),(0,.7),(.45,.5),(.9,.2)]:line([(x,.8),(x,-h)])
    elif kind=='info':
        d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=color,width=width)
        line([(0,-.1),(0,.65)]);line([(0,-.65),(0,-.4)])
    elif kind=='plus':line([(-.8,0),(.8,0)]);line([(0,-.8),(0,.8)])
    elif kind=='minus':line([(-.8,0),(.8,0)])
    elif kind=='more':
        for x in [-.7,0,.7]:polygon([(x-.1,-.1),(x+.1,-.1),(x+.1,.1),(x-.1,.1)])
    elif kind=='search':
        d.ellipse((cx-r,cy-r,cx+r*.4,cy+r*.4),outline=color,width=width);line([(.2,.2),(.95,.95)])
    elif kind=='eq':
        polygon([(0,-1),(.7,0),(0,1),(-.7,0)])
    if kind in ('min','max','close'):
        outline=Image.new('RGBA',im.size,'#100e10')
        outline.putalpha(im.getchannel('A').filter(ImageFilter.MaxFilter(11)))
        im=Image.alpha_composite(outline,im)
    return im.resize(size,Image.Resampling.LANCZOS)


# Frame order and frame dimensions come from the supplied working project.
SPECS = {
209:('close',4),210:('max',4),211:('min',4),214:('prev',4),
216:('shuffle',6),217:('shuffle',6),218:('shuffle',6),
219:('repeat',6),220:('repeat',6),221:('repeat',6),
223:('repeat',6),224:('repeat',6),225:('repeat',6),235:('shuffle',6),236:('shuffle',6),237:('shuffle',6),
238:('cover',4),239:('list',4),240:('settings',4),241:('music',4),242:('spectrum',4),245:('info',4),
247:('plus',4),248:('minus',4),250:('minus',4),251:('more',4),
253:('list',4),263:('next',1),264:('prev',1),275:('eq',2),
349:('prev',4),353:('next',4),360:('play',6),361:('play',4),362:('play',4),
366:('cover',4),381:('next',4),382:('plus',4),384:('play',6),385:('play',4),386:('play',4),
393:('list',4),394:('list',4),395:('list',4),396:('list',4),397:('more',4),398:('minus',4),
401:('search',4),402:('search',4),403:('search',4),407:('close',4),409:('info',4),
}


def build():
    for k,(kind,frames) in SPECS.items():
        _,typ,data=resources[k]
        mode,w,h,size=texture(data)
        assert typ==1 and mode==3 and h%frames==0
        old=Image.frombytes('RGBA',(w,h),zlib.decompress(data[40:40+size]),'raw','BGRA')
        result=Image.new('RGBA',(w,h))
        for frame in range(frames):
            pixels=list(old.crop((0,frame*h//frames,w,(frame+1)*h//frames)).get_flattened_data())
            colored=any(r>150 and r>g*1.1 and g>b*1.2 and a>100 for r,g,b,a in pixels)
            bright=max((max(r,g,b) for r,g,b,a in pixels if a>150),default=100)
            color=RED if colored or (frames==4 and frame==2) else SILVER if bright>175 else DIM
            name='pause' if frames==6 and kind=='play' and frame>=3 else kind
            if kind=='play': color=('#a61929','#d03846','#730d19')[frame%3]
            result.alpha_composite(glyph(name,(w,h//frames),color),(0,frame*h//frames))
        assert result.size==(w,h) and result.getbbox()
        result.save(OUT/f'{k}.png')
    atlas=Image.new('RGB',(960,((len(SPECS)+11)//12)*250),'#100E10')
    draw=ImageDraw.Draw(atlas)
    for j,k in enumerate(SPECS):
        im=Image.open(OUT/f'{k}.png');im.thumbnail((76,225))
        x=j%12*80;y=j//12*250
        atlas.paste(im,(x,y+20),im);draw.text((x+4,y+3),str(k),fill=SILVER)
    atlas.save('assets/icons/controls-atlas.png')
    print(f'{len(SPECS)} sprites validated')

if __name__=='__main__':build()