import json

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

import chart
from models import AnalyzedSet, AnalyzedWorkout, Set, Workout


def analyze(
	data: list[Workout],
	on_progress: callable = None,
) -> list[AnalyzedWorkout]:
	output = []
	total = len(data)
	for done, workout in enumerate(data, 1):
		workout_output = {
			"name": workout["name"],
			"exercises": [],
		}
		for exercise in workout["exercises"]:
			exercise_output = {
				"exercise": exercise["exercise"],
				"data": [],
			}
			sets = exercise["sets"]
			map: dict[int, list[Set]] = {}
			for set_group in sets:
				for set_number, set in enumerate(set_group, 1):
					if set_number not in map:
						map[set_number] = []
					map[set_number].append(set)
			chart_map: dict[str, dict[int, AnalyzedSet]] = {}
			for set_number, set_group in map.items():
				# use min_weight for rank calculation
				min_weight = min(set_group, key=lambda x: x["weight"])["weight"]
				previous_day = None
				for day in list(reversed(set_group)):
					date = day["date"]
					if date not in chart_map:
						chart_map[date] = {}
					weight = day["weight"]
					reps = day["reps"]
					e1RM = weight * (1 + reps / 30)
					volume_rank = e1RM * 10
					d = {
						"date": date,
						"exercise": exercise["exercise"],
						"set_number": set_number,
						"reps": reps,
						"weight": weight,
						"volume_rank": volume_rank,
						"weight_diff": weight - previous_day["weight"] if previous_day is not None else 0,
						"reps_diff": reps - previous_day["reps"] if previous_day is not None else 0,
						"volume_rank_diff": volume_rank - previous_day["volume_rank"] if previous_day is not None else 0,
						"e1RM": e1RM,
					}
					chart_map[date][set_number] = d
					previous_day = d
			exercise_output["data"] = chart_map
			workout_output["exercises"].append(exercise_output)
		output.append(workout_output)
		if on_progress:
			on_progress(done / total)
	return output

if __name__ == "__main__":
	with open("output/strength_activities.json", "r", encoding="utf-8") as f:
		data = analyze(json.load(f))
		for workout in data:
			chart.create_workout_pdf(workout)