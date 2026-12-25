"""Chapter 1, scenes 09–12. Shared paintbrushes, architecture and woman reference.
All frames are painted as full 1720×560 compositions, then cropped without stretch.
Variants preserve geometry and lighting: only identified stateful objects change.
"""
from pathlib import Path
BASE=Path(__file__).resolve().parent
chapter_source=(BASE/'generate_v10_chapter1.py').read_text()
exec(chapter_source.split('# 01: the familiar original motif')[0])
exec(chapter_source[chapter_source.index('def room_base('):chapter_source.index('def coat(')])
exec(chapter_source[chapter_source.index('def chair('):chapter_source.index('def kitchen(')])
def plank(d,bounds,color='#73543d',n=500,angle=.08):
 speckled_polygon(d,color,wood+['#ac8e62','#977149','#573d31'],bounds,n,angle)
 line(d,'#49382d',2.0,.8)
def shelf(x,y,w):
 plank(f'M{x} {y}H{x+w}V{y+12}H{x}Z',(x,y,x+w,y+12),n=120)
 line(f'M{x+4} {y+2}H{x+w-4}','#bc9870',1.2,.7)
def hearth(x,y,w,h):
 speckled_polygon(f'M{x} {y}H{x+w}V{y+h}H{x}Z','#827261',WALL,(x,y,x+w,y+h),1000,.2)
 for row in range(6):
  yy=y+row*(h/6);line(f'M{x} {yy}H{x+w}','#5e5349',1.7,.65)
  for k in range(3):
   xx=x+18+k*w/3+(row%2)*13
   if xx<x+w-2:line(f'M{xx} {yy}v{h/6:.1f}','#65594d',1.2,.65)
 path(f'M{x+w*.18} {y+h}V{y+h*.48}Q{x+w*.50} {y+h*.18} {x+w*.82} {y+h*.48}V{y+h}Z','#2b2c29','#53483a',4)
 ellipse(x+w*.5,y+h*.86,w*.27,h*.15,'#c88441',op=.2)
 for q in [-1,1]:path(f'M{x+w*.5+q*23:.1f} {y+h-9}l{-q*40} -15l5 -8l{q*40} 15Z','#6d4832','#3f3028',1.3)
 path(f'M{x+w*.28} {y+h-15}Q{x+w*.25} {y+h*.78} {x+w*.44} {y+h*.60}Q{x+w*.42} {y+h*.80} {x+w*.53} {y+h*.70}Q{x+w*.72} {y+h*.83} {x+w*.64} {y+h-15}Z','#d9a064')
 path(f'M{x+w*.4} {y+h-15}Q{x+w*.37} {y+h*.84} {x+w*.5} {y+h*.75}Q{x+w*.62} {y+h*.88} {x+w*.55} {y+h-15}Z','#edc888')
 glow_at(x+w*.5,y+h*.79,w*.87,'#e5a760',.34)
 shelf(x-10,y-9,w+20)
 path(f'M{x-15} {y+h-4}H{x+w+15}L{x+w+34} {y+h+15}H{x-34}Z','#8c7761','#5a4e43',2)
def armchair(x,y,s=1,shade='#76664a',front=True):
 # Origin is seat level; legs made first; back is a softly rounded upholstered silhouette.
 P.append(f'<g transform="translate({x} {y}) scale({s})">')
 ellipse(0,91,73,9,'#26251f',op=.45)
 path('M-60 12L-47 9L-45 88L-58 94Z','#59422f','#392f28',2);path('M53 5L65 4L73 87H60Z','#60452f','#392f28',2)
 path('M-69 5L-62 -116Q-61 -143 0 -142Q59 -139 63 -116L69 5Z',shade,'#453b30',3)
 path('M-48 -112Q0 -127 46 -111L47 -24H-47Z','#8d7d5c','#64543f',2.0)
 for i in range(85):
  xx=R.uniform(-46,46);yy=R.uniform(-111,-24);brush(xx,yy,1.57,R.uniform(3,13),R.uniform(1,3),R.choice(['#a08c67','#746446','#82745a']),.67)
 path('M-70 -3L67 -3L76 28L-77 28Z','#89724e','#50402f',2)
 path('M-76 28H76L65 44H-66Z','#6d563b','#47392a',2)
 if front:chair_arms()
 P.append('</g>')
def chair_arms():
 path('M-79 -50Q-70 -62 -52 -51L-44 -22V31H-75Z','#846447','#493a2d',2)
 path('M49 -50Q65 -62 78 -49L84 -20V31H54Z','#846447','#493a2d',2)
 line('M-75 -53Q-62 -57 -50 -48M51 -49Q63 -56 76 -50','#b18d63',2.4,.8)
def iris_stitch(x,y,s=1):
 P.append(f'<g transform="translate({x} {y}) scale({s})">')
 path('M0 2Q-9 -4 -4 -9Q0 -4 4 -9Q9 -4 0 2Z','#927e91','#c2b0bf',.6)
 line('M0 1v7m0 -3l-4 -2','#788665',1.4,.9);P.append('</g>')
def widow(x,y,s=1):
 # Same base face and coat as porch. Lower body is a real bent seated silhouette.
 P.append(f'<g transform="translate({x} {y}) scale({s}) translate(-534 -110)">')
 # Shoes emerge below the hanging skirt and blanket; heels touch floor.
 path('M482 492Q497 488 514 502L515 514L475 515Q463 512 469 505Z','#423c32','#302c27',2)
 path('M555 493Q570 489 589 504L594 514L552 515Z','#494034','#302c27',2)
 d='M472 353Q504 366 534 366Q573 359 597 356Q620 401 614 444L594 506Q545 522 479 503L454 434Z'
 speckled_polygon(d,'#64573e',['#504b38','#887453','#716249','#938365'],(451,352,617,520),650,1.24);line(d,'#443b30',2,.8)
 d='M461 348Q520 371 604 347L608 453Q547 473 468 455Z'
 speckled_polygon(d,'#9b8762',['#af9c77','#9d8e6d','#84714e','#baa883'],(460,342,610,475),460,1.43);line(d,'#665b42',1.7,.85)
 line('M480 359Q481 403 481 453M524 367Q529 409 526 464M579 358Q583 410 582 457','#c4af86',2.1,.62)
 begin=len(P);mara_common(False);mara_hands()
 for i in range(begin,len(P)):
  for old,new in [('#644851','#655e43'),('#503744','#4b4c3d'),('#785862','#7e7555'),('#876469','#8f815f'),('#a17b75','#ad9b76'),('#503c43','#51493b'),('#49373b','#443b30'),('#71555b','#71684b'),('#72555c','#72674b'),('#635054','#6b6049')]:P[i]=P[i].replace(old,new)
 iris_stitch(590,327,1.1)
 P.append('</g>')
def desk_simple(x,y,w):
 # back plane, ledge, two legs in proper perspective.
 plank(f'M{x} {y}H{x+w}L{x+w+28} {y+43}H{x-25}Z',(x-25,y,x+w+28,y+43),n=370)
 path(f'M{x-25} {y+43}H{x+w+28}V{y+57}H{x-25}Z','#755438','#483729',2)
 for xx in [x-12,x+w+7]:
  path(f'M{xx} {y+57}h15v77h-13Z','#68503a','#48392d',1.8)
# 09 Living room: a warm place, a quietly empty seat and a recognisable elder.
room_base(11009);glow_at(245,304,250,'#efbc77',.32)
# Architectural continuity, opening back to kitchen on left and writing alcove on right.
rect(-222,103,238,301,'#493e32','#8e7354',7);path('M-205 113H6V398H-205Z','#776b54')
line('M-200 114V396M6 113V396','#c0a57b',3,.7)
hearth(135,191,160,199)
# framed landscape over mantel, everyday clock on inner wall
panel(163,69,114,92,'#776045',100);rect(175,81,90,68,'#596653')
path('M176 121Q204 99 225 113L265 102V149H176Z','#9c8b56');ellipse(245,92,6,6,'#c0b485')
path('M673 57H720V143H673Z','#735439','#4b3f30',2)
ellipse(696,84,17,17,'#ae9a74','#584b38',1.8);line('M696 84L695 71M696 84L705 89','#5d4b36',1.4)
line('M692 103V130','#99815c',1.7);ellipse(692,130,6,6,'#ba9059')
# warm window, same crossbars and four-pane proportion as kitchen.
arch_window(746,95,174,153,True)
path('M744 96Q761 121 758 219L777 231L777 100Z','#cbb99a','#96886c',1.4,.7)
path('M919 95Q901 125 907 221L887 231L887 100Z','#cbb99a','#96886c',1.4,.7)
# alcove desk visible beneath window, set away from foreground chairs.
desk_simple(813,295,136);paper(831,302,52,24,-7);cup_local(916,306,.65)
# quiet natural light and floor rug, not competing focal points
speckled_polygon('M288 444Q520 410 739 433L796 510Q533 555 245 527Z','#6e5945',['#6e5945','#7b6651','#a08a6a','#5d5241'],(243,413,800,554),900,.0)
line('M283 451Q529 423 738 441L777 503Q525 536 265 519Z','#a18a67',2.6,.68)
armchair(431,407,.86,shade='#73684d',front=False)
widow(430,182,.72)
P.append('<g transform="translate(431 407) scale(.86)">');chair_arms();P.append('</g>')
armchair(603,396,.88,shade='#79674c')
# the small table and familiar second tea cup sit between chairs
ellipse(513,476,42,6,'#322c24',op=.4);path('M503 380H518L517 469H505Z','#674a33','#44372a',2)
ellipse(510,377,40,12,'#ad885c','#503c2c',2.1);cup_local(507,364,.75);line('M511 361l2 2l3 -2','#5b4d3b',1.3,.9)
render('c1_living')
# 10 Window from outside of the established cream plaster/ochre timber house.
def outside_window(clear=False):
 wide_start(11010);grad('nightwall',['#645f56','#a38f75','#bbab8e']);rect(-360,0,1720,560,'url(#nightwall)')
 speckled_polygon('M-360 0H842V465H-360Z','#ad987a',WALL,(-360,0,842,465),3800,.16)
 # Side wall edge at right; view of wheat with low stone base and path.
 path('M843 0L897 43V465L843 482Z','#6f6d5d','#514e44',2.4)
 grad('nightout',['#253e59','#566b70','#9a8e60']);rect(898,0,462,560,'url(#nightout)')
 for i in range(1350):
  xx=R.uniform(900,1360);yy=R.uniform(0,560);brush(xx,yy,.1+.4*math.sin(xx*.014+yy*.019),R.uniform(8,38),R.uniform(1,5),R.choice(SKY if yy<320 else WHEAT),R.uniform(.23,.55))
 glow_at(1050,85,90,'#e5cf9c',.32);ellipse(1050,85,25,25,'#d6c194')
 speckled_polygon('M898 350Q1100 324 1360 341V560H898Z','#a58a50',WHEAT,(898,330,1360,560),1300,.25)
 for i in range(210):
  xx=R.uniform(904,1360);yy=R.uniform(354,560);q=(yy-330)/230;line(f'M{xx:.1f} {yy:.1f}q7 -11 {6+q*10:.1f} {-8-q*30:.1f}',R.choice(WHEAT),1+q,.65)
 speckled_polygon('M-360 466H842L897 445L905 467L842 513L-360 514Z','#8b7b66',WALL+EARTH,(-360,445,905,514),1300,.05)
 speckled_polygon('M-360 514H842L897 467V560H-360Z','#786c58',WALL+EARTH,(-360,468,898,560),950,.06)
 for yy in [527,551]:line(f'M-360 {yy}H842L897 {yy-35}','#5e594c',1.5,.54)
 # Front window is structurally inset narrow view, not a floating UI board.
 plank('M280 98H744V410H280Z',(280,98,744,410),'#70543b',820,1.42)
 rect(297,116,429,276,'#3b3830','#c3a77a',3.5)
 # A clipped interior view with matching chairs, hearth and cloth.
 global C;C+=1;cid=f'outsideView{C}';P.append(f'<defs><clipPath id="{cid}"><rect x="301" y="120" width="421" height="270"/></clipPath></defs><g clip-path="url(#{cid})">')
 rect(301,120,421,270,'#918067')
 speckled_polygon('M301 120H722V344H301Z','#8a765b',WALL,(301,120,722,344),1150,.2)
 plank('M301 344H722V394H301Z',(301,344,722,394),'#73583e',290)
 hearth(317,208,98,135);armchair(483,330,.61,shade='#73684d')
 armchair(608,326,.63,shade='#79674c')
 ellipse(545,332,25,7,'#b38e60','#493b2c',1.5);cup_local(545,323,.48)
 path('M310 124Q332 165 318 278L344 292L351 126Z','#c8b59a','#8b7c66',1.4,.84)
 path('M715 123Q697 163 703 281L675 292L668 126Z','#c8b59a','#8b7c66',1.4,.84)
 P.append('</g>')
 state_rng=R.getstate()
 if not clear:
  # Fog is a translucent physical condensation layer with irregular edge brush marks.
  P.append(f'<g clip-path="url(#{cid})">')
  rect(301,120,421,270,'#b9c2b2',sw=0)
  # underlying furnished shapes still visible via a soft translucent fog layer by rebuilding alpha.
  P[-1]=P[-1].replace('/>',' opacity=".61"/>')
  for j in range(510):
   xx=R.uniform(301,722);yy=R.uniform(120,390);brush(xx,yy,1.37,R.uniform(8,28),R.uniform(1.5,5),R.choice(['#d1d4c5','#8dada9','#bcc9bd']),R.uniform(.10,.24))
  for j in range(24):
   xx=R.uniform(307,715);yy=R.uniform(128,369);line(f'M{xx:.1f} {yy:.1f}l1 {R.uniform(3,12):.1f}','#dce1d4',.8,.46)
  P.append('</g>')
 R.setstate(state_rng)
 # mullion, sash right side in angled open position, actual hinges and latch.
 line('M512 118V392M298 253H728','#574531',11,.99)
 line('M513 122V389M301 248H723','#d1b28a',2.6,.8)
 path('M724 120L695 142V374L724 393Z','#644b37','#443729',2.2)
 line('M707 136V377','#bfa17a',2.4,.8)
 for yy in [163,326]:path(f'M715 {yy}l12 -6v21l-12 7Z','#918064','#5c4e3b',1.3)
 path('M687 250Q704 246 709 253L708 265L697 268L685 264Z','#a18956','#554634',1.6)
 for j in range(6):
  line(f'M{682+j*2.4:.1f} {242+j*.7:.1f}l{4+j*.5:.1f} 19','#c9b493',1.6,.82)
 path('M275 397H748L775 419H248Z','#927d62','#514638',2.7)
 line('M262 418H761','#c6ac82',2,.68);path('M248 419H775V429H248Z','#675b4d')
 # Left wall rain pipe and weathered plaster, small grounded stone plinth.
 line('M108 0V465Q110 493 135 498','#544b3f',13);line('M112 0V463','#898069',2.3,.76)
 for i in range(14):
  x=R.uniform(-300,230);y=R.uniform(440,499);brush(x,y,.12,R.uniform(14,46),3,R.choice(EARTH),.65)
 render('c1_window_clear' if clear else 'c1_window',clear)
outside_window(False);outside_window(True)
# 11 Pantry: old arrival basket on counter, envelope and clip are physically removable.
def jar(x,y,s,col):
 P.append(f'<g transform="translate({x} {y}) scale({s})">')
 path('M-20 -48Q-23 -36 -26 -24L-24 -2Q0 9 24 -2L26 -24Q23 -36 20 -48Z',col,'#50483b',2)
 ellipse(0,-48,20,5,'#ad9d79','#6f5f45',1.3);ellipse(0,-48,14,3,'#655747')
 line('M-17 -38L-19 -8','#c5b38e',2,.56);path('M-25 -32H25V-13H-25Z','#b5a285',op=.75)
 P.append('</g>')
def sack(x,y,s=1):
 P.append(f'<g transform="translate({x} {y}) scale({s})">')
 d='M-26 -73Q-15 -66 0 -70Q15 -65 22 -74L23 -58Q48 -34 41 -2Q-10 12 -41 -4Q-48 -31 -25 -57Z'
 speckled_polygon(d,'#9b8a68',['#b8a17a','#9b8a68','#83775c','#c6b38d'],(-47,-74,46,13),210,1.15);line(d,'#63553f',1.6,.9);line('M-24 -58Q0 -62 23 -58M-16 -54Q-12 -31 -16 -11','#6d5b42',1.8,.8);P.append('</g>')
def basket():
 path('M380 355Q455 337 535 352L520 406Q456 422 395 407Z','#6e573a','#4a3c2d',2)
 ellipse(458,354,79,15,'#493d2c','#a78a5c',2)
 path('M389 356Q457 367 530 354L520 405Q455 422 395 406Z','#93764e','#5b492f',1.8)
 for yy in range(365,407,7):
  line(f'M394 {yy}Q458 {yy+10} 524 {yy-1}','#c09b62',2.5,.88)
 for xx in range(398,527,9):
  line(f'M{xx} 362Q{xx-2} 385 {xx+1} 406','#6f5737',1.9,.8)
 line('M382 355Q452 374 535 354','#c6a46b',4.8,.9)
def envelope():
 path('M415 340L505 335L526 365L427 371Z','#3e3126',op=.40)
 path('M412 335L503 330L523 360L423 366Z','#c5ad81','#7f6d50',1.35)
 path('M412 335L461 351L503 330M423 366L461 348L523 360','none','#967c55',1.25,.86)
 path('M503 330L511 341L499 343Z','#e0ca99','#a99469',.8)
def clip():
 # Tangible bent spring-steel paper clip on low cabinet.
 P.append('<g transform="translate(591 365) rotate(-12) scale(.72)">');path('M-22 -5Q-22 -12 -13 -12H17Q27 -12 27 -1Q27 9 16 9H-13Q-19 9 -19 3Q-19 -3 -12 -3H15','none','#393b37',3.1)
 path('M-21 -6Q-21 -13 -12 -13H17Q26 -13 26 -2Q26 8 16 8H-12Q-18 8 -18 2Q-18 -4 -11 -4H15','none','#b1b0a0',1.4);P.append('</g>')
def pantry(mode):
 room_base(11011)
 # Timber shelves on right wall, access to kitchen on left, low cabinet central.
 path('M100 401V113H253V401Z','#493f32','#a28560',6);path('M113 123H238V395H113Z','#514d3e');glow_at(186,229,170,'#c0a472',.25)
 path('M115 124L148 155V314L115 395Z','#655442','#443a2e',1.5)
 path('M236 124L204 155V314L236 395Z','#7d674b','#4a3b30',1.5)
 path('M148 155H204V314H148Z','#9c8564')
 plank('M148 314H204L238 395H113Z',(112,313,239,398),'#795b3d',260)
 for x in [675,965]:
  plank(f'M{x} 66H{x+22}V396H{x}Z',(x,65,x+22,397),'#5f4b36',180,1.5)
 for yy in [156,261,370]:
  shelf(675,yy,314)
  if yy<350:
   for j in range(5):
    xx=706+52*j
    if yy==261 and j>2:sack(xx,yy,.63)
    else:jar(xx,yy-2,.64,R.choice(['#a08a65','#847a62','#ad9873','#7f7562']))
  else:
   sack(739,yy,.9);sack(825,yy,.85);jar(921,yy,.82,'#9e8a66')
 # Cabinet and countertop: top plane is large enough for loose papers and basket.
 ellipse(473,510,222,17,'#352d24',op=.45)
 plank('M286 321H613L648 422H252Z',(252,319,650,423),'#99744b',940,.08)
 path('M252 422H648V443H252Z','#805d3b','#453629',2.4)
 plank('M263 443H637V506H263Z',(262,443,638,508),'#6b5139',470)
 line('M274 480H625M449 443V478','#4a3c2c',2.2,.82)
 for x in [355,539]:ellipse(x,461,11,4,'#a78b5d','#5f4f39',1.2)
 for x in [272,616]:path(f'M{x} 506h16v22h-16Z','#695039','#403329',1.3)
 # scattered account pages, small real scale
 paper(280,365,66,37,-11);paper(306,377,59,36,6)
 basket()
 # Save random state because pickup variants must have identical other paint strokes.
 if mode=='base':
  # Broken paper pieces with visible jagged seams on the actual basket lip.
  for d in ['M418 330l26 -5 4 12 -7 7 -20 -2Z','M451 329l27 -3 8 14 -15 6 -13 -6Z','M485 332l26 -1 8 9 -9 14 -19 -3Z','M430 350l21 -4 12 9 -4 10 -27 1Z']:
   path(d,'#d8c399','#806949',1.2)
  line('M427 334l12 -2M461 336l12 0M492 339l16 -1M440 358l16 1','#72573a',1.2,.7)
 elif mode=='reconstructed':envelope()
 # scale at left wall shelf and sacks on floor.
 shelf(-105,282,184);path('M-35 277H38L28 269H-25Z','#746b54','#4c483a',1.5);path('M0 269V230M-42 230H42','#625945','#aaa085',2)
 ellipse(-39,249,29,8,'#a28d61','#6b5e47',1.4);ellipse(39,249,29,8,'#a28d61','#6b5e47',1.4)
 line('M-42 230L-67 247M-42 230L-12 247M42 230L10 247M42 230L68 247','#a59269',1.6,.82);sack(46,493,1.0)
 render('c1_pantry' if mode=='base' else 'c1_pantry_'+mode,mode!='base')
for mode in ['base','reconstructed']:pantry(mode)
# 12 Desk: time is in lifelike documents, not built into a giant puzzle keyboard.
room_base(11012)
# desk is the same alcove visual language as 09, but nearer camera.
arch_window(125,67,165,144,False);glow_at(205,148,105,'#91a69d',.24)
# three pinned consecutive date sheets under one small hanging calendar header.
path('M579 93H872V237H579Z','#5e4c37','#483c30',2)
line('M599 93L726 67L851 93','#b4a079',1.8,.8);ellipse(726,67,3,3,'#b1a07b')
rect(586,100,279,28,'#947e5f','#604f3c',1.8);text(725,118,'十月 · 记事',15,'#e0cba5')
for x,n in [(590,23),(682,24),(774,25)]:
 path(f'M{x} 128L{x+88} 129L{x+85} 220L{x+3} 219Z','#cec0a0','#89765c',1.4)
 for j in range(40):
  xx=R.uniform(x+7,x+79);yy=R.uniform(134,213);brush(xx,yy,-.1,R.uniform(3,9),1.4,R.choice(['#b19c79','#d1c4a1','#bca986']),.40)
 ellipse(x+44,130,2.5,2.5,'#695d49')
 text(x+44,160,'10月',11,'#756044');text(x+44,186,str(n),22,'#65533f')
 line(f'M{x+12} 198h64M{x+12} 205h58','#9d8b6b',1.1,.60)
 # modest fold at paper corner.
 path(f'M{x+73} 220L{x+85} 208V220Z','#b2a183','#917d60',.7)
# restrained writing lamp has a base sitting on tabletop.
ellipse(471,513,350,28,'#342c25',op=.43)
plank('M179 258H775L847 425H108Z',(108,257,850,426),'#a17b51',1900,.05)
path('M108 425H847V448H108Z','#795637','#44362b',3)
for x in [127,813]:
 path(f'M{x} 448h22l-4 105h-17Z','#6c4c33','#3d3128',2)
line('M119 428H836','#c29d68',2,.72)
# open household ledger, actual spine, two bent sheets on desk plane.
path('M174 297Q242 278 321 294Q396 269 478 289L494 403Q406 391 323 415Q245 402 160 414Z','#5c4833','#3e342a',2.4)
path('M179 296Q251 283 320 297Q393 276 474 290L488 395Q404 384 323 406Q245 394 168 407Z','#dbca9f','#a18b62',1.8)
line('M320 297L323 406','#937d56',3)
for x0,x1 in [(191,307),(331,466)]:
 for y in range(308,390,11):line(f'M{x0} {y}L{x1} {y-3}','#8f7e5f',1.2,.55)
# Readable evidence supplied via observation text; handwritten titles remain understated.
text(245,324,'十月',13,'#766346')
for y,n in [(344,23),(364,24),(384,25)]:
 text(202,y,str(n),10,'#7a6045');line(f'M219 {y-4}h68','#72604a',1.0,.65)
# letters, stamp box, ink pot and nib sit on desk surface.
paper(527,333,112,64,-12);line('M645 367L686 336','#554538',5,.88);line('M686 336L696 329','#ceb184',2.6,.88)
path('M698 311L756 310L770 326L706 327Z','#ac8a5b','#594733',1.5);path('M706 327H770V352H706Z','#785938','#493a2b',1.8)
for j in range(3):path(f'M{712+j*18} 315l14 0l3 8h-15Z','#bdad86','#7f7054',.8)
ellipse(675,293,17,7,'#443f35','#726149',1.5);path('M660 287L663 271H685L690 287Z','#4e5148','#3b3d36',1.5);ellipse(673,271,11,4,'#353831','#8d8165',1.1)
ellipse(516,271,31,5,'#392f25',op=.5);lamp_on(486,204,.68)
# nearby chair pushed under desk; silhouette only below, appropriate height.
line('M448 448L444 505M505 448L512 505','#7f6040',7,.85);line('M441 501H514','#99764d',8,.8)
render('c1_desk')
