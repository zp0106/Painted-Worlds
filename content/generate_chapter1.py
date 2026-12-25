"""Author V1.0 first eight chapter-one scenes as coherent reusable data."""
from pathlib import Path
import json
p=Path(__file__).with_name('mvp.json');d=json.loads(p.read_text()); S=d['scenes']; T=d['transitions']
def obj(id,label,rect,text='',**kw):return dict(id=id,label=label,rect=rect,text=text,**kw)
def nav(id,label,rect,dest,requires=(),text=''):
 return obj(id,label,rect,text,goto=dest,nav=True,nav_text=label,requires=list(requires),blocked='这里还有没有核对的线索。')
def back(id,dest,label='‹ 返回'):
 return nav(id,label,[25,420,160,52],dest)
def forward(id,dest,label,req=()):return nav(id,label,[780,478,195,52],dest,req)
def obs(id,label,rect,text,*flags):return obj(id,label,rect,text,flags=list(flags),remember=True)
def scene(id,num,title,intro,hint,hotspots,**kw):
 S[id]=dict(title=f'{num:02d}  {title}',art=id+'.jpg',intro=intro,hint=hint,chapter='chapter_1',location=title,purpose=hint,visual_anchors=title,hotspots=hotspots,guide_points=[],**kw)
cross=next(a for a in S['crossing']['hotspots'] if a['id']=='cross');cross.update(goto='c1_entry',reusable_flag='prologue_complete',text='我握紧来信，跨过那道门槛。',repeat='我再次望向画里的麦田。');cross.pop('once',None)
T['crossing>c1_entry']='脚落在泥土上。刚才还在画框里的麦田，此刻竟有了风的重量。'
scene('c1_entry',1,'画框的另一侧','麦浪在风里微微起伏。一条泥径通向远处，那棵老树似曾相识。','这里的痕迹，和我方才看见的原画有所不同。',[
 obs('entry_frame','微光的画框',[45,102,150,240],'画框只有一线微光，像刚刚走过的门。', 'c1_entry_frame'),
 obs('entry_tracks','泥径脚印',[345,321,260,145],'地上有两组脚印，一组较深，一组较浅。','c1_entry_tracks'),
 obs('entry_wheat','麦穗',[690,285,190,125],'麦穗擦过我的手，竟然有温度。'),
 back('back_crossing','crossing','‹ 回望门槛'),forward('to_fork','c1_fork','沿田径前行 ›',['c1_entry_frame','c1_entry_tracks'])])
scene('c1_fork',2,'田间的三岔路','泥路在眼前分成三股。远处，那棵树仍然立在麦田里。','脚印不只是一种形状，还记录走过的方向。',[
 obs('fork_left','左侧石墙小径',[55,236,223,170],'左边的痕迹在石墙前中断了。','c1_fork_left'),
 obs('fork_right','右侧水洼',[700,237,220,190],'这一路有动物留下的浅印，脚印后来消失在水里。','c1_fork_right'),
 obs('fork_tracks','交会的泥地',[414,380,215,80],'两组成人脚印一直并行，在岔口往坡上收窄。','c1_fork_tracks'),
 obj('fork_center','通往风车的泥径',[486,249,137,109],'成对的脚印还延伸向那座坡。',goto='c1_mill',requires=['c1_fork_left','c1_fork_right','c1_fork_tracks'],flags=['c1_fork_proven'],blocked='还需要核对三条泥路上的痕迹。',remember=True),back('back_entry','c1_entry')])
scene('c1_mill',3,'失风的旧风车','风吹弯了麦子，坡上的旧风车却纹丝不动。','观察风存在的证据，再找机械不转的原因。',[
 obs('mill_wings','风车叶片',[410,54,337,241],'叶片没有破损。远处的麦穗都朝着一边。','c1_mill_wings'),
 obs('mill_rope','断掉的牵拉绳',[320,294,142,135],'牵拉绳断了，木杆跌在轮轴底部。','c1_mill_rope'),
 obj('mill_brake','卡住的木杆',[470,303,190,109],'我把木杆推回原来的卡位。叶片随风缓缓转动，麦穗下露出脚印。',requires=['c1_mill_wings','c1_mill_rope'],flags=['c1_wind_free'],once='c1_wind_free',repeat='风车已经随风转动。',blocked='还需要观察风车与牵拉装置。',remember=True),back('back_fork','c1_fork'),forward('to_bridge','c1_bridge','循着脚印 ›',['c1_wind_free'])],variants=[{'when':'c1_wind_free','art':'c1_mill_free.jpg'}])
scene('c1_bridge',4,'河沟与旧栈桥','浅水在桥下流淌。湿泥上的脚印到了对岸。','桥面松动，但附近似乎掉落了原来的支撑物。',[
 obj('bridge_board','松动的桥板',[360,215,300,203],'桥边有一处楔形的缺口。桥板一受力就会歪斜。',flags=['c1_bridge_seen'],remember=True,item_variant={'label':'桥板支座','text':'木楔的磨损端与支座吻合。桥板稳稳落回原位。','item':'wood_wedge','requires':['c1_bridge_seen','inspected:wood_wedge:front'],'flags':['c1_bridge_fixed'],'retire':['wood_wedge'],'remember':True,'remember_id':'bridge_fixed','feedback':'木楔已固定桥板'}),
 obj('bridge_wedge','河岸短木楔',[273,420,94,64],'一截原本用来卡住桥板的木楔。',gain=['wood_wedge'],flags=['c1_wedge_found'],once='c1_wedge_found',repeat='木楔已经取走。',remember=True),
 obs('bridge_tracks','对岸足迹',[690,215,190,114],'对岸的两组脚印依然并行，朝屋子去。','c1_bridge_tracks'),
 back('back_mill','c1_mill'),forward('to_path','c1_path','走过栈桥 ›',['c1_bridge_fixed','c1_bridge_tracks'])],variants=[{'when':'c1_bridge_fixed','art':'c1_bridge_fixed.jpg','hide_hotspots':['bridge_wedge']},{'when':'c1_wedge_found','art':'c1_bridge_empty.jpg','hide_hotspots':['bridge_wedge']}])
scene('c1_path',5,'月光落在田埂上','田埂上的脚印一度分成两道。远处的屋窗在风中时明时暗。','想一想，哪一道痕迹会随着灯光的位置改变。',[
 obs('path_moon','老树与月光',[175,36,165,196],'树枝的影子向右前方延伸，随风变长又变短。','c1_path_moon'),
 obs('path_shadow','泥地边缘',[355,335,155,82],'斜影边缘不断改变，泥地较深处的鞋印轮廓却始终不变。','c1_path_shadow'),
 obs('path_warm','远窗暖光',[685,169,146,108],'窗帘晃动时，浅浅的痕迹会忽然不见。','c1_path_warm'),
 obj('false_track','树影中的小径',[242,269,172,62],'这道窄痕随光影稍稍移位，渐渐消失。',wrong=True,requires=['c1_path_moon','c1_path_shadow','c1_path_warm']),
 obj('real_track','田埂深处的泥痕',[530,277,190,134],'泥痕没有移动，沿着它，我终于走向那座小屋。',requires=['c1_path_moon','c1_path_shadow','c1_path_warm'],flags=['c1_path_proven'],goto='c1_house',remember=True,blocked='还需要比较月光和泥痕。'),back('back_bridge','c1_bridge')])
scene('c1_house',6,'麦田尽头的小屋','一座小屋静静待在麦田边。窗里透出一点暖色。','屋子里似乎有人。',[
 obs('house_shoes','门旁泥地',[421,419,176,55],'门旁有两双不同大小的磨损鞋印。','c1_house_shoes'),
 obs('house_window','暖光的窗',[655,210,165,145],'窗帘里透过一盏灯。有人轻声说：「天还早吗？我再等一会儿。」','c1_house_window'),
 obj('house_knock','木门',[440,214,146,191],'老妇人应了一声，门缓缓打开。',requires=['c1_house_shoes','c1_house_window'],flags=['c1_house_found'],goto='c1_porch',blocked='先看看屋前留下的生活痕迹。'),back('back_path','c1_path')])
scene('c1_porch',7,'门廊上的两件雨衣','门里很暖，门边的老妇人似乎一直在等谁。','两件衣物上的痕迹并不一样。',[
 obs('porch_coats','两件雨衣',[170,99,258,260],'大雨衣干燥，积了一层尘；另一件披肩还带着湿气。','c1_porch_coats'),
 obj('porch_mara','老妇人',[566,188,157,315],'「别把门闩上。他回来总先在这里抖掉雨水。」我问她等谁。她看向田里：「等一个会回来的人。」',flags=['c1_porch_entered'],remember=True),
 obs('porch_wood','门边柴篮',[330,380,132,64],'柴篮里放着刚捆好的干柴。'),back('back_house','c1_house'),forward('to_kitchen','c1_kitchen','走进屋里 ›',['c1_porch_coats','c1_porch_entered'])],npc_profiles={'porch_mara':{'eyes':[[627.32,239.3],[647.16,239.3]],'mouth':[636,256.66],'skin':'#c09a78','lip':'#7c5046','mouth_width':15.5,'blink':6.8,'speech_speed':5.2,'face_scale':0.62}})
scene('c1_kitchen',8,'两个人的晚餐','屋里摆着两套餐具。桌角的裂纹，似乎在哪里见过。','物件有时比一张脸更可靠。',[
 obj('kitchen_table','餐桌',[226,291,507,169],'桌角那道细裂纹分成两支。窗是四格的，两套餐具还留在原处。',flags=['c1_table_seen'],remember=True,item_variant={'label':'餐桌与旧照片','text':'照片中的桌角裂纹、四格窗和两套餐具与这里吻合。一只空杯上仿佛出现淡淡的热气。','item':'old_photo','requires':['c1_table_seen','inspected:old_photo:front'],'flags':['c1_photo_matched'],'remember':True,'remember_id':'c1_photo_match','feedback':'照片仍保留 · 屋里的摆设与照片吻合'}),
 obs('kitchen_cups','两只茶杯',[358,252,217,39],'一只杯子的杯垫干净，另一只留着旧茶渍。','c1_kitchen_cups'),
 obs('kitchen_chair','磨损的椅背',[755,257,128,182],'这把椅子的磨损痕迹很深，另一把却像很久没人坐过。','c1_kitchen_chairs'),
 back('back_porch','c1_porch'),obj('stage_done','继续调查 ›',[780,478,195,52],'我认出了这张桌子，却仍不知道老妇人等待的人是谁。',requires=['c1_photo_matched'],nav=True,nav_text='继续调查 ›',once='c1_part1_complete',flags=['c1_part1_complete'],repeat='第一章后续仍在制作中。')],variants=[{'when':'c1_photo_matched','art':'c1_kitchen_matched.jpg'}])
# The two object uses have one physical hotspot each; no alternate invisible hitbox.
# Item variants inherit the observed object flag rather than knowing a particular scene.
for name,aid,flag in [('c1_bridge','bridge_board','c1_bridge_seen'),('c1_kitchen','kitchen_table','c1_table_seen')]:
 a=next(x for x in S[name]['hotspots'] if x['id']==aid);a['item_variant']['observe_flag']=flag
# Existing old photo remains active in chapter one. Local wedge is not a cross-chapter item.
d['items']['wood_wedge']={'name':'木楔','symbol':'楔','description':'一截小木楔，尖端的磨损符合长期敲入支座的痕迹。','back':'wood_wedge','back_description':'宽端残留潮湿的泥，尖端已经被压得发亮。','archive_visible':False}
for a,b,v in [('c1_entry','crossing','我回望刚刚跨过的门槛。'),('c1_entry','c1_fork','我沿泥径走到分岔的路口。'),('c1_fork','c1_entry','我循着来时的痕迹回到画框边。'),('c1_fork','c1_mill','两组脚印爬过一座小坡。那里有一座旧风车。'),('c1_mill','c1_fork','我下了小坡，回到三岔路。'),('c1_mill','c1_bridge','麦浪让开一线，河沟上的木桥出现在眼前。'),('c1_bridge','c1_mill','我沿着沟边回望风车。'),('c1_bridge','c1_path','两组脚印越过小桥，在月下的田埂重新出现。'),('c1_path','c1_bridge','我回到沟边，观察刚刚走过的桥。'),('c1_path','c1_house','那道真实的泥痕一直延伸到暖光的小屋。'),('c1_house','c1_path','我转身走回月光下的田埂。'),('c1_house','c1_porch','门开了。老妇人把湿披肩挂在门边，请我进去。'),('c1_porch','c1_house','我走出门廊，回到屋前的月光中。'),('c1_porch','c1_kitchen','屋里有细小的木柴响声，空气里仿佛有茶的气息。'),('c1_kitchen','c1_porch','我回到门廊，雨衣依旧挂在那里。')]:T[a+'>'+b]=v
d['audio']['music']['chapter_1']='chapter_1.ogg';d['audio']['items']['wood_wedge']='wood';d['audio']['actions'].update({'mill_brake':'wood','bridge_board':'wood','house_knock':'wood','kitchen_table':'paper'})
# V1.0.1 adult exploration redraft; preserve V1.0 flags and solved saves.
def action(scene_id,id):return next(a for a in S[scene_id]['hotspots'] if a['id']==id)
action('c1_entry','entry_frame').update(label='画境之门',rect=[31,94,199,270],text='框内仍有画室的暖光，边缘却像水面般轻轻浮动。那是我来时的门。')
action('c1_entry','entry_tracks').update(rect=[360,300,215,255],text='泥地留下两种鞋印：一双鞋底宽，后跟缺了一角；另一双鞋印浅，前端微微向内。')
action('c1_fork','fork_left').update(text='矮石墙堵住泥路。墙前的湿泥中，一串旧脚印转了回来。',rect=[52,237,230,137])
action('c1_fork','fork_right').update(text='水洼边缘有细小的爪印，宽鞋底和缺角鞋跟的痕迹都不在这里。',rect=[700,286,223,125])
action('c1_fork','fork_tracks').update(rect=[414,374,203,166],text='一深一浅两组鞋印并行；深鞋印的后跟缺了一小角。')
action('c1_fork','fork_center').update(text='鞋印与入口的痕迹吻合。我循着它们走上坡。',requires=['c1_entry_tracks','c1_fork_left','c1_fork_right','c1_fork_tracks'],blocked='我还不能确定这条路上的足迹是谁留下的。')
S['c1_fork']['hotspots'].insert(4,obj('fork_left_route','左侧泥路',[207,360,183,57],'路走到石墙就断了。我没有找到能继续的痕迹。',wrong=True))
S['c1_fork']['hotspots'].insert(5,obj('fork_right_route','右侧泥路',[620,410,154,45],'这里的浅印不是人的鞋印，不能据此判断去向。',wrong=True))
S['c1_fork']['hint']='入口处见过的鞋印，到了岔路又留下了什么细节？'
S['c1_mill']['intro']='风吹弯了麦子，坡上的旧风车却纹丝不动。木门虚掩着。'
S['c1_mill']['hint']='外侧看不出轮轴为什么停下。也许需要看看风车里面。'
a=action('c1_mill','mill_brake')
a.clear();a.update(obs('mill_brake','外侧刹杆',[468,348,49,61],'木杆斜卡在轮轴下，外侧断绳已经失去拉力。','c1_mill_brake_seen'))
# Door uses a physical object hotspot rather than a floating arrow.
S['c1_mill']['hotspots'].insert(3,obj('mill_enter','虚掩的木门',[518,287,85,124],'里面传来木轮轻微的响声。',goto='c1_mill_inside'))
action('c1_mill','mill_rope').update(rect=[391,306,86,98],text='外墙的绳尾已经断开，剩下一点麻丝。')
action('c1_mill','to_bridge').update(label='沿河沟前行 ›',nav_text='沿河沟前行 ›',blocked='风车前的麦浪遮住了沟沿；先弄清风车停下的原因。')
scene('c1_mill_inside',3,'旧风车内部','木梁和齿轮在昏暗的房间里投下厚重的影子。桌上留着一份旧维修记录。','观察木轮下的铁眼和旧维修记录，再判断缺少的东西。',[
 obs('inside_note','旧维修记录',[178,291,180,63],'记录写着：刹杆上的铁眼磨得发亮，旧绳的结已经松了。末页还有两行字：雨停后，沿木桥回去，晚饭别凉了。','c1_inside_note'),
 obj('inside_rope','备用短绳',[652,159,84,140],'一条备用短绳，绳端还打着旧结。',gain=['mill_rope_item'],flags=['c1_rope_taken'],once='c1_rope_taken',repeat='短绳已经取走。',remember=True),
 obj('inside_hook','桌上铁钩',[391,313,90,56],'一个弯曲的铁钩，尾端有固定绳结的小孔。',gain=['mill_hook'],flags=['c1_hook_taken'],once='c1_hook_taken',repeat='铁钩已经取走。',remember=True),
 obj('inside_brake','木轮刹杆',[578,247,96,88],'刹杆的铁眼空着，木轮被卡住。单凭手拉不动这根杆。',flags=['c1_inside_brake_seen'],remember=True,
     item_variant={'label':'木轮刹杆','text':'铁钩扣进磨亮的铁眼。我拉住绳子，刹杆回到原位，木轮缓慢转动。','item':'mill_pull','observe_flag':'c1_inside_brake_seen','requires':['c1_inside_note','c1_inside_brake_seen'],'flags':['c1_wind_free'],'retire':['mill_pull'],'remember':True,'remember_id':'c1_mill_fixed','feedback':'刹杆已复位'}),
 obj('inside_brake_fixed','复位的刹杆',[578,247,96,88],'刹杆已经复位，绳子和铁钩牢牢固定在铁眼里。',visible_when='c1_wind_free'),
 obj('inside_exit','门外的麦田',[812,160,145,278],'我推开门，回到风车外。',goto='c1_mill'),
 back('inside_back','c1_mill','‹ 风车外')],variants=[
  {'when':'c1_wind_free','art':'c1_mill_inside_fixed.jpg','hide_hotspots':['inside_rope','inside_hook','inside_brake']},
  {'when':'combined:mill_pull_build','art':'c1_mill_inside_both_taken.jpg','hide_hotspots':['inside_rope','inside_hook']},
  {'when':'c1_rope_taken','art':'c1_mill_inside_rope_taken.jpg','hide_hotspots':['inside_rope']},
  {'when':'c1_hook_taken','art':'c1_mill_inside_hook_taken.jpg','hide_hotspots':['inside_hook']}])
# When both components are in inventory (before the combination), display both removed.
S['c1_mill_inside']['variants'].insert(2,{'when_all':['c1_rope_taken','c1_hook_taken'],'art':'c1_mill_inside_both_taken.jpg','hide_hotspots':['inside_rope','inside_hook']})
# Later kitchen evidence has distinct physical targets; require all before matching.
action('c1_kitchen','kitchen_table')['item_variant']['requires']=['c1_table_seen','c1_kitchen_cups','c1_kitchen_chairs','inspected:old_photo:front']
action('c1_kitchen','kitchen_table').update(text='桌角的细裂纹分成两支，四格窗的光落在桌边。')
action('c1_kitchen','kitchen_cups').update(text='两个杯子都在，一只杯垫有新水痕，另一只留着淡淡的旧茶渍。')
action('c1_kitchen','kitchen_chair').update(text='靠近窗的椅背光滑发亮，另一把椅子却积了薄尘。')
S['c1_kitchen']['hint']='相片里的摆设和眼前有什么相同？两个人留下的生活痕迹又有什么不同？'
# Actual visible footprints and shadow occupy the painted ground, not sky or wheat.
action('c1_bridge','bridge_tracks').update(rect=[644,213,148,55])
action('c1_bridge','bridge_wedge').update(rect=[285,425,75,42])
action('c1_path','path_shadow').update(rect=[345,260,47,92],label='木桩与影子',text='木桩的影子斜落在田埂上，随远处的光线稍稍移位。')
action('c1_path','false_track').update(rect=[252,340,173,50])
action('c1_path','real_track').update(rect=[460,328,180,216])
action('c1_house','house_shoes').update(rect=[416,412,182,115])
action('c1_kitchen','kitchen_table').update(rect=[230,294,502,119])
action('c1_kitchen','kitchen_cups').update(rect=[366,262,54,32])
S['c1_kitchen']['hotspots'].insert(2,obs('kitchen_cup_right','另一只茶杯',[529,246,56,43],'两只杯子对着摆放。一边有新水痕，另一边却只剩旧茶渍。','c1_kitchen_cups'))

d['items'].update({
 'mill_rope_item':dict(name='短绳',symbol='绳',description='一段粗麻绳，尾端打着很紧的绳结。',back='mill_rope_item',back_description='绳结的末端没有固定在任何物件上。',archive_visible=False,chapter='chapter_1'),
 'mill_hook':dict(name='铁钩',symbol='钩',description='小铁钩的尾端有一个能穿过细绳的孔。',back='mill_hook',back_description='钩尖有旧磨痕，铁柄上残留麻丝。',archive_visible=False,chapter='chapter_1'),
 'mill_pull':dict(name='带钩短绳',symbol='绳',description='铁钩与绳结牢牢接在一起，拉动时不会滑脱。',back='mill_pull',back_description='绳尾上已经固定了铁钩。',archive_visible=False,chapter='chapter_1')})
d['items']['wood_wedge']['chapter']='chapter_1'
d['combinations']=[r for r in d['combinations'] if r['id']!='mill_pull_build']
d['combinations'].append(dict(id='mill_pull_build',items=['mill_rope_item','mill_hook'],requires=['inspected:mill_rope_item:front','inspected:mill_hook:front'],consume=['mill_rope_item','mill_hook'],gain=['mill_pull'],reveal_item='mill_pull',text='铁钩穿过绳结并固定。短绳可以拉住有铁眼的物件。',journal='短绳与铁钩已接合。'))
T['c1_mill>c1_mill_inside']='木门吱呀一声。风车里的木香和干草气息迎面而来。'
T['c1_mill_inside>c1_mill']='我走出风车，又听见了麦浪的声音。'
T['c1_mill>c1_bridge']='维修记录提到的木桥就在河沟边。我循着两个人留下的足迹走过去。'
d['audio']['items'].update({'mill_rope_item':'wood','mill_hook':'key','mill_pull':'wood'})
d['audio']['actions'].update({'inside_brake':'wood','inside_note':'paper','mill_enter':'wood','inside_exit':'wood'})


# V1.0.2: natural environment and optional legacy windmill repair. No main progress reset.
action('c1_fork','fork_left').update(label='林边的路',rect=[158,252,230,103],text='左路弯向疏林。车轮压过的湿泥中只有一串较旧的鞋印，和入口的两组足迹不同。')
action('c1_fork','fork_right').update(label='田边小路',rect=[700,260,235,148],text='右路沿着田边伸向敞开的篱门。泥地上留着小动物的爪印。')
action('c1_fork','fork_left_route').update(label='林边的泥径',rect=[288,354,120,58],text='沿左路走了几步，林带附近有轮辙和单串鞋印。我返回岔口继续辨认。',wrong=False,flags=['c1_fork_left'],remember=True)
action('c1_fork','fork_right_route').update(label='田边的泥径',rect=[599,355,101,68],text='小路继续沿田地延伸，篱门前是小动物的爪印。我返回岔口。',wrong=False,flags=['c1_fork_right'],remember=True)
action('c1_fork','fork_center').update(rect=[486,196,148,164])
S['c1_fork']['intro']='三条田间泥径在这里相会：一条通向林边，一条爬上缓坡，另一条沿着田畦。'
S['c1_fork']['hint']='入口那两组足迹中，有一双后跟留下特殊的缺口。比较不同去向的痕迹。'
action('c1_path','path_shadow').update(label='路边的旧围栏',rect=[267,417,110,105],text='月光照在木围栏上，木柱与横木的斜影落向田埂。树叶被风吹动，影子的边缘也晃了一下。')
action('c1_path','path_moon').update(rect=[170,30,152,263],text='月亮从树冠左边照来，树与木围栏的影子向右前方延伸。')
action('c1_path','path_warm').update(text='小屋的窗透出暖光。那只是一处远方的灯，不是田埂上斜影的来源。')
action('c1_path','false_track').update(label='横过田埂的影子',rect=[300,322,136,69],text='这道斜痕与围栏的影子相接，边缘随着枝叶摇动，不是脚印。')
S['c1_path']['intro']='月光洒在木围栏和麦田边的小径上。远处小屋仍亮着灯。'
S['c1_path']['hint']='光影会跟着投影的物件变化，泥地上真正留下的痕迹不会。'
# For a V1.0 solved save, allow an explicit optional local repair without locking the route.
S['c1_mill']['variants'][0].update(unless=['c1_replay_active'],intro='叶片正随风转动。木门虚掩着。')
S['c1_mill_inside']['variants'][0].update(unless=['c1_replay_active'],intro='风车正在转动。先前的维修已经完成。')
action('c1_mill_inside','inside_brake_fixed').update(visible_unless=['c1_replay_active'])
action('c1_mill_inside','inside_brake')['item_variant'].update(remove_flags=['c1_replay_active','c1_legacy_mill'])
S['c1_mill_inside']['hotspots'].append(obj('inside_replay','体验维修谜题',[780,478,195,52],'我暂时停下木轮，重新检查备用绳钩。原来的调查进度不受影响。',nav=True,nav_text='体验维修谜题',visible_when='c1_legacy_mill',visible_unless=['c1_replay_active'],flags=['c1_replay_active']))

# V1.0.3: one continuous wheat-field route, compatible with existing scene and proof flags.
route=S['c1_fork']
route.update(title='02  麦田泥径',location='麦田泥径',visual_anchors='连绵金色麦田、泥径与远处风车',intro='一条湿润的泥径穿过连绵的麦田，缓缓爬向远处的风车。',hint='泥地里两组鞋印的间距与入口的痕迹是否吻合？')
route['hotspots']=[a for a in route['hotspots'] if a['id'] not in ['fork_left','fork_right','fork_left_route','fork_right_route']]
action('c1_fork','fork_tracks').update(label='泥径上的足迹',rect=[430,350,180,190],text='泥里有一深一浅两组鞋印，深鞋印后跟缺了一小角；两行痕迹一起延向坡上。')
action('c1_fork','fork_center').update(rect=[544,150,110,200],requires=['c1_entry_tracks','c1_fork_tracks'],text='两组鞋印与入口处相符。我循着它们沿田径走上风车坡。',blocked='先辨认泥地上留下的足迹，确认它们的来向。')
T['c1_entry>c1_fork']='我顺着麦田里的泥径朝风车坡走去。'
T['c1_mill>c1_fork']='我下了小坡，回到金色麦田里的泥径。'
# Visible mechanical fit does not require ritual inspection. Hidden information still does.
for recipe in d['combinations']:
 if recipe['id'] in ['mill_pull_build','seal_letter','reflector_build']:
  recipe['requires']=[]
 if recipe['id']=='reflector_build':
  recipe['journal']='缺角铜环与反光片的凹槽吻合，组成了可靠的反光装置。'
action('c1_bridge','bridge_board')['item_variant']['requires']=['c1_bridge_seen']

p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
