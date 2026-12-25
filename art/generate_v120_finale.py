"""Chapter I finale: shared space, natural objects, same hand-painted vector workflow."""
from pathlib import Path
import tempfile,subprocess,math
from PIL import Image
import generate_v110_backrooms as B
import generate_v112_spatial as L
BASE=Path(__file__).resolve().parent
def emit(P,name,x=0,y=0,k=1):
    vb=f'{x-360/k} {y} {1720/k} {560/k}'
    with tempfile.TemporaryDirectory() as td:
        s=Path(td)/'s.svg'; p=Path(td)/'s.png'
        s.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1720" height="560" viewBox="{vb}">'+''.join(P[1:])+'</svg>')
        subprocess.run(['inkscape',str(s),'--export-filename='+str(p)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        im=Image.open(p).convert('RGB')
        im.crop((360,0,1360,560)).save(BASE/f'{name}.jpg',quality=89,optimize=True)
        for side,box in [('left',(0,0,360,560)),('right',(1360,0,1720,560))]:
            im.crop(box).save(BASE.parent/'assets'/'margins'/f'{name}-{side}.jpg',quality=85,optimize=True)
    print(name,flush=True)
def txt(x,y,t,size=12,c='#625342'):
    B.P.append(f'<text x="{x}" y="{y}" font-family="Noto Serif CJK SC, serif" font-size="{size}" fill="{c}">{t}</text>')
def rainhall(_):
    B.path('M848 151H988V398H848Z','#343932','#9d8060',2)
    B.path('M848 151L875 168V378L848 398Z','#5b4937')
    B.path('M988 151L967 168V378L988 398Z','#65503b')
    B.path('M875 168H967V378H875Z','#636155')
    B.path('M879 180Q919 185 964 180V375Q921 364 879 375Z','#788179','#434b48',1.5)
    for x in range(885,960,12):B.line(f'M{x} 183Q{x-6} 273 {x+2} 370','#4d5955',1.4,.75)
    B.path('M842 398H995L1004 410H830Z','#a28b6b','#5f5142',1.5)
    B.grounded_shadow(770,449,59)
    for x,y,h in [(713,350,89),(801,345,82),(731,368,90),(819,361,83)]:
        B.path(f'M{x} {y}h9v{h}h-7Z','#6b503b','#4a3c30',1)
    B.woodface('M698 333L800 320L831 343L725 359Z',(698,320,831,359),200,'#9b7952')
    B.path('M725 359L831 343V357L725 374Z','#765337','#493b32',1)
    B.path('M744 335L795 328L815 342L764 350Z','#c6b59b','#837561',1)
    B.line('M744 335L777 340L795 328','#927e63',1)
    B.ellipse(779,340,5,3.2,'#7d4942','#5c3f35',.8)
    for x,y,s,a in [(720,416,.67,-25),(742,442,.78,-20),(752,465,.81,-24)]:
        B.trace_shoe(x,y,s,a,wide=True)
    emit(B.P,'c1_rainhall',260,54,1.35)
B.emit=rainhall;B.clock('rain')
def room(variant,truth=False):
    B.room_base(1218,floor_vp=(500,225));B.path('M-360 0H1360V560H-360Z','#364d55',op=.27)
    B.path('M110 402V112H253V402Z','#584532','#a28665',4)
    B.rect(121,124,120,270,'#566264');B.path('M122 320H241V395H122Z','#745b44')
    B.path('M143 154Q143 142 163 142Q183 142 183 154V319H143Z','#77583e','#49392b',1)
    B.ellipse(163,176,15,15,'#d0c3a0','#69543d',2);B.line('M163 176v-11M163 176h-9','#42392b',2)
    B.path('M106 401H259L267 418H95Z','#a28b71','#5e4c3d',2)
    # Low fitted storage and shelf are naturally part of this little study.
    B.woodface('M821 290H984L1007 313H804Z',(804,290,1007,313),260,'#9c8058')
    B.path('M804 313H1007V405H804Z','#715439','#4b392e',2)
    B.line('M903 320V399','#523d2c',2)
    B.ellipse(892,352,3,4,'#c3a66e');B.ellipse(914,352,3,4,'#c3a66e')
    B.path('M823 227H982V236H823Z','#806449','#4e3f30',1.4)
    for x,h,w in [(835,44,18),(856,33,14),(874,39,20),(898,30,16)]:
        B.path(f'M{x} {227-h}h{w}v{h}h-{w}Z','#786a55','#4f4536',1.2)
        B.line(f'M{x+3} {227-h+5}v{h-10}','#aa936a',1)
    B.rect(330,85,450,15,'#64503b','#402f26',2)
    for x,y,h in [(365,335,139),(718,335,139),(342,392,133),(742,392,130)]:
        B.path(f'M{x} {y}h13v{h}h-9Z','#76563a','#42362c',2)
    B.woodface('M365 328H713L773 388H314Z',(314,328,773,388),850,'#9f8057')
    B.path('M314 388H773V409H314Z','#735239','#4b3b2c',2)
    B.line('M321 390H765','#ba986a',2,.7)
    B.ellipse(399,351,39,10,'#4b3a2c',op=.4)
    B.path('M381 346Q398 353 416 346L410 337H387Z','#ad915d','#584b37',1.5)
    B.path('M390 335Q383 314 383 292L388 270L389 252H405L406 270L412 292Q412 314 405 335Z','#84988d','#82704d',1.8);B.line('M391 260Q387 298 393 331','#c8c8a9',1.8,.67);B.ellipse(397,334,8,3,'#63533c')
    B.path('M391 334H405L412 346H384Z','#ad925c','#5e4f37',1)
    B.path('M477 342L635 335L674 374L498 385Z','#cbbb9a','#74634c',1.5)
    B.line('M498 350L629 345M503 359L644 351M507 367L648 360','#887b65',1,.66)
    if variant=='revealed' or truth:
        txt(519,360,'送别 · 已确认',12,'#574b43');txt(523,375,'勿待',12,'#574b43')
        B.path('M464 343L478 339L491 350L475 354Z','#6693a1','#b8c1a7',1)
    if truth:
        B.path('M345 344L447 338L463 367L353 374Z','#a48d64','#564a37',1.5)
        B.path('M352 346L440 341L450 362L358 369Z','#d2c4a7')
        B.line('M365 349L430 345M367 354L435 350M369 360L437 356','#766b55',.8)
        B.path('M441 355L487 350L500 374L452 379Z','#b8a98d','#665b47',1)
        B.path('M446 358L484 354L494 370L455 375Z','#50646a')
        B.path('M551 336L696 330L731 371L575 381Z','#d5c5a9','#806e56',1.3)
        txt(582,353,'雨夜来信' if variant!='solved' else '讣告',13)
        for t in range(3):B.line(f'M{585+t*4} {359+t*5}l100 -5','#98876c',.9)
    # Same curtain rail, same side gathering, same underlying desk.
    if variant=='closed':
        cloth='M348 102Q532 112 744 102Q751 210 742 315Q751 368 738 420Q556 410 350 420Q343 266 348 102Z'
        B.cloth_paint(cloth,(342,100,752,420),'#879084',1200,1.5)
        for x in range(365,740,24):B.line(f'M{x} 105Q{x+9} 260 {x-4} 416','#56625c',2,.66)
    else:
        cloth='M725 104Q750 109 770 103Q761 208 750 256Q761 321 779 421L720 423Q734 330 731 256Q725 185 725 104Z'
        B.cloth_paint(cloth,(715,100,781,423),'#879084',350,1.5);B.line('M731 255Q750 264 759 254','#b19a6e',4)
    if truth:emit(B.P,'c1_truth_solved' if variant=='solved' else 'c1_truth',160,112,1.25)
    else:emit(B.P,{'closed':'c1_hiddenroom','open':'c1_hiddenroom_open','revealed':'c1_hiddenroom_revealed'}[variant])
for v in ['closed','open','revealed']:room(v)
for v in ['revealed','solved']:room(v,True)
L.emit112=lambda n,close=False: emit(L.P,'c1_farewell',65,40,1.22) if n=='c1_living_clear' else None
L.living(True)
# Continuous reverse route under the same gold night, no false forks.
B.night(1221,moon=(1340,97),h=243)
B.mud('M316 560Q348 455 437 378L468 353L491 322Q511 289 552 251L568 252Q542 291 530 326L508 367Q585 428 702 560Z',(315,250,706,560))
B.speckled_polygon('M-360 343Q260 308 485 351Q802 379 1360 319L1360 354Q800 407 485 381Q260 343 -360 378Z','#4b6871',['#6f8990','#486771','#889b91'],(-360,308,1360,410),700,.08)
# bridge deck spans the stream, rails meet adjacent banks in perspective.
B.path('M430 380L543 395L554 342L480 332Z','#92734f','#4b4030',2)
for j in range(6):
    t=j/6; x1=430+50*t;y1=380-48*t;x2=543+11*t;y2=395-53*t
    B.line(f'M{x1} {y1}L{x2} {y2}','#5f4b34',1.3)
for x,y in [(431,380),(478,332),(543,395),(554,342)]:B.line(f'M{x} {y}v-34','#72583d',5)
B.line('M431 346L478 298M543 361L554 308','#a38356',5)
# windmill and cypress remain recognizable landmarks.
L.P=B.P;L.R=B.R;L.mill_silhouette(350,267,1.05);B.cypress(394,267,.43)
B.evidence_tracks([(551,421,.65),(575,454,.9),(601,488,1.1),(624,532,1.32)])
emit(B.P,'c1_returnpath')
# Re-render the exact entrance in close-up, with unchanged architecture.
source=(BASE/'generate_v10_chapter1.py').read_text()
ns={'__file__':str(BASE/'generate_v10_chapter1.py')}
exec(source[:source.index('# 01: the familiar')],ns)
def portal(_name,*args):
    P=ns['P'];emit(P,'c1_exitframe',-30,55,1.8)
    base=P[:]
    ns['path']('M48 211L57 209V229L48 231Z','#6d9ca7','#bdd0b6',1)
    ns['line']('M91 327l9 -2M119 321l9 -2','#f3dc99',2.4,.95)
    emit(P,'c1_exitframe_marked',-30,55,1.8)
    ns['glow_at'](116,225,105,'#dfc588',.35)
    ns['line']('M67 141L170 119V301L67 322Z','#f9e2b2',2.7,.9)
    emit(P,'c1_exitframe_open',-30,55,1.8)
ns['render']=portal
exec(source[source.index('# 01: the familiar'):source.index('# 02: one uninterrupted')],ns)
