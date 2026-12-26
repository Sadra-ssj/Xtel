import zlib,struct,pathlib as P
R=P.Path('TMessagesProj/src/main/res')
PINK=(233,30,120,255);WHITE=(255,255,255,255)
TR=[[(.16,.30),(.30,.16),(.485,.485)],[(.70,.16),(.84,.30),(.515,.485)],[(.16,.70),(.30,.84),(.485,.515)],[(.70,.84),(.84,.70),(.515,.515)]]
def s(p,q,r):return (p[0]-r[0])*(q[1]-r[1])-(q[0]-r[0])*(p[1]-r[1])
def tri(x,y,a,b,c):
 d1=s((x,y),a,b);d2=s((x,y),b,c);d3=s((x,y),c,a)
 return not((d1<0 or d2<0 or d3<0) and (d1>0 or d2>0 or d3>0))
def ink(x,y):return any(tri(x,y,t[0],t[1],t[2]) for t in TR)
def png(w,h,fn):
 rows=bytearray()
 for y in range(h):
  rows.append(0)
  for x in range(w):
   r=g=b=a=0
   for dy in (0,1):
    for dx in (0,1):
     c=fn((x+(dx+.5)/2)/w,(y+(dy+.5)/2)/h)
     r+=c[0];g+=c[1];b+=c[2];a+=c[3]
   rows.extend((r//4,g//4,b//4,a//4))
 def ch(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+ch(b'IDAT',zlib.compress(bytes(rows),9))+ch(b'IEND',b'')
def sq(u,v):return WHITE if ink(u,v) else PINK
def rd(u,v):
 if (u-.5)**2+(v-.5)**2>.25:return (0,0,0,0)
 return WHITE if ink(u,v) else PINK
for d,siz in [('mdpi',48),('hdpi',72),('xhdpi',96),('xxhdpi',144),('xxxhdpi',192)]:
 p=R/('mipmap-'+d);p.mkdir(parents=True,exist_ok=True)
 (p/'ic_launcher.png').write_bytes(png(siz,siz,sq))
 (p/'ic_launcher_round.png').write_bytes(png(siz,siz,rd))
assert (R/'mipmap-mdpi/ic_launcher.png').read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
print('ICONS_OK')
