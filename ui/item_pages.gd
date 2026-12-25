extends RefCounted
## Shared touch-friendly four-column pages for inventory and combinations.
const P=preload("res://ui/palette.gd")
const PAGE_SIZE=8
static func count(items:Array)->int:
 return maxi(1,ceili(float(items.size())/PAGE_SIZE))
static func slice_page(items:Array,page:int)->Array:
 return items.slice(clampi(page,0,count(items)-1)*PAGE_SIZE,mini(items.size(),(clampi(page,0,count(items)-1)+1)*PAGE_SIZE))
static func controls(parent:Control,items:Array,page:int,at:Vector2,change:Callable):
 var n=count(items)
 var prev=P.button(parent,"上一页",at,Vector2(104,36),18);prev.name="page_prev";prev.disabled=page<=0;prev.pressed.connect(func():change.call(page-1))
 var label=P.label(parent,str(page+1)+" / "+str(n),at+Vector2(109,0),Vector2(82,36),18);label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
 var next=P.button(parent,"下一页",at+Vector2(196,0),Vector2(104,36),18);next.name="page_next";next.disabled=page>=n-1;next.pressed.connect(func():change.call(page+1))
