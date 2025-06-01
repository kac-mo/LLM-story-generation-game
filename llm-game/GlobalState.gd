# GlobalState.gd
extends Node

var scenario_data := ""
var character_data: Array = []

func set_scenario(data: String) -> void:
	scenario_data = data

func get_scenario() -> String:
	return scenario_data

func add_character(json: String) -> void:
	character_data.append(json)

func get_characters() -> Array:
	return character_data
