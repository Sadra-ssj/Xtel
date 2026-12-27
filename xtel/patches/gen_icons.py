import zlib,struct,pathlib as P
R=P.Path('TMessagesProj/src/main/res')
PINK=(233,30,120,255);WHITE=(255,255,255,255)
def tl_petal():
 P0=(21.0,43.0);P1=(21.0,21.0);P2=(43.0,21.0)
 pts=[]
 for t in (0,0.25,0.5,0.75,1.0):
  x=(1-t)**2*P0[0]+2*(1-t)*t*P1[0]+t**2*P2[0]
  y=(1-t)**2*P0[1]+2*(1-t)*t*P1[1]+t**2*P2[1]
  pts.append((x,y))
 pts.append((52.0,52.0))
 return pts
def rot90(poly):return[(54-(y-54),54+(x-54)) for x,y in poly]
TL=tl_petal();TR=rot90(TL);BR=rot90(TR);BL=rot90(BR)
PETALS=[TL,TR,BR,BL]
def bbox(poly):
 xs=[p[0] for p in poly];ys=[p[1] for p in poly]
 return(min(xs),min(ys),max(xs),max(ys))
PB=[(p,bbox(p)) for p in PETALS]
def pip(x,y,poly):
 n=len(poly);inside=False;j=n-1
 for i in range(n):
  xi,yi=poly[i];xj,yj=poly[j]
  if((yi>y)!=(yj>y))and(x<(xj-xi)*(y-yi)/(yj-yi+1e-12)+xi):inside=not inside
  j=i
 return inside
def ink(x,y):
 for p,(bx0,by0,bx1,by1) in PB:
  if x<bx0 or x>bx1 or y<by0 or y>by1:continue
  if pip(x,y,p):return True
 return False
def in_rsq(x,y,r):
 if x<0 or x>108 or y<0 or y>108:return False
 if r<=x<=108-r and r<=y<=108-r:return True
 cx=min(max(x,r),108-r);cy=min(max(y,r),108-r)
 return(x-cx)**2+(y-cy)**2<=r*r
def in_circ(x,y):return(x-54)**2+(y-54)**2<=54*54
def px_factory(bg):
 def f(u,v):
  x,y=u*108,v*108
  if not bg(x,y):return(0,0,0,0)
  return WHITE if ink(x,y) else PINK
 return f
def png(w,h,fn):
 rows=bytearray()
 for py in range(h):
  rows.append(0)
  for px in range(w):
   r=g=b=a=0
   for dy in (0,1):
    for dx in (0,1):
     c=fn((px+(dx+.5)/2)/w,(py+(dy+.5)/2)/h)
     r+=c[0];g+=c[1];b+=c[2];a+=c[3]
   rows.extend((r//4,g//4,b//4,a//4))
 def ch(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+ch(b'IDAT',zlib.compress(bytes(rows),9))+ch(b'IEND',b'')
sq=px_factory(lambda x,y:in_rsq(x,y,18))
rd=px_factory(in_circ)
for d,siz in [('mdpi',48),('hdpi',72),('xhdpi',96),('xxhdpi',144),('xxxhdpi',192)]:
 p=R/('mipmap-'+d);p.mkdir(parents=True,exist_ok=True)
 (p/'ic_launcher.png').write_bytes(png(siz,siz,sq))
 (p/'ic_launcher_round.png').write_bytes(png(siz,siz,rd))
d=R/'drawable';d.mkdir(parents=True,exist_ok=True)
parts=[]
for poly in PETALS:
 s=f"M{poly[0][0]:.1f},{poly[0][1]:.1f}"
 for pt in poly[1:]:s+=f" L{pt[0]:.1f},{pt[1]:.1f}"
 s+=" Z";parts.append(s)
path=" ".join(parts)
fg='<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108"><path android:fillColor="#FFFFFF" android:pathData="'+path+'"/></vector>\n'
(d/'ic_xtel_fg.xml').write_text(fg)
assert(R/'mipmap-mdpi/ic_launcher.png').read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
assert(R/'mipmap-xxxhdpi/ic_launcher.png').stat().st_size>500
assert 'M21.0,43.0' in (d/'ic_xtel_fg.xml').read_text()
print('ICON_V3_OK')
