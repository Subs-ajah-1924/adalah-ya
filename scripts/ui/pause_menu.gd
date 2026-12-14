class_name PauseMenu
extends CanvasLayer

## Popup Pause Menu bergaya panel kayu + pita emas (seragam dengan How To Play).
## Tetap merespons tombol saat SceneTree sedang di-pause (PROCESS_MODE_ALWAYS).

signal resumed
signal restarted
signal home_requested
signal audio_toggled(enabled: bool)

@export var start_hidden: bool = false
@export var toggle_sfx_with_music: bool = true
@export_file("*.tscn") var main_menu_scene_path: String = ""

@export_group("Audio Button Icons")
@export var sound_on_texture: Texture2D = preload("res://assets/sprites/ui/00_Common/Buttons/Sound_On_Button.png")
@export var sound_off_texture: Texture2D = preload("res://assets/sprites/ui/00_Common/Buttons/Sound_Off_Button.png")

@export_group("Theme Textures")
@export var day_panel_texture: Texture2D = preload("res://assets/sprites/ui/00_Common/Panels/Wooden_Info_Panel.png")
@export var day_banner_texture: Texture2D = preload("res://assets/sprites/ui/00_Common/Panels/Gold_Title_Banner.png")
@export var purple_panel_texture: Texture2D = preload("res://assets/sprites/ui/00_Common/Panels/Haunted_Stone_Panel.png")
@export var purple_banner_texture: Texture2D = preload("res://assets/sprites/ui/00_Common/Panels/Purple_Title_Banner.png")

@onready var menu_card: Node2D = $Root/CenterAnchor/MenuCard
@onready var panel_sprite: Sprite2D = $Root/CenterAnchor/MenuCard/WoodenInfoPanel
@onready var banner_sprite: Sprite2D = $Root/CenterAnchor/MenuCard/GoldTitleBanner
@onready var title_curved: Node2D = $Root/CenterAnchor/MenuCard/GoldTitleBanner/TitleCurvedText
@onready var backdrop: ColorRect = $Root/Backdrop
@onready var restart_button: TextureButton = $Root/CenterAnchor/MenuCard/RestartButton
@onready var play_button: TextureButton = $Root/CenterAnchor/MenuCard/PlayButton
@onready var home_button: TextureButton = $Root/CenterAnchor/MenuCard/HomeButton
@onready var music_toggle_button: TextureButton = $Root/CenterAnchor/MenuCard/MusicToggleButton
@onready var restart_label: Label = get_node_or_null("Root/CenterAnchor/MenuCard/RestartLabel")
@onready var play_label: Label = get_node_or_null("Root/CenterAnchor/MenuCard/PlayLabel")
@onready var home_label: Label = get_node_or_null("Root/CenterAnchor/MenuCard/HomeLabel")

var _is_open: bool = false
var _tween: Tween


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS

	if restart_button:
		restart_button.pressed.connect(_on_restart_pressed)
		_setup_button_feedback(restart_button)
	if play_button:
		play_button.pressed.connect(_on_play_pressed)
		_setup_button_feedback(play_button)
	if home_button:
		home_button.pressed.connect(_on_home_pressed)
		_setup_button_feedback(home_button)
	if music_toggle_button:
		music_toggle_button.pressed.connect(_on_music_toggle_pressed)
		_setup_button_feedback(music_toggle_button)

	_refresh_audio_icon()

	if start_hidden:
		visible = false
		_is_open = false
	else:
		visible = true
		_is_open = true


func _unhandled_input(event: InputEvent) -> void:
	if not _is_open:
		return
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_ESCAPE:
		get_viewport().set_input_as_handled()
		_on_play_pressed()


func set_purple_theme(enabled: bool) -> void:
	if panel_sprite:
		panel_sprite.texture = purple_panel_texture if enabled else day_panel_texture
		panel_sprite.scale = Vector2(1.80, 1.98) if enabled else Vector2(1.95, 1.95)
	if banner_sprite:
		banner_sprite.texture = purple_banner_texture if enabled else day_banner_texture
	if title_curved:
		title_curved.set("outline_color", Color(0.16, 0.04, 0.28, 1.0) if enabled else Color(0.32, 0.14, 0.05, 1.0))
	for lbl in [restart_label, play_label, home_label]:
		if lbl and lbl.label_settings:
			if enabled:
				lbl.label_settings.font_color = Color(0.96, 0.92, 1.0, 1.0)
				lbl.label_settings.outline_color = Color(0.16, 0.04, 0.28, 1.0)
			else:
				lbl.label_settings.font_color = Color(0.278431, 0.133333, 0.0431373, 1.0)
				lbl.label_settings.outline_color = Color(1.0, 0.960784, 0.847059, 0.85)


func open_menu() -> void:
	if _is_open and visible:
		return
	_is_open = true
	visible = true
	get_tree().paused = true
	_refresh_audio_icon()
	AudioManager.play_sfx(&"ui_pause", -2.0, 0.0)

	if _tween and _tween.is_running():
		_tween.kill()

	menu_card.scale = Vector2(0.84, 0.84)
	menu_card.modulate.a = 0.0
	if backdrop:
		backdrop.modulate.a = 0.0

	_tween = create_tween()
	_tween.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	_tween.set_parallel(true)
	_tween.tween_property(menu_card, "scale", Vector2.ONE, 0.24) \
		.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_tween.tween_property(menu_card, "modulate:a", 1.0, 0.18)
	if backdrop:
		_tween.tween_property(backdrop, "modulate:a", 1.0, 0.18)


func close_menu(play_sfx: bool = true) -> void:
	if not _is_open:
		return
	_is_open = false
	get_tree().paused = false
	if play_sfx:
		AudioManager.play_sfx(&"ui_resume", -2.0, 0.0)

	if _tween and _tween.is_running():
		_tween.kill()

	_tween = create_tween()
	_tween.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	_tween.set_parallel(true)
	_tween.tween_property(menu_card, "scale", Vector2(0.88, 0.88), 0.15) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_tween.tween_property(menu_card, "modulate:a", 0.0, 0.15)
	if backdrop:
		_tween.tween_property(backdrop, "modulate:a", 0.0, 0.15)
	_tween.chain().tween_callback(func() -> void:
		visible = false
	)


func _on_play_pressed() -> void:
	close_menu(true)
	resumed.emit()


func _on_restart_pressed() -> void:
	AudioManager.play_sfx(&"ui_click", -2.0, 0.02)
	get_tree().paused = false
	_is_open = false
	visible = false
	restarted.emit()

	var current_root := get_tree().current_scene
	if current_root and current_root.has_method("reload_current_scene"):
		current_root.call("reload_current_scene")
	else:
		get_tree().reload_current_scene()


func _on_home_pressed() -> void:
	AudioManager.play_sfx(&"ui_back", -2.0, 0.02)
	get_tree().paused = false
	_is_open = false
	visible = false
	home_requested.emit()

	var current_root := get_tree().current_scene
	if not main_menu_scene_path.is_empty() and ResourceLoader.exists(main_menu_scene_path):
		var menu_scene := load(main_menu_scene_path) as PackedScene
		if menu_scene:
			if current_root and current_root.has_method("change_scene"):
				current_root.call("change_scene", menu_scene)
			else:
				get_tree().change_scene_to_packed(menu_scene)
			return

	# Fallback sementara jika Main Menu belum dibuat: kembali ke scene awal di Main
	if current_root and current_root.has_method("change_scene") and current_root.get("starting_scene") != null:
		current_root.call("change_scene", current_root.get("starting_scene"))
	elif current_root and current_root.has_method("reload_current_scene"):
		current_root.call("reload_current_scene")
	else:
		get_tree().reload_current_scene()


func _on_music_toggle_pressed() -> void:
	var next_enabled := not AudioManager.music_enabled
	AudioManager.set_music_enabled(next_enabled)
	if toggle_sfx_with_music:
		AudioManager.set_sfx_enabled(next_enabled)
	if next_enabled:
		AudioManager.play_sfx(&"ui_click", -2.0, 0.04)
	_refresh_audio_icon()
	audio_toggled.emit(next_enabled)


func _refresh_audio_icon() -> void:
	if music_toggle_button == null:
		return
	var is_on := AudioManager.music_enabled
	music_toggle_button.texture_normal = sound_on_texture if is_on else sound_off_texture


func _setup_button_feedback(btn: TextureButton) -> void:
	btn.pivot_offset = btn.size * 0.5
	btn.mouse_entered.connect(func() -> void:
		btn.scale = Vector2(1.05, 1.05)
		AudioManager.play_sfx(&"ui_hover", -8.0, 0.06)
	)
	btn.button_down.connect(func() -> void:
		btn.scale = Vector2(0.90, 0.90)
		btn.modulate = Color(0.88, 0.88, 0.88, 1.0)
	)
	btn.button_up.connect(func() -> void:
		btn.scale = Vector2(1.05, 1.05) if btn.is_hovered() else Vector2.ONE
		btn.modulate = Color.WHITE
	)
	btn.mouse_exited.connect(func() -> void:
		btn.scale = Vector2.ONE
		btn.modulate = Color.WHITE
	)
