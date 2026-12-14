class_name Level1Controller
extends Node2D

signal item_collected(item_id: StringName, collected_count: int, total_items: int)
signal level_completed

const GATE_LOCKED_COOLDOWN := 1.0

@export var restart_delay_after_death: float = 2.0

@onready var collectibles_root: Node = get_node_or_null("Collectibles")
@onready var finish_gate: Area2D = get_node_or_null("Interactables/FinishGate_Uninu")
@onready var pit_fall_zone: Area2D = get_node_or_null("Zones/PitFallZone")
@onready var zones_root: Node = get_node_or_null("Zones")
@onready var player: PlayerYanto = get_node_or_null("Yanto")
@onready var item_popup: Node = get_node_or_null("ItemPopup")

var collected_count: int = 0
var total_items: int = 0
var _level_completed: bool = false
var _gate_sfx_cooldown: float = 0.0
var _is_restarting: bool = false


func _ready() -> void:
	_setup_collectibles()
	_sync_hud()

	if finish_gate:
		finish_gate.body_entered.connect(_on_finish_gate_entered)

	if pit_fall_zone:
		pit_fall_zone.body_entered.connect(_on_pit_fall_entered)

	if player:
		player.died.connect(_on_player_died)


func _process(delta: float) -> void:
	if _gate_sfx_cooldown > 0.0:
		_gate_sfx_cooldown = maxf(0.0, _gate_sfx_cooldown - delta)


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
	item_collected.emit(item_id, collected_count, total_items)

	var hud := _get_hud()
	if hud and hud.has_method("mark_item_collected"):
		hud.call("mark_item_collected", item_id)

	if item_popup and item_popup.has_method("show_item"):
		var progress := "%d/%d" % [collected_count, total_items] if total_items > 0 else ""
		item_popup.call("show_item", item_texture, item_name, progress)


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
			_gate_sfx_cooldown = GATE_LOCKED_COOLDOWN
		return

	_level_completed = true
	AudioManager.play_sfx(&"level_complete", -1.0, 0.0)
	level_completed.emit()


func _on_player_died() -> void:
	if _is_restarting:
		return
	_is_restarting = true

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
