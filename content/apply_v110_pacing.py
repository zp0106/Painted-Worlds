"""Approved pacing revision. The eight-mechanism lab stays a design reserve, four real puzzles are active."""
from pathlib import Path
import json
p=Path(__file__).with_name('mvp.json');d=json.loads(p.read_text());S=d['scenes']
def obj(id,label,rect,text='',**kw):return dict(id=id,label=label,rect=rect,text=text,**kw)
def action(sc,id):return next(a for a in S[sc]['hotspots'] if a['id']==id)
def remove(sc,id):S[sc]['hotspots']=[a for a in S[sc]['hotspots'] if a['id']!=id]
# 09 narrative, warmth. One real conversation; independent details optional.
a=action('c1_living','living_mara')
a.pop('visible_unless',None)
a.update(label='壁炉旁的老妇人',text='老妇人：「这两只杯子是我和丈夫的。以前饭凉了，我到窗边看一眼，就知道他快到家了。……今天怎么这样慢呢？」',flags=['c1_husband_waiting'],remember=True)
remove('c1_living','testimony')
action('c1_living','to_window')['requires']=['c1_husband_waiting']
S['c1_living'].update(title='09  壁炉旁的人',location='壁炉旁的人',intro='炉火照着老妇人膝上的旧毯。另一把扶手椅空着。',hint='听听老妇人为什么一直等候。')
# 10 an exploration beat, a single physical wipe clears actual condensation.
a=action('c1_window','window_latch');a.update(visible_when='c1_window_clear',text='右侧窗扣磨得发亮。顺着这扇窗望去，田埂通向远处的风车。',flags=['c1_window_view'])
a=action('c1_window','sight');a.clear();a.update(obj('window_wipe','蒙雾的玻璃',[285,115,385,288],'我把雾气拭开，透过常开的右窗，恰好能看到田埂上的路。这里是她一再等待的位置。',flags=['c1_window_clear','c1_window_view'],once='c1_window_clear',repeat='玻璃已经擦清。',remember=True,visible_unless=['c1_window_clear'],feedback='雾气散开'))
S['c1_window'].update(title='10  窗外的一道缺席',location='窗外的一道缺席',hint='玻璃外沿的雾气挡住了视野。')
# 11/12 keep the original new puzzle mechanisms. First visual puzzle is simpler;
# 12 adds multi-constraint reasoning. No rote combination or new inventory.
# 13 a deliberate narrative breath after the first two puzzles.
a=action('c1_yard','rainflow');a.clear();a.update(obj('yard_cloth','潮湿花布',[420,142,240,248],'井沿和石阶已经干透，花布却湿着。我收下它，后面的工作间门露了出来。这个地方似乎记得不止一个时刻。',flags=['c1_laundry_moved'],remember=True,once='c1_laundry_moved',repeat='花布已经收好。',visible_unless=['c1_laundry_moved'],feedback='花布已收起'))
action('c1_yard','to_workshop')['requires']=['c1_laundry_moved']
S['c1_yard'].update(title='13  屋后的潮湿花布',location='屋后的潮湿花布',hint='院子里的水迹和这块布为何不同？')
# 14 remains a distinct mechanical challenge.
# 15 a real window-state change rather than another separate strategy puzzle.
remove('c1_bedroom','shadow')
a=action('c1_bedroom','bedroom_window');a.pop('visible_unless',None)
a.update(label='旧窗扇',text='修好的窗扣落在真实卡位，我把窗扇推开。月光越过床边，落向走廊里那座旧钟。',flags=['c1_window_fixed'],once='c1_window_fixed',repeat='窗扇已固定，月光仍指向旧钟。',remember=True,feedback='窗扇已打开')
action('c1_bedroom','to_clock')['requires']=['c1_window_fixed']
S['c1_bedroom'].update(title='15  一张始终未收起的床',location='一张始终未收起的床',art='c1_bedroom.jpg',hint='打开修好的窗扇，看看月光会落到哪里。',variants=[{'when':'c1_window_fixed','art':'c1_bedroom_fixed.jpg'}])
# 16 phase climax: contextual sequence reconstruction using 12's inferred time.
a=action('c1_clock','rainmemory');a['requires']=['c1_clock_note_seen','c1_timetable_proven','c1_window_fixed','c1_work_interrupted']
a['text']='旧日的光影、来信与静止的钟逐一回到原位。窗外的麦浪变成雨，记忆回到那一夜。'
# The prototype's already designed alternatives have no playable route in this release.
# Only the four intentional new mechanisms are registered in the runtime.
d['audio']['actions'].update({'window_wipe':'wood','yard_cloth':'paper','bedroom_window':'wood'})
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
