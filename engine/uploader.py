"""
STEP 6 - Upload the video to YouTube with the official YouTube Data API.

The first time, a browser window opens so YOU log in and click "Allow".
Google then gives us a token that is saved in token.json, and every later run
uploads silently with no browser. (Run `run.bat auth` once to do this.)
"""
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from config import (
    CLIENT_SECRET_FILE, MADE_FOR_KIDS, SYNTHETIC_MEDIA, TOKEN_FILE, YOUTUBE_CATEGORY_ID, YOUTUBE_PRIVACY,
)

SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly"]     # readonly: to show which channel is linked


def _load_saved_login():
    """Read token.json. An empty or broken file is simply ignored."""
    if not TOKEN_FILE.exists() or TOKEN_FILE.stat().st_size == 0:
        return None
    try:
        return Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    except (ValueError, KeyError):
        print("  (token.json is not valid, logging in again)")
        return None


def get_credentials() -> Credentials:
    """Load saved login, refresh it if expired, or run the browser login."""
    creds = _load_saved_login()

    if creds and creds.valid:
        return creds
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
            TOKEN_FILE.write_text(creds.to_json())
            return creds
        except Exception as err:            # e.g. the login expired (7-day limit in Testing)
            print(f"  (saved login no longer works: {err}; logging in again)")

    if not CLIENT_SECRET_FILE.exists():
        raise FileNotFoundError("client_secret.json not found. See README 'YouTube setup'.")
    print("A browser window will open. Log in with the Google account that owns your\n"
          "YouTube channel and click Allow. If Google says 'Access blocked', add that\n"
          "account as a Test user: Google Cloud > Google Auth Platform > Audience.")
    flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET_FILE), SCOPES)
    # prompt="consent" makes Google always send a refresh token, so later runs
    # can log in silently without the browser.
    creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
    TOKEN_FILE.write_text(creds.to_json())
    return creds


def linked_channel():
    """Return (channel name, handle, subscribers) of the logged-in account, or None."""
    youtube = build("youtube", "v3", credentials=get_credentials())
    items = youtube.channels().list(part="snippet,statistics", mine=True).execute().get("items", [])
    if not items:
        return None
    sn, st = items[0]["snippet"], items[0].get("statistics", {})
    return sn.get("title"), sn.get("customUrl", ""), st.get("subscriberCount", "?")


def upload_video(video: Path, thumbnail: Path, title: str,
                 description: str, tags: list, publish_at: str = None) -> str:
    """Upload and return the new video's URL.
    publish_at: optional RFC 3339 UTC time ("2026-10-17T14:00:00Z"). The video stays
    private and YouTube makes it public by itself at that time."""
    youtube = build("youtube", "v3", credentials=get_credentials())

    body = {
        "snippet": {
            "title": title[:100],
            "description": description[:4900],
            "tags": tags,
            "categoryId": YOUTUBE_CATEGORY_ID,
        },
        "status": {
            "privacyStatus": YOUTUBE_PRIVACY,
            "selfDeclaredMadeForKids": MADE_FOR_KIDS,
            # YouTube's "altered or synthetic content" label is for REALISTIC content that
            # could be mistaken for real (real people, events or places). Cartoon characters
            # with AI voices don't need it. Set SYNTHETIC_MEDIA=true in .env to turn it on.
            "containsSyntheticMedia": SYNTHETIC_MEDIA,
        },
    }
    if publish_at:
        body["status"]["privacyStatus"] = "private"
        body["status"]["publishAt"] = publish_at

    # resumable=True lets big files upload in chunks and survive bad networks.
    media = MediaFileUpload(str(video), mimetype="video/mp4",
                            chunksize=8 * 1024 * 1024, resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"  uploaded {int(status.progress() * 100)}%")

    video_id = response["id"]

    # Attach the custom thumbnail (channel must be verified for this to work).
    # Shorts have no custom thumbnail, so `thumbnail` is None for them.
    if thumbnail is not None:
        try:
            youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(str(thumbnail), mimetype="image/jpeg"),
            ).execute()
        except Exception as err:
            print(f"  (thumbnail not set: {err})")

    return f"https://youtu.be/{video_id}"
