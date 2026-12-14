class_name ItemPickupPopup
extends CanvasLayer

## Popup animasi dari tengah atas saat pemain mendapatkan item.
## Di editor tetap terlihat agar mudah diatur; saat game berjalan otomatis sembunyi sampai dipanggil.

@export_group("Animation")
@export var shown_y: float = 114.0
@export var hidden_y: float = -180.0
@export var slide_in_duration: float = 0.36
@export var hold_duration: float = 2.8
@export var slide_out_duration: float = 0.30
@export var preview_on_start: bool = false
@export var use_purple_theme: bool = false

@export_group("Theme Textures")
@export var purple_panel_texture: Texture2D = preload("res://assets/sprites/ui/00_Common/Panels/Haunted_Stone_Panel.png")
@export var purple_banner_texture: Texture2D = preload("res://assets/sprites/ui/00_Common/Panels/Purple_Title_Banner.png")

@onready var popup_card: Node2D = $Root/TopCenter/PopupCard
@onready var panel_sprite: Sprite2D = $Root/TopCenter/PopupCard/WoodenInfoPanel
@onready var banner_sprite: Sprite2D = $Root/TopCenter/PopupCard/GoldTitleBanner
@onready var title_curved: Node2D = $Root/TopCenter/PopupCard/GoldTitleBanner/TitleCurvedText
@onready var item_icon: Sprite2D = $Root/TopCenter/PopupCard/ItemIcon
@onready var item_name_label: Label = $Root/TopCenter/PopupCard/ItemNameLabel

var _base_card_scale: Vector2 = Vector2(0.72, 0.72)
var _base_icon_scale: Vector2 = Vector2(0.38, 0.38)
var _tween: Tween
var _queue: Array[Dictionary] = []
var _is_showing: bool = false


func _ready() -> void:
	if use_purple_theme:
		if panel_sprite and purple_panel_texture:
			panel_sprite.texture = purple_panel_texture
		if banner_sprite and purple_banner_texture:
			banner_sprite.texture = purple_banner_texture
		if title_curved:
			title_curved.set("outline_color", Color(0.16, 0.04, 0.28, 1.0))
		if item_name_label and item_name_label.label_settings:
			item_name_label.label_settings.outline_color = Color(0.16, 0.04, 0.28, 1.0)

	if popup_card:
		_base_card_scale = popup_card.scale
	if item_icon:
		_base_icon_scale = item_icon.scale

	if not preview_on_start:
		visible = false
		if popup_card:
			popup_card.position.y = hidden_y
			popup_card.modulate.a = 0.0


func show_item(item_texture: Texture2D, item_name: String = "", progress_text: String = "") -> void:
	_queue.append({
		"texture": item_texture,
		"name": item_name,
		"progress": progress_text,
	})
	if not _is_showing:
		_play_next()


func _play_next() -> void:
	if _queue.is_empty():
		_is_showing = false
		visible = false
		return

	_is_showing = true
	var entry: Dictionary = _queue.pop_front()
	var tex: Texture2D = entry["texture"]
	var title: String = entry["name"]
	var progress: String = entry["progress"]

	if item_icon:
		item_icon.texture = tex
		item_icon.scale = Vector2.ZERO

	if item_name_label:
		if not title.is_empty() and not progress.is_empty():
			item_name_label.text = "%s (%s)" % [title, progress]
		elif not title.is_empty():
			item_name_label.text = title
		else:
			item_name_label.text = progress
		item_name_label.visible = not item_name_label.text.is_empty()

	if _tween and _tween.is_running():
		_tween.kill()

	visible = true
	popup_card.position.y = hidden_y
	popup_card.scale = _base_card_scale * 0.88
	popup_card.modulate.a = 0.0

	_tween = create_tween()

	# 1) Slide turun halus dari tengah atas + pop-in
	_tween.set_parallel(true)
	_tween.tween_property(popup_card, "position:y", shown_y, slide_in_duration) \
		.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_tween.tween_property(popup_card, "scale", _base_card_scale, slide_in_duration) \
		.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_tween.tween_property(popup_card, "modulate:a", 1.0, slide_in_duration * 0.55) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	if item_icon:
		_tween.tween_property(item_icon, "scale", _base_icon_scale, 0.34) \
			.set_delay(0.10).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)

	# 2) Tahan sejenak agar pemain bisa melihat item yang didapat
	_tween.chain().tween_interval(hold_duration)

	# 3) Slide naik kembali ke atas layar & sembunyi
	var out_step := _tween.chain()
	out_step.set_parallel(true)
	out_step.tween_property(popup_card, "position:y", hidden_y, slide_out_duration) \
		.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	out_step.tween_property(popup_card, "modulate:a", 0.0, slide_out_duration * 0.85) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)

	_tween.chain().tween_callback(_play_next)
