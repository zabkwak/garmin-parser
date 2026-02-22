import io
import os
import zipfile

from garminconnect import Garmin

# TODO put to env variables
email = os.getenv("GARMIN_EMAIL")
password = os.getenv("GARMIN_PASSWORD")

client = Garmin(email, password)
client.login()

# Get list of activities
activities = client.get_activities(0, 10) # 'strength_training' = 13

for activity in activities:
	if not activity["activityType"]["typeId"] == 13:
		continue
	activity_id = activity["activityId"]
	data = client.download_activity(activity_id, dl_fmt=client.ActivityDownloadFormat.ORIGINAL)
	with zipfile.ZipFile(io.BytesIO(data)) as z:
		for name in z.namelist():
			if name.endswith(".fit"):
				fit_bytes = z.read(name)
				with open(name, "wb") as f:
					f.write(fit_bytes)
				
	