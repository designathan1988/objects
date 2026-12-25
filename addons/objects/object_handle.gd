class_name ObjectHandle
extends RefCounted
## A handle the player drags: where it stands, along what, and which values it moves between which limits. A corner moves two at once.

## What a handle does to one value.
class Pull extends RefCounted:
	var param: StringName
	## The way that makes the value grow, in the object's own axes.
	var axis: Vector3
	## How much the value grows for each metre: 2 where the object stays centred and both sides move.
	var rate: float
	## Its value now, its limits and its step.
	var value: float
	var low: float
	var high: float
	var step: float
	var unit: String

	## The value once the handle has been dragged by `by` metres, held to the limits and to the step.
	func after(by: Vector3) -> float:
		var x: float = clampf(value + by.dot(axis) * rate, low, high)
		return clampf(low + floorf((x - low) / step + 0.5) * step, low, high) if step > 0.0 else x


## axis: one value. corner: two at once. point: a corner of a run's path. between: a new corner of the path may be drawn out here.
var kind: StringName = &"axis"
## In the object's own axes.
var at: Vector3
var pulls: Array[Pull] = []
## The point of a run's path, or the one after which a new one goes; -1 elsewhere.
var point: int = -1
## It moves the object up and down on its wall instead of changing its shape: a window's sill.
var moves_place: bool = false


## Every value the handle moves, once it has been dragged by `by` metres in the object's own axes.
func dragged(by: Vector3) -> Dictionary[StringName, float]:
	var out: Dictionary[StringName, float] = {}
	for p: Pull in pulls:
		out[p.param] = p.after(by)
	return out
