"""V1.1, chapter one frames 09–16. Existing approved scene IDs and save schema stay unchanged."""
from pathlib import Path
import json
p=Path(__file__).with_name('mvp.json');d=json.loads(p.read_text());S=d['scenes'];T=d['transitions']
def obj(id,label,rect,text='',**kw):return dict(id=id,label=label,rect=rect,text=text,**kw)
def obs(id,label,rect,text,*flags,**kw):return obj(id,label,rect,text,flags=list(flags),remember=True,**kw)
def nav(id,label,dest,requires=(),back=False):
 return obj(id,label,[25,420,160,52] if back else [780,478,195,52],goto=dest,nav=True,nav_text=label,requires=list(requires),blocked='这里还有值得查清的事。')
def prev(id,dest,label='‹ 返回'):return nav(id,label,dest,back=True)
def scene(id,n,title,intro,hint,hotspots,**kw):
 S[id]=dict(title=f'{n:02d}  {title}',art=id+'.jpg',intro=intro,hint=hint,chapter='chapter_1',location=title,purpose=hint,visual_anchors=title,hotspots=hotspots,guide_points=[],**kw)
def action(sc,id):return next(a for a in S[sc]['hotspots'] if a['id']==id)
a=action('c1_kitchen','stage_done');a.update(label='去起居室 ›',nav_text='去起居室 ›',goto='c1_living',text='我认出了这张桌子。炉火在隔壁轻轻作响。');a.pop('once',None);a.pop('repeat',None)
scene('c1_living',9,'壁炉旁的人','炉火照着老妇人膝上的旧毯。另一把扶手椅空着。','屋里的第二个位置属于谁？',[
 obj('living_mara','壁炉旁的老妇人',[340,176,190,300],'老妇人：「他以前总是沿着田埂回来。我只要去窗边看看，就知道他快到家了。」',
   dialogue=[{'text':'埃利亚斯：「餐桌那边有两套餐具，还有两件雨衣。」\n老妇人：「那是我和丈夫的。饭凉了，我就去窗边看看他走到哪儿了。」','flags':['c1_husband_waiting']},{'text':'老妇人：「今天怎么这样慢呢……别把门闩上。他是会回来的。」','flags':['c1_living_second']}],
   item_dialogue={'old_photo':{'text':'老妇人：「这是我们从前的桌子。我的丈夫总坐在那一边。你去窗边看看吧，他走田埂回来。」','flags':['c1_husband_waiting']}},remember=True),
 obs('living_empty_chair','空扶手椅',[530,225,145,250],'一把椅子正对炉火，扶手磨得发亮。另一把仍空着。','c1_living_chair'),
 obs('living_hearth','壁炉',[126,186,170,210],'炉火很暖，却仿佛很久没有添过柴。'),
 prev('back_kitchen','c1_kitchen'),nav('to_window','去窗外看看 ›','c1_window',['c1_husband_waiting'])])
scene('c1_window',10,'窗外的一道缺席','我绕到小屋窗前。玻璃凝了一层细雾。','窗框上能留下生活习惯的痕迹。',[
 obs('window_wipe','蒙雾的玻璃',[285,115,455,288],'我拂去玻璃上的雾气。窗内空椅与炉光清楚了一些。','c1_window_clear',once='c1_window_clear',repeat='玻璃已经擦清。',feedback='雾气散开'),
 obs('window_latch','靠田埂的窗扣',[680,230,75,85],'这一侧的窗扣有反复开合的磨损，窗外的视线恰好越过麦田泥径。','c1_window_view',visible_when='c1_window_clear'),
 obs('window_chairs','窗内的两把椅',[325,250,350,125],'火光落在两把椅子上，一把仍空着。',visible_when='c1_window_clear'),
 prev('back_living','c1_living'),nav('to_pantry','回屋查看收信处 ›','c1_pantry',['c1_window_view'])],
 variants=[{'when':'c1_window_clear','art':'c1_window_clear.jpg','hide_hotspots':['window_wipe']}])
scene('c1_pantry',11,'储物间的收信篮','木架上积着面粉与灰尘；柜面有只收信篮。','旧信上的折痕遮住了什么？',[
 obs('pantry_envelope','篮里的旧邮封',[385,350,145,75],'邮封的折角压住邮戳，纸面潮湿。','c1_envelope_taken',gain=['old_envelope'],once='c1_envelope_taken',repeat='旧邮封已经取走。'),
 obs('pantry_clip','压纸夹',[558,346,65,45],'一个压平纸角的小夹子。','c1_clip_taken',gain=['paper_clip'],once='c1_clip_taken',repeat='压纸夹已经取走。'),
 obs('pantry_pages','散落的账页',[260,358,105,60],'零碎粮食账页夹在信篮旁边。'),
 prev('back_window','c1_window'),nav('to_desk','去书桌核对日期 ›','c1_desk',['c1_envelope_unfolded'])],
 variants=[{'when_all':['c1_envelope_taken','c1_clip_taken'],'art':'c1_pantry_both_taken.jpg','hide_hotspots':['pantry_envelope','pantry_clip']},{'when':'c1_envelope_taken','art':'c1_pantry_envelope_taken.jpg','hide_hotspots':['pantry_envelope']},{'when':'c1_clip_taken','art':'c1_pantry_clip_taken.jpg','hide_hotspots':['pantry_clip']}])
scene('c1_desk',12,'书桌上的日子','墨迹已经干了。翻开的家用账簿记录着几天里再平常不过的事。','将送达日期和家中的日常记录对应起来。',[
 obs('desk_ledger','家用账簿',[160,292,330,122],'十月二十三日：两人晚餐。二十四日：雨夜来信。二十五日：一人购粮。页边写着家中惯例：晚九点熄灯。','c1_ledger_seen'),
 obs('desk_calendar','月历',[560,78,320,40],'月历停留在十月，三日相邻。','c1_calendar_seen'),
 obj('date_23','十月二十三日',[590,118,92,104],'这一页记录的是两人晚餐，邮封日期并不对应。',wrong=True),
 obj('date_24','十月二十四日',[682,118,92,104],'邮戳与雨夜来信记录相符。老妇人从门边说：「屋后的花布还晾着，能帮我收回来吗？」',item='opened_envelope',requires=['c1_ledger_seen'],flags=['c1_dates_linked'],remember=True,feedback='邮戳与账页吻合'),
 obj('date_25','十月二十五日',[774,118,92,104],'这一天的账页只有一份购粮记录，邮封并不对应。',wrong=True),
 prev('back_pantry','c1_pantry'),nav('to_yard','去后院收花布 ›','c1_yard',['c1_dates_linked'])])
scene('c1_yard',13,'屋后的潮湿花布','院里泥地干了，晾衣绳上的花布却还湿着。','花布后面还有什么生活痕迹？',[
 obs('yard_well','干燥的井沿',[55,335,150,135],'井沿已经干透，只有陈旧的水印。'),
 obs('yard_barrel','雨水桶',[225,320,113,140],'桶内水面安静，院里仿佛早就没有下雨。'),
 obs('yard_cloth','晾衣绳的花布',[420,142,240,248],'花布上的鸢尾刺绣被雨浸深。我将它从绳上取下，后面的工作间入口露了出来。','c1_laundry_moved',once='c1_laundry_moved',repeat='花布已经收下。',feedback='花布已收起'),
 obs('yard_door','工作间门',[476,165,150,246],'布后是一间与小屋相连的工作间。',visible_when='c1_laundry_moved'),
 prev('back_desk','c1_desk'),nav('to_workshop','进入工作间 ›','c1_workshop',['c1_laundry_moved'])],
 variants=[{'when':'c1_laundry_moved','art':'c1_yard_clear.jpg','hide_hotspots':['yard_cloth']}])
scene('c1_workshop',14,'无人使用的工作间','木工台上有一件还没有装到窗上的零件。','最后一项活计停在了哪一天？',[
 obs('workshop_record','工作记事',[245,255,170,94],'雨夜前的最后一行写着：调整靠田埂的窗扣，给家里的窗装上销。此后整列空白。','c1_work_record_seen',
   item_variant=dict(label='工作记事与邮封',text='邮封送达地址正是小屋；账簿里的雨夜过后，工作记事再没有新的一笔。窗扣停在临装之前。',item='opened_envelope',observe_flag='c1_work_record_seen',direct_use=True,requires=['c1_dates_linked','c1_window_view'],flags=['c1_work_interrupted'],retire=['opened_envelope'],remember=True,remember_id='work_date_matched',feedback='日期证据已归入笔记')),
 obs('workshop_piece','未装好的窗扣',[442,262,190,89],'木工台的窗扣半成品，与窗边磨损的尺寸相符。'),
 obs('workshop_cabinet','罩柜的扭扣',[737,110,200,291],'旋开扭扣，柜门露出里面备好的小零件。','c1_workshop_open',once='c1_workshop_open',repeat='柜门已经打开。'),
 obs('workshop_pin','柜里的窗扣销',[772,204,100,80],'这是用来固定窗扣轴的小铜销，两端有磨亮的痕迹。','c1_window_pin_taken',gain=['window_pin'],visible_when='c1_workshop_open',requires=['c1_work_interrupted'],once='c1_window_pin_taken',repeat='窗扣销已经取走。',blocked='先核对工作台记事，确定哪件零件属于家里的窗扣。'),
 prev('back_yard','c1_yard'),nav('to_bedroom','回屋检查卧室窗 ›','c1_bedroom',['c1_window_pin_taken'])],
 variants=[{'when':'c1_window_pin_taken','art':'c1_workshop_pin_taken.jpg','hide_hotspots':['workshop_pin','workshop_cabinet']},{'when':'c1_workshop_open','art':'c1_workshop_open.jpg','hide_hotspots':['workshop_cabinet']}])
scene('c1_bedroom',15,'一张始终未收起的床','一只枕头有睡过的凹痕，另一只却一直保持原样。','窗扣为什么不能保持打开？',[
 obs('bedroom_pillows','床头的两只枕头',[274,190,204,95],'靠窗那只枕头平整如初，积了极薄的一层灰。'),
 obs('bedroom_wax','床头的烛泪',[118,313,90,80],'蜡油沿着同一侧床柜滴落，另一边始终空着。'),
 obs('bedroom_window','松脱的窗扣',[682,80,210,202],'窗扣少了固定销，风一吹窗扇就合回去。','c1_bedroom_window_seen',
   item_variant=dict(label='窗扣轴',text='我将铜销压进扣轴，窗扇终于能固定在向田埂打开的角度。月光从窗边落向内侧走廊的旧钟。',item='window_pin',observe_flag='c1_bedroom_window_seen',direct_use=True,requires=[],flags=['c1_window_fixed'],retire=['window_pin'],remember=True,remember_id='window_fixed',feedback='窗扣已固定')),
 prev('back_workshop','c1_workshop'),nav('to_clock','循窗光去看旧钟 ›','c1_clock',['c1_window_fixed'])],
 variants=[{'when':'c1_window_fixed','art':'c1_bedroom_fixed.jpg'}])
scene('c1_clock',16,'停在雨夜的钟','旧钟的摆锤一动不动，月光从卧室窗扇照到钟身。','那一夜，她为什么要让钟停住？用日常记录和便条推断时刻。',[
 obs('clock_note','钟旁的便条',[190,330,145,88],'便条写道：「快到熄灯了，我把钟停下，今天不要过去。」','c1_clock_note_seen'),
 obs('clock_pendulum','静止的钟摆',[505,253,137,170],'钟摆安静地垂着，外壳边有一小滴旧煤油。'),
 obj('clock_turn','钟面时针',[512,102,116,116],'',mechanism={'group':'c1_clock_time','slot':'hour','states':12},visible_unless=['c1_dusk_reconstructed']),
 obj('clock_test','旧钟调时柄',[505,430,137,45],'窗影顿时拉长，屋外的风像被一场迟来的雨吞没。钟停在她最想忘记的那个时刻。',requires=['c1_window_fixed','c1_dates_linked','c1_clock_note_seen'],check_mechanism={'group':'c1_clock_time','target':{'hour':9}},flags=['c1_dusk_reconstructed'],once='c1_dusk_reconstructed',repeat='旧钟保持在雨夜的时刻。',remember=True,feedback='雨夜的记忆已显现'),
 prev('back_bedroom','c1_bedroom'),obj('stage2_done','继续调查 ›',[780,478,195,52],'雨声响了起来。门外的脚步，终于不再属于两个人。',requires=['c1_dusk_reconstructed'],nav=True,nav_text='继续调查 ›',flags=['c1_part2_complete'],once='c1_part2_complete',repeat='我还不知道那封来信的内容。')],
 mechanism_visuals=[{'group':'c1_clock_time','slot':'hour','center':[570,160],'radius':58,'style':'clock','states':12}],
 variants=[{'when':'c1_dusk_reconstructed','art':'c1_clock_rain.jpg'},{'when':'c1_window_fixed','art':'c1_clock_open.jpg'}])
for a,b,t in [
 ('c1_kitchen','c1_living','我循炉火的光，走进隔壁起居室。'),('c1_living','c1_window','老妇人指向外面的窗。我沿门廊绕到窗前。'),('c1_window','c1_pantry','我回到屋里，在靠厨房的储物间寻找来信的痕迹。'),('c1_pantry','c1_desk','我带着展开的邮封，回到起居室墙边的书桌。'),('c1_desk','c1_yard','老妇人说花布还在院里，我从厨房后门出去。'),('c1_yard','c1_workshop','收起布后，原来遮在布后面的工作间门露了出来。'),('c1_workshop','c1_bedroom','我从后门回屋，沿着内侧走廊来到卧室。'),('c1_bedroom','c1_clock','月光跨过门边，落在走廊里的旧钟上。')]:
 T[a+'>'+b]=t;T[b+'>'+a]='我循着刚才走过的路返回。'
d['items'].update({
 'old_envelope':dict(name='旧邮封',symbol='信',description='一只受过潮的邮封，折角挡住邮戳；纸边脆弱。',back='envelope_reverse',back_description='背面的水痕沿着折角渗开。',archive_visible=False,chapter='chapter_1'),
 'paper_clip':dict(name='压纸夹',symbol='夹',description='一个小小的压纸夹，适合把折起的纸角压平。',back='paper_clip',back_description='夹子开口尚好。',archive_visible=False,chapter='chapter_1'),
 'opened_envelope':dict(name='展开的旧邮封',symbol='信',description='压平的折角露出十月二十四日邮戳，送达地址是麦田尽头的小屋，落款残缺。',back='envelope_reverse',back_description='纸上的雨水痕迹仍在。地址和日期清楚，姓名已模糊。',archive_visible=True,chapter='chapter_1'),
 'window_pin':dict(name='窗扣铜销',symbol='销',description='小铜销，两端有磨亮的痕迹，恰能固定旧窗扣。',back='window_pin',back_description='铜销背面同样磨亮。',archive_visible=False,chapter='chapter_1')})
d['combinations']=[x for x in d['combinations'] if x['id']!='post_unfold']
d['combinations'].append(dict(id='post_unfold',items=['old_envelope','paper_clip'],requires=[],consume=['old_envelope','paper_clip'],gain=['opened_envelope'],flags=['c1_envelope_unfolded'],reveal_item='opened_envelope',text='夹子压平了折角，邮戳是十月二十四日，地址指向这间小屋。',journal='旧邮封上的十月二十四日邮戳与小屋地址终于可辨。'))
d['audio']['items'].update({'old_envelope':'paper','paper_clip':'key','opened_envelope':'paper','window_pin':'key'})
d['audio']['actions'].update({'window_wipe':'wood','yard_cloth':'paper','workshop_cabinet':'wood','bedroom_window':'wood','clock_turn':'wood','clock_test':'wood','desk_ledger':'paper'})
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
