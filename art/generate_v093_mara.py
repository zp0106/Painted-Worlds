"""V0.9.3: two Mara scenes share one vector character and grounded furniture.
The approved V0.9.2 room palette and recognizable surrounding composition remain.
"""
from pathlib import Path
from PIL import Image
import tempfile,subprocess
BASE=Path(__file__).resolve().parent
legacy=(BASE/'generate_v092_early.py').read_text()
exec(legacy.split('# 01 station interior.')[0])

def mara_common(standing=False):
    # One consistent widow/innkeeper; small, anatomically contiguous silhouette.
    # All coordinates local to the inn reference. Lighting from upper left.
    if standing:
        ellipse(540,605,75,9,'#2a2825',op=.5)
        texture_poly('M477 358Q510 371 535 365Q565 364 594 357L606 586Q537 602 469 587Z',
                     '#503c43',['#49373b','#635054','#766060','#473b40'],(468,350,608,597),200,1.5,'#3b3035')
        path('M487 580L519 580L518 605L480 607Q470 606 475 600Z','#3b3835','#272523',2)
        path('M553 581L584 580L595 601Q600 607 587 608L552 606Z','#3b3835','#272523',2)
        line('M527 379V589M565 379l11 204','#96786a',2,.4)
    # Hair joins to face and rests at nape. Deliberately soft silhouette.
    texture_poly('M489 144Q485 119 515 111Q551 99 578 126Q590 142 588 169L582 210Q570 231 553 235L511 235Q489 227 481 206L485 164Z',
                 '#797368',['#90877b','#b3a492','#777064','#9e9688'],(480,105,590,236),180,-.85,'#4b4842')
    # Body and sleeves overlap shoulder/neck seam, not head floating over jacket.
    texture_poly('M493 239Q509 231 518 231L551 233Q575 227 594 239Q622 253 628 291L621 365Q592 390 535 391Q485 390 446 369L440 294Q442 261 470 247Z',
                 '#644851',['#503744','#785862','#876469','#a17b75'],(440,225,630,392),350,1.46,'#49373b')
    # Neck visibly emerges from beneath jaw into collar.
    texture_poly('M518 207Q534 219 551 206L554 234Q553 247 536 253Q522 247 514 235Z',
                 '#ae8568',['#9e765f','#bf9674','#d2aa85','#966c54'],(514,206,555,254),60,1.35,'#795949')
    path('M518 221Q536 229 551 217L552 227Q536 235 519 228Z','#8c6655',op=.68)
    # Scarf collar lies on shoulders, rather than hiding the neck/head join.
    path('M489 239L515 228Q518 244 536 253Q553 241 554 228L581 240L562 263L536 270L510 262Z','#9e8569','#624d3e',2)
    path('M515 235L536 253L526 266L507 254Z','#b6a080',op=.75)
    path('M554 234L536 253L548 267L565 253Z','#b69a79',op=.72)
    # Earrings not needed; restrained eyes, warm nose and cheek, textured skin.
    texture_poly('M503 143Q524 135 548 139Q563 143 568 162L568 183Q565 204 552 218Q542 225 533 224Q515 219 504 202Q497 185 498 166Z',
                 '#be9473',['#b08a6d','#d0a582','#c49a7a','#a77e65'],(497,137,569,226),150,1.46,'#876754')
    path('M504 152Q501 178 507 195Q513 210 524 216Q515 218 506 209Q492 187 498 158Z','#9f765e',op=.55)
    path('M535 142Q554 144 563 157L565 173Q556 158 546 152Z','#d1af8f',op=.35)
    # Hair overlaps temples and forehead, never floats separately.
    path('M492 163Q492 136 513 122Q533 111 552 120Q569 127 578 145Q568 151 565 173L560 155Q540 143 529 130Q514 140 501 156L500 180Z','#92877a','#6b665d',1.6)
    for i in range(38):
        x=R.uniform(498,569);y=R.uniform(119,146)
        brush(x,y,-.65,R.uniform(5,11),1.8,R.choice(['#b6aa9b','#8f8175','#c9b9a2','#777266']),.6)
    line('M510 170Q520 166 528 170M544 170Q553 167 561 172','#6a5449',1.5)
    ellipse(520,175,2.6,2.5,'#354144');ellipse(552,175,2.7,2.5,'#354144')
    line('M534 177L531 190Q536 194 540 190M522 203Q534 207 547 203','#865d50',1.5)
    line('M509 184l7 2M555 184l6 -1M516 208l3 3M551 208l-3 3','#8f705e',1.1,.6)
    # Garment folds set direction of limbs, with elbow and hand joints.
    line('M469 265Q475 294 488 313M591 262Q590 291 582 311M528 276V318','#a67f78',2.2,.55)
    path('M448 269Q459 266 475 282L490 325L522 343L516 359L479 356Q465 352 460 339L448 304Z','#71555b','#46343b',2)
    path('M609 268Q621 271 625 292L616 333Q609 350 591 356L559 361L548 344L582 326L593 289Z','#72555c','#48353d',2)
    line('M454 294Q463 321 477 338L507 350M617 290L604 337L575 350','#a17b73',2.2,.65)

def mara_hands():
    path('M507 343L523 345Q532 344 537 350L554 356L551 364Q540 370 525 365L509 359Z','#b78e72','#805e50',1.5)
    path('M566 343L551 347L534 354Q528 358 532 363Q539 369 553 367L572 359Z','#bf9778','#805d50',1.5)
    line('M524 352l12 6M528 355l13 6M553 354l-12 6M558 356l-12 6','#835e50',1,.78)

def grounded_floor(vx,vy):
    P.append(f'<defs><clipPath id="floorOnly"><rect x="0" y="{vy}" width="1000" height="{560-vy}"/></clipPath></defs><g clip-path="url(#floorOnly)">')
    floor(vx,vy);P.append('</g>')
    line(f'M0 {vy}H1000','#3c3731',3,.78)

# Inn: preserve layout and color, rebuild the three grounded structures.
ambient(9302);grounded_floor(565,421)
ellipse(270,296,290,235,'url(#warm)')
texture_poly('M0 0H166V421H0Z','#384d49',green,(0,0,166,421),390,1.36)
panel(27,62,123,67,'#67543b');small_symbol(88,89,'iris',.62);text(88,119,'鸢尾旅店',15)
arch_window(180,59,212,236,False)
panel(173,297,232,18,'#775a43')
# Lantern bottom y≈299, physically seated on sill, slight contact shadow.
ellipse(257,299,42,6,'#332f2a',op=.6);lamp_on(219,219,.86)
# Freestanding right cabinet with plinth, feet, side panel and cast shadow.
ellipse(847,443,130,14,'#262824',op=.45)
path('M720 120L699 130V421L720 430Z','#584332','#382f29',2)
panel(720,116,254,302,'#674d39',400);panel(729,125,235,35,'#826449');text(848,149,'寄存柜',18)
for x,k in [(734,'left'),(814,'right'),(894,'star')]:
    panel(x,169,66,216,'#584537',60);line(f'M{x+8} 179h50v194h-50Z','#96734f',2)
    ellipse(x+32,242,18,18,'#404a43','#b99765',2);small_symbol(x+32,242,k,.42);ellipse(x+51,313,4,5,'#c7a16a')
panel(720,394,254,25,'#70543c',70);line('M724 420H974','#362d27',3)
for x in (735,942):panel(x,419,18,23,'#513d2d',20)
# Mara, counter physically spans beneath her arms; matched front horizontal edges.
mara_common()
ellipse(535,474,195,17,'#282724',op=.45)
# back/top plate horizontal in same one-point projection; edge thickness joined directly
texture_poly('M402 347H650L710 383H348Z','#93704f',wood,(348,347,710,383),200,-.06,'#47362c')
path('M348 383H710V396H348Z','#6c4b35','#3a2e27',2)
texture_poly('M356 396H702V478H356Z','#70513b',wood,(356,396,702,478),240,.08,'#3a2f29')
for X in [370,526,688]:line(f'M{X} 400V474','#a17b55',2,.6)
line('M358 465H700','#3f3229',3);line('M359 397H700','#ad8157',1.5,.65)
# Contact shadow and hands drawn over top so wrists rest on desk plane.
ellipse(540,365,54,8,'#4d3c30',op=.42);mara_hands()
# Low near table unchanged composition, horizontal tabletop and floor contact.
wood_table('M70 412L325 388L379 457L80 482Z','M80 482L379 457V479L80 503Z')
line('M101 498L91 560M352 482L369 560','#3e3028',8)
cup(157,424,.92);cup(287,435,.90);paper(223,405,46,29,-7)
finish('inn')

# Album room: same base design, visible Mara standing in open doorway.
ambient(9310);grounded_floor(610,413)
ellipse(139,340,350,285,'url(#warm)')
texture_poly('M20 93L177 93V403H20Z','#6c5748',wood+wall,(20,93,178,403),290,0,'#4a3f36')
path('M43 181Q97 119 153 181V395H43Z','#2b2b2b','#94785e',6)
for y in [113,145,177,215,253,292,330,369,400]:line(f'M20 {y}H177','#4f4942',1.5,.6)
path('M77 371l32 -12l19 14l-10 9H68Z','#704a32','#302923',1.4);ellipse(96,340,86,108,'url(#warm)')
path('M76 366Q68 345 91 318Q91 349 108 335Q118 349 114 367Z','#aa7642',op=.75)
panel(10,93,177,19,'#8a6647')
for x in [226,381,537,676,895]:line(f'M{x} 34V409','#2c3b3a',1.4,.38)
# Doorway has a visible opening and an actual threshold, with her feet on floor.
panel(706,126,178,281,'#76543c',230);rect(721,140,147,255,'#2c302d','#b7986a',2)
path('M722 139L745 157V395L723 395Z','#866547','#4d3b2e',2)
ellipse(735,274,4,6,'#b9a16a','#544638',1)
path('M716 393H873L884 414H707Z','#776048','#42382e',2)
ellipse(802,320,112,145,'url(#warm)')
mara_begin=len(P)
P.append('<g transform="translate(798 138) scale(.54) translate(-534 -110)">')
mara_common(True);mara_hands();P.append('</g>')
mara_end=len(P)
arch_window(902,103,80,169,False)
wood_table('M72 315L480 258L645 403L73 468Z','M73 468L645 403V437L73 504Z')
path('M96 494V560H120L138 489M580 443V560H601L613 441Z','#4f382c','#332c27',2)
path('M174 299Q245 281 314 273Q393 250 472 277L462 368Q397 358 320 387Q240 387 174 369Z','#d4bc91','#7d6348',2.7)
line('M314 273L320 387','#7e674d',3.5)
for y in range(310,353,8):line(f'M188 {y}L291 {y-10}','#8b7656',1.1,.6)
path('M323 304L417 286L427 344L343 354L335 335L346 329Z','#b5a080','#6f5c49',2)
path('M342 307L407 296L414 337L354 344Z','#52616a')
cup(552,352,.75);paper(504,303,57,30,-11)
line('M168 368L174 372M468 367L460 378','#765c43',2,.8)
finish('album')
# Remove only the character group; every other brush stroke remains identical.
(BASE/'album_departed.svg').write_text(''.join(P[:mara_begin]+P[mara_end:])+'</svg>',encoding='utf-8')
for name in ('inn','album','album_departed'):
    p=BASE/(name+'.svg')
    with tempfile.TemporaryDirectory() as tmp:
        out=Path(tmp)/'scene.png'
        subprocess.run(['inkscape',str(p),'--export-filename='+str(out)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        Image.open(out).convert('RGB').save(p.with_suffix('.jpg'),quality=88,optimize=True)
    p.unlink()
# Only regenerate these two margins, using the established edge-continuation brush method.
margin_source=(BASE/'generate_v092_early_margins.py').read_text()
exec(margin_source.replace("scenes=['station','inn','cabinet','street','studio','threshold','frame_back','album','florist','crossing']","scenes=['inn','album']"))
