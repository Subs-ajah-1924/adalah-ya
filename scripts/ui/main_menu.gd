class_name MainMenu
extends Control

## Main Menu Journey To The Uninu:
## - Background desa pagi + pohon bergoyang + Yanto idle
## - Logo judul game mengambang halus
## - Tombol MULAI -> Level 1, CARA MAIN -> overlay How To Play, KELUAR -> keluar game

@export_file("*.tscn") var play_scene_path: String = "res://scenes/levels/level_1/lvl_1.tscn"

@onready var title_logo: TextureRect = $CenterAnchor/TitleLogo
@onready var mulai_button: TextureButton = $CenterAnchor/MulaiButton
@onready var cara_main_button: TextureButton = $CenterAnchor/CaraMainButton
@onready var keluar_button: TextureButton = $CenterAnchor/KeluarButton
@onready var yanto_idle: AnimatedSprite2D = $BottomLeft/YantoIdle

@onready var how_to_play_overlay: Control = $HowToPlayOverlay
@onready var how_to_play_holder: Node2D = $HowToPlayOverlay/CenterAnchor/HowToPlayHolder
@onready var close_htp_button: TextureButton = $HowToPlayOverlay/CenterAnchor/HowToPlayHolder/CloseButton

var _time: float = 0.0
var _title_base_y: float = 0.0
var _htp_open: bool = false


func _ready() -> void:
	get_tree().paused = false

	# Pastikan intro Level 1 muncul lagi setiap kali mulai baru dari Main Menu
	Level1Controller._intro_shown_this_session = false
	AudioManager.play_bgm_named(&"village", -10.5, 0.5)

	if title_logo:
		_title_base_y = title_logo.position.y

	if yanto_idle and yanto_idle.sprite_frames and yanto_idle.sprite_frames.has_animation(&"idle"):
		yanto_idle.play(&"idle")

	if how_to_play_overlay:
		how_to_play_overlay.visible = false

	if mulai_button:
		mulai_button.pressed.connect(_on_mulai_pressed)
		_setup_button_feedback(mulai_button)
	if cara_main_button:
		cara_main_button.pressed.connect(_on_cara_main_pressed)
		_setup_button_feedback(cara_main_button)
	if keluar_button:
		keluar_button.pressed.connect(_on_keluar_pressed)
		_setup_button_feedback(keluar_button)
	if close_htp_button:
		close_htp_button.pressed.connect(_on_close_htp_pressed)
		_setup_button_feedback(close_htp_button)

	call_deferred("_hide_gameplay_hud")


func _process(delta: float) -> void:
	_time += delta
	# Animasi mengambang lembut pada judul game
	if title_logo:
		title_logo.position.y = _title_base_y + sin(_time * 2.1) * 5.0


func _unhandled_input(event: InputEvent) -> void:
	if _htp_open and event is InputEventKey:
		var key := event as InputEventKey
		if key.pressed and not key.echo and key.keycode == KEY_ESCAPE:
			get_viewport().set_input_as_handled()
			_on_close_htp_pressed()


func _hide_gameplay_hud() -> void:
	if not is_inside_tree():
		return
	var hud := get_tree().get_first_node_in_group(&"hud_utama")
	if hud is CanvasLayer:
		hud.visible = false


func _on_mulai_pressed() -> void:
	AudioManager.play_sfx(&"ui_click", -1.5, 0.03)
	if play_scene_path.is_empty() or not ResourceLoader.exists(play_scene_path):
		return
	var next_scene := load(play_scene_path) as PackedScene
	if next_scene == null:
		return

	var hud := get_tree().get_first_node_in_group(&"hud_utama")
	if hud is CanvasLayer:
		hud.visible = true

	var current_root := get_tree().current_scene
	if current_root and current_root.has_method("change_scene"):
		current_root.call("change_scene", next_scene)
	else:
		get_tree().change_scene_to_packed(next_scene)


func _on_cara_main_pressed() -> void:
	if _htp_open or how_to_play_overlay == null:
		return
	_htp_open = true
	AudioManager.play_sfx(&"ui_click", -2.0, 0.03)
	how_to_play_overlay.visible = true
	how_to_play_overlay.modulate.a = 0.0
	if how_to_play_holder:
		how_to_play_holder.scale = Vector2(0.88, 0.88)

	var tween := create_tween()
	tween.set_parallel(true)
	tween.tween_property(how_to_play_overlay, "modulate:a", 1.0, 0.20)
	if how_to_play_holder:
		tween.tween_property(how_to_play_holder, "scale", Vector2.ONE, 0.24) \
			.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _on_close_htp_pressed() -> void:
	if not _htp_open or how_to_play_overlay == null:
		return
	_htp_open = false
	AudioManager.play_sfx(&"ui_back", -2.0, 0.03)

	var tween := create_tween()
	tween.set_parallel(true)
	tween.tween_property(how_to_play_overlay, "modulate:a", 0.0, 0.16)
	if how_to_play_holder:
		tween.tween_property(how_to_play_holder, "scale", Vector2(0.90, 0.90), 0.16)
	tween.chain().tween_callback(func() -> void:
		how_to_play_overlay.visible = false
	)


func _on_keluar_pressed() -> void:
	AudioManager.play_sfx(&"ui_back", -2.0, 0.02)
	var timer := get_tree().create_timer(0.18)
	timer.timeout.connect(func() -> void:
		get_tree().quit()
	)


func _setup_button_feedback(btn: TextureButton) -> void:
	btn.pivot_offset = btn.size * 0.5
	btn.mouse_entered.connect(func() -> void:
		btn.scale = Vector2(1.04, 1.04)
		AudioManager.play_sfx(&"ui_hover", -8.0, 0.06)
	)
	btn.mouse_exited.connect(func() -> void:
		btn.scale = Vector2.ONE
		btn.modulate = Color.WHITE
	)
	btn.button_down.connect(func() -> void:
		btn.scale = Vector2(0.93, 0.93)
		btn.modulate = Color(0.90, 0.90, 0.90, 1.0)
	)
	btn.button_up.connect(func() -> void:
		btn.scale = Vector2(1.04, 1.04) if btn.is_hovered() else Vector2.ONE
		btn.modulate = Color.WHITE
	)
