import requests
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from app.config import settings
from app.models import Workout, Sleep, DailyMetrics

class GarminService:
    def __init__(self):
        self.base_url = settings.GARMIN_API_BASE
        self.client_id = settings.GARMIN_CLIENT_ID
        self.client_secret = settings.GARMIN_CLIENT_SECRET
        self.access_token = settings.GARMIN_ACCESS_TOKEN
        self.refresh_token = settings.GARMIN_REFRESH_TOKEN

    def _get_headers(self):
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }

    def _refresh_access_token(self):
        """Refresh Garmin access token using refresh token"""
        try:
            response = requests.post(
                "https://oauth.garmin.com/oauth-server/oauth/token",
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": self.refresh_token,
                    "client_id": self.client_id,
                    "client_secret": self.client_secret
                }
            )
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get("access_token")
                self.refresh_token = data.get("refresh_token", self.refresh_token)
                return True
        except Exception as e:
            print(f"Error refreshing Garmin token: {e}")
        return False

    def fetch_activities(self, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> List[Workout]:
        """Fetch workout/activity data from Garmin"""
        if not start_date:
            start_date = datetime.utcnow() - timedelta(days=7)
        if not end_date:
            end_date = datetime.utcnow()

        try:
            start_ts = int(start_date.timestamp() * 1000)
            end_ts = int(end_date.timestamp() * 1000)

            url = f"{self.base_url}/activities"
            params = {
                "startTimeInSeconds": int(start_ts / 1000),
                "endTimeInSeconds": int(end_ts / 1000)
            }

            response = requests.get(url, headers=self._get_headers(), params=params)

            if response.status_code == 401:
                if self._refresh_access_token():
                    response = requests.get(url, headers=self._get_headers(), params=params)
                else:
                    raise Exception("Failed to refresh Garmin token")

            if response.status_code == 200:
                activities = response.json()
                workouts = []
                for activity in activities:
                    workout = self._parse_activity(activity)
                    if workout:
                        workouts.append(workout)
                return workouts
            else:
                print(f"Error fetching activities: {response.status_code}")
                return []

        except Exception as e:
            print(f"Error in fetch_activities: {e}")
            return []

    def fetch_sleep(self, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> List[Sleep]:
        """Fetch sleep data from Garmin"""
        if not start_date:
            start_date = datetime.utcnow() - timedelta(days=7)
        if not end_date:
            end_date = datetime.utcnow()

        try:
            start_ts = int(start_date.timestamp() * 1000)
            end_ts = int(end_date.timestamp() * 1000)

            url = f"{self.base_url}/sleep"
            params = {
                "startTimeInSeconds": int(start_ts / 1000),
                "endTimeInSeconds": int(end_ts / 1000)
            }

            response = requests.get(url, headers=self._get_headers(), params=params)

            if response.status_code == 401:
                if self._refresh_access_token():
                    response = requests.get(url, headers=self._get_headers(), params=params)
                else:
                    raise Exception("Failed to refresh Garmin token")

            if response.status_code == 200:
                sleep_data = response.json()
                sleep_records = []
                for record in sleep_data:
                    sleep = self._parse_sleep(record)
                    if sleep:
                        sleep_records.append(sleep)
                return sleep_records
            else:
                print(f"Error fetching sleep: {response.status_code}")
                return []

        except Exception as e:
            print(f"Error in fetch_sleep: {e}")
            return []

    def fetch_stress_levels(self, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> Dict[str, int]:
        """Fetch stress/fatigue metrics from Garmin"""
        if not start_date:
            start_date = datetime.utcnow() - timedelta(days=7)
        if not end_date:
            end_date = datetime.utcnow()

        try:
            start_ts = int(start_date.timestamp() * 1000)
            end_ts = int(end_date.timestamp() * 1000)

            url = f"{self.base_url}/stats"
            params = {
                "startTimeInSeconds": int(start_ts / 1000),
                "endTimeInSeconds": int(end_ts / 1000)
            }

            response = requests.get(url, headers=self._get_headers(), params=params)

            if response.status_code == 401:
                if self._refresh_access_token():
                    response = requests.get(url, headers=self._get_headers(), params=params)
                else:
                    raise Exception("Failed to refresh Garmin token")

            if response.status_code == 200:
                stats = response.json()
                stress_data = {}
                for record in stats:
                    date = record.get("calendarDate", "")
                    stress = record.get("maxStressLevel", 0)
                    stress_data[date] = stress
                return stress_data
            else:
                print(f"Error fetching stress: {response.status_code}")
                return {}

        except Exception as e:
            print(f"Error in fetch_stress_levels: {e}")
            return {}

    def _parse_activity(self, activity: Dict[str, Any]) -> Optional[Workout]:
        """Parse Garmin activity data into Workout model"""
        try:
            return Workout(
                activity_type=activity.get("activityType", "unknown"),
                duration_minutes=int(activity.get("duration", 0) / 60000),  # Convert ms to minutes
                calories=float(activity.get("calories", 0)),
                distance_km=activity.get("distance", 0) / 1000 if activity.get("distance") else None,
                heart_rate_avg=activity.get("avgHeartRate"),
                heart_rate_max=activity.get("maxHeartRate"),
                start_time=datetime.fromtimestamp(int(activity.get("startTimeInSeconds", 0))),
                end_time=datetime.fromtimestamp(int(activity.get("endTimeInSeconds", 0)))
            )
        except Exception as e:
            print(f"Error parsing activity: {e}")
            return None

    def _parse_sleep(self, sleep_record: Dict[str, Any]) -> Optional[Sleep]:
        """Parse Garmin sleep data into Sleep model"""
        try:
            sleep_data = sleep_record.get("sleep", [{}])[0]  # Garmin returns array
            duration_seconds = sleep_data.get("duration", 0)
            duration_hours = duration_seconds / 3600 if duration_seconds else 0

            return Sleep(
                date=sleep_record.get("calendarDate", ""),
                duration_hours=duration_hours,
                quality_score=int(sleep_data.get("sleepQuality", 50)),
                deep_sleep_minutes=int(sleep_data.get("deepSleepSeconds", 0) / 60) if sleep_data.get("deepSleepSeconds") else None,
                light_sleep_minutes=int(sleep_data.get("lightSleepSeconds", 0) / 60) if sleep_data.get("lightSleepSeconds") else None,
                rem_sleep_minutes=int(sleep_data.get("remSleepSeconds", 0) / 60) if sleep_data.get("remSleepSeconds") else None,
            )
        except Exception as e:
            print(f"Error parsing sleep: {e}")
            return None

garmin_service = GarminService()
