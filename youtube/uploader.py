import os
import time
from typing import Dict, Optional

class YouTubeUploader:
    """Simplified YouTube uploader that avoids import issues."""
    
    def __init__(self):
        self.service = None
        self.authenticated = False

    def authenticate(self) -> bool:
        """Authenticate with YouTube API."""
        try:
            from google_auth_oauthlib.flow import InstalledAppFlow
            from googleapiclient.discovery import build
            from google.oauth2.credentials import Credentials
            from google.auth.transport.requests import Request
            
            # Load config safely
            try:
                from config import YOUTUBE_OAUTH_CLIENT_SECRETS, YOUTUBE_TOKEN_FILE, YOUTUBE_SCOPES
            except ImportError:
                print("❌ YouTube configuration not found")
                return False

            if not os.path.isfile(YOUTUBE_OAUTH_CLIENT_SECRETS):
                print(f"❌ OAuth secrets file not found: {YOUTUBE_OAUTH_CLIENT_SECRETS}")
                return False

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

            self.service = build("youtube", "v3", credentials=creds)
            self.authenticated = True
            print("✅ YouTube authentication successful")
            return True
            
        except Exception as e:
            print(f"❌ YouTube authentication failed: {e}")
            return False

    def upload_video(self, video_file: str, meta: Dict) -> Optional[str]:
        """Upload video to YouTube with retry logic and timeout handling."""
        if not self.authenticated and not self.authenticate():
            return None

        try:
            from googleapiclient.http import MediaFileUpload
            import socket
            
            # Set timeout for all socket operations
            socket.setdefaulttimeout(60)  # 60 second timeout
            
            # Get file size for resumable upload optimization
            file_size = os.path.getsize(video_file)
            chunksize = 10 * 1024 * 1024  # 10MB chunks (resumable, handles drops)
            
            body = {
                "snippet": {
                    "title": meta["title"][:100],
                    "description": meta["description"][:5000],
                    "tags": meta.get("tags", [])[:500],
                    "categoryId": "22"
                },
                "status": {
                    "privacyStatus": "public",
                    "selfDeclaredMadeForKids": False
                }
            }
            
            print(f"[UPLOAD] Starting YouTube upload ({file_size / (1024*1024):.1f} MB)...")
            
            # Use resumable upload with chunking
            media = MediaFileUpload(
                video_file, 
                chunksize=chunksize, 
                resumable=True, 
                mimetype="video/mp4"
            )
            
            req = self.service.videos().insert(
                part="snippet,status", 
                body=body, 
                media_body=media
            )
            
            response = None
            retry_count = 0
            max_retries = 3
            
            while response is None and retry_count <= max_retries:
                try:
                    status, response = req.next_chunk()
                    
                    if status:
                        percent = int(status.progress() * 100)
                        print(f"[PROGRESS] {percent}% uploaded")
                        time.sleep(1)  # Avoid rate limiting
                        
                except socket.timeout:
                    retry_count += 1
                    if retry_count <= max_retries:
                        wait_time = 30 * (2 ** (retry_count - 1))  # Exponential backoff
                        print(f"[WARN] Upload timeout (attempt {retry_count}/{max_retries}), retrying in {wait_time}s...")
                        time.sleep(wait_time)
                    else:
                        print(f"[ERROR] Max retries exceeded ({max_retries})")
                        raise
                        
                except Exception as e:
                    if "HttpError" in str(type(e).__name__):
                        # YouTube API error
                        retry_count += 1
                        if retry_count <= max_retries:
                            wait_time = 30 * (2 ** (retry_count - 1))
                            print(f"[WARN] API error: {e}")
                            print(f"[INFO] Retrying in {wait_time}s...")
                            time.sleep(wait_time)
                        else:
                            raise
                    else:
                        raise
            
            if response:
                video_id = response.get("id")
                print(f"[OK] Upload complete. Video ID: {video_id}")
                return video_id
            else:
                print("[ERROR] Upload failed - no response received")
                return None
            
        except socket.timeout:
            print("[ERROR] Upload timeout - YouTube server not responding")
            print("[INFO] Video may still be processing on YouTube")
            return None
        except Exception as e:
            print(f"[ERROR] Upload failed: {e}")
            import traceback
            traceback.print_exc()
            return None

# Global uploader instance
_uploader = YouTubeUploader()

def upload_to_youtube(video_file: str, meta: dict) -> bool:
    """Legacy upload function."""
    video_id = _uploader.upload_video(video_file, meta)
    return video_id is not None

def upload_video_with_metadata(video_file: str, meta: dict, privacy_status: str = "public") -> Optional[str]:
    """Upload video and return video ID."""
    return _uploader.upload_video(video_file, meta)

def validate_youtube_credentials() -> bool:
    """Validate YouTube credentials."""
    return _uploader.authenticate()

def get_youtube_service():
    """Get YouTube service instance."""
    if not _uploader.authenticated and not _uploader.authenticate():
        raise Exception("YouTube authentication failed")
    return _uploader.service
