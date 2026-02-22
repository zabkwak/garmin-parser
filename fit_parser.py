import io
import json

from fitparse import FitFile

# for msg in fitfile.get_messages("exercise_title"):
#	 for field in msg:
#		 print(field.name, field.value)

def parse_strength_bytes(fit_bytes: bytes, working_sets_only: bool = False):
	data = parse_fitfile(FitFile(io.BytesIO(fit_bytes)))
	if working_sets_only:
		return [d for d in data if d["working_set"]]
	return data

# TODO type
def parse_fitfile(fitfile: FitFile):
	results = []

	titles = fitfile.get_messages("exercise_title")
	steps = fitfile.get_messages("workout_step")
	sets = fitfile.get_messages("set")

	titles_map = {}
	steps_map = {}
	for title in titles:
		exercise_category = title.get_value("exercise_category")
		exercise_name = title.get_value("exercise_name")
		key = f"{exercise_category}_{exercise_name}"
		titles_map[key] = title.get_value("wkt_step_name")

	for step in steps:
		steps_map[step.get_value("message_index")] = {
			"exercise_name": step.get_value("exercise_name"),
			"exercise_title": titles_map.get(f"{step.get_value("exercise_category")}_{step.get_value("exercise_name")}"),
			"exercise_category": step.get_value("exercise_category"),
			"notes": step.get_value("notes"),
			"intensity": step.get_value("intensity"),
			"wkt_step_name": step.get_value("wkt_step_name"),
		}

	for set in sets:
		step_index = set.get_value("wkt_step_index")
		exercise = steps_map.get(step_index)
		if exercise is None:
			continue
		if exercise["intensity"] == "rest":
			continue
		results.append({
			"key": step_index,
			"exercise": exercise["exercise_title"] if exercise else None,
			"reps": set.get_value("repetitions"),
			"weight": set.get_value("weight"),
			"unit": set.get_value("weight_display_unit"),
			"working_set": exercise["intensity"] == "active",
			"exercise_details": exercise,
		})

	return results

def parse_strength_fit(file_path):
	fitfile = FitFile(file_path)

	results = []

	titles = fitfile.get_messages("exercise_title")
	steps = fitfile.get_messages("workout_step")
	sets = fitfile.get_messages("set")

	titles_map = {}
	steps_map = {}
	for title in titles:
		exercise_name = title.get_value("exercise_name")
		if exercise_name is not None:
			titles_map[exercise_name] = title.get_value("wkt_step_name")
		else:
			titles_map[title.get_value("exercise_category")] = title.get_value("wkt_step_name")

	for step in steps:
		steps_map[step.get_value("message_index")] = {
			"exercise_name": step.get_value("exercise_name"),
			"exercise_title": titles_map.get(step.get_value("exercise_name") or step.get_value("exercise_category")),
			"exercise_category": step.get_value("exercise_category"),
			"notes": step.get_value("notes"),
			"intensity": step.get_value("intensity"),
			"wkt_step_name": step.get_value("wkt_step_name"),
		}

	for set in sets:
		exercise = steps_map.get(set.get_value("wkt_step_index"))
		if exercise is None:
			continue
		if exercise["intensity"] == "rest":
			continue
		results.append({
			"exercise": exercise["exercise_title"] if exercise else None,
			"reps": set.get_value("repetitions"),
			"weight": set.get_value("weight"),
			"unit": set.get_value("weight_display_unit"),
			"exercise_details": exercise,
		})

	return results
