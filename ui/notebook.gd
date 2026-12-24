extends Control
signal done
const P=preload("res://ui/palette.gd")
func setup(entries:Array,viewport:Vector2):
	size=viewport;mouse_filter=Control.MOUSE_FILTER_IGNORE
	var dim=Vector2(720,430)
	var panel=P.panel(self,(viewport-dim)/2,dim,Color("#203039"),P.GOLD)
	P.label(panel,"线索笔记",Vector2(24,10),Vector2(330,45),30,P.GOLD)
	P.label(panel,"仅记录已经发现的信息",Vector2(343,12),Vector2(350,42),21)
	var scroll=ScrollContainer.new();scroll.position=Vector2(23,65);scroll.size=Vector2(674,286);scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED;panel.add_child(scroll)
	var rows=VBoxContainer.new();rows.size_flags_horizontal=Control.SIZE_EXPAND_FILL;rows.add_theme_constant_override("separation",10);scroll.add_child(rows)
	if entries.is_empty():
		var empty=Label.new();empty.text="尚未发现线索。";rows.add_child(empty)
	for i in range(entries.size()-1,-1,-1):
		var entry:Dictionary=entries[i]
		var title=Label.new();title.text=str(entry.title);title.add_theme_color_override("font_color",P.GOLD);title.add_theme_font_size_override("font_size",22);rows.add_child(title)
		var body=Label.new();body.text=str(entry.text);body.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;body.add_theme_font_size_override("font_size",21);body.custom_minimum_size.x=640;rows.add_child(body)
		var sep=HSeparator.new();rows.add_child(sep)
	P.button(panel,"返回背包",Vector2(520,367),Vector2(176,45)).pressed.connect(func():done.emit())
