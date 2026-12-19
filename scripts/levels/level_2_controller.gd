class_name Level2Controller
extends Node2D

signal spirit_collected(item_id: StringName, collected_count: int, total_items: int)
signal portal_unlocked
signal level_completed

@export var restart_delay_after_death: float = 2.0
@export var required_spirits: int = 3
@export var spirit_item_scene: PackedScene = preload("res://scenes/objects/collectibles/spirit_item.tscn")
@export_file("*.tscn") var main_menu_scene_path: String = "res://scenes/ui/menus/main_menu.tscn"

@onready var collectibles_root: Node = get_node_or_null("Collectibles")
@onready var enemies_root: Node = get_node_or_null("Enemies")
@onready var portal: Level2Portal = get_node_or_null("Interactables/PortalLevel2")
@onready var pit_fall_zone: Area2D = get_node_or_null("Zones/PitFallZone")
@onready var cemetery_whisper_zone: Area2D = get_node_or_null("Zones/CemeteryWhisperZone")
@onready var zones_root: Node = get_node_or_null("Zones")
@onready var player: PlayerYanto = get_node_or_null("Yanto")
@onready var item_popup: Node = get_node_or_null("ItemPopup")
@onready var status_panel: PanelContainer = get_node_or_null("StatusUI/StatusPanel")
@onready var status_label: Label = get_node_or_null("StatusUI/StatusPanel/Margin/StatusLabel")
@onready var ending_overlay: Control = get_node_or_null("EndingUI/EndingRoot")
@onready var main_menu_button: Button = get_node_or_null("EndingUI/EndingRoot/VBox/ButtonHolder/MainMenuButton")
@onready var fog_drift_root: Node2D = get_node_or_null("AmbientFog")

var collected_count: int = 0
var total_items: int = 3
var _aura_carrier_ids: Dictionary = {}
var _remaining_drops_needed: int = 0
var _drops_spawned: int = 0
var _level_completed: bool = false
var _is_returning_to_menu: bool = false
var _is_restarting: bool = false
var _cemetery_whispered: bool = false
var _status_tween: Tween
var _time: float = 0.0
var _fog_bases: Array[Vector2] = []
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.randomize()
	_setup_collectibles()
	_setup_enemies()
	_sync_hud()
	AudioManager.play_bgm_named(&"haunted", -10.5, 0.65)

	if status_panel:
		status_panel.modulate.a = 0.0
	if ending_overlay:
		ending_overlay.visible = false
		ending_overlay.modulate.a = 0.0
	if main_menu_button:
		main_menu_button.pressed.connect(_on_main_menu_pressed)
		main_menu_button.mouse_entered.connect(func() -> void:
			AudioManager.play_sfx(&"ui_hover", -8.0, 0.06)
		)

	if fog_drift_root:
		fog_drift_root.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		for child in fog_drift_root.get_children():
			if child is Node2D:
				_fog_bases.append(child.position)

	if portal:
		portal.player_touched_locked_portal.connect(_on_portal_locked_touched)
		portal.player_entered_open_portal.connect(_on_portal_entered)

	if pit_fall_zone:
		pit_fall_zone.body_entered.connect(_on_pit_fall_entered)

	if cemetery_whisper_zone:
		cemetery_whisper_zone.body_entered.connect(_on_cemetery_entered)

	if player:
		player.action_mode = &"attack"
		player.died.connect(_on_player_died)

	var intro_timer := get_tree().create_timer(0.45)
	intro_timer.timeout.connect(func() -> void:
		if is_inside_tree() and not _level_completed:
			_show_status("Kalahkan hantu pakai Serang Tas untuk cari 2 Aura + ambil 1 Aura parkour (3/3)!", 4.8)
	)


func _process(delta: float) -> void:
	_time += delta
	if fog_drift_root:
		var idx := 0
		for child in fog_drift_root.get_children():
			if child is Node2D and idx < _fog_bases.size():
				var base := _fog_bases[idx]
				var phase := float(idx) * 1.3
				child.position.x = base.x + sin(_time * 0.5 + phase) * 24.0
				child.position.y = base.y + cos(_time * 0.75 + phase) * 8.0
				idx += 1


func _setup_collectibles() -> void:
	var parkour_count := 0
	if collectibles_root != null:
		for child in collectibles_root.get_children():
			if child is CollectibleItem:
				var item := child as CollectibleItem
				parkour_count += 1
				var tex: Texture2D = item.get_item_texture()
				var label: String = item.get_display_name()
				item.collected.connect(_on_spirit_picked.bind(tex, label))

	total_items = maxi(required_spirits, parkour_count)
	_remaining_drops_needed = maxi(0, total_items - parkour_count)
	_drops_spawned = 0


func _setup_enemies() -> void:
	_aura_carrier_ids.clear()
	if enemies_root == null:
		return

	var enemies: Array[PatrolEnemy] = []
	for child in enemies_root.get_children():
		if child is PatrolEnemy:
			var enemy := child as PatrolEnemy
			enemies.append(enemy)
			enemy.defeated.connect(_on_enemy_defeated)

	# Acak daftar hantu lalu pilih tepat N hantu random (2 hantu), masing-masing bawa 1 Aura
	for i in range(enemies.size() - 1, 0, -1):
		var j := _rng.randi_range(0, i)
		var tmp := enemies[i]
		enemies[i] = enemies[j]
		enemies[j] = tmp

	var carrier_count := mini(_remaining_drops_needed, enemies.size())
	for i in range(carrier_count):
		_aura_carrier_ids[enemies[i].get_instance_id()] = true


func _on_enemy_defeated(enemy: PatrolEnemy, drop_pos: Vector2) -> void:
	if enemy == null or _remaining_drops_needed <= 0 or spirit_item_scene == null:
		return

	var enemy_id := enemy.get_instance_id()
	if not _aura_carrier_ids.has(enemy_id):
		return

	# Satu hantu terpilih selalu menjatuhkan tepat 1 Aura
	_aura_carrier_ids.erase(enemy_id)
	_remaining_drops_needed -= 1
	_drops_spawned += 1
	_spawn_dropped_spirit(drop_pos, _drops_spawned)


func _spawn_dropped_spirit(drop_pos: Vector2, drop_index: int) -> void:
	var inst := spirit_item_scene.instantiate()
	var item := inst as CollectibleItem
	if item == null:
		inst.queue_free()
		return

	var id_num := drop_index + 1
	item.item_id = StringName("spirit_%d" % id_num)
	item.display_name = "Spirit Item: Aura Roh" if drop_index == 1 else "Spirit Item: Aura Bayangan"

	var parent_node: Node = collectibles_root if collectibles_root != null else self
	parent_node.add_child(item)

	var spawn_pos := drop_pos + Vector2(0.0, -14.0)
	item.global_position = spawn_pos

	var tex: Texture2D = item.get_item_texture()
	var label: String = item.get_display_name()
	item.collected.connect(_on_spirit_picked.bind(tex, label))

	# Efek muncul melambung lembut saat aura jatuh dari hantu
	item.scale = Vector2(0.2, 0.2)
	var tween := create_tween()
	tween.set_parallel(true)
	tween.tween_property(item, "scale", Vector2.ONE, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.tween_property(item, "global_position:y", spawn_pos.y - 34.0, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.chain().tween_property(item, "global_position:y", spawn_pos.y - 10.0, 0.20).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)

	_show_status("Aura Roh terjatuh dari hantu! Ambil untuk membuka portal!", 3.2)


func _sync_hud() -> void:
	call_deferred("_deferred_sync_hud")


func _deferred_sync_hud() -> void:
	if not is_inside_tree():
		return
	var hud := get_tree().get_first_node_in_group(&"hud_utama")
	if hud == null:
		return
	if hud is CanvasLayer:
		hud.visible = true
	if hud.has_method("configure_level_2_items"):
		hud.call("configure_level_2_items")
	elif hud.has_method("reset_items"):
		hud.call("reset_items")
	if player and hud.has_method("bind_player"):
		hud.call("bind_player", player)


func _on_spirit_picked(item_id: StringName, item_texture: Texture2D, item_name: String) -> void:
	collected_count += 1
	spirit_collected.emit(item_id, collected_count, total_items)

	var hud := get_tree().get_first_node_in_group(&"hud_utama")
	if hud and hud.has_method("mark_item_collected"):
		hud.call("mark_item_collected", item_id)

	if item_popup and item_popup.has_method("show_item"):
		var progress := "%d/%d" % [collected_count, total_items] if total_items > 0 else ""
		item_popup.call("show_item", item_texture, item_name, progress)

	if total_items > 0 and collected_count >= total_items:
		if portal:
			portal.open_portal(true)
		portal_unlocked.emit()
		_show_status("Portal berhasil dibuka! Segera menuju Altar Portal di ujung kanan!", 4.5)


func _on_portal_locked_touched() -> void:
	var remaining := maxi(0, total_items - collected_count)
	_show_status("Portal masih terkunci! Cari %d Spirit Item lagi." % remaining, 3.0)


func _on_portal_entered() -> void:
	if _level_completed:
		return
	_level_completed = true
	level_completed.emit()

	if is_instance_valid(player):
		player.set_physics_process(false)
		player.velocity = Vector2.ZERO

	var hud := get_tree().get_first_node_in_group(&"hud_utama")
	if hud and hud.has_method("_clear_controls"):
		hud.call("_clear_controls")

	AudioManager.stop_bgm(0.45)
	AudioManager.play_sfx(&"level_complete", -1.0, 0.0)

	if ending_overlay:
		ending_overlay.visible = true
		var tween := create_tween()
		tween.tween_property(ending_overlay, "modulate:a", 1.0, 0.65)
	if main_menu_button:
		main_menu_button.disabled = false


func _on_main_menu_pressed() -> void:
	if _is_returning_to_menu or not is_inside_tree():
		return
	_is_returning_to_menu = true
	if main_menu_button:
		main_menu_button.disabled = true

	AudioManager.play_sfx(&"ui_back", -2.0, 0.02)
	AudioManager.stop_bgm(0.25)
	get_tree().paused = false

	var current_root := get_tree().current_scene
	if not main_menu_scene_path.is_empty() and ResourceLoader.exists(main_menu_scene_path):
		var menu_scene := load(main_menu_scene_path) as PackedScene
		if menu_scene:
			if current_root and current_root.has_method("change_scene"):
				current_root.call("change_scene", menu_scene)
			else:
				get_tree().change_scene_to_packed(menu_scene)
			return

	if current_root and current_root.has_method("change_scene") and current_root.get("starting_scene") != null:
		current_root.call("change_scene", current_root.get("starting_scene"))
	else:
		get_tree().reload_current_scene()


func _on_cemetery_entered(body: Node) -> void:
	if _cemetery_whispered or not (body is PlayerYanto):
		return
	_cemetery_whispered = true
	AudioManager.play_sfx(&"ghost_whisper", -5.0, 0.04)
	_show_status("Area Pemakaman... Hati-hati dengan tangan dari tanah dan para hantu!", 3.6)


func _on_player_died() -> void:
	if _is_restarting:
		return
	_is_restarting = true
	AudioManager.stop_bgm(0.35)

	var sfx_timer := get_tree().create_timer(0.55)
	sfx_timer.timeout.connect(func() -> void:
		if is_inside_tree():
			AudioManager.play_sfx(&"game_over", -1.5, 0.0)
	)

	var restart_timer := get_tree().create_timer(maxf(0.6, restart_delay_after_death))
	restart_timer.timeout.connect(_restart_level)


func _restart_level() -> void:
	if not is_inside_tree():
		return
	var current_root := get_tree().current_scene
	if current_root and current_root.has_method("reload_current_scene"):
		current_root.call("reload_current_scene")
	else:
		get_tree().reload_current_scene()


func _on_pit_fall_entered(body: Node) -> void:
	if not (body is PlayerYanto) or body.is_dead:
		return
	body.take_damage(1)
	if not body.is_dead:
		body.respawn_at(_get_safe_respawn_position(body.global_position.x))


func _get_safe_respawn_position(player_x: float) -> Vector2:
	var fallback := Vector2(150.0, 488.0)
	if zones_root == null:
		return fallback

	var best_pos := fallback
	var best_x := -INF
	for child in zones_root.get_children():
		var marker := child as Marker2D
		if marker:
			var mx: float = marker.global_position.x
			if mx <= player_x and mx > best_x:
				best_x = mx
				best_pos = marker.global_position
	return best_pos


func _show_status(text: String, duration: float = 3.2) -> void:
	if status_panel == null or status_label == null:
		return
	status_label.text = text
	if _status_tween and _status_tween.is_running():
		_status_tween.kill()
	_status_tween = create_tween()
	_status_tween.tween_property(status_panel, "modulate:a", 1.0, 0.25)
	_status_tween.tween_interval(duration)
	_status_tween.tween_property(status_panel, "modulate:a", 0.0, 0.35)
