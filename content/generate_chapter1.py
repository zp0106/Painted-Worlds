"""Author V1.0 first eight chapter-one scenes as coherent reusable data."""
from pathlib import Path
import json
p=Path(__file__).with_name('mvp.json');d=json.loads(p.read_text()); S=d['scenes']; T=d['transitions']
def obj(id,label,rect,text='',**kw):return dict(id=id,label=label,rect=rect,text=text,**kw)
def nav(id,label,rect,dest,requires=(),text=''):
 return obj(id,label,rect,text,goto=dest,nav=True,nav_text=label,requires=list(requires),blocked='这里还有没有核对的线索。')
def back(id,dest,label='‹ 返回'):
 return nav(id,label,[25,466,160,52],dest)
def forward(id,dest,label,req=()):return nav(id,label,[780,478,195,52],dest,req)
def obs(id,label,rect,text,*flags):return obj(id,label,rect,text,flags=list(flags),remember=True)
def scene(id,num,title,intro,hint,hotspots,**kw):
 S[id]=dict(title=f'{num:02d}  {title}',art=id+'.jpg',intro=intro,hint=hint,chapter='chapter_1',location=title,purpose=hint,visual_anchors=title,hotspots=hotspots,guide_points=[],**kw)
cross=next(a for a in S['crossing']['hotspots'] if a['id']=='cross');cross.update(goto='c1_entry',reusable_flag='prologue_complete',text='我握紧来信，跨过那道门槛。',repeat='我再次望向画里的麦田。');cross.pop('once',None)
T['crossing>c1_entry']='脚落在泥土上。刚才还在画框里的麦田，此刻竟有了风的重量。\n第一章 · 麦田尽头的月光'
scene('c1_entry',1,'画框的另一侧','麦浪在风里微微起伏。一条泥径通向远处，那棵老树似曾相识。','这里的痕迹，和我方才看见的原画有所不同。',[
 obs('entry_frame','微光的画框',[45,102,150,240],'画框只有一线微光，像刚刚走过的门。', 'c1_entry_frame'),
 obs('entry_tracks','泥径脚印',[345,321,260,145],'地上有两组脚印，一组较深，一组较浅。','c1_entry_tracks'),
 obs('entry_wheat','麦穗',[690,285,190,125],'麦穗擦过我的手，竟然有温度。'),
 back('back_crossing','crossing','‹ 回望门槛'),forward('to_fork','c1_fork','沿田径前行 ›',['c1_entry_frame','c1_entry_tracks'])])
scene('c1_fork',2,'田间的三岔路','泥路在眼前分成三股。远处，那棵树仍然立在麦田里。','脚印不只是一种形状，还记录走过的方向。',[
 obs('fork_left','左侧石墙小径',[55,236,223,200],'左边的痕迹在石墙前中断了。','c1_fork_left'),
 obs('fork_right','右侧水洼',[700,237,220,190],'这一路有动物留下的浅印，脚印后来消失在水里。','c1_fork_right'),
 obs('fork_tracks','交会的泥地',[414,380,215,80],'两组成人脚印一直并行，在岔口往坡上收窄。','c1_fork_tracks'),
 obj('fork_center','通往风车的泥径',[366,150,264,205],'成对的脚印还延伸向那座坡。',goto='c1_mill',requires=['c1_fork_left','c1_fork_right','c1_fork_tracks'],flags=['c1_fork_proven'],blocked='还需要核对三条泥路上的痕迹。',remember=True),back('back_entry','c1_entry')])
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
 obs('house_shoes','门旁泥地',[421,390,176,70],'门旁有两双不同大小的磨损鞋印。','c1_house_shoes'),
 obs('house_window','暖光的窗',[655,210,165,145],'窗帘里透过一盏灯。有人轻声说：「天还早吗？我再等一会儿。」','c1_house_window'),
 obj('house_knock','木门',[440,214,146,191],'老妇人应了一声，门缓缓打开。',requires=['c1_house_shoes','c1_house_window'],flags=['c1_house_found'],goto='c1_porch',blocked='先看看屋前留下的生活痕迹。'),back('back_path','c1_path')])
scene('c1_porch',7,'门廊上的两件雨衣','门里很暖，门边的老妇人似乎一直在等谁。','两件衣物上的痕迹并不一样。',[
 obs('porch_coats','两件雨衣',[170,99,258,260],'大雨衣干燥，积了一层尘；另一件披肩还带着湿气。','c1_porch_coats'),
 obj('porch_mara','老妇人',[566,188,157,230],'「别把门闩上。他回来总先在这里抖掉雨水。」我问她等谁。她看向田里：「等一个会回来的人。」',flags=['c1_porch_entered'],remember=True),
 obs('porch_wood','门边柴篮',[330,380,132,64],'柴篮里放着刚捆好的干柴。'),back('back_house','c1_house'),forward('to_kitchen','c1_kitchen','走进屋里 ›',['c1_porch_coats','c1_porch_entered'])],npc_profiles={'porch_mara':{'eyes':[[627.32,239.3],[647.16,239.3]],'mouth':[636,256.66],'skin':'#c09a78','lip':'#7c5046','mouth_width':15.5,'blink':6.8,'speech_speed':5.2,'face_scale':0.62}})
scene('c1_kitchen',8,'两个人的晚餐','屋里摆着两套餐具。桌角的裂纹，似乎在哪里见过。','物件有时比一张脸更可靠。',[
 obj('kitchen_table','餐桌',[226,270,507,190],'桌角那道细裂纹分成两支。窗是四格的，两套餐具还留在原处。',flags=['c1_table_seen'],remember=True,item_variant={'label':'餐桌与旧照片','text':'照片中的桌角裂纹、四格窗和两套餐具与这里吻合。一只空杯上仿佛出现淡淡的热气。','item':'old_photo','requires':['c1_table_seen','inspected:old_photo:front'],'flags':['c1_photo_matched'],'remember':True,'remember_id':'c1_photo_match','feedback':'照片仍保留 · 屋里的摆设与照片吻合'}),
 obs('kitchen_cups','两只茶杯',[358,236,217,36],'一只杯子的杯垫干净，另一只留着旧茶渍。','c1_kitchen_cups'),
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
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
