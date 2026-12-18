"""An original copperplate-style dial and river skyline. Decorative, not calibrated."""
import math as m
import random
from pathlib import Path
rng=random.Random(421)
R=rng.uniform
tan,sin,cos,rad=m.tan,m.sin,m.cos,m.radians
art=[]
emit=art.append
ink='#503822'; metal='#cb9451'; gilt='#f7d796'
def line(x,y,X,Y,w=.85,c=ink,opacity=1):
    emit(f'<path d="M{x:.1f} {y:.1f}L{X:.1f} {Y:.1f}" stroke="{c}" opacity="{opacity:.2f}" stroke-width="{w:.2f}"/>')
def path(d,c='none',s=ink,w=1):
    emit(f'<path d="{d}" fill="{c}" stroke="{s}" stroke-width="{w}"/>')
def oval(x,y,a,b,c='none',s=ink,w=1):
    emit(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{c}" stroke="{s}" stroke-width="{w}"/>')
def dot(x,y,r,c): oval(round(x,2),round(y,2),r,r,c,'none',0)
def star(x,y,s,c):
    emit(f'<path transform="translate({x} {y})scale({s})" d="M0 -1Q.09 -.09 .72 0Q.09 .09 0 1Q-.09 .09 -.72 0Q-.09 -.09 0 -1" fill="{c}"/>')
emit("""<svg xmlns="http://www.w3.org/2000/svg" width="760" height="540" viewBox="0 0 760 540">
<defs>
<linearGradient id="brass"><stop stop-color="#805121"/><stop offset=".09" stop-color="#f4cb82"/><stop offset=".21" stop-color="#ac702e"/><stop offset=".46" stop-color="#74481c"/><stop offset=".62" stop-color="#a4692c"/><stop offset=".84" stop-color="#ecc582"/><stop offset="1" stop-color="#845025"/></linearGradient>
<linearGradient id="top" x1="0" x2=".9" y1="1" y2="0"><stop stop-color="#b57934"/><stop offset=".38" stop-color="#efc47d"/><stop offset="1" stop-color="#fff1c2"/></linearGradient>
<linearGradient id="light" x1="0" x2=".33" y1="1" y2="0"><stop stop-color="#573415"/><stop offset="1" stop-color="#dc9c42"/></linearGradient>
<linearGradient id="sun" x2="0" y2="1"><stop stop-color="#f5bf64"/><stop offset="1" stop-color="#e8832a"/></linearGradient>
<linearGradient id="edge"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".19" stop-color="#fff"/><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="fade"><rect width="760" height="540" fill="url(#edge)"/></mask>
<radialGradient id="glow"><stop stop-color="#ffc560" stop-opacity=".29"/><stop offset="1" stop-color="#ffd391" stop-opacity="0"/></radialGradient>
<pattern id="h" width="3" height="2" patternUnits="userSpaceOnUse"><path d="M0 0L3 2" stroke="#492914" stroke-width=".75"/></pattern>
<filter id="grain" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".64" numOctaves="3" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
</defs>""")
# Celestial paths, solar rays, and registration marks
emit('<g mask="url(#fade)">')
oval(508,156,270,160,'url(#glow)','none',0)
for x,y,r,w,d in [(404,291,257,.8,''),(404,291,249,.6,'2 5'),(374,413,326,.75,''),(427,380,310,.75,'3 6')]:
    emit(f'<path d="M{x-r} {y}a{r} {r} 0 0 1 {2*r} 0" fill="none" stroke="#b68a50" stroke-dasharray="{d or "none"}" stroke-width="{w}"/>')
for a in range(194,352):
    f=rad(a)
    r=256-(11 if a%10==0 else 6 if a%5==0 else 3)
    line(404+257*cos(f),291+257*sin(f),404+r*cos(f),291+r*sin(f),.85,'#ad8349',.85)
for i in range(12):
    f=rad(200+12*i)
    x,y=404+269*cos(f),291+269*sin(f)
    if i%2==0: star(x,y,4,'#ae7f46')
    else: dot(x,y,1.6,'#a57740')
path('M64 231Q333 -7 712 192','none','#b88540',.8)
path('M101 66Q334 294 720 82','none','#c69c62',.7)
for i in range(66):
    x,y=R(94,707),R(38,233)
    if i%7==2: star(x,y,R(4,7),'#b5813a')
    else: dot(x,y,round(R(.5,1.6),1),'#bc8c4c')
for x,y,s in [(229,99,11),(382,35,8),(602,148,12),(135,207,6),(658,89,7)]:star(x,y,s,'#a66727')
sx,sy=516,145
for i in range(132):
    a=rad(i*360/132)
    r=R(52,62) if i%3 else R(77,101)
    line(sx+46*cos(a),sy+46*sin(a),sx+r*cos(a),sy+r*sin(a),.7 if i%3 else 1,'#d39644',.75)
dot(sx,sy,40,'url(#sun)')
oval(sx,sy,43,43,'none','#e3a047',1)
for y in range(0,39,3):
    dx=(40**2-y*y)**.5
    line(sx-dx,sy+y,sx+dx,sy+y,.7,'#ffe6ac',.6)
# Distant riverbank
for level in range(3):
    points=[]
    for x in range(0,770,7):
        y=223+level*22+13*sin(x/34+level)+7*sin(x/12+level)+R(-3,3)
        points.append(f'{x} {y:.1f}')
    path('M0 305L'+' '.join(points)+'L760 305Z',['#f0dfbf','#ead1a5','#dbb987'][level],'none',0)
def temple(x,y,s,style):
    emit(f'<g transform="translate({x} {y}) scale({s})" fill="#bb8c58" stroke="#966538" stroke-width=".8">')
    if style:
        path('M-22 0 Q-5 -26 -2 -62H2 Q5 -26 22 0Z','#dcb078','#976638')
        for i in range(1,12):
            b=3+18*(1-i/13)**1.9
            line(-b,-5*i,b,-5*i,2,'#a5713a')
        for i in range(-18,20,6):path(f'M{i} 0Q{i*.43} -26 0 -60','none','#87562c',.65)
        y=-62
    else:
        path('M-20 0 Q-22 -14 0 -27Q22 -14 20 0Z','#c49254','#955b2a')
        for b in [-14,-9,0,9,14]:path(f'M{b} 0Q{b} -14 0 -27','none','#916134',1)
        y=-27
    for j,r in enumerate([5,3,2]):oval(0,y-2*j,r,1,'#985b2e','#855526',.7)
    line(0,y,0,y-23,1.3,'#85481f')
    if style:path(f'M0 {y-23}q-10 -1 -21 -6l5 6 -4 2 20 5z','#b65122','none',0)
    for i in range(4):line(-22-i,i*2,22+i,i*2,1.4,'#71431f')
    emit('<rect x="-22" y="7" width="44" height="54"/>')
    for i in range(-16,17,8):path(f'M{i-2} 26v-11l2 -4 2 4v11Z','#714420','#704720',.45)
    emit('</g>')
emit('<g opacity=".78">')
for x,y,s,t in [(118,273,.61,1),(155,261,.73,1),(181,268,.52,0),(212,250,1.23,1),(242,262,.71,1),(272,268,.52,1),(284,264,.41,0),(543,264,.7,0),(587,257,1.15,1),(612,257,.68,1),(656,252,.94,0),(692,267,.57,1)]:
    temple(x,y,s,t)
for x in range(6,753,13):
    y=rng.randrange(266,292)
    emit(f'<path d="M{x} 302V{y}h21v{302-y}" fill="#be905b" stroke="#966137" stroke-width=".7"/>')
    for j in range(3):line(x+j*6+2,y+4,x+j*6+2,y+10,2.6,'#714121')
    line(x-2,y-1,x+24,y-1,1.65,'#74431c')
for j in range(5):line(5,294+j*3,754,294+j*3,2,'#87542d')
emit('</g>')
for i in range(290):
    x=R(5,738);y=R(309,408)
    line(x,y,x+R(3,68),y,R(.45,1.6),'#b18348',.78-(y-309)*.006)
# Crosshatched ground
for j in range(400):
    t=R(0,m.tau);r=R(.64,1.0)
    x=355+302*r*cos(t);y=435+65*r*sin(t)
    line(x-9,y,x+R(3,40),y,R(.55,1.25),'#79522c',R(.17,.5))
emit('</g>')
# Brass equatorial scale drawn as nested projected circles
x=370
for y,a,b,depth in [(405,241,76,10),(388,223,72,14),(372,251,81,14),(356,260,87,11)]:
    path(f'M{x-a} {y}v{depth}a{a} {b} 0 0 0 {a*2} 0v-{depth}Z','url(#brass)',ink,2)
    for k in range(175):
        u=rad(k+3)
        X=x+a*cos(u);Y=y+b*sin(u)
        line(X,Y-2,X,Y+depth-1.2,.75 if k%3 else 1.4,ink,.64)
    for n in [1,depth-2]:
        path(f'M{x-a} {y+n}a{a} {b} 0 0 0 {2*a} 0','none',gilt,.9)
    oval(x,y,a,b,'url(#top)',ink,1.6)
y=356
def el(r):return x+r*cos(t),y+r*.3346*sin(t)
for a in [256,250,245,226,220,194,190,184,152,149,98,95,68,39,32,19]:
    oval(x,y,a,round(a*.3346,2),'none',ink,1.5 if a in [226,184,149] else .9)
for n in range(360):
    t=rad(n)
    line(*el(244),*el(226 if n%5==0 else 236),1.45 if n%5==0 else .72)
    if n%15==0:line(*el(33),*el(225),.9)
    if n%3==0:line(*el(153),*el(160),.8)
    if n%15==0:
        a,b=el(205)
        emit(f'<text transform="translate({a:.1f} {b:.1f})scale(1 .68) rotate({n-90})" fill="{ink}" font-family="serif" font-size="17" text-anchor="middle" dominant-baseline="middle">{(n//15+6)%12 or 12}</text>')
    if n%45==0:
        l,r=el(148)
        for d,k in [(-1,ink),(1,gilt)]:
            t=rad(n+11*d);a,b=el(43)
            path(f'M{x} {y}L{a:.1f} {b:.1f} {l:.1f} {r:.1f}Z',k,ink,.7)
for a in [3,173,298]:
    t=rad(a);X,Y=el(234);oval(X,Y,6,3,'url(#brass)',ink,1);line(X-4,Y+1,X+3,Y-1)
# Shadow, triangular gnomon and the engraved scales on its face
path('M340 346L126 381 419 371 530 336Z','#603717bb','none',0)
path('M284 355L339 340 522 331 534 338 327 375Z','url(#brass)',ink,1.8)
path('M290 354L343 116 353 116 526 336 325 370Z','url(#top)',ink,2)
path('M290 354L343 116 326 370Z','url(#light)',ink,1.6)
path('M326 370L343 116 517 338Z','#bf7f36',ink,1)
path('M326 370L343 116 517 338Z','url(#h)',ink,1)
path('M338 354L351 149 492 329Z','url(#light)',ink,1.6)
path('M351 149L492 329 338 354Q414 294 351 149Z','url(#top)',ink,1.2)
for i in range(36):
    line(344+i*.31,350-i*5.23,348+i*.31+(6 if i%5==0 else 0),349-i*5.23,.85,gilt)
for i in range(50):
    a=i/50
    line(343+174*a,116+222*a,341+174*a,120+222*a,1.1,ink)
for j in [8,12,17,22]:path(f'M{353+j} {170+j}Q{413+j} 287 {350+j} 347','none',ink,.72)
for j in range(28):
    a=j/28
    X=365+110*a;Y=174+144*a
    line(X,Y,X-4,Y+4,1,ink)
for a,b in [(333,360),(498,333),(349,138)]:dot(a,b,3.2,ink);dot(a-1,b-1,1.3,gilt)
emit('<path d="M344 116L516 145" stroke="#ce8124" stroke-dasharray="5 4"/><circle cx="344" cy="116" r="3" fill="#85441e"/>')
emit('</svg>')
Path('dist/dial.svg').write_text(''.join(art))
