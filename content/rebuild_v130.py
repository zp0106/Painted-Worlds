"""Reproducible V1.3 revision of V1.2 story data. Preserve scene ids/art and progress flags."""
import json,sys
from pathlib import Path
p=Path(sys.argv[1] if len(sys.argv)>1 else 'content/mvp.json')
d=json.loads(p.read_text());S=d['scenes'];I=d['items']
def act(s,a):return next(x for x in S[s]['hotspots'] if x['id']==a)
def edit(s,a,**kw):
 o=act(s,a);o.update(kw);return o
def remove(s,a,*keys):
 o=act(s,a)
 for k in keys:o.pop(k,None)
 return o
def req(s,a,flags=()):act(s,a)['requires']=list(flags)
def text(s,a,v):act(s,a)['text']=v
def meta(s,**kw):S[s].update(kw)
def add(s,a):S[s]['hotspots'].append(a)
def nav(s,id,label,to,requires=(),flags=(),rect=[780,478,195,52]):
 add(s,dict(id=id,label=label,nav=True,nav_text=label,rect=rect,goto=to,requires=list(requires),flags=list(flags),text="",blocked="先确认当前线索。"))
def item(id,name,desc,back=None,archive=True):
 I[id]=dict(name=name,symbol=name[0],description=desc,back=id,back_description=back or desc,archive_visible=archive,chapter='chapter_1')
# First two scenes simple onboarding; encourage natural, voluntary observations.
meta('station',hint='把委托信交给灯光，辨认目的地。')
meta('inn',hint='与柜台后的玛拉交谈，她可能知道寄存人的东西。')
# Register requires a decision with evidence, not clicking the only unlocked cabinet.
meta('cabinet',hint='登记簿里有不止一位匿名寄存人，用委托信和谈话里的事实辨认。',purpose='从信封缺角及登记方式共同推断寄存格。')
edit('cabinet','ledger',label='核对登记簿',puzzle_id='deposit_deduction',flags=['ledger_seen','deposit'],gain=['key','glass','card'],text='登记簿与来信吻合。左缺月牙柜打开，里面有铜钥匙、蓝玻璃和寄存卡。',prompt='哪条登记能同时解释信封和玛拉的话？',repeat='归属已核实，寄存柜已经打开。',remember=True)
for n in ['box_left','box_right','box_star']:
 o=act('cabinet',n);o.pop('wrong',None);o.pop('once',None);o.pop('gain',None);o['requires']=[];o['flags']=[]
 o['text']={'box_left':'柜门是左缘缺角的月牙，须与登记簿核验。','box_right':'柜门是右缘缺角的月牙，须与登记簿核验。','box_star':'这个柜门刻着六芒星。'}[n]
edit('cabinet','street',flags=['signs'])
# The numbers are ordinary door plates in the lamplight; no colored glass needed.
remove('street','lamp_post','item')
edit('street','lamp_post',text='路灯照在旧门牌上，左为十一号，中为十七号，右为二十一号。',flags=['signs'],remember=True)
req('street','door17')
meta('street',hint='钥匙上的号码是实际门牌，街灯本来就亮着。')
# Only one blue filter use remains, on faded pigments. Clues imply order instead of listing answer.
meta('studio',hint='习作的覆盖关系与寄存卡残留的颜料相互印证。')
text('studio','studies','三幅习作依次留下夜空、麦田、柏树。麦色压着夜空下缘，柏树的绿压在麦穗上；要按画家落笔的先后复原。')
for a in ['blue','gold','green']:req('studio',a,['pigment_seen'])
act('studio','green')['retire']=['card','glass']
I['glass'].update(description='一片普通的深蓝滤色玻璃，只适合辨认寄存卡上褪色的颜料。',back_description='薄玻璃有一角缺口，不具备其他特殊能力。',persistent=False,archive_visible=True)
I['card']['reveal']['description']='滤去杂色后，三层残留笔触终于可辨：麦色覆盖夜空边缘，柏树又压住麦色。'
for recipe in d['combinations']:
 if recipe['id']=='pigment_card':
  recipe['requires']=[];recipe['text']='滤去环境杂色，残留的颜料层次变得可辨。';recipe['journal']='麦色压在夜空下缘，柏树的绿色覆盖在麦田上。'
# Free observations; a real obstacle or narrative exchange still gates onward travel.
req('threshold','return_frame')
for a in ['latch_a','latch_b','latch_c','frame_open']:req('frame_back',a)
meta('frame_back',hint='扣件旁的旧刻线是方向依据；直接转动扣件试合，不必先点击刻线。')
req('desk','desk_note',['seal_matched'])
req('florist','flower_receipt')
# Genuine date clue is retained; correct bundle cannot be decided from an inspection ritual alone.
for a in ['flower_star','flower_iris','flower_moon']:req('florist',a,['flower_receipt','inspected:old_photo:back'])
req('lamp_repair','lens_mount',['repair_box_open'])
req('lamp_repair','reflector')
req('lamp_repair','lamp_test',['lens_fitted'])
# Already repaired lamp lights the wall; no second use of blue glass.
remove('lane','relief','item_variant')
edit('lane','relief',text='刚修好的路灯斜照石壁，缺角月牙的凹刻清晰可见。星形和鸢尾的刻口却没有相同磨损。',flags=['relief_seen','relief_revealed'],remember=True)
for a in ['relief_star','relief_moon','relief_iris']:req('lane',a)
meta('lane',hint='利用刚修好的路灯和石墙实际磨损，判断哪枚石扣曾被经常按动。')
# Drawer not locked by separately reading a maintenance note.
req('tools','tool_drawer')
req('optics','optics_mount')
req('optics','optics_test',['reflector_mounted'])
for a in ['study_match_left','study_match_right']:req('studies',a,['optics_aligned'])
# Keep entry and footpath optional, as paths do not require touching every clue.
req('crossing','cross',[])
req('c1_entry','to_fork')
req('c1_fork','fork_center')
edit('c1_fork','fork_center',text='唯一的泥径沿麦田走向风车。深浅两列鞋印是留给日后判断的线索。')
for n in ['c1_entry','c1_fork']:
 meta(n,hint='沿实际田埂前行；鞋印值得观察，但不必重复验证才能走。')
# Windmill memo is a physical clue; hook combination remains practical. The fitted rope stays on brake.
item('mill_note','风车维修页','风车旧维修记录末页：雨停后沿木桥回家，晚饭别凉了。两种鞋底印并列画在旁边。')
edit('c1_mill_inside','inside_note',gain=['mill_note'],text='维修记录图示：钩尖穿入刹杆铁眼，绳结拉住钩柄。末页写着雨停后沿桥回家，我取下松落的这一页作记录。')
v=act('c1_mill_inside','inside_brake')['item_variant'];v.pop('observe_flag',None);v['requires']=[];v['text']='铁钩穿入铁眼，短绳固定刹杆回位。木轮慢慢转起来。'
# Bridge wedge in foreground can be taken and fitted without a mandatory observation click.
v=act('c1_bridge','bridge_board')['item_variant'];v.pop('observe_flag',None);v['requires']=[]
req('c1_bridge','to_path',['c1_bridge_fixed'])
edit('c1_bridge','bridge_wedge',rect=[260,400,116,73],text='桥边落着原来的楔子，宽端有敲击痕，尖端磨得发亮。')
# A new cross-scene deduction turns the otherwise empty path into a meaningful choice.
remove('c1_path','false_track','wrong')
edit('c1_path','false_track',requires=[],text='斜痕从围栏伸出，边缘随树叶轻晃；不可能是人的足印。')
o=edit('c1_path','real_track',label='比较田埂泥痕',puzzle_id='trail_deduction',requires=['c1_inside_note'],flags=['c1_path_proven'],rect=[454,312,221,195],text='深浅两组足印与入口、桥边一致；不是围栏投下的影子。它们属于沿同一条路回家的人。',repeat='已经辨清两组足迹所去的方向。',remember=True)
o.pop('goto',None);o.pop('reusable_flag',None)
nav('c1_path','to_house','前往小屋 ›','c1_house',['c1_path_proven'])
meta('c1_path',hint='根据风车维修页和泥痕，判断哪些是真足迹、两人去了哪里。')
req('c1_house','house_knock')
req('c1_porch','to_kitchen',['c1_porch_entered'])
# Let the player use the photo immediately, not demand tapping cups/chairs and front beforehand.
v=act('c1_kitchen','kitchen_table')['item_variant'];v.pop('observe_flag',None);v['requires']=[]
# Keep photo evidence useful, make object interactions physically meaningful in the middle/later scenes.
req('c1_living','living_window_link')
req('c1_living','to_window')
item('blotter','干吸水纸','储物间账页下的一张洁净吸水纸，能吸去受潮文件的水分，而不刮掉墨迹。')
edit('c1_pantry','pantry_pages',gain=['blotter'],text='账页旁压着一张干净的吸水纸。我取了一张留作整理旧纸用。',remember=True)
# Anyone who solves the postmark can pick up the paper in the same room without a tedious click gate.
act('c1_pantry','postmark').setdefault('gain',[]).append('blotter')
# Yard cloth remains in the hamper; it reveals the actual door, not another new inventory object.
text('c1_yard','yard_cloth','我把花布移进洗衣筐。井沿与石阶已经干透，花布却依旧湿着；这地方似乎保存了不止一个时刻。')
item('window_latch','修好的窗扣','夹具里释放的旧窗扣，尺寸和卧室窗扇上的缺口正好相合。',archive=False)
item('flat_driver','短柄螺丝刀','木工台上的一字螺丝刀，能拧紧松脱的木框和卡槽螺钉。',archive=True)
edit('c1_workshop','workbench',requires=['c1_work_record_seen'],gain=['window_latch'],text='滑轨对齐，旧窗扣释放出来。我把修好的窗扣收好。')
add('c1_workshop',dict(id='workshop_driver',label='短柄螺丝刀',rect=[645,320,87,66],text='一把短柄一字螺丝刀。修窗扣和木框上的旧螺丝都能用它。',gain=['flat_driver'],flags=['c1_driver_taken'],visible_unless=['c1_driver_taken'],once='c1_driver_taken',remember=True))
S['c1_workshop']['props']=[{'item':'flat_driver','rect':[646,331,64,33],'unless':'c1_driver_taken'}]
edit('c1_bedroom','bedroom_window',item='window_latch',retire=['window_latch'],flags=['c1_window_fixed'],once='c1_window_fixed',repeat='修好的窗扣仍稳稳卡在原位，窗扇开着。',text='修好的窗扣落进木槽。我把它固定在原处，推开窗扇；月光照向走廊的旧钟。')
meta('c1_bedroom',hint='把工作间取出的窗扣安装在缺口，不用重复检查窗扇。')
# Explicit new physical letter and drying material, not a universal colored glass.
item('wet_notice','受潮公函','旧病院的公函，封口印章和日期清楚，内页潮湿。直接用火烤会损伤墨迹。')
item('dry_notice','吸干的公函','吸去纸面水分后，残墨仍很浅。把它放在灯旁斜照，或许能看清楚。')
item('matchbox','火柴盒','暗室柜上的小盒火柴，可以点亮煤油灯。',archive=False)
act('c1_rainhall','rain_envelope')['gain']=['wet_notice']
text('c1_rainhall','rain_envelope','旧病院院印，十月二十四日送达。我抽出潮湿内页，封套还留在小桌上，正文被水迹遮住。')
edit('c1_rainhall','rain_footprint',rect=[540,440,205,106],text='门槛只留一个陌生湿鞋印，鞋跟完整；与田埂上缺角宽鞋不是同一双。')
req('c1_rainhall','to_hiddenroom')
req('c1_rainhall','rain_inner_door')
meta('c1_hiddenroom',hint='先用吸水纸处理受潮内页，再点亮桌灯斜照残字。不要把湿纸直接放到火上。')
edit('c1_hiddenroom','hidden_paper',text='桌上的旧纸痕很浅；灯没有亮，湿纸也不能直接靠近火焰。')
v=act('c1_hiddenroom','hidden_paper')['item_variant'];v.update(item='dry_notice',requires=['c1_curtain_open','c1_lamp_lit'],text='温暖的灯光斜照吸干的公函，几段残字显露：送别、已确认、勿待。姓名仍然模糊。',feedback='公函残字已可辨',observe_flag='c1_curtain_open')
v.pop('retire',None)
add('c1_hiddenroom',dict(id='hidden_matches',label='柜上的火柴盒',rect=[828,256,100,70],gain=['matchbox'],flags=['c1_matches_taken'],visible_when='c1_curtain_open',visible_unless=['c1_matches_taken'],once='c1_matches_taken',text='小木柜上有一盒火柴，里面还有几根未用过的。'))
S['c1_hiddenroom']['props']=[{'item':'matchbox','rect':[863,275,45,23],'when':'c1_curtain_open','unless':'c1_matches_taken'}]
o=act('c1_hiddenroom','hidden_lamp')
o['text']='灯芯没有燃烧，但灯油尚在；柜上的火柴可以点亮它。'
o['item_variant']={'label':'煤油灯','item':'matchbox','observe_flag':'c1_curtain_open','requires':['c1_curtain_open'],'flags':['c1_lamp_lit'],'retire':['matchbox'],'text':'我点亮煤油灯。灯芯稳稳燃起，桌上的纸面被侧光照亮。','feedback':'煤油灯已点亮','once':'c1_lamp_lit','repeat':'煤油灯已经亮着。'}
d['combinations'].append(dict(id='blot_notice',items=['wet_notice','blotter'],requires=[],consume=['wet_notice','blotter'],gain=['dry_notice'],flags=['c1_notice_dried'],text='我把吸水纸压在湿纸上，水迹慢慢散开；墨痕仍需斜光来辨认。',journal='受潮公函已经吸干，不能用火直接烘纸。'))
# Continue directly after proper deduction; no repeated evidence recaps required.
req('c1_truth','truth',['c1_rain_print','c1_rain_letter','c1_words_found','c1_timetable_proven','c1_photo_matched'])
text('c1_truth','truth_notes','账簿、照片和信件都在桌上。需要从各自留下的实际事实作出判断，而不是选一段重复的答案。')
edit('c1_truth','truth',gain=['hospital_notice'])
item('hospital_notice','旧病院讣告','通过雨夜证据核验后的讣告：丈夫去世，姓名被水迹掩住。院方印章可辨。')
meta('c1_returnpath',hint='来时走过的路仍然通畅，直接回画框；地标与鞋印可自由观察。')
req('c1_returnpath','return_walk')
req('c1_returnpath','to_exitframe')
S['c1_returnpath']['hotspots']=[a for a in S['c1_returnpath']['hotspots'] if a['id']!='return_walk']
# Driver is a real tool that releases the integral glass rail; no carried glass.
meta('c1_exitframe',hint='框角的卡槽被旧螺钉锁住。木工台那把一字螺丝刀能松开它；随后调整框上原有的玻璃片。')
o=act('c1_exitframe','exit_glass');o['label']='画框左侧卡槽';o['text']='框角嵌着原来的玻璃片，木轨上的旧一字螺钉把它锁住。'
v=o['item_variant'];v.update(item='flat_driver',label='画框卡槽',text='短柄螺丝刀松开一字螺钉。画框本身嵌着的玻璃片现在能沿木轨移动，不需要随身蓝玻璃。',feedback='木框卡槽已松开')
# Photo remains a story item; hospital notice can also be shown to Mara after truth.
req('c1_realstudio','real_compare',['c1_photo_matched','c1_truth_proven'])
act('c1_realinn','real_mara')['item_variant']['requires']=['c1_truth_proven','c1_farewell','c1_reality_inference']
# A new clue can be brought to Mara; photograph remains the main way to trigger dialogue.
add('c1_realinn',dict(id='real_notice',label='柜台上的旧事',rect=[318,350,122,47],item='hospital_notice',requires=['c1_reality_inference'],text='玛拉看见旧病院的院印，沉默了一会儿。她确实曾去过那里。',remember=True))
# No accidental map show markers after previous required object removed.
for sc in S.values():
 if sc.get('guide_points') is None:continue
# Stable metadata, migration marker for new saves.
act('c1_bedroom','bedroom_window')['requires']=['c1_driver_taken']
act('c1_bedroom','bedroom_window')['text']='我把新取出的窗扣卡入缺口，用螺丝刀拧紧两枚旧螺丝。窗扇终于能稳稳打开，月光照向走廊。'
act('c1_bedroom','bedroom_window')['blocked']='窗扣需要固定。工作间有实际的木工工具。'
act('c1_path','real_track')['rect']=[450,312,235,235]
act('c1_path','real_track')['retire']=['mill_note']
act('c1_path','real_track')['blocked']='风车里的维修页记有沿桥回家的路线。先去辨认那页记录。'
act('c1_truth','truth')['retire']=['dry_notice']
S['c1_rainhall']['guide_points']=[[623,490,12],[688,387,12]]
S['c1_path']['guide_points']=[[530,375,13],[366,350,13]]
a=act('album','album')
a.update(puzzle_id='photo_fragment',label='相册夹页 · 对照残片',flags=['album_half','photo_joined','combined:photo_join'],gain=['photo_right','old_photo'],retire=['photo_left','photo_right'],text='纸边、窗格和桌面终于对齐。我把两半残片拼成一张完整旧照片。',repeat='相册里的照片已经拼好。')
S['album']['hint']='用手中的照片残片调查相册，挑出并转正能够拼合的另一半。'
for h in S['c1_living']['hotspots']:
 if h['id'] in ['living_window_link','to_window']:h['requires']=['c1_husband_waiting']
d['rules_version']='1.3'
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
