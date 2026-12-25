class_name ObjectHandle
extends RefCounted
## A handle the player drags: where it stands, along what, and which values it moves between which limits. A corner moves two at once.

## What a handle does to one value.
class Pull extends RefCounted:
	var param: StringName
	## The way that makes the value grow, in the object's own axes.
	var axis: Vector3
	## How much the value grows for each metre when both sides move alike: 2 where the object is measured across its middle.
	var rate: float
	## It moves one of the object's sides (left, right, front, back): see `ObjectHandle.stay`.
	var is_side: bool = false
	## Its value now, its limits and its step.
	var value: float
	var low: float
	var high: float
	var step: float
	var unit: String

	## The value once the handle has been dragged by `by` metres, held to the limits and to the step. `both`: the side across moves as well.
	func after(by: Vector3, both: bool = false) -> float:
		var x: float = clampf(value + by.dot(axis) * (rate if both else 1.0), low, high)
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


## Every value the handle moves, once it has been dragged by `by` metres in the object's own axes. Only the side that is held moves, as in any
## editor; with `both` the one across from it moves too.
func dragged(by: Vector3, both: bool = false) -> Dictionary[StringName, float]:
	var out: Dictionary[StringName, float] = {}
	for p: Pull in pulls:
		out[p.param] = p.after(by, both)
	return out


## An object is built round its middle, so when one side is dragged the object has to go half of what it grew, or both sides would move. This is
## that way, in the object's own axes: add it to the position. `before` and `after`: `ObjectView.box().size` when the drag began and now.
func stay(before: Vector3, after: Vector3) -> Vector3:
	var out: Vector3 = Vector3.ZERO
	for p: Pull in pulls:
		if p.is_side:
			out += p.axis * (after - before).dot(p.axis.abs()) / 2.0
	return out
