from typing import TypedDict


class Set(TypedDict):
	date: str
	key: int
	exercise: str
	reps: int
	weight: float
	unit: str
	working_set: bool
	# TODO
	exercise_details: dict

class Exercise(TypedDict):
	exercise: str
	key: int
	sets: list[list[Set]]
	
class Workout(TypedDict):
	name: str
	exercises: list[Exercise]

class AnalyzedSet(TypedDict):
	date: str
	exercise: str
	set_number: int
	reps: int
	weight: float
	volume_rank: float
	weight_diff: float
	reps_diff: int
	volume_rank_diff: float
	e1RM: float

class AnalyzedExercise(TypedDict):
	exercise: str
	data: dict[str, dict[int, AnalyzedSet]]

class AnalyzedWorkout(TypedDict):
	name: str
	exercises: list[AnalyzedExercise]