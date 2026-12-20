import re,struct,zlib
from pathlib import Path
b=Path('references/Desonime/Soundmax v2 rus.acs5proj').read_bytes()
i=43536
resources=[]
for k in range(606):
 l=int.from_bytes(b[i:i+2],'little');i+=2;name=b[i:i+l*2].decode('utf-16le');i+=l*2
 s=int.from_bytes(b[i:i+4],'little');i+=4
 typ=b[i];i+=1
 d=b[i:i+s];i+=s
 resources.append((name,typ,d))
assert i == len(b)
def texture(d):
 assert d[16:20]==b'bitz'
 mode,w,h,size=struct.unpack_from('<IIII',d,24)
 return mode,w,h,size
if __name__=='__main__':
 for k,(name,typ,d) in enumerate(resources):
  if typ in [2,3]:Path('.lab/'+name+'.xml').write_bytes(d)
  if typ!=1 or d[16:20]==b'bitz':print(k,name,typ,texture(d)[:3] if typ==1 else len(d))
