"""Prepare original cover crops, portrait mattes, engraved borders and AIMP textures."""
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter,ImageEnhance
import numpy as np
from pathlib import Path
A=Path('assets')
titles=['TORN APART','RESENTIMENT','THRONE OF CORPSES','BLUE FLAMES','Lux in Tenebris',"Empire's Torch and the Girl's Flames",'Creeping Chaos','MOGARI']
def source(pattern):
 return Image.open(next(Path('references/Art').glob(pattern))).convert('RGB')
def fit(im,sz):return ImageOps.fit(im,sz,Image.Resampling.LANCZOS)
def rgba(sz):return Image.new('RGBA',sz)
def font(px):return ImageFont.truetype(str(A/'fonts/Cinzel.ttf'),px)
def resize(im,w):return im.resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS)
def paste(im,fg,x,y):
 im.paste(fg,(x,y),fg.getchannel('A') if fg.mode=='RGBA' else None)
def ink(mask,color):
 im=Image.new('RGBA',mask.size,color);im.putalpha(mask);return im
def rule(w):
 im=rgba((w,21));d=ImageDraw.Draw(im);c=w//2
 for s in [-1,1]:
  for j in range(c-6):
   d.point((c+s*(j+6),10),(211,200,189,int(208*(1-j/c))))
  d.line([(c+s*i,10+y) for i,y in [(34,0),(16,-3),(8,0),(16,3),(34,0)]],'#a9a1a0')
 d.polygon([(c-4,10),(c,3),(c+4,10),(c,17)],'#730d19','#ddd5cc')
 return im
def art():
 logo=ink(Image.open('references/03.png').convert('L'),'#f2ebe3')
 logo.save(A/'logos/ICDD.png')
 blue=source('Blue-wide.png')
 assert blue.size==(1200,675)
 p=[source('Torn-original.png'),source('02-*jpg'),source('Throne-wide.jpg'),blue]
 assert p[0].size==(1080,1080) and p[2].size==(1366,768)
 v=source('Booklet-Cathedral.png').crop((506,176,1260,275));mask=v.convert('L').point(lambda a:max(0,min(255,(a-139)*2.6)))
 ink(mask,'#ddd5cc').save(A/'logos/VDAS.png')
 mats=[
 [(390,0),(455,37),(500,82),(552,69),(523,0),(617,77),(644,117),(690,75),(632,168),(623,216),(676,267),(721,363),(880,575),(846,626),(750,528),(666,438),(672,716),(434,920),(469,714),(354,784),(428,612),(374,574),(382,519),(299,610),(273,595),(372,444),(442,277),(477,123)],
 [(206,403),(243,256),(274,100),(242,96),(301,6),(343,47),(366,9),(403,77),(390,134),(429,202),(511,272),(483,319),(433,269),(414,411),(217,435)],
 [(820,255),(937,143),(999,80),(983,34),(1019,3),(1029,84),(1124,178),(1193,306),(1148,303),(1216,457),(1148,505),(1075,569),(976,567),(913,523),(908,434),(943,342),(892,362),(792,365),(889,280)],
 [(477,0),(553,0),(563,198),(677,221),(735,346),(898,291),(917,327),(769,389),(764,503),(723,549),(656,527),(657,443),(584,388),(569,315),(505,300)]]
 portraits=[]
 for j,(im,coords,base,box) in enumerate(zip(p,mats,[1080,700,1366,1200],[(360,0,740,380),(152,0,510,358),(863,80,1163,380),(593,341,833,581)])):
  f=im.width/base
  mask=Image.new('L',im.size);ImageDraw.Draw(mask).polygon([(round(x*f),round(y*f)) for x,y in coords],255)
  mask=mask.filter(ImageFilter.GaussianBlur(f*1.6))
  q=im.convert('RGBA');q.putalpha(mask);q=q.crop(q.getbbox());q.save(A/f'characters/{j+1}-cut.png')
  q=im.crop(tuple(round(a*f) for a in box));portraits.append(q);q.save(A/f'characters/{j+1}-portrait.png')
 steel=Image.fromarray(np.clip(np.random.default_rng(42).normal(0,3,(256,256,1))+np.array([25,22,25]),0,255).astype('uint8'))
 steel.save(A/'textures/steel.png');rule(320).save(A/'ornaments/divider.png')
 cover=fit(steel,(300,300));d=ImageDraw.Draw(cover)
 for r in [111,117]:d.ellipse((150-r,150-r,150+r,150+r),outline='#51494a')
 paste(cover,resize(logo,245),27,99)
 d.text((150,210),'S O U N D M A X   V I',font=font(11),fill='#ddd5cc',anchor='mm')
 cover.save(A/'textures/no-cover.png')
 bg=source('VDAS-Vanitas-architecture-1600.jpg').crop((0,0,1600,930))
 bg=ImageOps.mirror(bg.crop((890,0,1600,930)))
 arch=Image.new('RGB',(1420,930));arch.paste(bg);arch.paste(ImageOps.mirror(bg),(710,0));bg=arch
 bg=ImageOps.colorize(bg.convert('L'),'#080708','#8993b0')
 bg=fit(bg,(1920,1080))
 bg=ImageEnhance.Brightness(bg).enhance(.58);bg.save(A/'backgrounds/nave.png')
 # Continue the original ribs across the left side, keeping the figure pixel-for-pixel.
 original=p[0]
 canvas=Image.new('RGB',(1920,1080))
 outer=resize(original.crop((735,0,1080,490)),790)
 canvas.paste(outer,(0,0))
 arch=ImageOps.mirror(resize(original.crop((0,0,360,716)),752))
 for layer,left,top,feather in [(arch,456,-123,286),(original.copy(),986,0,206)]:
  seam=np.clip(np.arange(layer.width)/feather,0,1)
  mask=(255*seam*seam*(3-2*seam)).astype('uint8')
  canvas.paste(layer,(left,top),Image.fromarray(np.broadcast_to(mask,(layer.height,layer.width))))
 assert canvas.crop((1466,65,1616,259)).tobytes()==original.crop((480,65,630,259)).tobytes()
 save_scene(0,canvas,portraits[0])
 save_scene(2,fit(p[2],canvas.size),portraits[2])
 # Preserve the inverted figure, moon and weapons in the maximized view.
 full=resize(blue,1920)
 full.save(A/'backgrounds/4-full.png')
 # Anchor the face beyond the right edge of the transport in a 1000 px window.
 window=Image.fromarray(np.pad(np.array(blue),((199,206),(1040,0),(0,0)),mode='reflect')[:,:1920])
 save_scene(3,window,portraits[3],full)
 # Purple cover, retaining the original painted transition.
 q=resize(p[1].crop((0,0,p[1].width,round(454*p[1].width/700))),1410)
 x=int(q.width*.495)
 patch=q.crop((x-79,428,x-32,q.height)).resize((96,q.height-428))
 feather=Image.new('L',patch.size)
 ImageDraw.Draw(feather).rectangle((14,16,82,patch.height),255)
 q.paste(patch,(x-44,428),feather.filter(ImageFilter.GaussianBlur(7)))
 q=ImageEnhance.Color(q).enhance(1.09)
 y,x=np.indices((q.height,q.width),dtype=np.float32)
 a=np.clip(np.minimum(x,q.width-x)/(q.width*.32),0,1)*np.clip(y/(q.height*.03),0,1)*np.clip((q.height-y)/(q.height*.27),0,1)
 q.putalpha(Image.fromarray((a*255).astype('uint8')))
 canvas=ImageOps.colorize(ImageEnhance.Brightness(bg).enhance(1.52).convert('L'),'#080708','#9967a3')
 paste(canvas,q,1550-round(q.width*.455),175)
 save_scene(1,canvas,portraits[1])
 for j in range(4,7):
  make_scene(j,bg)
 mogari()
 make_controls(p[2],bg)
 for i,title in enumerate(titles,1):
  mark=rgba((672,340))
  vdas=i in (3,4)
  symbol=Image.open(A/('logos/VDAS.png' if vdas else 'logos/ICDD.png'))
  mark.alpha_composite(resize(symbol,612),(30,115 if vdas else 3))
  d=ImageDraw.Draw(mark)
  size=41 if i!=6 else 28
  words=title if i==6 else title.upper()
  while d.textlength(words,font=font(size))>646:size-=1
  d.text((336,260),words,font=font(size),fill='#f2ebe3',anchor='mm',stroke_width=1,stroke_fill='#100e10')
  mark=resize(mark,336);mark.alpha_composite(rule(240),(48,145))
  # Keyline follows the lettering, keeping the open areas of the artwork visible.
  edge=mark.getchannel('A').filter(ImageFilter.MaxFilter(3))
  shadow=ink(edge.filter(ImageFilter.GaussianBlur(2)),'#130d10')
  shadow.alpha_composite(ink(edge.filter(ImageFilter.GaussianBlur(1)),'#160d0e'))
  shadow.alpha_composite(mark)
  shadow.save(A/f'logos/{i}-edition.png')

def save_scene(j,canvas,portrait,library=None):
 canvas.save(A/f'backgrounds/{j+1}-wide.png')
 for main in [False,True]:
  w,h=(740,850) if main else (1920,1080)
  panel=canvas.crop((1920-w,(1080-h)//2,1920,1080-(1080-h)//2))
  if main:
   x={2:936,3:705,7:912}.get(j,1046)
   y={0:-125,2:-125,3:360,7:115}.get(j,(1080-h)//2)
   panel=ImageEnhance.Brightness((library or canvas).crop((x,y,x+w,y+h))).enhance(.54)
   alpha=np.clip(np.arange(w)/200,0,1)[None,:]*np.clip((h-112-np.arange(h))/120,0,1)[:,None]
   if j in (0,2,3,7):
    # Keep the picture inside the list, clear of the transport bar at minimum height.
    alpha*=np.clip((np.arange(h)-125)/50,0,1)[:,None]*np.clip((725-np.arange(h))/32,0,1)[:,None]
   panel.putalpha(Image.fromarray((alpha*255).astype('uint8')))
  elif j in (4,5):
   # Avoid sharpening drawn hair and the grain of the printed art.
   panel=panel.filter(ImageFilter.GaussianBlur(.34))
   panel=panel.point(lambda value:3+.975*value)
  elif j not in (0,2,3):
   panel=panel.filter(ImageFilter.UnsharpMask(radius=1.15,percent=58,threshold=5))
  panel.save(A/f'backgrounds/{j+1}-{"main" if main else "stage"}.png')

 badge=rgba((250,250));paste(badge,fit(portrait,(226,178)),12,8)
 badge.save(A/f'characters/{j+1}-badge.png')

def mogari():
 album=Image.open('references/NewArt/8.jpg').convert('RGB')
 assert album.size==(2000,2000)
 terrain=Image.open('references/NewArt/terrain.png').convert('RGB')
 face=Image.open('references/NewArt/face.png').convert('RGB')
 portrait=face.crop((0,0,410,410))
 portrait.save(A/'characters/8-portrait.png')
 library=fit(terrain,(1920,1080))
 full=library.copy()
 square=resize(album,1080)
 # Join the empty border of the square to the mist on the left.
 fade=np.clip(np.arange(1080)/146,0,1)
 mask=Image.fromarray(np.broadcast_to((255*fade*fade*(3-2*fade)).astype('uint8'),square.size))
 full.paste(square,(840,0),mask)
 full.save(A/'backgrounds/8-full.png')
 # Keep the original close-up in the restored window.
 # The pagoda, skyline and halo stay in daylight. Crop before the box lettering.
 # Extend the landscape with the left cliff and unprinted cords from the album.
 canvas=Image.new('RGB',(1920,1080))
 cliff=resize(album.crop((0,525,650,1580)),835)
 canvas.paste(cliff,(0,0))
 # One continuous scene across the entire height, without reflected edges.
 extended=Image.new('RGB',canvas.size)
 ox=476
 extended.paste(library,(ox,0))
 ramp=np.clip((np.arange(1920)-ox)/340,0,1)
 mask=Image.fromarray(np.broadcast_to((255*ramp*ramp*(3-2*ramp)).astype('uint8'),(1080,1920)))
 canvas=Image.composite(extended,canvas,mask)
 q=face.crop((0,0,445,600))
 y,x=np.indices((q.height,q.width),dtype=np.float32)
 matte=np.clip(np.minimum(x,445-x)/70,0,1)*np.clip(y/61,0,1)*np.clip((600-y)/113,0,1)
 q=ImageEnhance.Color(q).enhance(1.16)
 q=ImageEnhance.Contrast(q).enhance(1.08)
 q.putalpha(Image.fromarray((255*matte*matte*(3-2*matte)).astype('uint8')))
 paste(canvas,q,1380,198)

 def seated(width):
  q=resize(album,width)
  y,x=np.indices(q.size,dtype=np.float32)/width
  top=.26-.055*np.exp(-((x-.51)/.085)**2)
  edge=np.minimum.reduce([x/.18,(1-x)/.13,(y-top)/.042,(.95-y)/.022])
  alpha=np.clip(edge,0,1)
  q.putalpha(Image.fromarray((255*alpha*alpha*(3-2*alpha)).astype('uint8')))
  return q
 paste(library,seated(710),976,130)
 save_scene(7,canvas,portrait,library)

def make_scene(j,bg):
 path=Path("references/NewArt/7.png") if j==6 else Path(f'references/NewArt/{j+1}.jpg')
 if not path.exists():path=Path('references/Anima.png') if j==4 else Path(f'references/0{j+1}.png')
 im=Image.open(path).convert('RGB')
 if j==4 and im.width>1.3*im.height:im=fit(im,(im.height,im.height))
 # Source-relative face centre, portrait span and usable region above the printed titles.
 cx,cy,span,top,bottom,width,tint=[
  (.491,.221,.40,0,.737,1650,'#a5a4ae'),
  (.709,.214,.39,0,.595,1500,'#ba9274'),
  (.354,.377,.40,.143,.92,960,'#ab5035')][j-4]
 if j==6 and im.width>1.25*im.height:cx,cy,top,bottom=.356,.39,.132,.92
 if j==5 and im.height>im.width*1.1:cy,bottom=.157,.70
 w,h=im.size
 centre=int(cx*w),int(cy*h)
 side=int(min(span*w,2*(cy-top)*h,2*(bottom-cy)*h))
 portrait=im.crop((centre[0]-side//2,centre[1]-side//2,centre[0]+side//2,centre[1]+side//2))
 portrait.save(A/f'characters/{j+1}-portrait.png')
 q=resize(im.crop((0,int(top*h),w,int(bottom*h))),min(width,w))
 y,x=np.indices((q.height,q.width),dtype=np.float32)
 edge=np.minimum(x,q.width-x)
 alpha=np.clip(edge/(q.width*.13),0,1)*np.clip(y/(q.height*.07),0,1)*np.clip((q.height-y)/(q.height*.13),0,1)
 if j==4:alpha*=np.clip((x/q.width-.22)*7,0,1)
 if j==5:alpha*=np.clip((x/q.width-.2)*4,0,1)
 # Smooth the join into the nave without stretching the figures.
 alpha=alpha*alpha*(3-2*alpha)
 q.putalpha(Image.fromarray((alpha*255).astype('uint8')))
 canvas=ImageOps.colorize(bg.convert('L'),'#080708',tint)
 x0=1570-int(cx*q.width);y0=397-int((cy-top)*h*q.width/w)
 library=None
 if j==4:
  # Preserve the detailed eyes and horns of the 3000 px cover at the front.
  scene=Image.open('references/NewArt/arms.png').convert('RGB')
  assert scene.width>=1900
  library=Image.new('RGB',canvas.size)
  library.paste(scene,(1570-int(scene.width*.459),397-int(scene.height*.252)))
  # Use a single continuous fragment of the wing and the outer arm.
  canvas=scene.crop((0,0,1920,1080))
  wing=ImageOps.mirror(im.crop((2140,263,3000,1343)))
  seam=np.clip(np.arange(wing.width)/162,0,1)
  wing.putalpha(Image.fromarray(np.broadcast_to((255*seam).astype('uint8'),(1080,wing.width))))
  paste(canvas,wing,570,0)
  canvas=ImageEnhance.Color(canvas).enhance(1.12)
 if j==5:
  canvas=fit(im.crop((0,246,508,875)),canvas.size)
  paper=ImageOps.mirror(im.crop((0,255,620,875)))
  canvas=Image.blend(canvas,fit(paper,canvas.size),.27)
 if j==6:
  # Keep the grain of the only full print available at its native resolution.
  ruins=source('Booklet-Ruins.png')
  canvas=ImageOps.colorize(fit(ruins,canvas.size).convert('L'),'#10090c','#ed8849')
  canvas=ImageEnhance.Brightness(canvas).enhance(1.75)
  x0,y0=1342,235
  # The title cut from the printed EP follows the drifting ribbons.
  top_edge=37+22*np.sin(x*.027)+15*np.sin(x*.062)
  bottom_edge=48+27*np.cos(x*.033)
  feather=np.clip((y-top_edge+27)/62,0,1)*np.clip((q.height-y-bottom_edge+50)/72,0,1)
  feather*=np.clip((edge-17*np.sin(.052*y))/120,0,1)
  q.putalpha(Image.fromarray((255*alpha*feather).astype('uint8')))
 paste(canvas,q,x0,y0)
 save_scene(j,canvas,portrait,library)

def make_controls(red,bg):
 board=Image.new('RGBA',(735,266),(12,10,13,227))
 draw=ImageDraw.Draw(board)
 for x in range(735):
  strength=min(1,x/78,(735-x)/140)
  draw.point((x,0),(187,166,156,int(154*strength)))
  draw.point((x,265),(103,88,84,int(144*strength)))
 draw.line((27,0,118,0),'#d03846',2)
 draw.line((265,120,707,120),(221,213,204,44))
 board.save(A/'textures/stage-controls.png')
 panel=Image.blend(Image.new('RGB',(568,144),'#0c0a0c'),fit(bg,(568,144)),.19)
 portrait=fit(red.crop((821,59,1158,356)),(178,157))
 mask=np.clip((np.arange(178)-14)/88,0,1)
 mask=mask*mask*(3-2*mask)
 mask=mask[None,:]*np.clip((157-np.arange(157))/29,.05,1)[:,None]
 portrait.putalpha(Image.fromarray((mask*255).astype('uint8')))
 paste(panel,portrait,390,0)
 draw=ImageDraw.Draw(panel);draw.line((132,68,405,68),'#31282a')
 draw.line((16,0,111,0),'#d03846',2)
 panel.save(A/'textures/mini-panel.png')

if __name__=='__main__':art()