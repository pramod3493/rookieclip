# RookieClip

Turn your OBS recordings into YouTube Shorts in about two minutes. Free, runs only on your own PC, no watermark, no subscription, no AI.

![RookieClip clip editor](docs/editor.png)

## What it does

- **Finds your OBS recordings** by itself (or add any folder) and previews them in the browser, MKV included.
- **Suggest highlights:** jumps to the moments worth clipping. If your mic is on its own audio track, it listens for *your* reactions (yelling, laughing louder than normal talk), and a reaction during a loud game moment scores highest. It only measures loudness, so it's fast, but it can be wrong. You still choose.
- **Drag to trim:** pull the start and end handles on the trim bar and see the exact frame while you drag. **I** / **O** keys and typed times work too.
- **Vertical formats:** *game fit* (whole screen with a blurred background, so the HUD stays visible), *crop to fill* (zoomed, with a crop slider), or *landscape 16:9*.
- **Create Short:** one click gives a folder with `video.mp4`, a vertical and a landscape thumbnail with your title on them, and a ready-to-paste title, description and tags. Game and mic audio are mixed and the volume is evened out.
- **Upload to YouTube as private** straight from the Library (optional, one-time setup, see below).
- **Import from your own YouTube videos:** download just the time ranges you need from your own streams, even right after a stream ends while YouTube still says "processing".

| Crop to fill | Your Shorts library |
|---|---|
| ![Crop to fill with the crop box](docs/crop-to-fill.png) | ![Library with a finished Short](docs/library.png) |

## Download (Windows)

1. Download **RookieClip-win64.zip** from the [latest release](../../releases/latest).
2. Unzip it anywhere, for example in `Documents`.
3. Double-click **RookieClip.exe**. Your browser opens RookieClip by itself. Keep the black RookieClip window open while you use it, and close it to quit.

No Python or other installs needed. Windows may say *"Windows protected your PC"* the first time, because the app is not code-signed: click **More info**, then **Run anyway**.

- Your Shorts are saved in `Videos\RookieClip Shorts`.
- Settings and cache are in `%LOCALAPPDATA%\RookieClip`. Open it with **Open settings folder** in the YouTube panel. `config.json` holds your folders, default description footer and tags.

## Upload to YouTube as private (optional)

Click **Connect YouTube** at the top right. The panel walks you through it:

<img src="docs/youtube-connect.png" alt="Connect YouTube panel" width="440">

1. On [console.cloud.google.com](https://console.cloud.google.com/), create a project (free).
2. APIs & Services › Library: enable **YouTube Data API v3**.
3. OAuth consent screen: User type **External**, and add your own Google account under **Test users**.
4. Credentials › Create credentials › OAuth client ID › **Desktop app**. Download the JSON.
5. Pick that file in the panel. Your first upload opens a Google sign-in page in your browser.

Each user connects their own Google project, so RookieClip can only upload to your own channel, and your keys stay on your PC.

Good to know:
- New Google projects can only upload as **private**. Make the video public in YouTube Studio afterwards (one click).
- While the consent screen is in Testing mode, the sign-in expires about every 7 days. You just sign in again on the next upload.
- The free daily API quota allows about 6 uploads a day.
- Thumbnails aren't set through the API. Set them in YouTube Studio (they're in the Short's folder).

You can always skip all this and drag `video.mp4` into YouTube Studio.

## OBS tips

- **Replay Buffer:** Settings › Output › Replay Buffer, and set a hotkey. Press it after a great play and OBS saves the last 30-60 seconds. Those clips show up in RookieClip right away.
- **Mic on its own track** makes Suggest highlights much better. Settings › Output › Recording: tick Audio Tracks 1 and 2. Then Edit › Advanced Audio Properties: Mic/Aux on tracks 1 and 2, Desktop Audio on track 1 only.

More tips are in [studio/README.txt](studio/README.txt).

## Run from source

1. Install Python 3.12.
2. `pip install -r studio/requirements.txt`
3. Double-click `studio/run.bat`, or run `python studio/app.py`, then open http://127.0.0.1:5055

From source, settings and cache stay inside `studio/` and Shorts go in `shorts/`.

## Build the .exe

```
python build.py
```

This creates its own build environment (`.build-venv`), so your normal Python packages aren't touched. The result is `dist/RookieClip-win64.zip`.

## Notes

- Only use the YouTube link import on videos you own. Downloading other people's videos breaks YouTube's terms, and re-uploading their footage can get your channel a copyright strike.
- RookieClip only listens on `127.0.0.1` (your own PC) and can only read the folders you configured.
- Never commit `studio/config/`. It holds your Google `client_secret.json` and sign-in token, and it's in `.gitignore`.

## License

[MIT](LICENSE). The packaged .exe also includes FFmpeg (GPLv3) and other open-source packages; see [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt).
