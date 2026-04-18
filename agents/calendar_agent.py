import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar"]


class CalendarAgent:

    def __init__(self):
        self.service = self.authenticate()

    def authenticate(self):
        creds = None

        if os.path.exists("cal_token.json"):
            creds = Credentials.from_authorized_user_file("cal_token.json", SCOPES)

        if not creds or not creds.valid:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

            with open("cal_token.json", "w") as token:
                token.write(creds.to_json())

        return build("calendar", "v3", credentials=creds)

    def create_event(self, event_data):
        event = {
            "summary": event_data["title"],
            "description": event_data.get("description", ""),
            "start": {
                "dateTime": event_data["start_time"],
                "timeZone": "Asia/Kolkata",
            },
            "end": {
                "dateTime": event_data["end_time"],
                "timeZone": "Asia/Kolkata",
            },
        }

        result = self.service.events().insert(
            calendarId="primary",
            body=event
        ).execute()

        return result.get("htmlLink")