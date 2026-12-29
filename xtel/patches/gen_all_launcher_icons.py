#!/usr/bin/env python3
"""Generate all Xtel launcher and status-bar notification icons from approved reference geometry."""
import pathlib, struct, zlib
ROOT=pathlib.Path("TMessagesProj/src/main/res")
STANDALONE=pathlib.Path("TMessagesProj_AppStandalone/src/main/res")
WHITE=(255,255,255,255)
DENSITIES={"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}
NOTIFICATION_DENSITIES={"mdpi":24,"hdpi":36,"xhdpi":48,"xxhdpi":72,"xxxhdpi":96}
POLYS=[
[(122,96),(120,98),(120,103),(128,114),(294,296),(300,301),(304,301),(304,276),(303,281),(301,277),(291,157),(289,150),(265,140),(261,140),(241,132),(212,124),(192,116),(157,106),(136,98)],
[(484,96),(477,96),(318,148),(315,154),(310,222),(308,230),(306,267),(304,276),(304,301),(307,300),(454,140),(454,138),(482,109),(486,102)],
[(304,308),(300,308),(294,313),(259,353),(121,503),(120,511),(122,513),(135,511),(150,505),(154,505),(198,491),(200,489),(210,487),(237,478),(239,476),(240,477),(255,471),(285,462),(289,459),(291,453),(290,450),(295,406),(300,337),(303,328),(304,332)],
[(304,308),(304,332),(308,363),(308,377),(313,423),(312,425),(315,455),(317,459),(326,464),(327,463),(359,475),(452,504),(454,506),(455,505),(477,513),(484,513),(486,508),(482,500),(313,315)]]
def inside(x,y,p):
 hit=False;j=len(p)-1
 for i,(xi,yi) in enumerate(p):
  xj,yj=p[j]
  if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi+1e-12)+xi:hit=not hit
  j=i
 return hit
def icon_pixel(x,y,circle=False):
 if not(0<=x<=609 and 0<=y<=609):return(0,0,0,0)
 if circle:
  if (x-304.5)**2+(y-304.5)**2>304.5**2:return(0,0,0,0)
 else:
  r=47;cx=min(max(x,r),609-r);cy=min(max(y,r),609-r)
  if (x-cx)**2+(y-cy)**2>r*r:return(0,0,0,0)
 return WHITE if any(inside(x,y,p) for p in POLYS) else (233,30,120,255)
def glyph_pixel(x,y,size):
 scale=(size*0.82)/417.0
 ox=304.5+(x-size/2)/scale;oy=304.5+(y-size/2)/scale
 return WHITE if any(inside(ox,oy,p) for p in POLYS) else (0,0,0,0)
def encode_png(size,sampler):
 rows=bytearray()
 for py in range(size):
  rows.append(0)
  for px in range(size):
   rgba=[0,0,0,0]
   for dy in(.25,.75):
    for dx in(.25,.75):
     c=sampler(px+dx,py+dy)
     for k in range(4):rgba[k]+=c[k]
   rows.extend(v//4 for v in rgba)
 def chunk(kind,data):return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",size,size,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(bytes(rows),9))+chunk(b"IEND",b"")
def png(size,circle=False):return encode_png(size,lambda x,y:icon_pixel(x*609/size,y*609/size,circle))
def notification_png(size):return encode_png(size,lambda x,y:glyph_pixel(x,y,size))
def vector_xml():
 commands=[]
 for poly in POLYS:
  points=[(54+(x-304.5)*.15,54+(y-304.5)*.15) for x,y in poly]
  commands.append("M"+" L".join(f"{x:.2f},{y:.2f}" for x,y in points)+" Z")
 lines=['<?xml version="1.0" encoding="utf-8"?>','<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">']
 lines.extend(f'<path android:fillColor="#FFFFFFFF" android:pathData="{p}"/>' for p in commands)
 lines.append("</vector>")
 return "\n".join(lines)+"\n"
def write_adaptive(res,names):
 folder=res/"mipmap-anydpi-v26";folder.mkdir(parents=True,exist_ok=True)
 xml='''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
 <background android:drawable="@color/xtel_icon_background"/>
 <foreground android:drawable="@drawable/ic_xtel_fg"/>
 <monochrome android:drawable="@drawable/xtel_icon_monochrome"/>
</adaptive-icon>
'''
 for name in names:(folder/f"{name}.xml").write_text(xml,encoding="utf-8")
def generate(res,standalone=False):
 suffix="_sa" if standalone else ""
 names=[f"ic_launcher{suffix}"]+[f"icon_{i}_launcher{suffix}" for i in range(2,7)]
 for density,size in DENSITIES.items():
  folder=res/f"mipmap-{density}";folder.mkdir(parents=True,exist_ok=True)
  square=png(size,False);round_png=png(size,True)
  for name in names:
   (folder/f"{name}.png").write_bytes(square)
   (folder/f"{name.replace('_launcher','_launcher_round')}.png").write_bytes(round_png)
 drawable=res/"drawable";drawable.mkdir(parents=True,exist_ok=True)
 vector=vector_xml()
 (drawable/"ic_xtel_fg.xml").write_text(vector,encoding="utf-8")
 (drawable/"xtel_icon_monochrome.xml").write_text(vector,encoding="utf-8")
 (drawable/"xtel_notification_icon.xml").write_text(vector,encoding="utf-8")
 write_adaptive(res,names+[n.replace("_launcher","_launcher_round") for n in names])
 if not standalone:
  values=res/"values";values.mkdir(parents=True,exist_ok=True)
  (values/"xtel_icon_colors.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n<resources><color name="xtel_icon_background">#E91E78</color></resources>\n',encoding="utf-8")
  for density,size in NOTIFICATION_DENSITIES.items():
   folder=res/f"drawable-{density}";folder.mkdir(parents=True,exist_ok=True)
   (folder/"notification.png").write_bytes(notification_png(size))
 print("XTEL_ICON_FLAVOR_OK","standalone" if standalone else "main")
generate(ROOT,False)
generate(STANDALONE,True)
print("XTEL_ALL_LAUNCHER_AND_NOTIFICATION_ICONS_OK")
