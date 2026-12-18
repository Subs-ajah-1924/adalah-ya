extends Node

## Autoload global pengelola seluruh SFX & BGM — Journey To The Uninu.
## Pemakaian dari script mana saja:
##   AudioManager.play_sfx(&"jump")
##   AudioManager.play_sfx(&"footstep_grass", -6.0, 0.12)
##   AudioManager.play_sfx_at(&"fish_leap", global_position, -4.0, 0.10)

const SFX_PATHS: Dictionary = {
	# Player
	&"jump": "res://assets/audio/sfx/player/sfx_jump.wav",
	&"land": "res://assets/audio/sfx/player/sfx_land.wav",
	&"footstep_grass": "res://assets/audio/sfx/player/sfx_footstep_grass.wav",
	&"hurt": "res://assets/audio/sfx/player/sfx_hurt.wav",
	&"death": "res://assets/audio/sfx/player/sfx_death.wav",
	&"respawn": "res://assets/audio/sfx/player/sfx_respawn.wav",
	&"camera_flash": "res://assets/audio/sfx/player/sfx_camera_flash.wav",
	&"bag_attack": "res://assets/audio/sfx/player/sfx_bag_attack.wav",
	# Collectibles
	&"pickup_item": "res://assets/audio/sfx/collectibles/sfx_pickup_item.wav",
	&"pickup_spirit": "res://assets/audio/sfx/collectibles/sfx_pickup_spirit.wav",
	# Environment
	&"water_splash": "res://assets/audio/sfx/environment/sfx_water_splash.wav",
	&"puddle_squelch": "res://assets/audio/sfx/environment/sfx_puddle_squelch.wav",
	&"tree_bounce": "res://assets/audio/sfx/environment/sfx_tree_bounce.wav",
	&"spike_hit": "res://assets/audio/sfx/environment/sfx_spike_hit.wav",
	&"gate_locked": "res://assets/audio/sfx/environment/sfx_gate_locked.wav",
	&"portal_open": "res://assets/audio/sfx/environment/sfx_portal_open.wav",
	&"portal_enter": "res://assets/audio/sfx/environment/sfx_portal_enter.wav",
	# Enemies
	&"chicken_alert": "res://assets/audio/sfx/enemies/sfx_chicken_alert.wav",
	&"crow_caw": "res://assets/audio/sfx/enemies/sfx_crow_caw.wav",
	&"dog_bark_chase": "res://assets/audio/sfx/enemies/sfx_dog_bark_chase.wav",
	&"fish_leap": "res://assets/audio/sfx/enemies/sfx_fish_leap.wav",
	&"ghost_whisper": "res://assets/audio/sfx/enemies/sfx_ghost_whisper.wav",
	&"ghost_attack": "res://assets/audio/sfx/enemies/sfx_ghost_attack.wav",
	&"tuyul_hurt": "res://assets/audio/sfx/enemies/sfx_tuyul_hurt.wav",
	&"kuntilanak_hurt": "res://assets/audio/sfx/enemies/sfx_kuntilanak_hurt.wav",
	&"hantu_api_hurt": "res://assets/audio/sfx/enemies/sfx_hantu_api_hurt.wav",
	&"pocong_hurt": "res://assets/audio/sfx/enemies/sfx_pocong_hurt.wav",
	# UI & Flow
	&"ui_click": "res://assets/audio/sfx/ui/sfx_ui_click.wav",
	&"ui_hover": "res://assets/audio/sfx/ui/sfx_ui_hover.wav",
	&"ui_back": "res://assets/audio/sfx/ui/sfx_ui_back.wav",
	&"ui_pause": "res://assets/audio/sfx/ui/sfx_ui_pause.wav",
	&"ui_resume": "res://assets/audio/sfx/ui/sfx_ui_resume.wav",
	&"level_complete": "res://assets/audio/sfx/ui/sfx_level_complete.wav",
	&"game_over": "res://assets/audio/sfx/ui/sfx_game_over.wav",
}

const BGM_PATHS: Dictionary = {
	&"village": "res://assets/audio/bgm/bgm_village.wav",
	&"dusk": "res://assets/audio/bgm/bgm_dusk.wav",
	&"haunted": "res://assets/audio/bgm/bgm_haunted.wav",
}

const POOL_SIZE_2D := 6
const POOL_SIZE_GLOBAL := 12

var sfx_enabled: bool = true
var music_enabled: bool = true

var _streams: Dictionary = {}
var _bgm_streams: Dictionary = {}
var _current_bgm_name: StringName = &""
var _bgm_tween: Tween
var _global_pool: Array[AudioStreamPlayer] = []
var _spatial_pool: Array[AudioStreamPlayer2D] = []
var _global_idx: int = 0
var _spatial_idx: int = 0
var _bgm_player: AudioStreamPlayer
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	# Tetap aktif saat game sedang di-pause agar SFX tombol UI/Pause tetap bunyi
	process_mode = Node.PROCESS_MODE_ALWAYS
	_rng.randomize()

	var sfx_bus := &"SFX" if AudioServer.get_bus_index(&"SFX") != -1 else &"Master"
	var music_bus := &"Music" if AudioServer.get_bus_index(&"Music") != -1 else &"Master"

	for i in POOL_SIZE_GLOBAL:
		var p := AudioStreamPlayer.new()
		p.bus = sfx_bus
		add_child(p)
		_global_pool.append(p)

	for i in POOL_SIZE_2D:
		var p2d := AudioStreamPlayer2D.new()
		p2d.bus = sfx_bus
		p2d.max_distance = 720.0
		p2d.attenuation = 1.6
		add_child(p2d)
		_spatial_pool.append(p2d)

	_bgm_player = AudioStreamPlayer.new()
	_bgm_player.bus = music_bus
	add_child(_bgm_player)

	for key in SFX_PATHS:
		var path: String = SFX_PATHS[key]
		if ResourceLoader.exists(path):
			_streams[key] = load(path)

	for key in BGM_PATHS:
		var path: String = BGM_PATHS[key]
		if ResourceLoader.exists(path):
			var stream: AudioStream = load(path)
			if stream is AudioStreamWAV:
				var wav := stream as AudioStreamWAV
				wav.loop_mode = AudioStreamWAV.LOOP_FORWARD
				wav.loop_begin = 0
				wav.loop_end = int(wav.get_length() * wav.mix_rate)
			_bgm_streams[key] = stream


func _exit_tree() -> void:
	if _bgm_tween and _bgm_tween.is_running():
		_bgm_tween.kill()
	_bgm_tween = null
	if _bgm_player:
		_bgm_player.stop()
		_bgm_player.stream = null
	_bgm_streams.clear()
	_streams.clear()


func play_sfx(sfx_name: StringName, volume_db: float = 0.0, pitch_jitter: float = 0.04) -> void:
	if not sfx_enabled:
		return
	var stream: AudioStream = _streams.get(sfx_name)
	if stream == null:
		return

	var player := _next_global_player()
	player.stream = stream
	player.volume_db = volume_db
	player.pitch_scale = 1.0 + (_rng.randf_range(-pitch_jitter, pitch_jitter) if pitch_jitter > 0.0 else 0.0)
	player.play()


func play_sfx_at(sfx_name: StringName, world_pos: Vector2, volume_db: float = 0.0, pitch_jitter: float = 0.06) -> void:
	if not sfx_enabled:
		return
	var stream: AudioStream = _streams.get(sfx_name)
	if stream == null:
		return

	var player := _next_spatial_player()
	player.global_position = world_pos
	player.stream = stream
	player.volume_db = volume_db
	player.pitch_scale = 1.0 + (_rng.randf_range(-pitch_jitter, pitch_jitter) if pitch_jitter > 0.0 else 0.0)
	player.play()


func play_bgm_named(bgm_name: StringName, volume_db: float = -10.0, fade_time: float = 0.45) -> void:
	var stream: AudioStream = _bgm_streams.get(bgm_name)
	if stream == null:
		return
	if _current_bgm_name == bgm_name and _bgm_player.playing:
		return
	_current_bgm_name = bgm_name
	if _bgm_tween and _bgm_tween.is_running():
		_bgm_tween.kill()
	_bgm_player.stream = stream
	_bgm_player.volume_db = -32.0 if fade_time > 0.0 else volume_db
	if music_enabled:
		_bgm_player.play()
	if fade_time > 0.0:
		_bgm_tween = create_tween()
		_bgm_tween.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
		_bgm_tween.tween_property(_bgm_player, "volume_db", volume_db, fade_time)


func play_bgm(stream: AudioStream, volume_db: float = -4.0) -> void:
	if stream == null:
		return
	if _bgm_player.stream == stream and _bgm_player.playing:
		return
	_current_bgm_name = &""
	_bgm_player.stream = stream
	_bgm_player.volume_db = volume_db
	if music_enabled:
		_bgm_player.play()


func stop_bgm(fade_time: float = 0.0) -> void:
	_current_bgm_name = &""
	if _bgm_tween and _bgm_tween.is_running():
		_bgm_tween.kill()
	if fade_time > 0.0 and _bgm_player.playing:
		_bgm_tween = create_tween()
		_bgm_tween.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
		_bgm_tween.tween_property(_bgm_player, "volume_db", -38.0, fade_time)
		_bgm_tween.tween_callback(_bgm_player.stop)
	else:
		_bgm_player.stop()


func set_sfx_enabled(enabled: bool) -> void:
	sfx_enabled = enabled
	var idx := AudioServer.get_bus_index(&"SFX")
	if idx != -1:
		AudioServer.set_bus_mute(idx, not enabled)


func set_music_enabled(enabled: bool) -> void:
	music_enabled = enabled
	var idx := AudioServer.get_bus_index(&"Music")
	if idx != -1:
		AudioServer.set_bus_mute(idx, not enabled)
	if enabled and _bgm_player.stream and not _bgm_player.playing:
		_bgm_player.play()


func _next_global_player() -> AudioStreamPlayer:
	for p in _global_pool:
		if not p.playing:
			return p
	var p := _global_pool[_global_idx]
	_global_idx = (_global_idx + 1) % _global_pool.size()
	return p


func _next_spatial_player() -> AudioStreamPlayer2D:
	for p in _spatial_pool:
		if not p.playing:
			return p
	var p := _spatial_pool[_spatial_idx]
	_spatial_idx = (_spatial_idx + 1) % _spatial_pool.size()
	return p
