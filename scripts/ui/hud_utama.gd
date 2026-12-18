class_name HudUtama
extends CanvasLayer

## HUD Utama:
## - Logika nyawa (Heart1..3 otomatis berubah full/empty saat Yanto terkena damage/mati)
## - Indikator item yang sudah didapat di pinggir nyawa
## - Tombol kontrol HUD aktif (ControlLeft, ControlRight, ControlJump) untuk mouse & multi-touch
##   (PauseButton sengaja belum diaktifkan dulu)

const UNCOLLECTED_COLOR := Color(0.12, 0.08, 0.18, 0.55)
const COLLECTED_COLOR := Color(1.0, 1.0, 1.0, 1.0)
const COUNT_COLOR_NORMAL := Color(1.0, 0.976, 0.902, 1.0)
const COUNT_COLOR_DONE := Color(1.0, 0.87, 0.28, 1.0)
const BUTTON_NORMAL_COLOR := Color(1.0, 1.0, 1.0, 1.0)
const BUTTON_PRESSED_COLOR := Color(0.84, 0.84, 0.84, 0.95)
const MOUSE_POINTER_ID := -1

@export_group("Hearts")
@export var heart_full_texture: Texture2D = preload("res://assets/sprites/ui/02_Level2_HUD/Heart_Full_Icon.png")
@export var heart_empty_texture: Texture2D = preload("res://assets/sprites/ui/02_Level2_HUD/Heart_Empty_Icon.png")

@export_group("Item Tracker Presets")
@export var spirit_icon_texture: Texture2D = preload("res://assets/sprites/ui/02_Level2_HUD/Spirit_Flame_Icon.png")

@export_group("Theme Textures")
@export var lvl1_bar_frame: Texture2D = preload("res://assets/sprites/ui/00_Common/Bars/Gold_HUD_Bar_Frame.png")
@export var lvl2_bar_frame: Texture2D = preload("res://assets/sprites/ui/00_Common/Bars/Purple_HUD_Bar_Frame.png")
@export var lvl1_btn_left: Texture2D = preload("res://assets/sprites/ui/01_Level1_HUD/Control_Left.png")
@export var lvl1_btn_right: Texture2D = preload("res://assets/sprites/ui/01_Level1_HUD/Control_Right.png")
@export var lvl1_btn_jump: Texture2D = preload("res://assets/sprites/ui/01_Level1_HUD/Control_Jump.png")
@export var lvl1_btn_action: Texture2D = preload("res://assets/sprites/ui/01_Level1_HUD/Control_Flash.png")
@export var lvl2_btn_left: Texture2D = preload("res://assets/sprites/ui/02_Level2_HUD/Control_Left.png")
@export var lvl2_btn_right: Texture2D = preload("res://assets/sprites/ui/02_Level2_HUD/Control_Right.png")
@export var lvl2_btn_jump: Texture2D = preload("res://assets/sprites/ui/02_Level2_HUD/Control_Jump.png")
@export var lvl2_btn_action: Texture2D = preload("res://assets/sprites/ui/02_Level2_HUD/Control_Attack.png")

@export_group("HUD Controls")
@export var button_hit_radius: float = 92.0
@export var pressed_scale_factor: float = 0.88

@onready var heart_1: Sprite2D = get_node_or_null("Root/TopLeft/Heart1")
@onready var heart_2: Sprite2D = get_node_or_null("Root/TopLeft/Heart2")
@onready var heart_3: Sprite2D = get_node_or_null("Root/TopLeft/Heart3")

@onready var tracker_frame: Sprite2D = get_node_or_null("Root/TopLeft/ItemTracker/Frame")
@onready var slot_notebook: Sprite2D = get_node_or_null("Root/TopLeft/ItemTracker/SlotNotebook")
@onready var slot_student_id: Sprite2D = get_node_or_null("Root/TopLeft/ItemTracker/SlotStudentID")
@onready var slot_folder: Sprite2D = get_node_or_null("Root/TopLeft/ItemTracker/SlotFolder")
@onready var item_count_label: Label = get_node_or_null("Root/TopLeft/ItemTracker/ItemCountLabel")

@onready var btn_pause: Sprite2D = get_node_or_null("Root/TopRight/PauseButton")
@onready var btn_left: Sprite2D = get_node_or_null("Root/BottomLeft/ControlLeft")
@onready var btn_right: Sprite2D = get_node_or_null("Root/BottomLeft/ControlRight")
@onready var btn_jump: Sprite2D = get_node_or_null("Root/BottomRight/ControlJump")
@onready var btn_action: Sprite2D = get_node_or_null("Root/BottomRight/ControlFlash")
@onready var pause_menu: Node = get_node_or_null("PauseMenu")

var _hearts: Array[Sprite2D] = []
var _heart_base_scales: Array[Vector2] = []
var _last_lives: int = 3

var _slot_sprites: Array[Sprite2D] = []
var _slot_default_textures: Array[Texture2D] = []
var _slot_default_scales: Array[Vector2] = []
var _slots: Dictionary = {}
var _slot_base_scales: Dictionary = {}
var _collected_ids: Dictionary = {}
var _count_prefix: String = "Item"

var _buttons: Dictionary = {}
var _button_base_scales: Dictionary = {}
var _active_pointers: Dictionary = {}  # pointer_id (int) -> &"left" | &"right" | &"jump"

var _player: PlayerYanto
var _use_purple_theme: bool = false


func _ready() -> void:
	add_to_group(&"hud_utama")

	for h in [heart_1, heart_2, heart_3]:
		if h:
			_hearts.append(h)
			_heart_base_scales.append(h.scale)

	for s in [slot_notebook, slot_student_id, slot_folder]:
		if s:
			_slot_sprites.append(s)
			_slot_default_textures.append(s.texture)
			_slot_default_scales.append(s.scale)

	configure_level_1_items()

	_buttons = {
		&"left": btn_left,
		&"right": btn_right,
		&"jump": btn_jump,
		&"action": btn_action,
		&"pause": btn_pause,
	}
	for btn_id in _buttons:
		var btn_sprite: Sprite2D = _buttons[btn_id]
		if btn_sprite:
			_button_base_scales[btn_id] = btn_sprite.scale

	update_lives(_hearts.size(), _hearts.size(), false)


func bind_player(player: PlayerYanto) -> void:
	if is_instance_valid(_player):
		if _player.damaged.is_connected(_on_player_damaged):
			_player.damaged.disconnect(_on_player_damaged)
		if _player.died.is_connected(_on_player_died):
			_player.died.disconnect(_on_player_died)

	_player = player
	_clear_controls()

	if is_instance_valid(_player):
		_player.damaged.connect(_on_player_damaged)
		_player.died.connect(_on_player_died)
		_player.action_mode = &"attack" if _use_purple_theme else &"flash"
		update_lives(_player.lives, _player.max_lives, false)


func update_lives(current_lives: int, max_lives: int = 3, animate_loss: bool = true) -> void:
	var clamped_lives := clampi(current_lives, 0, maxi(max_lives, _hearts.size()))
	for i in _hearts.size():
		var heart := _hearts[i]
		heart.visible = i < max_lives
		var is_full := i < clamped_lives
		var was_full := i < _last_lives

		heart.texture = heart_full_texture if is_full else heart_empty_texture
		heart.modulate = Color.WHITE if is_full else Color(0.85, 0.85, 0.85, 0.92)
		heart.scale = _heart_base_scales[i]

		if animate_loss and was_full and not is_full:
			_animate_heart_lost(heart, _heart_base_scales[i])

	_last_lives = clamped_lives


func _animate_heart_lost(heart: Sprite2D, base_scale: Vector2) -> void:
	var tween := create_tween()
	tween.set_parallel(true)
	tween.tween_property(heart, "scale", base_scale * 1.28, 0.08) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(heart, "modulate", Color(1.0, 0.42, 0.42, 1.0), 0.08)
	var back := tween.chain()
	back.set_parallel(true)
	back.tween_property(heart, "scale", base_scale, 0.22) \
		.set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	back.tween_property(heart, "modulate", Color(0.85, 0.85, 0.85, 0.92), 0.22)


func _on_player_damaged(remaining_lives: int) -> void:
	var max_l := _player.max_lives if is_instance_valid(_player) else _hearts.size()
	update_lives(remaining_lives, max_l, true)


func _on_player_died() -> void:
	var max_l := _player.max_lives if is_instance_valid(_player) else _hearts.size()
	update_lives(0, max_l, true)
	_clear_controls()


func configure_level_1_items() -> void:
	_count_prefix = "Item"
	var ids: Array[StringName] = [&"notebook", &"student_id", &"assignment_folder"]
	_slots.clear()
	_slot_base_scales.clear()
	for i in mini(_slot_sprites.size(), ids.size()):
		var sprite := _slot_sprites[i]
		sprite.texture = _slot_default_textures[i]
		sprite.scale = _slot_default_scales[i]
		_slots[ids[i]] = sprite
		_slot_base_scales[ids[i]] = _slot_default_scales[i]
	_apply_hud_theme(false)
	reset_items()


func configure_level_2_items() -> void:
	_count_prefix = "Spirit"
	var ids: Array[StringName] = [&"spirit_1", &"spirit_2", &"spirit_3"]
	_slots.clear()
	_slot_base_scales.clear()
	for i in mini(_slot_sprites.size(), ids.size()):
		var sprite := _slot_sprites[i]
		if spirit_icon_texture:
			sprite.texture = spirit_icon_texture
		var spirit_scale := Vector2(0.21, 0.21)
		sprite.scale = spirit_scale
		_slots[ids[i]] = sprite
		_slot_base_scales[ids[i]] = spirit_scale
	_apply_hud_theme(true)
	reset_items()


func _apply_hud_theme(use_purple: bool) -> void:
	_use_purple_theme = use_purple
	if btn_left:
		btn_left.texture = lvl2_btn_left if use_purple else lvl1_btn_left
	if btn_right:
		btn_right.texture = lvl2_btn_right if use_purple else lvl1_btn_right
	if btn_jump:
		btn_jump.texture = lvl2_btn_jump if use_purple else lvl1_btn_jump
	if btn_action:
		btn_action.texture = lvl2_btn_action if use_purple else lvl1_btn_action
	if is_instance_valid(_player):
		_player.action_mode = &"attack" if use_purple else &"flash"

	if tracker_frame:
		tracker_frame.texture = lvl2_bar_frame if use_purple else lvl1_bar_frame
		tracker_frame.scale = Vector2(0.23, 0.66) if use_purple else Vector2(0.28, 0.52)

	if item_count_label and item_count_label.label_settings:
		item_count_label.label_settings.outline_color = Color(0.18, 0.05, 0.30, 1.0) if use_purple else Color(0.24, 0.11, 0.04, 1.0)

	if pause_menu and pause_menu.has_method("set_purple_theme"):
		pause_menu.call("set_purple_theme", use_purple)


func reset_items() -> void:
	_collected_ids.clear()
	for id in _slots:
		var sprite: Sprite2D = _slots[id]
		if sprite:
			sprite.modulate = UNCOLLECTED_COLOR
			if _slot_base_scales.has(id):
				sprite.scale = _slot_base_scales[id]
	_update_count_label()


func mark_item_collected(item_id: StringName) -> void:
	var target_id := item_id
	if not _slots.has(target_id):
		# Fallback urut untuk item generik seperti &"spirit_item"
		for id in _slots:
			if not _collected_ids.has(id):
				target_id = id
				break
	if _collected_ids.has(target_id):
		return
	_collected_ids[target_id] = true

	var sprite: Sprite2D = _slots.get(target_id)
	if sprite:
		sprite.modulate = COLLECTED_COLOR
		var base_scale: Vector2 = _slot_base_scales.get(target_id, sprite.scale)
		var tween := create_tween()
		tween.tween_property(sprite, "scale", base_scale * 1.4, 0.14) \
			.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tween.tween_property(sprite, "scale", base_scale, 0.24) \
			.set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)

	_update_count_label()


func _update_count_label() -> void:
	if item_count_label == null:
		return
	var total := _slots.size()
	var current := _collected_ids.size()
	item_count_label.text = "%s: %d/%d" % [_count_prefix, current, total]
	if item_count_label.label_settings:
		item_count_label.label_settings.font_color = COUNT_COLOR_DONE if current >= total else COUNT_COLOR_NORMAL


# --- Kontrol Tombol HUD (Mouse + Multi-Touch) ---

func _input(event: InputEvent) -> void:
	if not visible or get_tree().paused:
		return

	if event is InputEventKey:
		var key := event as InputEventKey
		if key.pressed and not key.echo and key.keycode == KEY_ESCAPE:
			get_viewport().set_input_as_handled()
			_open_pause_menu()
			return

	if event is InputEventScreenTouch:
		var touch := event as InputEventScreenTouch
		if touch.pressed:
			_handle_pointer_down(touch.index, touch.position)
		else:
			_handle_pointer_up(touch.index)
	elif event is InputEventScreenDrag:
		var drag := event as InputEventScreenDrag
		_handle_pointer_drag(drag.index, drag.position)
	elif event is InputEventMouseButton:
		var mb := event as InputEventMouseButton
		if mb.button_index == MOUSE_BUTTON_LEFT:
			if mb.pressed:
				_handle_pointer_down(MOUSE_POINTER_ID, mb.position)
			else:
				_handle_pointer_up(MOUSE_POINTER_ID)
	elif event is InputEventMouseMotion:
		if _active_pointers.has(MOUSE_POINTER_ID):
			var mm := event as InputEventMouseMotion
			_handle_pointer_drag(MOUSE_POINTER_ID, mm.position)


func _handle_pointer_down(pointer_id: int, pos: Vector2) -> void:
	var hit := _hit_test_button(pos)
	if hit == &"":
		return
	if hit == &"pause":
		_open_pause_menu()
		return
	_active_pointers[pointer_id] = hit
	if hit == &"jump":
		var player := _ensure_player()
		if player:
			player.trigger_touch_jump()
	elif hit == &"action":
		var player := _ensure_player()
		if player:
			player.trigger_touch_action()
	_sync_controls_to_player()


func _open_pause_menu() -> void:
	_clear_controls()
	if pause_menu and pause_menu.has_method("open_menu"):
		pause_menu.call("open_menu")


func _handle_pointer_drag(pointer_id: int, pos: Vector2) -> void:
	if not _active_pointers.has(pointer_id):
		return
	var prev_btn: StringName = _active_pointers[pointer_id]
	var hit := _hit_test_button(pos)
	# Izinkan geser jari mulus antara tombol Kiri dan Kanan
	if prev_btn == &"left" or prev_btn == &"right":
		if hit == &"left" or hit == &"right":
			if hit != prev_btn:
				_active_pointers[pointer_id] = hit
				_sync_controls_to_player()
		elif hit == &"":
			_active_pointers.erase(pointer_id)
			_sync_controls_to_player()


func _handle_pointer_up(pointer_id: int) -> void:
	if _active_pointers.erase(pointer_id):
		_sync_controls_to_player()


func _hit_test_button(screen_pos: Vector2) -> StringName:
	for btn_id in [&"pause", &"left", &"right", &"jump", &"action"]:
		var sprite: Sprite2D = _buttons.get(btn_id)
		if sprite == null or not sprite.visible:
			continue
		var base_scale: Vector2 = _button_base_scales.get(btn_id, sprite.scale)
		var radius := button_hit_radius * maxf(base_scale.x, base_scale.y)
		if btn_id == &"pause":
			radius = maxf(radius, 38.0)
		if screen_pos.distance_to(sprite.global_position) <= radius:
			return btn_id
	return &""


func _sync_controls_to_player() -> void:
	var left_pressed := false
	var right_pressed := false
	var jump_pressed := false
	var action_pressed := false

	for btn_id in _active_pointers.values():
		match btn_id:
			&"left":
				left_pressed = true
			&"right":
				right_pressed = true
			&"jump":
				jump_pressed = true
			&"action":
				action_pressed = true

	_set_button_visual(&"left", left_pressed)
	_set_button_visual(&"right", right_pressed)
	_set_button_visual(&"jump", jump_pressed)
	_set_button_visual(&"action", action_pressed)

	var dir := 0.0
	if left_pressed:
		dir -= 1.0
	if right_pressed:
		dir += 1.0

	var player := _ensure_player()
	if player:
		player.set_touch_move(dir)


func _set_button_visual(btn_id: StringName, is_pressed: bool) -> void:
	var sprite: Sprite2D = _buttons.get(btn_id)
	if sprite == null:
		return
	var base_scale: Vector2 = _button_base_scales.get(btn_id, Vector2.ONE)
	sprite.scale = base_scale * (pressed_scale_factor if is_pressed else 1.0)
	sprite.modulate = BUTTON_PRESSED_COLOR if is_pressed else BUTTON_NORMAL_COLOR


func _clear_controls() -> void:
	_active_pointers.clear()
	_set_button_visual(&"left", false)
	_set_button_visual(&"right", false)
	_set_button_visual(&"jump", false)
	_set_button_visual(&"action", false)
	if is_instance_valid(_player):
		_player.set_touch_move(0.0)


func _ensure_player() -> PlayerYanto:
	if is_instance_valid(_player):
		return _player
	var found := _find_player_in_tree(get_tree().current_scene)
	if found:
		bind_player(found)
	return _player


func _find_player_in_tree(node: Node) -> PlayerYanto:
	if node == null:
		return null
	if node is PlayerYanto:
		return node
	for child in node.get_children():
		var res := _find_player_in_tree(child)
		if res:
			return res
	return null
