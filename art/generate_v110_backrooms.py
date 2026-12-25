"""Chapter I, 13–16: the rear rooms of the same wheat-field cottage.
Hand-authored vector compositions, deterministic brushwork, 1720x560 panoramas.
One physical layout per room; variants keep geometry and interaction coordinates stable.
No image model. No generated audio.
"""
from pathlib import Path
import math,random,subprocess,tempfile,os
from PIL import Image
BASE=Path(__file__).resolve().parent
# reuse exactly the chapter's existing color, hill, grain and wood/architecture primitives
chapter=(BASE/'generate_v10_chapter1.py').read_text()
exec(chapter.split('# 01: the familiar')[0])
exec(chapter[chapter.index('def room_base('):chapter.index('def coat(')])
A=BASE.parent/'assets'/'margins';A.mkdir(exist_ok=True)

def emit(name):
    only=os.environ.get('PW_CH1_RENDER_ONLY','')
    if only and name not in only.split(','):return
    with tempfile.TemporaryDirectory() as d:
        d=Path(d);ss=d/'scene.svg';pp=d/'scene.png'
        ss.write_text(''.join(P)+'</svg>',encoding='utf-8')
        subprocess.run(['inkscape',str(ss),'--export-filename='+str(pp)],check=True,stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
        im=Image.open(pp).convert('RGB');assert im.size==(1720,560)
        im.crop((360,0,1360,560)).save(BASE/f'{name}.jpg',quality=88,optimize=True)
        im.crop((0,0,360,560)).save(A/f'{name}-left.jpg',quality=84,optimize=True)
        im.crop((1360,0,1720,560)).save(A/f'{name}-right.jpg',quality=84,optimize=True)
    print(name,flush=True)

def stonewall(d,bounds,seedn=400,shade='#ac9b83',angle=.15):
    speckled_polygon(d,shade,WALL+['#9b8d75','#8b8371','#a79a80','#6f7166'],bounds,seedn,angle)

def cloth_paint(d,bounds,base='#bcbba2',n=340,angle=1.45):
    speckled_polygon(d,base,['#8e978d','#abae99','#c5c5ad','#ded5b5','#7c8b83','#adab98'],bounds,n,angle)

def grounded_shadow(x,y,rx,ry=.1):
    ellipse(x,y,rx,max(5,rx*ry),'#302d29',op=.45)

def iris_stitch(x,y,s=.7,rotate=0):
    P.append(f'<g transform="translate({x} {y}) rotate({rotate}) scale({s})">')
    line('M0 38Q-3 11 3 -14M1 24Q-16 12 -22 3M0 22Q16 10 19 -1','#697762',2.1,.81)
    for d in ['M-1 -9Q-22 -17 -11 -24Q-3 -28 3 -14Z','M2 -12Q10 -35 19 -23Q24 -11 5 -7Z','M2 -10Q-3 -29 4 -32Q11 -30 8 -9Z']:
        path(d,'#77748b','#5c6379',.85,.84)
        line(d,'#c5b8af',.5,.56)
    path('M-22 3Q-14 14 -5 21Q-10 4 -22 3Z','#7c8a71',op=.73);path('M19 -1Q11 13 1 18Q5 4 19 -1Z','#8b9a76',op=.7)
    P.append('</g>')

def wet_barrel(x,y,s=1):
    P.append(f'<g transform="translate({x} {y}) scale({s})">')
    grounded_shadow(0,115,52)
    path('M-45 12Q-50 62 -36 120Q0 129 36 120Q50 62 45 12Z','#70533a','#403b2d',2)
    for dx in [-34,-21,-7,7,21,34]:
        line(f'M{dx} 9Q{dx*1.11:.2f} 65 {dx*.77:.2f} 122','#493c2d',1.3,.76)
        line(f'M{dx+2} 10Q{(dx+2)*1.1:.2f} 64 {(dx+2)*.77:.2f} 119','#b28d5a',1.45,.7)
    for yy in [26,89]:
        path(f'M-46 {yy}Q0 {yy+10} 46 {yy}L45 {yy+7}Q0 {yy+17} -45 {yy+7}Z','#53594e','#3a4139',1)
    ellipse(0,8,47,13,'#9f8661','#554634',2);ellipse(0,9,39,8,'#4e6b75','#43544f',1.5)
    for j in range(9):line(f'M{-28+j*7} {8+math.sin(j)*2.4:.2f}l7 -1','#adb7a4',.85,.62)
    P.append('</g>')

def well(x,y,s=1):
    P.append(f'<g transform="translate({x} {y}) scale({s})">')
    grounded_shadow(0,108,78,.14)
    path('M-73 16L-67 95Q0 118 67 95L73 16Z','#8e8a72','#56574b',2)
    for yy in [42,66,88]:
        line(f'M-70 {yy}Q0 {yy+20} 70 {yy}','#55584c',1.65,.65)
        for xx in [-53,-24,4,34,56]:
            x2=xx+(9 if yy==66 else 0);line(f'M{x2} {yy-15+15*(1-x2*x2/(74*74)):.2f}l0 19','#5f6053',1.25,.67)
    ellipse(0,15,76,24,'#b9ab88','#646153',2);ellipse(0,15,58,16,'#444941','#7f7867',2.3)
    ellipse(0,21,43,9,'#555346',op=.75)
    for i in range(45):
        a=R.uniform(0,2*math.pi);r=R.uniform(.8,1);x=math.cos(a)*65*r;y=15+math.sin(a)*20*r
        brush(x,y,a+.6,R.uniform(3,9),R.uniform(1,2.6),R.choice(WALL),.65)
    # masonry carries dry dust instead of rippling water
    for j in range(7):
        xx=-30+j*10;brush(xx,22+math.sin(j)*3,-.1,7,2.1,R.choice(['#817963','#777668','#a39778']),.9)
    P.append('</g>')

def rear_door():
    # full-width rear entry, not a flat puzzle label; matching old oak door and stone sill.
    path('M476 412V194Q551 170 626 194V412Z','#46382e','#5d4d3c',3)
    path('M487 407V199Q551 180 615 199V407Z','#806045','#43372b',2)
    for xx in [505,527,549,571,593]:line(f'M{xx} {194 if 527<xx<572 else 201}V406','#a08159',1.4,.72)
    rect(490,201,122,10,'#9a825f')
    path('M527 213H573V246H527Z','#b1976f','#67533b',2)
    rect(532,218,36,22,'#334c56');line('M550 217V241M531 229H570','#756448',2.1)
    for y in [229,375]:path(f'M488 {y}h13v7h-13Z','#57594b','#a49a79',.6)
    ellipse(603,316,4.6,6,'#c0aa76','#684f31',1)
    path('M470 411H632L642 427H457Z','#aaa08a','#615947',1.7);line('M472 413H628','#cfb98f',1.5,.6)

def yard(clear=False):
    night(1113,moon=(1089,84),h=271)
    # The rear wall is viewed diagonally from the field path. Roof tile, plaster, chimney,
    # window width and door timber all match Scene 06 exactly; open wheat continues at right.
    mud('M-360 421L681 385L1000 560H-360Z',(-360,380,1040,560))
    grounded_shadow(392,430,479,.06)
    stonewall('M-360 193L334 126L795 200V406L-360 427Z',(-360,126,795,427),2650,'#b19c7d')
    stonewall('M795 200L876 245V399L795 406Z',(795,199,877,408),450,'#817765')
    speckled_polygon('M-360 193L334 93L817 192L894 235L795 216L335 124L-360 223Z','#775d47',ROOF,(-360,92,896,235),2200,.18)
    path('M718 171V105L752 113V190Z','#846b57','#554b43',2);rect(714,99,42,10,'#604d42')
    for yy in [119,132,146,159,173]:line(f'M720 {yy}l28 7','#aa9070',1.2,.74)
    line('M-360 218L335 124L795 216','#574839',4,.79);line('M-360 223L335 131L795 223','#9a815d',1.8,.65)
    stonewall('M-360 383L795 373V406L-360 426Z',(-360,373,795,428),540,'#8b8270')
    arch_window(115,239,118,105,False);path('M110 348H238L242 354H106Z','#a58d6a','#6e604e',1.5)
    path('M110 237L100 244V339L110 345Z','#775b42','#533f30',2);path('M238 237L251 243V339L238 345Z','#775b42','#533f30',2)
    line('M103 258V324M246 256V326','#ac8a5f',1.35,.75)
    rear_door()
    # Step, well and catchment barrel are real grounded utility fixtures. The trough
    # is behind the barrel and catches roof-drip via a downpipe behind it.
    # Iron downpipe begins under the sloped eave at x286.
    line('M268 140L286 148V315Q286 322 277 326','#536056',5.5)
    line('M271 140L283 148V313','#a29774',1.45,.55)
    for y in [178,251,301]:line(f'M280 {y}H291','#7b8171',2.4)
    wet_barrel(281,326,.91)
    well(124,366,.99)
    # Two sturdy wooden washing posts are embedded in soil, in front of the rear door.
    for x,y in [(408,450),(709,430)]:
        grounded_shadow(x,y,16,.4)
        path(f'M{x-6} {y}L{x-7} {146 if x==408 else 151}L{x+7} {143 if x==408 else 148}L{x+7} {y-1}Z','#806346','#4b4133',2)
        line(f'M{x-3} {149 if x==408 else 155}L{x-1} {y-5}','#b59867',1.6,.72)
    line('M408 153Q552 167 709 158','#463b2d',3);line('M408 152Q552 166 709 157','#b59e7a',1.1,.8)
    # Natural stone stair slopes toward door, disappearing underneath the hanging laundry.
    path('M468 426H640L661 446H450Z','#918773','#645c4a',1.6);line('M457 445L658 446','#b6a182',1.3,.62)
    # fixed environment includes a wicker hamper; it is empty until laundry is gathered.
    grounded_shadow(686,484,53,.19)
    path('M643 463L651 488Q686 501 723 488L730 463Z','#9c8152','#6c5836',1.5)
    ellipse(686,463,43,11,'#ba9c63','#5a4b32',1.8);ellipse(686,463,34,6,'#756547','#8b754c',1.2)
    for xx in range(651,724,8):line(f'M{xx} 468l2 18','#5e543a',.9,.56)
    for yy in [471,479,487]:line(f'M653 {yy}Q686 {yy+6} 722 {yy}','#c7a970',1.1,.65)
    state_rng=R.getstate()
    if not clear:
        # Damp rectangular fabric hanging straight from actual clothespins; depth
        # in creases avoids icon-like flatness and obscures the doorway until moved.
        cloth='M428 155Q487 161 532 161Q592 160 665 157Q660 220 666 284Q672 345 655 385Q597 374 554 389Q510 376 432 386Q422 316 430 269Q435 221 428 155Z'
        cloth_paint(cloth,(420,153,675,391),'#b9bca6',1250,1.37)
        for d in ['M453 164Q460 238 450 378','M479 163Q469 264 487 378','M515 163Q527 237 516 382','M548 164Q540 290 551 384','M588 163Q601 289 591 380','M622 163Q614 287 629 376','M649 160Q640 238 654 380']:
            line(d,'#798980',2.3,.59)
        line('M437 371Q513 361 552 375Q602 364 653 371','#d4d1b7',1.8,.71)
        line('M435 364Q511 353 551 369Q601 359 652 364','#8b9680',.9,.59)
        iris_stitch(602,331,.83,-8)
        for xx,yy in [(444,153),(527,160),(610,157),(653,155)]:
            path(f'M{xx-3} {yy-4}l8 1l-1 17l-7 -1Z','#aa8b5d','#705637',.9)
        # Wet corners are slightly darker and heavy.
        path('M434 345Q460 358 470 380L434 386Z','#738e84',op=.22)
        path('M627 358Q643 355 655 385L631 380Z','#728a80',op=.21)
    else:
        # cloth is visibly gathered in the existing hamper, never inventory debris.
        cloth_paint('M651 461Q661 442 679 449Q694 439 711 450L723 459L719 471Q686 480 650 470Z',(650,439,724,480),'#b9bca6',215,.10)
        line('M657 456Q676 449 691 461Q705 450 718 459','#8c9b8d',1.65,.69);iris_stitch(691,455,.29,-82)
    # Grass stays byte-for-byte in the same positions after moving laundry.
    R.setstate(state_rng)
    # rooted grass and leaves complete ground instead of floating props.
    for j in range(85):
        x=R.uniform(-200,1000);y=R.uniform(433,557)
        if 440<x<735 and y<505:continue
        line(f'M{x:.1f} {y:.1f}q{R.uniform(-7,7):.1f} {-R.uniform(3,13):.1f} {R.uniform(-9,9):.1f} {-R.uniform(11,25):.1f}',R.choice(LEAF+WHEAT),.8,.73)
    emit('c1_yard_clear' if clear else 'c1_yard')

def interior_window(x,y,w,h,opened=False,rain=False):
    # Deep wood surround, blue sky, the established gold field under the same low hills;
    # geometry of the sill and frame matches front porch and kitchen.
    path(f'M{x-9} {y-9}H{x+w+9}V{y+h+10}H{x-9}Z','#55412e','#392e28',2)
    rect(x,y,w,h,'#75604a','#b79a70',2.5)
    inside=f'M{x+10} {y+10}H{x+w-10}V{y+h-13}H{x+10}Z'
    global C;C+=1;cid=f'room_view{C}';P.append(f'<defs><clipPath id="{cid}"><path d="{inside}"/></clipPath></defs><g clip-path="url(#{cid})">')
    rect(x+10,y+10,w-20,h-20,'#3e576c' if not rain else '#344855')
    # brushed lower ridge and wheat; two colors never split the terrain.
    speckled_polygon(f'M{x+6} {y+h*.59:.1f}Q{x+w*.32:.1f} {y+h*.47:.1f} {x+w*.62:.1f} {y+h*.58:.1f}T{x+w+4} {y+h*.56:.1f}V{y+h}H{x+6}Z','#536560',['#69817d','#586d66','#8f8f70'],(x,y+h*.44,x+w,y+h),150,.13)
    speckled_polygon(f'M{x+5} {y+h*.72:.1f}Q{x+w*.60:.1f} {y+h*.62:.1f} {x+w+4} {y+h*.70:.1f}V{y+h}H{x+5}Z','#9f884e' if not rain else '#6b6952',WHEAT if not rain else LEAF+EARTH,(x,y+h*.62,x+w,y+h),290,.14)
    for j in range(65):
        xx=R.uniform(x+9,x+w-8);yy=R.uniform(y+h*.72,y+h-9)
        line(f'M{xx:.1f} {yy:.1f}q3 -6 5 -11',R.choice(WHEAT if not rain else EARTH),.7,.70)
    if rain:
        for j in range(100):
            xx=R.uniform(x,x+w);yy=R.uniform(y,y+h)
            line(f'M{xx:.1f} {yy:.1f}l-5 18',R.choice(['#9ab3b8','#728e97','#a0ada7']),.8,.5)
    else:
        ellipse(x+w*.71,y+h*.23,11,11,'#dacf9b',op=.91)
    P.append('</g>')
    if not opened:
        line(f'M{x+w/2} {y+8}V{y+h-11}M{x+9} {y+h*.49:.1f}H{x+w-9}','#66513c',5)
        for xx in [x+14,x+w*.5+9]:
            path(f'M{xx:.1f} {y+14}l{w*.37:.1f} 1l-4 5l{-w*.37:.1f} -1Z','#a3b0ae',op=.14)
    else:
        # Left sash hinged open towards the room. Right half remains in its jamb.
        line(f'M{x+w/2} {y+8}V{y+h-11}M{x+w/2} {y+h*.49:.1f}H{x+w-9}','#66513c',5)
        sash=f'M{x+w*.5:.1f} {y+10}L{x-36} {y+27}V{y+h-21}L{x+w*.5:.1f} {y+h-13}Z'
        path(sash,'#607f83','#60462e',5,.74)
        path(f'M{x-28} {y+33}L{x+w*.5-8:.1f} {y+18}V{y+h-23}L{x-28} {y+h-29}Z','#738f91',op=.25)
        line(f'M{x-34} {y+h*.49+2:.1f}L{x+w*.5:.1f} {y+h*.49:.1f}','#6b5238',4)
        line(f'M{x+w*.5:.1f} {y+10}V{y+h-13}','#a88a64',1.9,.65)
    path(f'M{x-13} {y+h}H{x+w+13}L{x+w+17} {y+h+12}H{x-17}Z','#a58a64','#69563c',1.8)
    line(f'M{x-11} {y+h+1}H{x+w+12}','#c2a87d',1.2,.72)

def woodface(d,bounds,n=340,shade='#795a40',angle=1.38):
    speckled_polygon(d,shade,wood+['#9f7d55','#b08b5b','#604831'],bounds,n,angle)

def pin_piece(x,y,s=1):
    P.append(f'<g transform="translate({x} {y}) scale({s})">')
    # compact brass cylindrical retaining pin, small relative to the real shelf.
    ellipse(0,4,18,6,'#302e28',op=.34)
    path('M-13 -4L13 -7Q20 -4 16 1L-12 5Z','#a89358','#695d38',1.25)
    ellipse(-13,.2,4.7,5.1,'#c1a96f','#695c37',.8)
    ellipse(15,-3,2.2,2.5,'#776640')
    line('M-8 -2L15 -5','#e0c68d',1.1,.81)
    P.append('</g>')

def workshop(mode='base'):
    room_base(1114)
    # Common warm plaster, solid beams and floor seams. The view is from the next door,
    # looking along a small carpenter's bench. Ordinary wall hooks, no puzzle icons.
    interior_window(127,88,188,176)
    glow_at(221,169,165,'#9bb0ad',.18)
    # Hanging shop tools on a mounted rail: 2 files, wooden plane and simple mallet.
    woodface('M341 116H685V145H341Z',(341,116,685,145),220,'#805f41',.03)
    for xx in [375,467,556,636]:
        ellipse(xx,132,3.8,4.2,'#5c5141','#c4aa81',.65)
        line(f'M{xx} 132V143q0 5 -5 5','#5d584c',2.1,.9)
    line('M375 145L368 149M467 143L461 143M556 143L553 145M636 143L636 146','#514c42',1.3,.88)
    # small hand-saw rests diagonally on hooks; actual proportions.
    path('M359 149L383 143L424 195L398 209L383 187L373 194L361 179L372 166Z','#a28f72','#584c3a',1.4)
    path('M381 145L393 145L427 193L420 199Z','#778681','#4e5c56',1)
    for j in range(9):line(f'M{393+j*3.2:.1f} {152+j*5.1:.1f}l3 -1','#b8b9a2',.65,.78)
    line('M459 137L473 219','#9c7b54',6);path('M452 141L475 135L481 151L458 158Z','#615e51','#443d31',1.3)
    line('M553 144L540 221','#7c6043',7);path('M540 213H547V225H540Z','#8f9b91','#5e6860',.8)
    line('M636 141L638 219','#a08057',4.5);path('M633 185H643L643 221H633Z','#6f817c','#4c5a53',1)
    # Bench spans the middle behind the work, with a real broad top and deep base.
    grounded_shadow(418,516,310,.085)
    # Rear legs are visible beneath the bench before its top is layered.
    path('M171 302L189 301V465L174 465Z','#684e36','#4a382a',1.55)
    path('M646 276L663 273V414L648 418Z','#71533a','#4d3b2d',1.4)
    line('M180 308V461M654 279V414','#a28054',1.35,.59)
    woodface('M166 283L650 253L724 326L197 387Z',(164,251,726,390),1500,'#a08054',.02)
    path('M197 387L724 326V349L197 409Z','#725234','#44362b',2)
    path('M166 283L197 387V409L166 304Z','#775838','#45362a',1.6)
    for x0,y0,y1 in [(212,407,509),(675,355,482)]:
        path(f'M{x0} {y0}L{x0+23} {y0-2}V{y1}H{x0+4}Z','#76573c','#4b3b2d',1.8)
        line(f'M{x0+8} {y0+4}V{y1-3}','#a48054',1.7,.69)
    path('M227 455L682 405V416L230 469Z','#6f5237','#4e3e2d',1.3);line('M232 456L680 406','#ab885b',1.05,.62)
    for y in [285,304,325,347]:line(f'M{178+(y-285)*.45:.1f} {y}L{650+(y-285)*.65:.1f} {y-29}','#64543a',1.35,.56)
    # work record is an opened, weathered notebook on the near left bench. The written
    # date/address can be read as dialogue on inspection; visual marks stay natural.
    path('M245 292L335 269L413 287L421 340L334 353L251 339Z','#6a5335',op=.43)
    cloth_paint('M247 286L334 263L414 281L418 334L335 347L250 333Z',(246,262,419,348),'#c7b38a',300,.1)
    line('M334 263L335 347','#756346',1.65,.8)
    for xx0,xx1,yy in [(257,322,290),(345,402,288)]:
        for j in range(5):line(f'M{xx0} {yy+j*8}L{xx1-4*(j%2)} {yy+j*8-9}','#76684b',1.1,.6)
    path('M341 280L353 277L357 289L345 290Z','#a88f61',op=.75)
    # half-finished casement fittings rest on an actual utility cloth, not an abstract device.
    cloth_paint('M444 277L588 263L634 315L484 339Z',(443,262,636,341),'#a5a18b',450,.16)
    line('M452 281L489 335L629 315','#7b806b',1.1,.65)
    path('M478 290L524 285L550 305L501 312Z','#827b58','#4e513e',1.8)
    ellipse(490,295,2.8,2.1,'#41483b');ellipse(538,304,2.8,2.1,'#41483b')
    path('M557 284L584 279L602 291L571 299Z','#b19660','#745d37',1.3);ellipse(574,286,5,3,'#685738')
    line('M543 322l55 -10','#856544',4);line('M545 320l52 -11','#b5956b',1.5,.78)
    # Plain cupboard of real cabinet dimensions. Doors have normal hinge/jamb,
    # top/bottom rails and rotary latch. Open variant reveals a small brass pin.
    grounded_shadow(827,441,108,.1)
    woodface('M737 111H911V404H737Z',(737,110,911,405),850,'#77573d')
    path('M911 111L938 132V410L911 404Z','#5f4635','#44382d',2)
    path('M731 108H915L941 124V132H731Z','#8c6a45','#5f4936',1.6)
    path('M745 402H906V434H893L888 415H763L758 434H745Z','#71523a','#4d3c2d',1.6)
    rect(752,126,143,255,'#443628','#5e4937',2)
    if mode=='base':
        woodface('M758 132H888V374H758Z',(758,132,888,374),470,'#96724b')
        path('M769 147H876V359H769Z','#78593d','#5a432f',2)
        line('M774 152H871V354H774Z','#a68558',1.5,.76)
        for yy in [151,353]:path(f'M756 {yy}h15v8h-15Z','#585b4d','#aa9671',.7)
        # small ordinary rotating latch fixed to cabinet stile
        ellipse(879,257,5.8,5.8,'#a48d5a','#655538',1.0)
        path('M878 253L901 255L900 263L878 261Z','#c0a36a','#725f3b',1.2)
    else:
        rect(759,133,128,235,'#4c4131','#806445',1.3)
        for yy in [200,268,336]:
            path(f'M761 {yy}H887V{yy+9}H761Z','#846341','#4c3b2a',1.2)
            line(f'M764 {yy+1}H885','#b28e5e',.9,.72)
        # Door now swung towards viewer about the same left hinge. No teleport.
        woodface('M758 132L708 153V384L758 374Z',(707,132,759,386),180,'#826345')
        line('M710 157V378','#ba9566',1.45,.7)
        cloth_paint('M770 228L859 225L875 251L780 260Z',(770,224,875,260),'#a99e78',150,.1)
        if mode=='open':pin_piece(818,242,1)
        # Small everyday tin on bottom shelf placed structurally.
        path('M797 302H824V330Q813 334 797 330Z','#777e6e','#4e594d',1.2);ellipse(810,303,13.5,4.1,'#a3ab91','#6a715c',1)
    emit({'base':'c1_workshop','open':'c1_workshop_open','taken':'c1_workshop_pin_taken'}[mode])

def candle_stump(x,y,s=1):
    P.append(f'<g transform="translate({x} {y}) scale({s})">')
    ellipse(0,12,27,8,'#7e735a','#504a3c',1.4)
    path('M-8 10L8 10L9 -13Q0 -18 -8 -13Z','#d2ba8b','#a48d69',1.1)
    ellipse(.2,-13,8.6,3.4,'#b6a17b','#dbcb9d',.8)
    line('M0 -15L1 -22','#514a3b',1.3)
    path('M-9 -6Q-13 0 -8 4L-6 -3Z','#e0c79b',op=.82)
    path('M-18 12Q-9 7 -4 11T18 15Q9 22 -15 17Z','#cbb78a',op=.9)
    P.append('</g>')

def bedroom(fixed=False):
    room_base(1115)
    # One high-field window, matching household's width and eave alignment.
    interior_window(682,80,210,202,opened=fixed)
    # unlatched sash has a slight twist and visibly vacant hinge hole, no floating key marker.
    if not fixed:
        path('M760 224L788 221L791 237L763 241Z','#988353','#665940',1.6)
        ellipse(768,233,3,3.3,'#3d4236','#b09a6c',.7);ellipse(784,230,3,3,'#3d4236')
        line('M788 228l13 12','#88734b',3)
    else:
        path('M760 224L788 221L791 237L763 241Z','#988353','#665940',1.6)
        pin_piece(778,233,.45)
        line('M787 227L800 215','#a08b5d',3.3)
    # Room's soft light changes plausibly when the sash is held open. Runs from
    # window toward doorway to the hall, not a disembodied spotlight.
    if fixed:
        path('M682 270L892 270L962 438L562 463Z','#d2b984',op=.10)
        path('M690 286L786 280L887 511L646 524Z','#e4c68a',op=.10)
        path('M798 282L888 280L968 500L898 508Z','#d8ba86',op=.12)
    else:
        path('M681 273L892 275L834 394L660 402Z','#b6b090',op=.11)
    # Bed is seen from foot/side three-quarter. Headboard firmly on floor,
    # mattress thickness, actual two pillows, blanket and visible four posts.
    grounded_shadow(450,508,279,.12)
    for xx,yy,yend in [(253,157,414),(521,141,394),(171,344,540),(626,300,504)]:
        path(f'M{xx-7} {yy}L{xx+7} {yy}L{xx+8} {yend}L{xx-6} {yend}Z','#74513a','#44332a',1.9)
        ellipse(xx,yy,9.6,5,'#b49261','#5f4830',1.4)
    woodface('M253 172Q375 137 521 157V257L253 281Z',(252,139,522,282),650,'#866343')
    line('M260 179Q377 149 514 162','#b89667',2.6,.74)
    for xx in range(277,515,29):line(f'M{xx} {171 if xx>390 else 183}V{274-(xx-277)*.058:.1f}','#604733',1.35,.52)
    # Mattress as raised rectangle with thickness; blankets naturally sag.
    cloth_paint('M260 218L521 197L630 323L185 373Z',(185,197,631,374),'#c7b898',1150,.12)
    path('M185 373L630 323V354L185 407Z','#9b8b6e','#6e604c',1.7)
    path('M260 218L185 373V407L260 248Z','#ae9b7a','#7a6950',1.3)
    line('M188 375L627 325','#d6c4a3',1.9,.73)
    # Thick pillows separated on their own flat spaces. Left is indented/wrinkled,
    # right uninterrupted and smooth. Both follow the headward plane.
    leftp='M267 230Q265 206 288 201L363 196Q380 211 373 244L285 253Q272 247 267 230Z'
    rightp='M385 219Q379 201 402 195L482 188Q505 199 505 227L412 240Q392 237 385 219Z'
    cloth_paint(leftp,(264,195,381,254),'#d2c5a8',440,.11)
    # Less folded, brighter fabric at the untouched place.
    speckled_polygon(rightp,'#d6cab0',['#cdc4aa','#e0d5ba','#c4bea5','#d8ccb1'],(379,188,506,242),240,.08)
    line('M392 206Q441 194 494 199','#e2d7bd',1.55,.73)
    path('M281 218Q302 207 324 211Q350 206 361 221Q349 232 326 228Q308 234 281 218Z','#848d79',op=.38)
    for d in ['M271 215Q289 231 285 245','M289 244Q313 230 351 240','M318 200Q332 210 329 223','M361 202Q353 213 367 229']:
        line(d,'#928f75',1.7,.68)
    line('M395 232L498 223','#b6b19a',1.0,.52)
    # Blanket rests below pillows, with subtle asymmetric creasing on the used side.
    blanket='M254 273Q305 260 350 266Q425 253 469 251L551 266L634 323V395L196 447L185 373Z'
    speckled_polygon(blanket,'#827e64',['#92917a','#b2a382','#6c7463','#8d856c','#c0ad88','#72755f'],(183,250,635,447),1550,.18)
    for d in ['M253 273Q313 276 333 268T469 251','M270 282Q243 337 221 394','M322 273Q318 320 285 378','M354 271Q345 316 327 373','M453 258Q478 303 506 342','M538 270Q559 307 584 330']:
        line(d,'#666e5f',2.25,.63)
    path('M190 408L634 354L634 393L197 449Z','#74735c',op=.55)
    line('M203 443L627 392','#b3a585',1.8,.69)
    # Footboard and poles separate from the mattress, grounded and structurally connected.
    woodface('M171 354L626 302V451L171 506Z',(171,302,627,507),1070,'#866747',.03)
    path('M183 370L614 320V439L183 489Z','#927450','#60482f',1.65)
    line('M186 375L610 325V435L186 484Z','#bc9460',1.35,.61)
    for xx in range(214,597,53):line(f'M{xx} {369-(xx-183)*.115:.1f}V{486-(xx-183)*.115:.1f}','#725536',1.3,.68)
    # Bedside lamp/candle table on the left, with accumulated wax embedded in a dish.
    grounded_shadow(133,466,69,.15)
    woodface('M69 325L166 311L200 343L96 361Z',(69,310,201,362),280,'#a17a50',.04)
    path('M96 361L200 343V359L96 378Z','#6c4e35','#4a372a',1.7)
    for xx,yy,end in [(100,376,468),(181,363,450)]:path(f'M{xx} {yy}h10v{end-yy}h-9Z','#795638','#4c392a',1.3)
    candle_stump(143,330,.86)
    # Soft rug and cabinet reflect the same palette, not extra gameplay objects.
    path('M671 422L891 412L1044 546L741 560L610 482Z','#736d55',op=.60)
    for j in range(17):
        xx=663+j*19;line(f'M{xx} 427l51 105','#aa9473',1.2,.34)
    woodface('M968 283L1113 272V409L968 425Z',(968,271,1113,425),580,'#785b40')
    path('M968 283L989 298L1125 289L1113 272Z','#a7895e','#69553d',1.6);ellipse(1040,348,3.8,4.1,'#b39b64')
    emit('c1_bedroom_fixed' if fixed else 'c1_bedroom')

def clock(mode='closed'):
    # Same plaster/timber corridor continues the west-facing window. Rain state
    # is a lighting recollection; geometry remains identical in every variant.
    room_base(1116)
    if mode=='rain':
        path('M-360 0H1360V560H-360Z','#3d6070',op=.29)
    # deep sill on the left, open angle from the bedroom transferred logically
    interior_window(165,85,197,184,opened=mode!='closed',rain=mode=='rain')
    if mode=='rain':
        path('M168 269L361 269L629 449L350 478Z','#b1bec0',op=.13)
        path('M169 269L256 269L493 473L356 481Z','#96aab1',op=.12)
        glow_at(265,175,190,'#879fa6',.16)
    elif mode=='open':
        # physically consistent window light crosses the wide corridor toward the clock.
        path('M169 267L361 267L646 461L392 489Z','#dbc99b',op=.16)
        path('M171 269L256 270L507 482L393 488Z','#edcf94',op=.13)
        line('M259 272L508 483','#4b5145',2,.43)
        glow_at(265,175,195,'#e5ce98',.20)
    else:
        path('M169 269L360 269L427 392L303 408Z','#b8b69e',op=.075)
    # Clock stands on the floor, cabinet with separate upper hood and pendulum glass.
    grounded_shadow(570,487,100,.12)
    woodface('M473 114Q473 69 570 66Q668 70 668 114V487H473Z',(473,66,668,489),1250,'#77543a')
    path('M480 109Q482 75 570 72Q656 76 661 109V484H480Z','#936d46','#543e2d',2)
    path('M462 117H679V130H462Z','#5d432e','#4a392d',1.8)
    line('M467 116H674','#b99362',1.8,.72)
    # Complete top case includes the dial and molding. No pre-drawn hands: runtime
    # overlays minute/hour hands at exact center 570,160, radius58.
    path('M487 230V123Q570 90 653 123V230Z','#6e5039','#4c392e',2)
    ellipse(570,160,70,70,'#4a4235','#b0966b',2.4)
    ellipse(570,160,65,65,'#ad9263','#574b36',2)
    ellipse(570,160,58,58,'#d6c5a0' if mode!='rain' else '#bec2ac','#7d725b',1.35)
    # engraving and fine engraved hour ticks; readable XII,III,VI,IX.
    for j in range(60):
        a=j*math.tau/60-math.pi/2;rr=53 if j%5 else 50
        line(f'M{570+rr*math.cos(a):.2f} {160+rr*math.sin(a):.2f}L{570+56*math.cos(a):.2f} {160+56*math.sin(a):.2f}','#6c5f49',1.25 if j%5==0 else .6,.88)
    for label,x,y in [('XII',570,122),('III',607,164),('VI',570,203),('IX',532,164)]:
        P.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-family="DejaVu Serif, serif" font-weight="bold" font-size="12.3" fill="#655844">{label}</text>')
    line('M570 160L570 115','#302720',3.2,.95)
    line('M570 160L535 160' if mode=='rain' else 'M570 160L577 134','#302720',4,.95)
    ellipse(570,160,3.1,3.1,'#89754f','#544b39',.7)
    # Pendulum cabinet, lower base and supporting skirting. Wick/coal mark below.
    path('M489 236H651V443H489Z','#5f432f','#443529',2)
    path('M501 250H639V431H501Z','#926d46','#4b3829',2)
    path('M511 260H629V421H511Z','#38443f','#b18c61',1.7)
    line('M518 265V414M622 266V414','#6a7c72',2,.48)
    line('M570 267V377','#9b885a',5)
    ellipse(570,379,28,31,'#a39064','#62553b',1.8);ellipse(566,374,17,17,'#c0aa78',op=.35)
    ellipse(634,347,3.8,4.5,'#b69a63','#695433',.7)
    # Small pendulum-stop lever on the lower rail, used to release the test setting.
    # It is visibly mounted (pivot, narrow backing plate and curved brass grip).
    path('M549 431H590L594 440L590 447H549Z','#67573d','#493d2c',1.1)
    rect(554,435,31,8,'#8f8057','#685738',.8)
    ellipse(565,439,4,4,'#c2aa70','#655338',.9)
    line('M565 439Q578 437 581 443','#b49d68',3.2)
    ellipse(581,443,3.2,3,'#d1b981','#75633d',.7)
    path('M478 448H663V459H478Z','#5c4230','#4b382a',1.8)
    path('M467 461H675L681 485H460Z','#72523a','#423328',1.8)
    line('M468 463H675','#b68d61',2,.60)
    # Darkened oil contact residue on the floor near the pendulum case.
    ellipse(527,461,13,3.6,'#5a5545',op=.53);ellipse(517,466,9,2.6,'#68614e',op=.46)
    # The dated scrap rests on the adjacent grounded narrow console table.
    grounded_shadow(263,474,96,.12)
    path('M162 355h10v79h-9Z','#6a4d35','#4a392b',1.2)
    path('M314 344h9v87h-9Z','#6a4d35','#4a392b',1.2)
    woodface('M157 344L320 323L355 348L189 376Z',(157,323,355,376),420,'#a17c52',.04)
    path('M189 376L355 348V367L189 398Z','#765235','#4e382a',1.65)
    for xx,yy,end in [(197,396,478),(334,374,457)]:
        path(f'M{xx} {yy}h13v{end-yy}h-11Z','#785639','#503c2c',1.5)
    # Folded paper on the tabletop; visual text is authentic and small, not a giant answer UI.
    cloth_paint('M204 350L293 336L329 353L238 371Z',(203,335,330,372),'#cbbb99',165,.13)
    for j in range(4):line(f'M{219+j*5} {348+j*4}l61 -9','#74694f',.9,.66)
    path('M204 350L216 357L238 371Z','#dfccaa',op=.56)
    # A matching old door at far right grounds the corridor as a domestic room.
    woodface('M836 138H1002V402H836Z',(836,137,1002,404),680,'#79593d')
    path('M848 150H988V398H848Z','#68503b','#a3865d',2)
    for xx in [877,913,949]:line(f'M{xx} 151V397','#886f4d',1.5,.67)
    ellipse(971,291,4.3,5.5,'#b39b65','#66513b',1)
    if mode=='rain':
        # cooler reflection on the glass and exposed tabletop, never replace structure.
        path('M512 260L629 260V421L605 421Z','#91a0a2',op=.08)
        path('M-360 0H1360V560H-360Z','#2a4d63',op=.085)
    emit({'closed':'c1_clock','open':'c1_clock_open','rain':'c1_clock_rain'}[mode])

if __name__=='__main__':
    yard(False);yard(True)
    for m in ['base','open','taken']:workshop(m)
    bedroom(False);bedroom(True)
    for m in ['closed','open','rain']:clock(m)
