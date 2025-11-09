from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from config import YOUTUBE_OAUTH_CLIENT_SECRETS, YOUTUBE_TOKEN_FILE, YOUTUBE_SCOPES
import os

def get_youtube_service():
    if not os.path.isfile(YOUTUBE_OAUTH_CLIENT_SECRETS):
        raise FileNotFoundError("OAuth client secrets file not found.")

    creds = None
    if os.path.isfile(YOUTUBE_TOKEN_FILE):
        try:
            creds = Credentials.from_authorized_user_file(YOUTUBE_TOKEN_FILE, scopes=YOUTUBE_SCOPES)
        except Exception:
            creds = None

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception:
                creds = None
        if not creds:
            flow = InstalledAppFlow.from_client_secrets_file(YOUTUBE_OAUTH_CLIENT_SECRETS, scopes=YOUTUBE_SCOPES)
            creds = flow.run_local_server(port=0)

    with open(YOUTUBE_TOKEN_FILE, "w", encoding="utf-8") as fh:
        fh.write(creds.to_json())

    return build("youtube", "v3", credentials=creds)

def upload_to_youtube(video_file: str, meta: dict) -> bool:
    try:
        youtube = get_youtube_service()
        body = {
            "snippet": {
                "title": meta["title"],
                "description": meta["description"],
                "tags": meta.get("tags", []),
                "categoryId": "22"
            },
            "status": {
                "privacyStatus": "public",
                "selfDeclaredMadeForKids": False
            }
        }
        media = MediaFileUpload(video_file, chunksize=-1, resumable=True, mimetype="video/*")
        req = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
        response = None
        print("Uploading to YouTube...")
        while response is None:
            status, response = req.next_chunk()
            if status:
                print(f"Upload progress: {int(status.progress() * 100)}%")
        print("✅ Upload complete. Video ID:", response.get("id"))
        return True
    except Exception as e:
        print("❗ Upload failed:", e)
        return False
