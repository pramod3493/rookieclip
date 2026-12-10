# RookieClip

A small local web app that turns OBS recordings into YouTube Shorts. It runs only on your own PC.

- Finds your OBS recordings and previews them in the browser
- Mark a clip with the **I** / **O** keys, or jump to the loudest moments (audio volume only, no AI)
- Exports a vertical Short (game fit with blurred background, crop to fill, or landscape) with thumbnails and a ready-to-paste title, description and tags
- Optional: download time ranges from **your own** YouTube videos, and upload as private through the YouTube API

## Run it (Windows)

1. Install Python 3.12.
2. `pip install -r studio/requirements.txt`
3. Double-click `studio/run.bat`, or run `python studio/app.py`, then open http://127.0.0.1:5055

See [studio/README.txt](studio/README.txt) for the OBS tips and the one-time YouTube upload setup.

## Notes

- Only use the YouTube link import on videos you own. Downloading other people's videos breaks YouTube's terms.
- Never commit `studio/config/` (it holds your Google `client_secret.json` and sign-in token). It is in `.gitignore`.
- Channel branding and the video scripts for demoing this tool are kept outside this repo, in `..\RespawnRookieYtChannel\`.
