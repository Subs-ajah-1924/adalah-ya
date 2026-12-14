class_name Level1Controller
extends Node2D

signal item_collected(item_id: StringName, collected_count: int, total_items: int)
signal level_completed

const GATE_LOCKED_COOLDOWN := 1.0

static var _intro_shown_this_session: bool = false

@export var show_intro_story: bool = true
@export var restart_delay_after_death: float = 2.0
@export_file("*.tscn") var next_scene_path: String = "res://scenes/levels/level_2/lvl_2_intro.tscn"

@onready var collectibles_root: Node = get_node_or_null("Collectibles")
@onready var finish_gate: Area2D = get_node_or_null("Interactables/FinishGate_Uninu")
@onready var pit_fall_zone: Area2D = get_node_or_null("Zones/PitFallZone")
@onready var zones_root: Node = get_node_or_null("Zones")
@onready var player: PlayerYanto = get_node_or_null("Yanto")
@onready var chicken: Node = get_node_or_null("Enemies/Chicken_End")
@onready var item_popup: Node = get_node_or_null("ItemPopup")
@onready var story_ui: Node = get_node_or_null("StoryUI")

var collected_count: int = 0
var total_items: int = 0
var _collected_ids: Dictionary = {}
var _level_completed: bool = false
var _gate_sfx_cooldown: float = 0.0
var _is_restarting: bool = false

var _hint_bush_shown: bool = false
var _hint_bridge_shown: bool = false
var _hint_tree_shown: bool = false
var _hint_rock_folder_shown: bool = false
var _hint_chicken_shown: bool = false


func _ready() -> void:
	_setup_collectibles()
	_sync_hud()
	AudioManager.play_bgm_named(&"village", -11.0, 0.45)

	if finish_gate:
		finish_gate.body_entered.connect(_on_finish_gate_entered)

	if pit_fall_zone:
		pit_fall_zone.body_entered.connect(_on_pit_fall_entered)

	if player:
		player.died.connect(_on_player_died)

	if chicken and chicken.has_signal("chase_started"):
		chicken.connect("chase_started", _on_chicken_chase_started)

	if story_ui:
		if story_ui.has_signal("intro_started"):
			story_ui.connect("intro_started", _on_intro_started)
		if story_ui.has_signal("continue_to_next_level"):
			story_ui.connect("continue_to_next_level", _go_to_next_level)

		if show_intro_story and not _intro_shown_this_session and story_ui.has_method("show_intro"):
			_intro_shown_this_session = true
			call_deferred("_open_intro_card")
		else:
			_show_story_banner("Misi: Kumpulkan 3 perlengkapan kuliah lalu capai Gerbang Uninu!", 3.6)


func _open_intro_card() -> void:
	if is_inside_tree() and story_ui and story_ui.has_method("show_intro"):
		story_ui.call("show_intro")


func _on_intro_started() -> void:
	_show_story_banner("Misi: Cari Buku Catatan, Kartu Mahasiswa, & Map Tugas (0/3)!", 3.8)


func _process(delta: float) -> void:
	if _gate_sfx_cooldown > 0.0:
		_gate_sfx_cooldown = maxf(0.0, _gate_sfx_cooldown - delta)

	if not _level_completed and is_instance_valid(player) and not player.is_dead:
		_check_story_milestones(player.global_position.x)


func _check_story_milestones(px: float) -> void:
	if not _hint_bush_shown and px >= 1320.0:
		_hint_bush_shown = true
		if not _collected_ids.has(&"notebook"):
			_show_story_banner("Hmm... seperti ada sesuatu yang tersembunyi di balik semak depan!", 3.8)

	if not _hint_bridge_shown and px >= 2450.0:
		_hint_bridge_shown = true
		_show_story_banner("Hati-hati! Jembatannya rusak dan ada ikan melompat dari sungai!", 3.8)

	if not _hint_tree_shown and px >= 3860.0:
		_hint_tree_shown = true
		if not _collected_ids.has(&"student_id"):
			_show_story_banner("Eh, Kartu Mahasiswa-ku tersangkut menggantung di dahan pohon itu!", 3.8)

	if not _hint_rock_folder_shown and px >= 6820.0:
		_hint_rock_folder_shown = true
		if not _collected_ids.has(&"assignment_folder"):
			_show_story_banner("Itu Map Tugas terakhir di atas batu! Lompat ambil lalu naik ke peti kayu!", 3.8)


func _on_chicken_chase_started() -> void:
	if _hint_chicken_shown or _level_completed:
		return
	_hint_chicken_shown = true
	if not _collected_ids.has(&"assignment_folder"):
		_show_story_banner("Waduh! Ayam kampungnya ngamuk!! Ambil Map Tugas di atas batu depan lalu naik ke peti kayu!", 4.2)
	else:
		_show_story_banner("Waduh! Ayam kampungnya ngamuk!! Lari & naik ke peti kayu!", 3.8)


func _setup_collectibles() -> void:
	if collectibles_root == null:
		return

	var items: Array[CollectibleItem] = []
	for child in collectibles_root.get_children():
		if child is CollectibleItem:
			items.append(child)

	total_items = items.size()
	for item in items:
		var tex: Texture2D = item.get_item_texture()
		var label: String = item.get_display_name()
		item.collected.connect(_on_collectible_picked.bind(tex, label))


func _on_collectible_picked(item_id: StringName, item_texture: Texture2D, item_name: String) -> void:
	collected_count += 1
	_collected_ids[item_id] = true
	item_collected.emit(item_id, collected_count, total_items)

	var hud := _get_hud()
	if hud and hud.has_method("mark_item_collected"):
		hud.call("mark_item_collected", item_id)

	if item_popup and item_popup.has_method("show_item"):
		var progress := "%d/%d" % [collected_count, total_items] if total_items > 0 else ""
		item_popup.call("show_item", item_texture, item_name, progress)

	if total_items > 0 and collected_count >= total_items:
		var goal_timer := get_tree().create_timer(1.2)
		goal_timer.timeout.connect(func() -> void:
			if is_inside_tree() and not _level_completed:
				_show_story_banner("Semua perlengkapan lengkap (3/3)! Segera menuju Gerbang Kampus Uninu!", 4.5)
		)


func _get_hud() -> Node:
	if not is_inside_tree():
		return null
	return get_tree().get_first_node_in_group(&"hud_utama")


func _sync_hud() -> void:
	# Tunggu 1 frame jika HudUtama berada setelah SceneContainer di tree Main
	call_deferred("_deferred_sync_hud")


func _deferred_sync_hud() -> void:
	var hud := _get_hud()
	if hud == null:
		return
	if hud.has_method("configure_level_1_items"):
		hud.call("configure_level_1_items")
	elif hud.has_method("reset_items"):
		hud.call("reset_items")
	if player and hud.has_method("bind_player"):
		hud.call("bind_player", player)


func _on_finish_gate_entered(body: Node) -> void:
	if _level_completed or not (body is PlayerYanto):
		return
	if body.is_dead:
		return

	if total_items > 0 and collected_count < total_items:
		if _gate_sfx_cooldown <= 0.0:
			AudioManager.play_sfx(&"gate_locked", -2.0, 0.04)
			var missing := maxi(0, total_items - collected_count)
			_show_story_banner("Perlengkapan belum lengkap! Masih kurang %d item lagi." % missing, 3.2)
			_gate_sfx_cooldown = GATE_LOCKED_COOLDOWN
		return

	_level_completed = true
	AudioManager.play_sfx(&"level_complete", -1.0, 0.0)
	level_completed.emit()

	if is_instance_valid(player):
		player.set_physics_process(false)
		player.velocity = Vector2.ZERO
		if player.anim and player.anim.sprite_frames.has_animation(&"idle"):
			player.anim.play(&"idle")

	var hud := _get_hud()
	if hud and hud.has_method("_clear_controls"):
		hud.call("_clear_controls")

	if story_ui and story_ui.has_method("show_level_complete"):
		var rem_lives := player.lives if is_instance_valid(player) else 3
		var max_l := player.max_lives if is_instance_valid(player) else 3
		story_ui.call("show_level_complete", collected_count, total_items, rem_lives, max_l)


func _go_to_next_level() -> void:
	if not is_inside_tree():
		return
	if next_scene_path.is_empty() or not ResourceLoader.exists(next_scene_path):
		return
	var next_scene := load(next_scene_path) as PackedScene
	if next_scene == null:
		return
	var current_root := get_tree().current_scene
	if current_root and current_root.has_method("change_scene"):
		current_root.call("change_scene", next_scene)
	else:
		get_tree().change_scene_to_packed(next_scene)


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
	var fallback := Vector2(140.0, 460.0)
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


func _show_story_banner(text: String, duration: float = 3.5) -> void:
	if story_ui and story_ui.has_method("show_banner"):
		story_ui.call("show_banner", text, duration)
