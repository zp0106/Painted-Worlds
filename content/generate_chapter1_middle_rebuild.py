"""V1.1 reboot: eight entirely new adult-facing puzzle mechanisms. Draft V1.1 interaction data is not used."""
from pathlib import Path
import json
p=Path(__file__).with_name('mvp.json');d=json.loads(p.read_text());S=d['scenes'];T=d['transitions']
def obj(id,label,rect,text='',**kw):return dict(id=id,label=label,rect=rect,text=text,**kw)
def obs(id,label,rect,text,*flags,**kw):return obj(id,label,rect,text,flags=list(flags),remember=True,**kw)
def nav(id,label,dest,requires=(),back=False):return obj(id,label,[25,420,160,52] if back else [780,478,195,52],goto=dest,nav=True,nav_text=label,requires=list(requires),blocked='还有关键的事情没有查清。')
def prev(id,dest,label='‹ 返回'):return nav(id,label,dest,back=True)
def puzzle(id,label,rect,requires,flags,text,**kw):return obj(id,label,rect,text,puzzle_id=id,requires=list(requires),flags=list(flags),remember=True,**kw)
def scene(id,num,title,intro,hint,hotspots,**kw):
 s=dict(title=f'{num:02d}  {title}',art=id+'.jpg',intro=intro,hint=hint,chapter='chapter_1',location=title,purpose=hint,visual_anchors=title,hotspots=hotspots,guide_points=[])
 s.update(kw);S[id]=s
def action(sc,id):return next(a for a in S[sc]['hotspots'] if a['id']==id)
a=action('c1_kitchen','stage_done');a.update(label='去起居室 ›',nav_text='去起居室 ›',goto='c1_living',text='炉火在隔壁轻轻作响。');a.pop('once',None);a.pop('repeat',None)
scene('c1_living',9,'壁炉旁的证言','老妇人看着炉火旁那张空椅。她把昨天与许多年前混在一起。','她的话与这里的生活遗痕，哪些地方不能同时成立？',[
 obs('living_mara','老妇人的证言',[340,176,190,300],'老妇人：「他昨晚才回来过。饭热着，那只杯子自然也用过。……不用去窗外看，他不走田埂，人总在屋后边。」','c1_testimony_heard',visible_unless=['c1_testimony_heard']),
 obs('living_empty_chair','那张空椅',[530,225,145,250],'第二只杯子摆好却积着旧渍；椅垫早已回弹。门廊那件大雨衣也积了长久未动的尘。','c1_waiting_evidence'),
 puzzle('testimony','与老妇人核对证言',[340,176,190,300],['c1_testimony_heard','c1_waiting_evidence'],['c1_husband_waiting','c1_testimony_linked'],'两条不同的生活痕迹互相印证：她仍在等待丈夫，但不是一次简单的迟归。她看向田埂那扇窗。',feedback='证言与证据已相互印证',visible_when='c1_testimony_heard'),
 prev('back_kitchen','c1_kitchen'),nav('to_window','去窗边调查 ›','c1_window',['c1_testimony_linked'])],
 npc_profiles={'living_mara':{'eyes':[[419.92,228.8],[442.96,228.8]],'mouth':[430.36,249.0],'skin':'#be9473','lip':'#865d50','mouth_width':17,'blink':6.8,'speech_speed':5.2,'face_scale':.72}})
scene('c1_window',10,'窗外的视线','窗上薄雾遮住了屋内与田埂的联系。找到她往日的观望位置。','开窗方向、遮挡物和视域不是同一件事。',[
 obs('window_latch','磨损的右窗扣',[670,235,55,48],'右侧窗扣被反复开合而磨亮；窗框外是田埂和坡上的风车。','c1_window_latch_seen'),
 puzzle('sight','检查窗内外的视线',[285,115,380,288],['c1_window_latch_seen'],['c1_window_clear','c1_window_view'],'视线跨过遮挡，准确落在丈夫曾循着回来的一段田埂上。等待的方向终于明确。',feedback='归家的视线已经复原'),
 prev('back_living','c1_living'),nav('to_pantry','回屋寻找来信 ›','c1_pantry',['c1_window_view'])],
 variants=[{'when':'c1_window_view','art':'c1_window_clear.jpg'}])
scene('c1_pantry',11,'破碎的邮戳','收信篮里是几片被潮气泡坏的纸，原有邮戳断成了几段。','复原纸边与墨迹，找出这封信何时来到小屋。',[
 obs('pantry_pages','散落账页',[260,358,105,60],'面粉账和零碎便条之间是习惯性收信的地方。','c1_pantry_evidence'),
 puzzle('postmark','复原信篮里的碎纸',[380,325,155,90],[],['c1_envelope_unfolded','c1_postmark_proven'],'纸边和墨迹重新吻合。十月二十四日的邮戳、送往这间小屋的地址清晰可见，落款仍不完整。',feedback='完整邮戳已记入线索'),
 prev('back_window','c1_window'),nav('to_desk','去书桌核对记录 ›','c1_desk',['c1_postmark_proven'])],
 variants=[{'when':'c1_postmark_proven','art':'c1_pantry_reconstructed.jpg'}])
scene('c1_desk',12,'三天的记录','家用账簿、邮资记录和月历互相补充，却没有一份记下完整经过。','对照各份记录，排出三件事的日期与时刻。',[
 obs('desk_ledger','家用账簿',[156,279,339,138],'账页记着：合餐在来信前一日，单份购粮在来信后一日的晨间；散工在下午五点之后。蜡烛和点灯记在另一本簿。','c1_ledger_seen'),
 puzzle('ledger','核对月历与账簿',[579,93,293,144],['c1_postmark_proven'],['c1_dates_linked','c1_timetable_proven'],'不同记录共同确定：二十三日十九点共餐，二十四日二十一点来信，二十五日晨间只买一份粮。她仍重复那一夜的等待。',feedback='三份记录已形成唯一的时间关系'),
 prev('back_pantry','c1_pantry'),nav('to_yard','去后院查看雨痕 ›','c1_yard',['c1_dates_linked'])])
scene('c1_yard',13,'不会干的花布','院里看起来久未下雨，花布却依然潮湿。屋檐导水装置留有旧雨痕。','让水沿真实结构流动，重现这里的反常雨迹。',[
 obs('yard_well','干燥井沿',[55,335,150,135],'井口和井沿没有刚落下的水迹。','c1_yard_dry'),
 obs('yard_barrel','雨水桶',[225,320,113,140],'桶中的水位很高，桶旁的花布还有新湿痕。','c1_yard_barrel_seen'),
 puzzle('rainflow','重现屋檐导水去向',[267,85,70,235],['c1_yard_dry','c1_yard_barrel_seen'],['c1_laundry_moved','c1_rainflow_proven'],'水路符合现存痕迹：桶和花布接到雨水，井沿没有被浇湿。记忆中的这场雨与此刻院子并不同步。收下花布，后面的工作间露了出来。',feedback='旧雨痕已复原'),
 prev('back_desk','c1_desk'),nav('to_workshop','去工作间 ›','c1_workshop',['c1_rainflow_proven'])],
 variants=[{'when':'c1_laundry_moved','art':'c1_yard_clear.jpg'}])
scene('c1_workshop',14,'没有完成的活计','木工台上旧窗扣卡在一套联动的夹具里，似乎有人做到一半就离开了。','观察互相牵动的滑轨，恢复窗扣真实的卡位。',[
 obs('workshop_record','最后的工作记事',[245,255,170,94],'最后一项活计是调整朝田埂的窗扣。来信之后，再没有任何新的记事。夹具会带动相邻的滑轨。','c1_work_record_seen'),
 puzzle('workbench','松开联动夹具',[442,262,190,89],['c1_work_record_seen','c1_window_view','c1_dates_linked'],['c1_work_interrupted','c1_latch_repaired'],'相互咬合的滑轨回到正确位置，缺口对齐，卡住的窗扣释放出来。我带着修好的窗扣走回卧室。',feedback='窗扣已经从夹具释放'),
 prev('back_yard','c1_yard'),nav('to_bedroom','回卧室安放窗扣 ›','c1_bedroom',['c1_latch_repaired'])])
scene('c1_bedroom',15,'错位的月光','我安放好窗扣，窗扇不再自行合上。床边一只枕头平整得仿佛从未被人使用。','调整实际遮挡，让月光的影形与墙上留下的痕迹吻合。',[
 obs('bedroom_window','窗框与旧刻痕',[682,80,210,202],'开窗后，月光受窗帘和遮板的形状影响，墙面留有几处被光照过的旧印记。','c1_bedroom_window_seen',visible_unless=['c1_bedroom_window_seen']),
 obs('bedroom_pillows','两只枕头',[274,190,204,95],'一边反复睡过，另一边却积了薄尘。'),
 puzzle('shadow','复原窗下的光影',[682,80,210,202],['c1_bedroom_window_seen','c1_latch_repaired'],['c1_window_fixed','c1_shadow_proven'],'光影边缘终于与墙上旧痕对上，月光跨过走廊落到那座停钟上。',feedback='旧钟的位置由光影确认',visible_when='c1_bedroom_window_seen'),
 prev('back_workshop','c1_workshop'),nav('to_clock','循光查看停钟 ›','c1_clock',['c1_shadow_proven'])],art='c1_bedroom_fixed.jpg')
scene('c1_clock',16,'重演那场雨夜','停钟的旁边叠着一张便条；走廊仍有月光，却像随时会变成雨。','根据已确认的旧证据重演一系列事件，而不是机械地调整一个钟点。',[
 obs('clock_note','钟旁的便条',[190,330,145,88],'她留下几行话：一直在窗边等待；门外来信后，灯熄了。她在那个时刻让钟停住。','c1_clock_note_seen'),
 puzzle('rainmemory','重演屋内的记忆',[460,66,220,419],['c1_clock_note_seen','c1_timetable_proven','c1_shadow_proven','c1_work_interrupted'],['c1_dusk_reconstructed','c1_rainmemory_proven'],'旧日的光影、来信和静止的钟逐一回到原位。窗外的麦浪变成雨，这一切终于回到那一夜。',feedback='雨夜情境已完整重演'),
 prev('back_bedroom','c1_bedroom'),obj('stage2_done','继续调查 ›',[780,478,195,52],'窗外雨声越来越近。等来的到底是谁？',requires=['c1_dusk_reconstructed'],nav=True,nav_text='继续调查 ›',flags=['c1_part2_complete'],once='c1_part2_complete',repeat='门外的来信仍未揭晓。')],
 art='c1_clock_open.jpg',variants=[{'when':'c1_dusk_reconstructed','art':'c1_clock_rain.jpg'}])
for a,b,t in [('c1_kitchen','c1_living','我沿炉火的光走到起居室。'),('c1_living','c1_window','我循门廊来到那扇朝向田埂的窗。'),('c1_window','c1_pantry','我回屋查看储物间的旧收信篮。'),('c1_pantry','c1_desk','我将邮戳的日期记下，走向记事的书桌。'),('c1_desk','c1_yard','时间之间存在空隙，我去后院找雨留下的痕迹。'),('c1_yard','c1_workshop','湿布后露出与小屋相通的工作间。'),('c1_workshop','c1_bedroom','我带着已经释放的窗扣回到卧室，将它安放到原来的位置。'),('c1_bedroom','c1_clock','复原的月光落到了走廊那座旧钟上。')]:
 T[a+'>'+b]=t;T[b+'>'+a]='我循着刚才走过的路返回。'
d['audio']['actions'].update({'testimony':'paper','sight':'glass','postmark':'paper','ledger':'paper','rainflow':'wood','workbench':'wood','shadow':'glass','rainmemory':'wood'})
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
