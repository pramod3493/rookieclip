"""YouTube upload via the official Data API (OAuth, runs on your own machine)."""
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def _service(config_dir):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    secret, token = config_dir / "client_secret.json", config_dir / "token.json"
    creds = Credentials.from_authorized_user_file(str(token), SCOPES) if token.exists() else None
    if creds and not creds.valid and creds.refresh_token:
        try:
            creds.refresh(Request())
        except Exception:
            creds = None
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(str(secret), SCOPES)
        creds = flow.run_local_server(port=0)
    token.write_text(creds.to_json())
    return build("youtube", "v3", credentials=creds)


def upload(config_dir, video, title, description, tags, privacy, made_for_kids, on_progress):
    from googleapiclient.http import MediaFileUpload

    body = {
        "snippet": {"title": title[:100], "description": description, "tags": tags, "categoryId": "20"},
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": bool(made_for_kids)},
    }
    media = MediaFileUpload(str(video), chunksize=8 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    req = _service(config_dir).videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            on_progress(status.progress())
    return resp["id"]
