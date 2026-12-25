extends Logger
## Counts what is wrong and says it: the first few in full. Errors and warnings of the engine itself count too.

const MOST_SAID: int = 25

var faults: int = 0


func wrong(what: String) -> void:
	faults += 1
	if faults <= MOST_SAID:
		print("  WRONG  ", what)


func done(what: String) -> void:
	print("  ", what)


func _log_error(function: String, file: String, line: int, code: String, rationale: String, _editor_notify: bool, _error_type: int, _script_backtraces: Array[ScriptBacktrace]) -> void:
	wrong("%s:%d %s: %s %s" % [file, line, function, code, rationale])
