class_name Level1StoryUI
extends CanvasLayer

## UI Story & Goal khusus Level 1 (bergaya kayu & pita emas siang hari):
## - IntroOverlay: kartu cerita pembuka + daftar 3 item misi + tombol Mulai
## - StoryBanner: notifikasi cerita & petunjuk kontekstual di atas tengah selama bermain
## - CompleteOverlay: kartu kemenangan saat mencapai Gerbang Uninu (3/3) + tombol Lanjut ke Level 2

signal intro_started
signal continue_to_next_level

@onready var intro_root: Control = $IntroOverlay
@onready var intro_card: Node2D = $IntroOverlay/CenterAnchor/Card
@onready var start_button: TextureButton = $IntroOverlay/CenterAnchor/Card/StartButton

@onready var story_banner: PanelContainer = $StoryBanner
@onready var story_banner_label: Label = $StoryBanner/Margin/BannerLabel

@onready var complete_root: Control = $CompleteOverlay
@onready var complete_card: Node2D = $CompleteOverlay/CenterAnchor/Card
@onready var complete_summary_label: Label = $CompleteOverlay/CenterAnchor/Card/SummaryLabel
@onready var continue_button: TextureButton = $CompleteOverlay/CenterAnchor/Card/ContinueButton

var _banner_tween: Tween
var _intro_open: bool = false
var _complete_open: bool = false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS

	if intro_root:
		intro_root.visible = false
	if complete_root:
		complete_root.visible = false
	if story_banner:
		story_banner.modulate.a = 0.0

	if start_button:
		start_button.pressed.connect(_on_start_pressed)
		_setup_button_feedback(start_button)
	if continue_button:
		continue_button.pressed.connect(_on_continue_pressed)
		_setup_button_feedback(continue_button)


func _unhandled_input(event: InputEvent) -> void:
	if not (event is InputEventKey):
		return
	var key := event as InputEventKey
	if not key.pressed or key.echo:
		return
	if key.keycode == KEY_SPACE or key.keycode == KEY_ENTER or key.keycode == KEY_KP_ENTER:
		if _intro_open:
			get_viewport().set_input_as_handled()
			_on_start_pressed()
		elif _complete_open:
			get_viewport().set_input_as_handled()
			_on_continue_pressed()


func show_intro() -> void:
	if intro_root == null:
		intro_started.emit()
		return
	_intro_open = true
	intro_root.visible = true
	get_tree().paused = true

	intro_root.modulate.a = 0.0
	intro_card.scale = Vector2(0.84, 0.84)
	var tween := create_tween()
	tween.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tween.set_parallel(true)
	tween.tween_property(intro_root, "modulate:a", 1.0, 0.24)
	tween.tween_property(intro_card, "scale", Vector2.ONE, 0.30) \
		.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func show_banner(text: String, duration: float = 3.8) -> void:
	if story_banner == null or story_banner_label == null:
		return
	story_banner_label.text = text
	if _banner_tween and _banner_tween.is_running():
		_banner_tween.kill()
	_banner_tween = create_tween()
	_banner_tween.tween_property(story_banner, "modulate:a", 1.0, 0.25)
	_banner_tween.tween_interval(duration)
	_banner_tween.tween_property(story_banner, "modulate:a", 0.0, 0.35)


func show_level_complete(collected: int, total: int, remaining_lives: int, max_lives: int) -> void:
	if complete_root == null:
		return
	_complete_open = true
	if story_banner:
		story_banner.modulate.a = 0.0
	if complete_summary_label:
		complete_summary_label.text = "Perlengkapan: %d/%d   •   Sisa Nyawa: %d/%d" % [collected, total, remaining_lives, max_lives]

	complete_root.visible = true
	complete_root.modulate.a = 0.0
	complete_card.scale = Vector2(0.82, 0.82)

	var tween := create_tween()
	tween.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tween.set_parallel(true)
	tween.tween_property(complete_root, "modulate:a", 1.0, 0.32)
	tween.tween_property(complete_card, "scale", Vector2.ONE, 0.36) \
		.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _on_start_pressed() -> void:
	if not _intro_open:
		return
	_intro_open = false
	AudioManager.play_sfx(&"ui_click", -2.0, 0.03)
	get_tree().paused = false

	var tween := create_tween()
	tween.set_parallel(true)
	tween.tween_property(intro_root, "modulate:a", 0.0, 0.18)
	tween.tween_property(intro_card, "scale", Vector2(0.90, 0.90), 0.18)
	tween.chain().tween_callback(func() -> void:
		intro_root.visible = false
		intro_started.emit()
	)


func _on_continue_pressed() -> void:
	if not _complete_open:
		return
	_complete_open = false
	AudioManager.play_sfx(&"ui_click", -2.0, 0.03)
	get_tree().paused = false
	continue_to_next_level.emit()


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
