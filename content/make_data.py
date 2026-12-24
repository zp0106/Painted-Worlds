import json
from pathlib import Path
def h(id,name,rect,text='',**kw):
 return dict(id=id,label=name,rect=rect,text=text,**kw)
def sc(name,art,intro,hint,hotspots):
 return dict(title=name,art=art,intro=intro,hint=hint,hotspots=hotspots)
items={
'letter':{'name':'委托信','symbol':'信','description':'「在最后一盏灯熄灭之前。请把他们还给我。」信封的月牙蜡印左侧缺了一块；背面字迹太淡。'},
'key':{'name':'铜钥匙','symbol':'匙','description':'一把贴着「17」的老铜钥匙。'},
'glass':{'name':'蓝玻璃','symbol':'镜','description':'一片偏蓝的旧玻璃。灯光透过它时，褪去的颜料似乎重新显现。'},
'card':{'name':'寄存卡','symbol':'签','description':'寄存物：铜钥匙、蓝玻璃。目的地：十七号。登记日期却比来信早了数年。'}}
scenes={
'station':sc('01  车站 · 深秋','station.jpg','一封没有署名的委托信。车站已空无一人。','试着从背包选中委托信，再靠近车站的灯。',[h('lamp','煤油灯',[137,194,128,154],'信封在灯下透出一枚鸢尾花的图案。三个旅店标志中，只有鸢尾花符合。',item='letter',flags=['letter_seen'],blocked='选择背包中的委托信，再照灯看看。'),h('map_iris','鸢尾招牌',[706,244,123,126],'沿着地图上的鸢尾小径，你抵达旅店。',requires=['letter_seen'],goto='inn',blocked='还没看清信上的地址。'),h('map_moon','月亮招牌',[553,244,135,126],'信封上的图案并不是月亮。',wrong=True),h('map_star','星星招牌',[847,244,130,126],'星星没有对应信封的纹样。',wrong=True)]),
'inn':sc('02  鸢尾旅店 · 两个人的晚餐','inn.jpg','桌上摆着两套餐具，但旅店老板娘声称她一直独居。','和柜台后的玛拉说话，检查她指向的老柜子。',[h('mara','玛拉',[430,133,203,254],'玛拉：「哦……又是那封信。您的寄存物一直没领走。」她指向寄存柜。',flags=['mara_spoke']),h('cups','两套餐具',[117,389,240,152],'一杯茶早已冷透。玛拉：「第二套餐具？只是习惯吧。」'),h('cabinet','老寄存柜',[735,133,235,360],'柜门有三个相似的印记。',requires=['mara_spoke'],blocked='应先询问老板娘。',goto='cabinet')]),
'cabinet':sc('03  寄存柜 · 缺角的月牙','cabinet.jpg','墙上的登记簿要求核对蜡印形状。','阅读登记簿，再在背包查看委托信的蜡印；左右缺角不同。',[h('ledger','登记簿',[89,122,269,182],'登记簿：「只凭寄存人亲手盖过的印记取物。」图案的缺角方向也是核验的一部分。',flags=['ledger_seen']),h('box_left','左缺月牙柜',[400,178,174,243],'箱中有铜钥匙、蓝玻璃和一张十七号寄存卡。日期比委托信早了数年。',requires=['ledger_seen'],blocked='先确认登记簿上的核验规则。',flags=['deposit'],gain=['key','glass','card'],once='deposit',repeat='这个柜子已经打开了。'),h('box_right','右缺月牙柜',[591,178,174,243],'缺口方向与委托信不符。',wrong=True),h('box_star','六芒星柜',[780,178,174,243],'这个印记不属于你的委托信。',wrong=True),h('street','前往旧街',[748,466,205,70],'你沿着寄存卡的地址，走向没有门牌的小街。',requires=['deposit'],blocked='还没有找到寄存物。',goto='street'),h('back_inn','回到旅店',[92,465,170,70],'玛拉又默默摆上了第二份餐具。',goto='inn')]),
'street':sc('04  旧街 · 不存在的十七号','street.jpg','三栋老房子都没有清楚的门牌，只有最后一盏路灯还亮着。','选中蓝玻璃检查路灯，读取门牌。之后选铜钥匙去找十七号。',[h('lamp_post','路灯',[117,106,140,261],'透过蓝玻璃，隐去的门牌浮现：左侧11、中间17、右侧21。',item='glass',flags=['signs'],blocked='普通的灯光照不清褪去的番号。'),h('door11','左侧房屋',[307,200,173,310],'这扇门并非十七号。',wrong=True),h('door17','中间房屋',[510,183,190,330],'铜钥匙吻合。门内传来一阵风，但窗户明明是关着的。',requires=['signs'],item='key',blocked='先看清门牌，再选择铜钥匙。',goto='studio'),h('door21','右侧房屋',[743,200,192,310],'这里只是一间空屋，钥匙并不对应。',wrong=True)]),
'studio':sc('05  荒废画室 · 被遗忘的画家','studio.jpg','画室里有三张未完成的习作，颜料箱上排列着三只色盘。','先看三张习作，观察先画了什么，再依次按三只色盘。',[h('studies','三张习作',[95,117,390,232],'习作一只有深蓝天空；习作二加上金黄麦田；习作三最后添上深绿柏树。',flags=['studies_seen']),h('blue','深蓝色盘',[120,409,120,100],requires=['studies_seen'],blocked='先观察画家的习作。',sequence=['blue','gold','green']),h('gold','金黄色盘',[265,409,120,100],requires=['studies_seen'],blocked='先观察画家的习作。',sequence=['blue','gold','green']),h('green','深绿色盘',[414,409,120,100],requires=['studies_seen'],blocked='先观察画家的习作。',sequence=['blue','gold','green'],flags=['painting_ready'],text='色盘亮起，画框前的锁扣松开。你在画布背面看见一句话：「不要把灯熄灭。」'),h('canvas','麦田油画',[584,102,376,389],'画中的夜晚与外面的夜晚毫不相干。你听见窗里传来轻轻敲击。',requires=['painting_ready'],blocked='画框前的木制锁扣还未开启。',goto='painting')]),
'painting':sc('06  麦田尽头的月光','painting.jpg','画中的一扇窗忽然亮起。麦浪似乎正朝着与你相反的方向摇动。','触碰亮着的窗户。',[h('window','亮着的小屋窗户',[492,262,216,137],'「你终于回来了，埃利亚斯。」\n一张空椅子在她身后慢慢摇动。\n序章最小试玩结束。',flags=['complete'],once='complete',repeat='「你终于回来了，埃利亚斯。」\n序章最小试玩结束。'),h('sky','星空',[35,30,920,195],'星空在画框之内缓缓流动。')])}
Path('mvp.json').write_text(json.dumps({'start':'station','initial_inventory':['letter'],'items':items,'scenes':scenes},ensure_ascii=False,indent=2))
