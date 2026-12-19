class_name Level2IntroController
extends Node2D

## Intro Level 2: Yanto keluar dari Gerbang Kampus Uninu menjelang malam,
## berjalan pulang melewati jalan desa yang semakin gelap, lalu tiba-tiba
## diculik oleh kabut ungu misterius dan terbawa ke Dunia Hantu (lvl_2.tscn).

@export_file("*.tscn") var next_scene_path: String = "res://scenes/levels/level_2/lvl_2.tscn"
@export var start_tint: Color = Color(0.84, 0.74, 0.78, 1.0)
@export var eerie_tint: Color = Color(0.46, 0.34, 0.62, 1.0)
@export var kidnap_tint: Color = Color(0.24, 0.14, 0.40, 1.0)
@export var dusk_start_x: float = 550.0
@export var dusk_end_x: float = 1520.0

@onready var player: PlayerYanto = get_node_or_null("Yanto")
@onready var world_tint: CanvasModulate = get_node_or_null("WorldTint")
@onready var dark_sky_overlay: ColorRect = get_node_or_null("Background/DarkSkyOverlay")
@onready var ambient_fog_root: Node2D = get_node_or_null("FogWorld/AmbientClouds")
@onready var kidnap_vortex: Sprite2D = get_node_or_null("FogWorld/KidnapVortex")
@onready var fog_surge_left: Sprite2D = get_node_or_null("FogWorld/FogSurgeLeft")
@onready var fog_surge_right: Sprite2D = get_node_or_null("FogWorld/FogSurgeRight")

@onready var trigger_warning: Area2D = get_node_or_null("Triggers/TriggerFogWarning")
@onready var trigger_kidnap: Area2D = get_node_or_null("Triggers/TriggerFogKidnap")

@onready var narration_panel: PanelContainer = get_node_or_null("StoryUI/NarrationPanel")
@onready var narration_label: Label = get_node_or_null("StoryUI/NarrationPanel/Margin/NarrationLabel")

@onready var screen_fade_rect: ColorRect = get_node_or_null("TransitionFogUI/FadeRect")
@onready var screen_fog_a: TextureRect = get_node_or_null("TransitionFogUI/ScreenFogA")
@onready var screen_fog_b: TextureRect = get_node_or_null("TransitionFogUI/ScreenFogB")
@onready var transition_label: Label = get_node_or_null("TransitionFogUI/CenterText")

var _time: float = 0.0
var _warning_triggered: bool = false
var _kidnap_triggered: bool = false
var _shake_intensity: float = 0.0
var _vortex_spinning: bool = false
var _ambient_base_positions: Array[Vector2] = []
var _narration_tween: Tween
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.randomize()

	var fog_world := get_node_or_null("FogWorld")
	if fog_world:
		fog_world.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF

	if ambient_fog_root:
		for child in ambient_fog_root.get_children():
			if child is Node2D:
				_ambient_base_positions.append(child.position)

	if kidnap_vortex:
		kidnap_vortex.visible = false
	if fog_surge_left:
		fog_surge_left.visible = false
	if fog_surge_right:
		fog_surge_right.visible = false

	if screen_fade_rect:
		screen_fade_rect.modulate.a = 0.0
	if screen_fog_a:
		screen_fog_a.modulate.a = 0.0
	if screen_fog_b:
		screen_fog_b.modulate.a = 0.0
	if transition_label:
		transition_label.modulate.a = 0.0
	if narration_panel:
		narration_panel.modulate.a = 0.0

	if trigger_warning:
		trigger_warning.body_entered.connect(_on_warning_entered)
	if trigger_kidnap:
		trigger_kidnap.body_entered.connect(_on_kidnap_entered)

	call_deferred("_sync_hud")
	AudioManager.play_bgm_named(&"dusk", -9.5, 0.65)

	# Tampilkan narasi pembuka singkat setelah scene siap
	var start_timer := get_tree().create_timer(0.35)
	start_timer.timeout.connect(func() -> void:
		if is_inside_tree() and not _kidnap_triggered:
			_show_narration("Kuliah sudah selesai... Hari mulai gelap, lebih baik segera pulang.", 4.2)
	)


func _sync_hud() -> void:
	if not is_inside_tree():
		return
	var hud := get_tree().get_first_node_in_group(&"hud_utama")
	if hud == null:
		return
	if hud is CanvasLayer:
		hud.visible = true
	if player and hud.has_method("bind_player"):
		hud.call("bind_player", player)


func _process(delta: float) -> void:
	_time += delta

	# Gerakkan kabut ambien secara halus agar terasa hidup dan mencekam
	if ambient_fog_root:
		var idx := 0
		for child in ambient_fog_root.get_children():
			if child is Node2D and idx < _ambient_base_positions.size():
				var base := _ambient_base_positions[idx]
				var phase := float(idx) * 1.45
				child.position.x = base.x + sin(_time * 0.65 + phase) * 28.0
				child.position.y = base.y + cos(_time * 0.9 + phase) * 10.0
				idx += 1

	# Semakin jauh Yanto berjalan ke kanan, suasana makin gelap dan ungu
	if not _kidnap_triggered and is_instance_valid(player):
		var t := clampf((player.global_position.x - dusk_start_x) / maxf(1.0, dusk_end_x - dusk_start_x), 0.0, 1.0)
		if world_tint:
			world_tint.color = start_tint.lerp(eerie_tint, t)
		if dark_sky_overlay:
			dark_sky_overlay.modulate.a = lerpf(0.0, 0.52, t)

	if _vortex_spinning and kidnap_vortex:
		kidnap_vortex.rotation += delta * 4.2

	# Efek getar kamera selama diculik kabut
	if _shake_intensity > 0.0 and is_instance_valid(player) and player.camera:
		player.camera.offset = Vector2(
			_rng.randf_range(-_shake_intensity, _shake_intensity),
			_rng.randf_range(-_shake_intensity, _shake_intensity)
		)
	elif is_instance_valid(player) and player.camera:
		player.camera.offset = player.camera.offset.lerp(Vector2.ZERO, minf(1.0, delta * 12.0))


func _on_warning_entered(body: Node) -> void:
	if _warning_triggered or _kidnap_triggered or not (body is PlayerYanto):
		return
	_warning_triggered = true
	AudioManager.play_sfx(&"ghost_whisper", -7.0, 0.04)
	_show_narration("Tunggu... kenapa tiba-tiba muncul kabut ungu pekat di depan?", 3.8)


func _on_kidnap_entered(body: Node) -> void:
	if _kidnap_triggered or not (body is PlayerYanto):
		return
	_kidnap_triggered = true
	_run_kidnap_sequence()


func _run_kidnap_sequence() -> void:
	# Kunci kontrol pemain agar cutscene berjalan mulus
	if is_instance_valid(player):
		player.set_physics_process(false)
		player.velocity = Vector2.ZERO
		if player.anim:
			player.anim.play(&"hurt" if player.anim.sprite_frames.has_animation(&"hurt") else &"idle")

	var hud := get_tree().get_first_node_in_group(&"hud_utama")
	if hud and hud.has_method("_clear_controls"):
		hud.call("_clear_controls")

	AudioManager.stop_bgm(1.1)
	AudioManager.play_sfx(&"ghost_whisper", 0.0, 0.02)
	AudioManager.play_sfx(&"portal_open", -2.0, 0.0)
	_show_narration("Lho?! Kabut apa ini—?! Tubuhku tertarik masuk!!", 2.4)

	var target_pos := player.global_position if is_instance_valid(player) else Vector2(1520.0, 480.0)

	# 1) Posisikan pusaran & dinding kabut penculik di sekitar Yanto
	if kidnap_vortex:
		kidnap_vortex.global_position = target_pos + Vector2(0.0, -28.0)
		kidnap_vortex.scale = Vector2(0.08, 0.08)
		kidnap_vortex.modulate.a = 0.0
		kidnap_vortex.visible = true
		_vortex_spinning = true

	if fog_surge_left:
		fog_surge_left.global_position = target_pos + Vector2(-460.0, -30.0)
		fog_surge_left.modulate.a = 0.0
		fog_surge_left.visible = true

	if fog_surge_right:
		fog_surge_right.global_position = target_pos + Vector2(460.0, -30.0)
		fog_surge_right.modulate.a = 0.0
		fog_surge_right.visible = true

	# 2) Fase Menelan & Mengangkat Yanto (0.0s -> 1.85s)
	var tween := create_tween()
	tween.set_parallel(true)

	tween.tween_property(self, "_shake_intensity", 7.5, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)

	if world_tint:
		tween.tween_property(world_tint, "color", kidnap_tint, 0.9)
	if dark_sky_overlay:
		tween.tween_property(dark_sky_overlay, "modulate:a", 0.92, 0.95)

	if kidnap_vortex:
		tween.tween_property(kidnap_vortex, "scale", Vector2(1.05, 1.05), 1.15) \
			.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tween.tween_property(kidnap_vortex, "modulate:a", 0.95, 0.65)

	if fog_surge_left:
		tween.tween_property(fog_surge_left, "global_position:x", target_pos.x - 40.0, 1.15) \
			.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
		tween.tween_property(fog_surge_left, "modulate:a", 0.95, 0.65)

	if fog_surge_right:
		tween.tween_property(fog_surge_right, "global_position:x", target_pos.x + 40.0, 1.15) \
			.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
		tween.tween_property(fog_surge_right, "modulate:a", 0.95, 0.65)

	# Yanto terangkat ke atas lalu lenyap ditelan kabut ungu
	if is_instance_valid(player):
		tween.tween_property(player, "global_position:y", target_pos.y - 82.0, 1.35) \
			.set_delay(0.25).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		tween.tween_property(player, "rotation_degrees", -18.0, 1.25).set_delay(0.3)
		tween.tween_property(player, "modulate", Color(0.55, 0.25, 0.95, 0.0), 0.95).set_delay(0.75)

	# 3) Tirai Kabut Layar Penuh menutup layar (mulai di 1.15s)
	if screen_fog_a:
		tween.tween_property(screen_fog_a, "modulate:a", 0.95, 0.85).set_delay(1.05)
	if screen_fog_b:
		tween.tween_property(screen_fog_b, "modulate:a", 0.95, 0.95).set_delay(1.15)
	if screen_fade_rect:
		tween.tween_property(screen_fade_rect, "modulate:a", 1.0, 0.95).set_delay(1.30)

	# Sembunyikan narasi atas saat layar sudah tertutup penuh, munculkan teks transisi di tengah
	var mid := tween.chain()
	mid.tween_callback(func() -> void:
		_shake_intensity = 0.0
		AudioManager.play_sfx(&"portal_enter", -1.5, 0.0)
		if narration_panel:
			narration_panel.modulate.a = 0.0
	)
	if transition_label:
		mid.tween_property(transition_label, "modulate:a", 1.0, 0.45)
		mid.tween_interval(1.25)
		mid.tween_property(transition_label, "modulate:a", 0.0, 0.40)
	else:
		mid.tween_interval(1.2)

	mid.tween_callback(_go_to_level_2)


func _go_to_level_2() -> void:
	if not is_inside_tree():
		return
	if next_scene_path.is_empty() or not ResourceLoader.exists(next_scene_path):
		push_warning("Level2Intro: next_scene_path belum ditemukan -> %s" % next_scene_path)
		return

	var next_scene := load(next_scene_path) as PackedScene
	if next_scene == null:
		return

	var current_root := get_tree().current_scene
	if current_root and current_root.has_method("change_scene"):
		current_root.call("change_scene", next_scene)
	else:
		get_tree().change_scene_to_packed(next_scene)


func _show_narration(text: String, duration: float = 3.5) -> void:
	if narration_panel == null or narration_label == null:
		return
	narration_label.text = text
	if _narration_tween and _narration_tween.is_running():
		_narration_tween.kill()
	_narration_tween = create_tween()
	_narration_tween.tween_property(narration_panel, "modulate:a", 1.0, 0.25)
	_narration_tween.tween_interval(duration)
	_narration_tween.tween_property(narration_panel, "modulate:a", 0.0, 0.35)
