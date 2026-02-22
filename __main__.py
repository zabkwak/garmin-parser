import json

import chart
import downloader
import fit_parser
from analyzer import analyze

activities = downloader.get_activities(
	10, 
	"strength_training", 
	names=["Push 1", "Pull 1", "Legs 1", "Push 2", "Pull 2"],
	on_progress=lambda progress: print(f"\rDownload: {progress:.2%}", end="", flush=True)
)

print()

activity_map = {}
total = len(activities)
for done, activity in enumerate(activities, 1):
	# print(activity["activityName"], activity["activityId"])
	date = activity["startTimeLocal"].split(" ")[0]
	activity_name = activity["activityName"]
	if activity_name not in activity_map:
		activity_map[activity_name] = {
			"name": activity_name,
			"exercises": {},
		}
	fit_data = downloader.get_activity_fit(activity["activityId"])
	parsed = fit_parser.parse_strength_bytes(fit_data, working_sets_only=True)
	# activityMap[activity["activityName"]]["exercises"].append(parsed)
	for entry in parsed:
		exercise_key = entry["key"]
		if exercise_key not in activity_map[activity_name]["exercises"]:
			activity_map[activity_name]["exercises"][exercise_key] = {
				"exercise": entry["exercise"],
				"key": exercise_key,
				"sets": {},
			}
		if date not in activity_map[activity_name]["exercises"][exercise_key]["sets"]:
			activity_map[activity_name]["exercises"][exercise_key]["sets"][date] = []
		activity_map[activity_name]["exercises"][exercise_key]["sets"][date].append({
			"date": date,
			**entry,
		})
	print(f"\rProcessing: {done / total:.2%}", end="", flush=True)
print()

data = list(activity_map.values())
for entry in data:
	exercises = list(entry["exercises"].values())
	for w in exercises:
		w["sets"] = list(w["sets"].values())
	entry["exercises"] = exercises

with open("output/strength_activities.json", "w", encoding="utf-8") as f:
	json.dump(data, f, ensure_ascii=False, indent=4)

analyzed_data = analyze(data, on_progress=lambda progress: print(f"\rAnalyzing: {progress:.2%}", end="", flush=True))
print()

for workout in analyzed_data:
	chart.create_workout_pdf(
		workout, 
		on_progress=lambda progress: print(f"\rCreating charts for workout {workout["name"]}: {progress:.2%}", end="", flush=True)
	)
	print()
print()