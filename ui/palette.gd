extends RefCounted
const GOLD = Color("#e9c58a")
const PALE = Color("#eee1c8")
static func style(fill:Color,border:Color,radius:=8,width:=1)->StyleBoxFlat:
	var s=StyleBoxFlat.new()
	s.bg_color=fill;s.border_color=border;s.set_corner_radius_all(radius);s.set_border_width_all(width)
	return s
static func panel(parent:Node,pos:Vector2,dim:Vector2,fill:Color,border:=Color("#a68b5c"),radius:=8)->Panel:
	var n=Panel.new();n.position=pos;n.size=dim;n.mouse_filter=Control.MOUSE_FILTER_IGNORE
	n.add_theme_stylebox_override("panel",style(fill,border,radius));parent.add_child(n);return n
static func label(parent:Node,value:String,pos:Vector2,dim:Vector2,fs:=24,color:=PALE)->Label:
	var n=Label.new();n.text=value;n.position=pos;n.size=dim;n.mouse_filter=Control.MOUSE_FILTER_IGNORE
	n.add_theme_font_size_override("font_size",fs);n.add_theme_color_override("font_color",color)
	n.vertical_alignment=VERTICAL_ALIGNMENT_CENTER;parent.add_child(n);return n
static func button(parent:Node,value:String,pos:Vector2,dim:Vector2,fs:=22)->Button:
	var n=Button.new();n.text=value;n.position=pos;n.size=dim
	n.add_theme_font_size_override("font_size",fs);n.add_theme_color_override("font_color",GOLD)
	n.add_theme_stylebox_override("normal",style(Color("#192835ed"),Color("#9e8052")))
	n.add_theme_stylebox_override("hover",style(Color("#3b4a56ed"),GOLD))
	n.add_theme_stylebox_override("pressed",style(Color("#645741ed"),GOLD))
	n.add_theme_stylebox_override("focus",style(Color(0,0,0,0),GOLD,8,2))
	parent.add_child(n);return n
static func texture(parent:Node,tex:Texture2D,pos:Vector2,dim:Vector2)->TextureRect:
	var n=TextureRect.new();n.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;n.texture=tex;n.position=pos;n.size=dim
	n.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED;n.mouse_filter=Control.MOUSE_FILTER_IGNORE;parent.add_child(n);return n
