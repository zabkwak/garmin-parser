
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

from models import AnalyzedExercise, AnalyzedWorkout


def create_workout_pdf(
	workout: AnalyzedWorkout, 
	on_progress: callable = None,
) -> None:
	filename = f"output/{workout["name"]}.pdf"
	total = len(workout["exercises"])
	with PdfPages(filename) as pdf:
		for done, exercise in enumerate(workout["exercises"], 1):
			plt.figure()
			create_exercise_chart(exercise)
			pdf.savefig()
			plt.close()
			if on_progress:
				on_progress(done / total)		

def create_exercise_chart(exercise: AnalyzedExercise):
	data = exercise["data"]
	name = exercise["exercise"]
	dates = list(data.keys())
	scores = {}
	for entry in data.values():
		for set_number, set_data in entry.items():
			if set_number not in scores:
				scores[set_number] = []
			scores[set_number].append(set_data["volume_rank"])
	labels = {}
	for date, entry in data.items():
		for set_number, set_data in entry.items():
			if set_number not in labels:
				labels[set_number] = []
			weight = set_data.get("weight", "")
			reps = set_data.get("reps", "")
			# TODO weight unit dynamically
			labels[set_number].append(f"{reps}x{weight}kg")

	min_number_of_scores = min(len(scores[set_number]) for set_number in scores)
	max_number_of_scores = max(len(scores[set_number]) for set_number in scores)
	if min_number_of_scores != max_number_of_scores:
		print(f"Warning: different number of scores for sets in exercise {name}: {min_number_of_scores} - {max_number_of_scores}")
	else:
		for set_number, set_scores in scores.items():
			plt.plot(dates, set_scores, marker='o', label=f"Set {set_number}")
			for i, (x, y, lbl) in enumerate(zip(dates, set_scores, labels[set_number])):
				plt.annotate(lbl, (x, y), textcoords="offset points", xytext=(0, -14),
							ha='center', fontsize=7)
	plt.title(name)
	plt.legend()
	plt.xlabel("Date")
	plt.ylabel("Volume Rank")
	plt.xticks(rotation=45)
	plt.tight_layout()
