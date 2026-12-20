"""Adapt the editable SoundMax project. Build the resulting project with AIMPSE F9."""
from project import b, resources, texture, zlib, struct
from art import titles, A, Path, Image, ImageDraw, ImageEnhance, np, fit, resize, rgba, rule
import xml.etree.ElementTree as ET
from copy import deepcopy
from hashlib import sha256
assert b[:5]==b'ACSJ\x05' and b[278:280]==b'BM' and len(resources)==606
def string(s):
 raw=s.encode('utf-16le')
 return struct.pack('<H',len(raw)//2)+raw
def pack(d,im):
 assert d[16:20] in [b'bitz',b'bits'] and d[24]==3
 raw=im.convert('RGBA').convert('RGBa').tobytes('raw','BGRa')
 a=struct.pack('<III',3,*im.size)
 if d[16:20]==b'bitz':
  raw=zlib.compress(raw,5);a+=struct.pack('<I',len(raw))
 a+=raw
 return d[:20]+struct.pack('<I',len(a))+a+d[24+int.from_bytes(d[20:24],'little'):]
def node(t,n):return t.find('.//*[@name="'+n+'"]')
def prop(c,n):return c.find('properties/property[@name="'+n+'"]')
def place(c,x,y,w,h,W,H,anchors='1,1,0,0'):
 pi=prop(c,'PlaceInfo');pi.set('anchors',anchors);pi.set('margins',f'{x},{y},{W-x-w},{H-y-h}');pi.set('Size',f'{w},{h}')
def link(c,n):
 p=prop(c,'Skin');p.attrib.pop('value',None);p.set('link','Skin.'+n+'.Skin');p.set('AllowColoration','0')
def tex(n,im,k=368):
 key='Skin.'+n+'.Skin'
 rs=schema.find('properties/resources')
 el=deepcopy(next(i for i in rs if i[0].get('value')=='Skin.LlennBG.Skin'))
 el[0].set('value',key);el[2].set('value',key+'Resource');rs.append(el)
 extra.append((key+'Resource',1,pack(resources[k][2],im)))
def decoration(c,name,res,x,y,w,h,W,H,anchors='1,1,0,0',first=False):
 a=deepcopy(node(main,'NBGLlenn'));a.set('name',name);pr=a.find('properties')
 pr.remove(prop(a,'Bindings'));link(a,res);place(a,x,y,w,h,W,H,anchors)
 cs=c.find('controls');cs.insert(0 if first else len(cs),a)
def button(c,n,action,res,x,y,W,H,anchors='1,1,0,0'):
 a=deepcopy(node(main,'N1Back'));a.set('name',n);link(a,res)
 bindings=prop(a,'Bindings');bindings.remove(bindings[1]);bindings[0].set('Source',action)
 place(a,x,y,23,21,W,H,anchors);c.find('controls').append(a)
def img(f):return Image.open(A/f).convert('RGBA')
def palette(t):
 colors=dict(zip('23242B 454545 371C23 18191E F4BA30 F0F0F0 FFFF00 000080 B87C3B C0C0C0 FFFFFF 808080 E6E6E6 D4284C BCBCBC 232323 DC8628 EDA659 FFD8B0 B66D1E 555555 7B7B7B 000000 CCCCCC 33333C 1C1E22 2D2F36 C2C2C2 1D1E23 A8203C C72647 282828 323232 5A5A5A 999999 E5E5E5'.split(),
 '100E10 080708 43080F 080708 D03846 DDD5CC EC5261 730D19 A61929 A9A1A0 F2EBE3 A9A1A0 DDD5CC A61929 A9A1A0 191619 A61929 D03846 DDD5CC 730D19 51494A A9A1A0 080708 DDD5CC 191619 100E10 191619 A9A1A0 100E10 A61929 730D19 191619 292428 51494A A9A1A0 DDD5CC'.split()))
 for p in t.iter('property'):
  v=p.get('value','')
  if v.isdigit() and 0xffffff<int(v)<=0xffffffff:
   h=f'{int(v):08X}';p.set('value',str(int(h[:2]+colors.get(h[2:],h[2:]),16)))
  if p.get('name')=='Name' and v in ['Roboto','Rockwell Nova','Sitka Text Semibold','Anaheim','Tahoma']:p.set('value','Segoe UI')
 for p in t.findall('.//resources/item'):
  if p[0].get('value')=='Skin.9623242B-000000000B2A8100':p[2].find("property[@name='Value']").set('value',str(0x26100e10))
trees={n:ET.fromstring(d) for n,t,d in resources if t==3}
main,schema,settings,tray=[trees[n] for n in ('AIMPMainForm','Schema','SettingsFrame','TrayControl')]
extra=[]
for t in trees.values():palette(t)
schema.set('ID','22d75e570cd74e9ba8ffef3af8b45a06')
schema.set('AllowColoration','0')
overlay=prop(node(main,'NCoverBG2'),'Color')
assert overlay.find("property[@name='ID']").get('value')=='Skin.9623242B-000000000B2A8100'
overlay[:]=[]
for p in main.iter('link'):
 if p.get('Source') in ['sPlayBGCover','sPlayBGWaifu']:p.set('Source','sPlayBGWaifu' if p.get('Source')=='sPlayBGCover' else 'sPlayBGCover')
# Keep the saved page IDs. The first page now renders the scene.
for n in ['Button46','Button47']:prop(node(settings,n),'Caption').set('value','@Lng:53;' if n=='Button46' else '@Lng:52;')
for n,label in [('Button60','@Lng:18;'),('Button72','SOUNDMax V6 — Lux in Tenebris')]:
 prop(node(settings,n),'Hint').set('value',label)
for c in settings.findall('.//control[@class="Button"]'):
 hit=prop(c,'HitTestByText')
 if hit is not None:hit.set('value','False')
# The legacy hidden page used to change file info from both mini-player buttons.
for n,target in [('Button80','Tray1'),('Button81','Tray2')]:
 for binding in node(settings,n).iter('link'):binding.set('Source',target)
for n,bg in [('Button46','NBG2'),('Button47','NBG')]:
 assert {l.get('Source') for l in node(settings,n).iter('link')}=={prop(node(main,bg),'Bindings')[0].get('Source')}
choices=['Llenn','Rem','Shigure','Kiana','Mashu','Sagiri','Tomori','Megumin','Hibiki','Fumika','Scathach','Eugen']
names=choices[:len(titles)]
for parent in list(settings.iter('controls')):
 for c in list(parent):
  n=c.get('name','')
  if n.startswith('m') and n[1:] in choices:
   if n[1:] not in names:parent.remove(c);continue
   j=names.index(n[1:]);place(c,41+j%2*126,21+j//2*77,111,66,600,340);prop(c,'Hint').set('value',titles[j])
  for p in c.findall('properties/property[@name="Template"]'):
   if p.get('value','').lower() in [k.lower() for k in choices+['Maki']]:
    j=next((i for i,k in enumerate(names) if k.lower()==p.get('value').lower()),0)
    p.set('value',titles[j]);f=prop(c,'Font')
    for el in f:
     if el.get('name')=='Height':el.set('value','14' if j==5 else '22')
     if el.get('name')=='Color':el.set('value',str(0xffddd5cc))
for parent in [node(main,'NBG2'),node(main,'MCLayar')]:
 stage=parent.get('name')=='NBG2'
 for c in parent.findall('controls/control'):
  nm=c.get('name')
  if nm=='NoBG' or c.get('class')!='Panel':continue
  if not stage:prop(c,'Color')[:]=[]
  w,h=(1920,1080) if stage else (740,850)
  H=665 if stage else 600
  if stage and nm=='NBGLlenn':
   place(c,1000-w,0,w,h,1000,H,'0,1,1,0')
  else:
   place(c,1000-w,(H-h)//2,w,h,1000,H,'0,0,1,0')
tex('Nave',img('backgrounds/nave.png'))
decoration(node(main,'NBG2'),'Architecture','Nave',0,0,1000,665,1000,665,'1,1,1,1',True)
# Parent selects the scene. The native window state selects the wide composition.
for j,name in [(4,'NBKiana'),(8,'NBGMegumin')]:
 parent=node(main,name)
 key='Maximized'+name
 tex(key,img(f'backgrounds/{j}-full.png'))
 ET.SubElement(parent,'controls')
 decoration(parent,key,key,0,0,1920,1080,1920,1080)
 child=node(parent,key)
 binding=ET.Element('property',name='Bindings')
 ET.SubElement(binding,'link',Source='AIMPMainForm',SourcePin='Maximize',TargetPin='Visibility')
 child.find('properties').insert(0,binding)
for j,n in enumerate(names):
 key='Edition'+n
 mark=img(f'logos/{j+1}-edition.png')
 tex(key,mark)
 tex(key+'Small',resize(mark,145))
 for container,prefix,textureName,rect in [
   ('NP1','ExLibris',key,(45,70,336,170,1000,615)),
   ('Navbar','NavbarTitle',key+'Small',(52,2,145,73,250,600))]:
  decoration(node(main,container),prefix+n,textureName,*rect)
  binding=deepcopy(prop(node(main,n+'BG'),'Bindings'))
  assert binding[0].get('Source')==n
  node(main,prefix+n).find('properties').insert(0,binding)
# Keep a fixed aspect ratio for the album art and character at all window sizes.
box=node(main,'N1Rectangle')
place(box,25,317,735,266,1000,615,'1,0,0,1')
box.find('controls').remove(node(box,'N1CoverBG'))
tex('Plaque',img('textures/stage-controls.png'));link(box,'Plaque')
for n,x,y,w,h in [
 ('N1Cover',27,27,212,212),('N1Title',265,19,444,40),('N1Artist',266,61,443,30),
 ('N1Album',266,94,443,22),('N1Stereo',266,126,316,22),('N1Year',591,126,118,22),
 ('N1Start',304,201,36,36),('N1Back',265,209,23,21),('N1Next',355,209,23,21),
 ('N1Elapsed',266,159,47,21),('N1Time',657,159,52,21),
 ('N1SProgress',321,164,335,12),('N1Progres',321,157,335,24)]:
 place(node(main,n),x,y,w,h,735,266)
for sym in ['Stop','Mute']:
 strip=rgba((23,84));draw=ImageDraw.Draw(strip)
 for i,col in enumerate(['#ddd5cc','#f2ebe3','#d03846','#51494a']):
  y=10+21*i
  if sym=='Stop':draw.rectangle((7,y-4,15,y+4),col)
  else:
   draw.polygon([(3,y-2),(6,y-2),(11,y-6),(11,y+6),(6,y+2),(3,y+2)],col)
   draw.line((14,y-3,18,y+3),col);draw.line((18,y-3,14,y+3),col)
 strip.save(A/f'buttons/{sym}.png');tex(sym,strip,349)
button(box,'StopStage','acPlayerStop','Stop',391,209,735,266)
# Keep a visible seek line while AIMP computes the waveform or when none is available.
for name in ['N1Progres','N2Progress']:
 link(node(main,name),'N1SProgress')
# SDArt takes 65 px on the right. Centre Play on the whole window.
prop(node(main,'RightControl'),'Alignment').set('value','laClient')
for n,keys,slider in [
 ('RC1',['Button17','Button12','Button11','Button14','Button5'],'SliderHorizontal4'),
 ('RC2',['Button1','Back','Play','Next','Button'],'SliderHorizontal1')]:
 bar=node(main,n)
 assert prop(bar,'SizeMinimal').get('value')=='935,65'
 cy=23
 for key,dx in zip(keys,[-88,-45,0,45,88]):
  control=node(bar,key)
  w,h=map(int,prop(control,'PlaceInfo').get('Size').split(','))
  place(control,500+dx-w//2,cy-h//2,w,h,935,65,'0,1,0,0')
 button(bar,'Stop'+n,'acPlayerStop','Stop',617,cy-10,935,65,'0,1,0,0')
 button(bar,'Mute'+n,'acPlayerVolumeMute','Mute',690,22,935,65,'0,1,1,0')
 place(node(bar,slider),722,26,188,12,935,65,'0,1,1,0')
 # Both bar modes use the native player position and duration, independent of the stage settings.
 for template,x,y,w,h in [('N1Elapsed',306,42,45,20),('N1SProgress',355,45,290,14),('N1Time',649,42,45,20)]:
  c=deepcopy(node(box,template))
  c.set('name',n+template)
  if n=='RC2' and template=='N1SProgress':
   c=deepcopy(node(box,'N1Progres'))
   y,h=42,20
   prop(c,'Waveform').find("property[@name='Offsets']").set('value','1,1,1,1')
   assert h-2>=16
   c.set('name','SliderHorizontal')
   bar.find('controls').remove(node(bar,'SliderHorizontal'))
  bindings=prop(c,'Bindings')
  bindings[:]=[v for v in bindings if v.get('TargetPin')!='Visibility']
  place(c,x,y,w,h,935,65,'0,1,0,0')
  bar.find('controls').append(c)
 assert len(bar.findall('controls/control[@class="SeekBar"]'))==1
repl={}
for j,ids in enumerate([(371,296,297,295,326),(374,410,412,411,344),(377,423,425,424,347),(379,286,288,287,315),
                        (372,304,306,305,342),(375,414,416,415,345),
                        (378,431,433,432,348),(373,308,310,309,343)],1):
 stage,mainid,sd,badge,btn=ids
 repl[stage]=img(f'backgrounds/{j}-stage.png')
 repl[mainid]=img(f'backgrounds/{j}-main.png')
 q=img(f'characters/{j}-portrait.png')
 repl[sd]=fit(q,(65,65))
 repl[badge]=img(f'characters/{j}-badge.png')
 strip=rgba((111,264))
 for k in range(4):
  tile=fit(q,(111,66))
  if k==0:tile=ImageEnhance.Color(tile).enhance(.25)
  if k>0:ImageDraw.Draw(tile).rectangle((0,63,110,65),fill='#d03846')
  strip.alpha_composite(tile,(0,k*66))
 repl[btn]=strip
for i in [255,256,257,258,259,260,261,262,350,363,364,380,408]:
 _,w,h,_=texture(resources[i][2]);q=img('textures/no-cover.png')
 if i in [261,262,380,257]:q=img('backgrounds/nave.png')
 im=fit(q,(w,h))
 if i in [364,408]:
  mask=Image.new('L',(w,h));ImageDraw.Draw(mask).ellipse((0,0,w-1,h-1),255);im.putalpha(mask)
 repl[i]=im
repl[435]=img('textures/mini-panel.png')
repl[260]=fit(img('textures/no-cover.png'),(96,96))
repl[215]=Image.fromarray(np.tile(np.array(img('textures/steel.png')),(1,4,1))[:65,:1000]);ImageDraw.Draw(repl[215]).line((0,0,999,0),'#51494a')
# Eliminate unused character bitmaps from the source and build.
for i in [276,277,278,279,280,282,283,284,285,289,298,301,302,303,307,311,312,313,314,346,368,369,370,376,413,417,418,419,420,421,426,434]:
 repl[i]=rgba((50,136) if i in [312,313,314,346] else (65,65))
for path in (A/'buttons').glob('*.png'):
 if path.stem.isdigit():repl[int(path.stem)]=Image.open(path)
for i in [291,292,293,294,316,387,352,355,356,357,427,13,390,391,400,552,553,557,222,244,246,227]:
 d=resources[i][2]
 if d[24]!=3:continue
 _,w,h=struct.unpack_from('<III',d,24)
 raw=d[36:36+w*h*4] if d[16:20]==b'bits' else zlib.decompress(d[40:40+texture(d)[3]])
 im=Image.frombytes('RGBa',(w,h),raw,'raw','BGRa').convert('RGBA')
 arr=np.array(im);r,g,bl=[arr[:,:,k].astype(float) for k in range(3)]
 accent=np.maximum.reduce([r,g,bl])-np.minimum.reduce([r,g,bl])>25
 arr[accent,:3]=[208,56,70]
 arr[(~accent)&(r<80),:3]=[25,22,25];arr[(~accent)&(r>160),:3]=[221,213,204]
 if i==355:
  arr[:,:,:3]=[169,161,160]
 if i==352:
  arr[:,:,:3]=np.linspace([236,82,97],[166,25,41],h)[:,None,:]
 repl[i]=Image.fromarray(arr)
assert repl[352].tobytes()!=repl[355].tobytes()
# Contrast and transport refinements from the first AIMP playback pass.
for n in ['N1Title','N2Title','LTitle','TextDisplay5','TextDisplay3','TextDisplay52','TextDisplay11','TextDisplay42']:
 c=node(tray if n in ['TextDisplay52','TextDisplay11','TextDisplay42'] else main,n)
 if c is None:continue
 for p in prop(c,'Font'):
  if p.get('name')=='Color':p.set('value',str(0xfff2ebe3))
for n,height in [('N1Artist',24),('N1Album',20),('N1Stereo',18),('N1Year',16),('N1Title',30)]:
 for p in prop(node(main,n),'Font'):
  if p.get('name')=='Height':p.set('value',str(height))
for i in schema.findall('properties/resources/item'):
 name=i[0].get('value')
 if name in ['AnaheimY','Skin.N1Time.Font','AnaheimG']:
  for p in i[2]:
   if p.get('name')=='Color':p.set('value',str({'AnaheimY':0xffffa1a5,'Skin.N1Time.Font':0xffddd5cc,'AnaheimG':0xffbfb6b5}[name]))
for p in node(main,'ItemBackgroundColors'):
 n=p.get('name')
 if n.startswith('Playing'):val=0xe3730d19 if n!='Playing' else 0xc543080f
 elif n.startswith('Selected'):val=0xcf372f38
 elif n in ('Normal','Normal2'):val=0x49100e10
 else:continue
 p[:]=[ET.Element('property',name='Value',value=str(val))]
for p in node(main,'ItemLine2Fonts'):
 if p.get('name').startswith('Playing'):p[0].set('value','AnaheimW')
# Keep the sidebar quiet and the portrait independent from the current album.
navbar=node(main,'Navbar').find('controls')
navbar.remove(node(main,'NavbarCover'))
stagebg=img('backgrounds/nave.png')
shade=Image.new('RGBA',(250,600),(10,8,11,220));shade=Image.alpha_composite(fit(stagebg,(250,600)),shade)
shade.alpha_composite(rule(201),(24,486))
ImageDraw.Draw(shade).line((249,0,249,599),'#51494a')
tex('Arcade',shade);link(node(main,'NavBG'),'Arcade')
for n in ['N1Spectrum','N1CSpectrum']:
 place(node(main,n),776,476,204,102,1000,615,'0,0,1,1')
place(node(main,'N1Line'),35,591,715,18,1000,615,'1,0,0,1')
tex('LinePaper',Image.new('RGBA',(735,23),(15,12,15,193)))
decoration(node(main,'NP1'),'LinePaperBG','LinePaper',25,589,735,23,1000,615,'1,0,0,1',True)
node(main,'LinePaperBG').find('properties').insert(0,deepcopy(prop(node(main,'N1Line'),'Bindings')))
# Match the navigation label to the contrast of the new window glyphs.
backParent=main.find('.//control[@name="Button10"]/../..')
tex('BackPaper',Image.new('RGBA',(94,29),(15,12,15,160)))
decoration(backParent,'BackPaperBG','BackPaper',0,8,94,29,1000,665,first=True)
for i in [356,427]:
 track=rgba((10,24));d=ImageDraw.Draw(track)
 d.rectangle((1,5,8,6),'#766d6a');d.rectangle((1,17,8,18),'#d03846');repl[i]=track
for i,r in [(357,12),(358,18),(359,24),(429,18),(430,24)]:
 knob=rgba((r,r));d=ImageDraw.Draw(knob);m=r//2
 d.polygon([(m,0),(r-1,m),(m,r-1),(0,m)],'#a61929','#f2ebe3');repl[i]=knob
for i in [350,363,256,364,408]:
 q=fit(img('textures/no-cover.png'),(212,212) if i==350 else texture(resources[i][2])[1:3])
 if i in (364,408):
  mask=Image.new('L',q.size);ImageDraw.Draw(mask).ellipse((0,0,q.width-1,q.height-1),255);q.putalpha(mask)
 repl[i]=q
button(box,'StageMute','acPlayerVolumeMute','Mute',554,209,735,266)
mini=node(tray,'Tray1')
# Reuse native controls and keep the compact layout independent from the large player.
controls=mini.find('controls')
keep=['CoverArtDisplay7','TextDisplay52','TextDisplay68','Button27','Button26','Button51','Button53','Button52','Button65','SpectrumDisplay']
controls[:]=[node(mini,n) for n in keep]
for n,x,y,w,h in [
 ('CoverArtDisplay7',16,17,96,96),('TextDisplay52',131,12,270,28),
 ('TextDisplay68',132,41,270,23),('Button27',166,83,23,21),
 ('Button26',201,75,36,36),('Button51',249,83,23,21),
 ('Button53',132,84,20,20),('Button52',286,84,20,20),
 ('Button65',534,6,29,24),('SpectrumDisplay',18,115,91,16)]:
 place(node(mini,n),x,y,w,h,568,144)
for n in ['N1SProgress','N1Elapsed','N1Time']:
 c=deepcopy(node(box,n));c.set('name','Mini'+n);controls.append(c)
 for l in list(prop(c,'Bindings')):
  if l.get('TargetPin')=='Visibility':prop(c,'Bindings').remove(l)
 place(c,*{'N1SProgress':(177,120,193,12),'N1Elapsed':(132,115,42,21),'N1Time':(373,115,42,21)}[n],568,144)
for parent,n,x,y,W,H,w in [(mini,'MiniVolume',329,87,568,144,82),(box,'StageVolume',584,213,735,266,122)]:
 control=deepcopy(node(main,'SliderHorizontal4'));control.set('name',n);place(control,x,y,w,12,W,H);parent.find('controls').append(control)
for n,height,color in [('TextDisplay52',22,0xfff2ebe3),('TextDisplay68',17,0xffbfb6b5)]:
 for p in prop(node(mini,n),'Font'):
  if p.get('name')=='Color':p.set('value',str(color))
  if p.get('name')=='Height':p.set('value',str(height))
  if p.get('name')=='Style':p.set('value','')
repl[243]=rgba((19,68))
for i,col in enumerate(['#ddd5cc','#f2ebe3','#d03846','#51494a']):
 ImageDraw.Draw(repl[243]).line([(4,11+i*17),(9,6+i*17),(14,11+i*17)],col,2)

about=trees['AboutFrame']
credits=node(about,'LayoutContainer6').find('controls')
credits.remove(node(about,'Panel20'))
for idx in (84,85,87):credits.remove(node(about,'TextDisplay'+str(idx)))
# One centred title avoids truncating the two halves independently on font fallback.
for idx,text,y,height,size,color in [
 (15,'SOUNDMax V6',14,41,40,0xfff2ebe3),
 (16,'Lux in Tenebris',55,28,26,0xffec5261),
 (18,'Edition',105,20,16,0xffa9a1a0),
 (79,'er1nz   ·   AIMP 5.40',126,23,19,0xfff2ebe3),
 (81,'Original SoundMax by Desonime',166,23,19,0xfff2ebe3),
 (86,'V2 adaptation by Turokirill',190,21,17,0xffddd5cc),
 (80,'Desonime.blogspot.com',214,19,16,0xffa9a1a0),
 (82,'Facebook.com/AnimeGirlsIND',233,19,16,0xffa9a1a0),
 (19,'Artwork',275,20,16,0xffa9a1a0),
 (83,'Rib:y(uhki)',296,23,19,0xfff2ebe3),
 (77,'Imperial Circus Dead Decadence',325,21,17,0xffddd5cc),
 (78,'Vermillion-D Alice Syndrome',347,21,17,0xffddd5cc)]:
 c=node(about,'TextDisplay'+str(idx))
 prop(c,'Template').set('value',text)
 place(c,55,y,490,height,600,400)
 if prop(c,'Alignment') is None:ET.SubElement(c.find('properties'),'property',name='Alignment',value='taCenter')
 for f in prop(c,'Font'):
  if f.get('name')=='Height':f.set('value',str(size))
  if f.get('name')=='Color':f.set('value',str(color))
  if f.get('name')=='Style' and idx not in (79,81,83):f.set('value','')
ornament=rule(255)
tex('CreditsRule',ornament)
decoration(node(about,'LayoutContainer6'),'CreditsRule','CreditsRule',172,83,255,ornament.height,600,400)

# Dim the live album background only. The thumbnail and captions draw above this panel.
info=node(trees['QFI'],'QFIShortBG')
paper=Image.new('RGBA',(398,130),(10,8,11,190))
shade=np.interp(np.arange(398),[0,85,125,397],[136,150,194,194]).astype('uint8')
paper.putalpha(Image.fromarray(np.tile(shade,(130,1))))
tex('InfoShade',paper)
link(node(info,'Panel3'),'InfoShade')
prop(node(info,'TextDisplay55'),'Font').find("property[@name='Color']").set('value',str(0xfff2ebe3))
# Mark buttons use AIMP's own playing-file actions.
gem=rgba((23,84));draw=ImageDraw.Draw(gem)
for i,col in enumerate(['#a9a1a0','#ec5261','#d03846','#51494a']):
 y=i*21+10;draw.polygon([(11,y-6),(15,y),(11,y+6),(7,y)],fill=col if i in (1,2) else None,outline=col)
gem.save(A/'buttons/Mark.png');tex('Mark',gem,349)
for i in range(1,6):
 button(box,'LuxMark'+str(i),'acPlayableFileSetMark'+str(i),'Mark',410+23*i,209,735,266)
 c=node(box,'LuxMark'+str(i));ET.SubElement(c.find('properties'),'property',name='Hint',value=str(i)+' / 5')
for parent,W,H in [(mini,568,144),(box,735,266)]:
 occupied=[]
 for c in parent.findall('controls/control'):
  pi=prop(c,'PlaceInfo');x,y=map(int,pi.get('margins').split(',')[:2]);w,h=map(int,pi.get('Size').split(','))
  assert 0<=x<=W-w and 0<=y<=H-h,c.get('name')
  if c.get('name')=='N1Progres':continue # alternate waveform and line share the seek area
  for left,top,right,bottom,label in occupied:
   assert x+w<=left or x>=right or y+h<=top or y>=bottom,(label,c.get('name'))
  occupied.append((x,y,x+w,y+h,c.get('name')))
raws=[]
for i,(name,typ,d) in enumerate(resources):
 if typ==4:continue
 if typ==3:d=ET.tostring(trees[name],encoding='utf-8',xml_declaration=True)
 if typ==6:
  s=d.decode('utf-16').replace('Файфу','Сцена').replace('Спектрограмма в панели упрпавления','Спектр панели').replace('Спектограмма','Спектр').replace('Другое','Оформление').replace('Waifu','Scene')
  d=s.encode('utf-16')
 if i in repl:d=pack(d,repl[i])
 raws.append((name,typ,d))
raws+=extra
title='SOUNDMax V6 — Lux in Tenebris'
head=b[:13]+string(title)+string('er1nz')+string('Original SoundMax by Desonime • Artwork by Rib:y(uhki) • SoundMax V2 adaptation by Turokirill')+b'\x01'
preview=fit(img('backgrounds/1-wide.png'),(120,90));preview.alpha_composite(resize(img('logos/ICDD.png'),69),(4,53))
head+=b[278:332]+preview.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes('raw','BGRA')
out=bytearray(head+struct.pack('<I',len(raws)))
for n,t,d in raws:out.extend(string(n)+struct.pack('<IB',len(d),t)+d)
# ACL.Hashes.pas TACLHashCRC32, non-reflected, initial and final values zero.
def crc(data):
 flip=bytes(int(f'{n:08b}'[::-1],2) for n in range(256))
 value=zlib.crc32(data.translate(flip),0xffffffff)^0xffffffff
 return int(f'{value:032b}'[::-1],2)
assert crc(b[13:])==int.from_bytes(b[9:13],'little')
out[9:13]=struct.pack('<I',crc(out[13:]))
Path('source/Lux.acs5proj').write_bytes(out)
print(len(raws),len(out),sha256(out).hexdigest())
