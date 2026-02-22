import io
import os
import zipfile

from garminconnect import Garmin

client = Garmin(os.getenv("GARMIN_EMAIL"), os.getenv("GARMIN_PASSWORD"))
client.login()

def get_activities(
		limit: int = 10, 
		activity_type: str = None, 
		names: list[str] = None, 
		filter_fn: callable = None, 
		on_progress: callable = None,
	) -> list[dict]:
	"""
	Fetches activities with optional filtering by activity type.
	Args:
		limit (int): Maximum number of activities to fetch.
		activity_type (str | None): Type of activity to filter by (e.g., "strength_training").
		names (list[str] | None): List of activity names to filter by. If None, no name filtering is applied. The limit is applied per name.
		filter_fn (callable | None): Optional function to further filter activities. Should take an activity dict as input and return True if the activity should be included.
		on_progress (callable | None): Optional function to report progress. Should take a single float argument representing the progress (0.0 to 1.0).
	Returns:
		list: List of activity dictionaries.
	"""
	offset = 0
	activities = []
	name_counter = {}
	if names is not None:
		for name in names:
			name_counter[name] = 0
	while True:
		batch = client.get_activities(offset, limit)
		if not batch:
			break
		for activity in batch:
			if activity_type and activity["activityType"]["typeKey"] != activity_type:
				continue
			if filter_fn and not filter_fn(activity):
				continue
			if names is None:
				activities.append(activity)
				if on_progress:
					on_progress(len(activities) / limit)
				if len(activities) == limit:
					break
				continue

			name = activity["activityName"]
			if name not in name_counter:
				continue
			if name_counter[name] == limit:
				continue
			activities.append(activity)
			name_counter[name] += 1
			if on_progress:
				on_progress(sum(name_counter.values()) / (limit * len(names)))
		if names is None:
			if len(activities) == limit:
				break
		else:
			if is_name_download_done(name_counter, limit, names):
				break
		offset += limit
	if on_progress:
		on_progress(1.0)
	return activities

def get_activity_fit(activity_id: int) -> bytes | None:
	data = client.download_activity(activity_id, dl_fmt=client.ActivityDownloadFormat.ORIGINAL)
	with zipfile.ZipFile(io.BytesIO(data)) as z:
		for name in z.namelist():
			if name.endswith(".fit"):
				return z.read(name)
	return None

def is_name_download_done(name_counter: dict[str, int], limit: int, names: list[str]) -> bool:
	for name in names:
		if name_counter[name] < limit:
			return False
	return True
				
	