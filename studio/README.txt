ROOKIECLIP
==============
Local web app: turns your OBS recordings into YouTube Shorts.
Start it by double-clicking run.bat, then open http://127.0.0.1:5055

HOW TO USE
1. Pick a recording on the left (OBS folder is auto-detected; add it by hand if not).
2. Scrub the video, press I / O to mark start / end (or type the times).
   Or click "Suggest highlights" to jump to the loudest moments.
3. Choose a format, type a hook title, click "Create Short".
   It lands in ..\shorts\NN-title\ (video.mp4, thumbnails, metadata.txt).
4. Open the Library tab to edit the title/description, then upload (see below).

KEEPING THE LIST TIDY
- Downloaded YouTube clips have a red "YouTube" tag; clips you already made a Short from show "Short made".
- Hover a recording and click the X: a downloaded YouTube clip is deleted; an OBS recording is only
  hidden from the list (the file stays on disk). "show them" under the list brings hidden ones back.
- "Clear YouTube clips" deletes every downloaded clip. "Clear all" also hides the current OBS recordings
  and clears the preview cache; new recordings still appear. Your finished Shorts are never touched.
- Library: "Delete" removes a Short from your shorts folder (not from YouTube).
- "Clear" next to Create Short resets the title, description and tags.

OBS TIPS
- Settings > Output > Recording Format: choose mkv (crash-safe) or hybrid mp4. This app handles both.
- Turn on the Replay Buffer (Settings > Output) and set a hotkey: press it right after a great
  play and OBS saves the last 30-60 s as a ready-made clip into the same folder.
- Recording game and mic on separate audio tracks is fine: all tracks are mixed together automatically.
- Put your MIC ALONE on its own track and "Suggest highlights" also listens for your reactions
  (yelling, laughing louder than normal talk), not just loud gameplay. In OBS:
  Settings > Output > Recording > tick Audio Tracks 1 and 2, then Edit > Advanced Audio Properties:
  Mic/Aux on tracks 1 + 2, Desktop Audio on track 1 only. The mic track is found automatically.
  If it picks the wrong one, add  "mic_track": 2  to config\config.json (OBS track number; 0 = off).
  Older recordings with one track work the same as before.

IMPORT FROM A YOUTUBE LINK (your own streams / videos)
- In the left panel paste the video link and one time range per line, e.g.  12:34-13:10
  (hours work too: 1:02:03-1:02:40; each range 1 s to 10 min, up to 10 lines).
- Tick "This is my own video / stream" and click Download clips. Only those sections are
  downloaded (up to 1080p) into the "imports" folder and appear in the Recordings list.
- Then trim, pick a format and Create Short as usual.
- Only use this for content you own. Downloading other people's videos breaks YouTube's terms,
  and re-uploading their footage as Shorts can get your channel a copyright strike.
- If downloads stop working, YouTube probably changed something: run  pip install -U yt-dlp

UPLOADING TO YOUTUBE (one-time setup, ~10 minutes)
You can always skip this and upload by hand in YouTube Studio.
1. console.cloud.google.com > create a project.
2. APIs & Services > Library > enable "YouTube Data API v3".
3. OAuth consent screen: User type External, add your own Google account under "Test users".
4. Credentials > Create credentials > OAuth client ID > "Desktop app".
5. Download the JSON, rename it client_secret.json, put it in the "config" folder here.
6. Click Upload on a Short in the Library: a browser opens once to sign in and allow it.

Things to know:
- New API projects are only allowed to upload as PRIVATE until Google audits them.
  Upload as private, then set it to Public in YouTube Studio (one click).
- While the consent screen is in "Testing" mode, the sign-in expires about every 7 days.
- Uploads use daily API quota (roughly 6 per day by default).
- No thumbnails/pinned comments through the API here; set them in Studio.

FILES
config\config.json   folders, default description footer and tags (edit freely)
work\                preview copies and highlight cache (safe to delete)
Everything only listens on 127.0.0.1 and can only read your configured folders.
