# RookieClip: video guide

Everything for the "how I turn OBS recordings into YouTube Shorts" video: what the tool does, how to set up, the full talking script, and the upload details.

---

## 1. What RookieClip is (one paragraph)

RookieClip is a small app that runs only on your own PC. It finds your OBS recordings, lets you mark a clip (or jump to loud moments), and exports a vertical YouTube Short with a thumbnail and a ready-to-paste title, description and tags. Everything stays on your computer. It uses no AI: the highlight finder only measures audio volume.

## 2. What it does (feature list)

| Feature | What it does | Honest limits |
|---|---|---|
| **Recordings list** | Shows your OBS videos, newest first. Auto-detects the OBS folder, or you add one. | Works with mp4, mkv, mov, flv, ts, webm. |
| **Preview** | Plays the recording in the browser. MKV files get a one-time preview copy. | First open of an MKV takes a moment. |
| **Mark a clip** | Keys **I** (start) and **O** (end), or type times. Preview plays only the selected part. | Shorts under 3 min qualify; the tool warns above 60 s. |
| **Suggest highlights** | Finds the loudest moments (up to 12, 45 s apart). Click one to set a 30 s clip around it. | Volume only: it can pick loud but boring moments and miss quiet great plays. Reads the first audio track. |
| **Formats** | *Game fit + blurred bg* (whole screen visible), *Crop to fill* (zoomed, with a crop-position slider), *Landscape 16:9*. | |
| **Audio** | If the recording has several tracks (game, mic, Discord) they are mixed together automatically and the volume is evened out. | |
| **Create Short** | Saves a numbered folder in `shorts\` with `video.mp4`, vertical and landscape thumbnails (your title on a frame), and `metadata.txt`. | Thumbnails need to be set by hand in YouTube. |
| **Library tab** | Lists all your Shorts. Edit title, description, tags. Play, open the folder, upload. | |
| **Import from YouTube link** | Downloads only the time ranges you type from a video link, then treats them like recordings. | **Your own videos only.** See section 8. Won't work on a stream that is still live or still processing. |
| **Upload from the app** | Uploads the Short to YouTube as private. | Needs a one-time Google setup (section 6). Optional. You can always drag the file into YouTube Studio. |

## 3. Setup before recording the video

### Tool
1. Double-click `studio\run.bat`. A browser opens at `http://127.0.0.1:5055`.
2. Paste your OBS recording folder into **Add OBS folder** and click **Add**.
3. Check at least one recording appears in the list.

### OBS (for recording the screen)
- Display Capture of the full screen (Window Capture on a browser can show black).
- Mic: headset mic, level peaking about half-way on the meter.
- Output 1920x1080, 30 fps. MKV is crash-safe.
- Tip for your own gameplay: turn on **Replay Buffer** (Settings > Output) with a hotkey. Press it after a great play and OBS saves the last 30-60 s as a clip.

### Before you press record
- Close other tabs and chat apps. Turn on Do Not Disturb.
- Hide personal info: do not open `client_secret.json`, `token.json`, or your email.
- Have one real OBS recording ready, with one good moment you remember.
- Have YouTube Studio open in another tab.
- Run through the demo once, so the tool is warm and the MKV preview is already made.

### Optional: iPhone as a face camera (Windows)
Windows cannot use an iPhone camera by itself. You need an app:

| Option | Notes |
|---|---|
| **VDO.Ninja** | Free, nothing to install. Open the link in Safari on the iPhone, add it in OBS as a **Browser source**. Easiest to try first. |
| **Iriun Webcam** | Windows app + iPhone app. Shows up in OBS as a **Video Capture Device**. Has a free tier. |
| **Camo** | Same idea, more settings, free tier plus paid upgrade. |
| **NDI HX Camera** | Paid iPhone app, good quality, needs the NDI plugin in OBS. |

Prices and free limits change, so check each app before installing. Same Wi-Fi for phone and PC. Prop the phone at eye level. A headset mic sounds better than the phone mic. A face camera is optional: a screen recording with your voice is fine.

---

## 4. Talking script (about 8-9 minutes)

Speak naturally. The text in *italics* is what to show on screen. You do not have to read word for word.

### 1. Hook (0:00-0:25)
*Show: one of your finished Shorts playing, then the RookieClip page.*

"This vertical clip came from my Apex stream, and making it took about two minutes. I built a small tool on my own PC to do this, and in this video I'll show you exactly how it works, what it can't do, and how I use it."

### 2. The problem (0:25-0:55)
*Show: an OBS recording folder with long files.*

"I stream Apex Legends with OBS. My recordings are an hour or more. The good moments are in there, but cutting them for Shorts, making them vertical, adding a thumbnail and writing a description is boring work. So I made this: RookieClip."

### 3. What it is (0:55-1:20)
*Show: RookieClip home screen.*

"RookieClip runs only on my computer. Nothing is uploaded anywhere while I use it. It finds my OBS recordings and turns a moment into a Short, with a thumbnail, title, description and tags saved in one folder. And one honest thing: there is no AI in it. I'll show you the one smart-looking feature and exactly how it works."

### 4. Pick a recording (1:20-1:50)
*Show: the Recordings list, click a file, wait for the preview.*

"On the left are my OBS recordings, newest first. It finds my OBS folder on its own, and if yours is somewhere else you paste the path once. I click a recording. If it's an MKV, it makes a quick preview copy the first time, so the browser can play it. After that it's instant. Under the video you can see the resolution, length, and how many audio tracks it has."

### 5. Find the moment (1:50-2:50)
*Show: scrub the video, then click Suggest highlights, then click a chip.*

"If I remember the moment, I just scrub to it. If I don't, I click Suggest highlights. It scans the audio and finds the loudest moments, like fights, kills or me yelling. Each button shows a time and how many times louder than normal it is. Click one, and it jumps there and sets a clip from 15 seconds before to 15 seconds after.

Now, the honest bit: this is not AI and it doesn't watch the video. It only measures volume. So it will sometimes pick something loud and boring, and it can miss a quiet clutch. Use it to jump around a long recording, not to decide what's good. You still choose."

### 6. Trim it (2:50-3:30)
*Show: I and O keys, the time boxes, Preview clip.*

"To fine-tune, I press I at the start and O at the end. Or I type the times in. Preview clip plays just that part. The little number next to it is the length. Shorts can be up to three minutes now, but short and tight tends to work best, so I aim for 20 to 45 seconds."

### 7. Pick the format (3:30-4:30)
*Show: the Format dropdown. Create one example of each if you have time, or show the thumbnails.*

"Gameplay is wide, but Shorts are tall. There are three options.

Game fit keeps the whole screen in the middle and fills the rest with a blurred copy of the video. My health, the map and the kill feed all stay visible.

Crop to fill zooms in so it fills the phone screen. It looks bigger, but you lose the sides, so there's a slider to choose which part to keep. A yellow box on the preview shows what will be kept.

Landscape is for a normal widescreen video.

If my recording has game audio and my mic on separate tracks, they're mixed together automatically and the volume is evened out. I don't have to do anything."

### 8. Title and create (4:30-5:30)
*Show: type a title, description, tags, click Create Short, show the progress bar.*

"Now the title. The hook goes first, because that's what people see. Something like 'Won the match with this R-301 fight'. I can add a short description and tags. My standard footer, with my channel line and hashtags, is added automatically. Then I click Create Short."

*Show: open the folder.*

"A few seconds later I have a new numbered folder. Inside is the video, a vertical thumbnail and a landscape thumbnail made from a frame of the clip with my title on it, and a text file with the title, description and tags, ready to paste."

### 9. The Library (5:30-6:10)
*Show: Library tab.*

"The Library tab lists everything I've made. I can fix a typo in the title, change the description, play the video, or open its folder. Nothing is published yet. It's all still local."

### 10. Importing from my own YouTube video (6:10-7:00)
*Show: left panel, paste your own stream link, type a range, tick the box, Download.*

"Sometimes my OBS file is gone, but the stream is on my channel. For that I can paste a link to my own video, type a time range, like 1:08:50 to 1:09:35, tick the box that says this is my own video, and it downloads just that section. Then it's treated like any other recording.

Two warnings. Only use this on your own videos. Downloading other people's videos breaks YouTube's rules, and re-uploading their footage can get your channel a copyright strike. And it won't work on a stream that just ended and is still processing, since YouTube hasn't finished preparing it. Wait a while and try again."

### 11. Uploading (7:00-7:50)
*Show: YouTube Studio, drag in video.mp4, paste title and description, set the thumbnail.*

"For uploading, the simple way is YouTube Studio. I drag in video.mp4, paste the title, description and tags from the text file, and set the thumbnail from the folder. The tool can also upload for you as private, but it needs a one-time Google setup, and YouTube makes you review before it goes public. So I just do it by hand. It takes about a minute."

*Mention:* "If you upload as a Short, make sure it's vertical and under three minutes."

### 12. Wrap up (7:50-8:30)
*Show: the finished Short in the Library, then your channel.*

"So that's the whole thing. Pick a recording, mark the moment, choose a format, type a hook, and get a Short with its thumbnail and text ready. It's simple, it's on my own PC, and it only uses volume to guess at highlights. If you'd like to see me add things like captions or a face-cam layout, tell me in the comments. Thanks for watching."

---

## 5. Things to say, and things not to say

- **Don't call it AI.** It measures loudness only. Say "it listens for loud moments".
- **Say it's for your own content.** The YouTube link import is for your own streams only.
- **Don't promise a release** unless you really plan to share it. If you do, check the name RookieClip first (search Google, GitHub, USPTO, EUIPO).
- **Be straight about limits:** it can pick boring loud moments, and it needs a one-time Google setup to upload.
- **Disclosure:** your real gameplay and your own voice do not need YouTube's "altered or synthetic content" label.

## 6. Upload from the app (optional, one-time setup, about 10 minutes)

1. console.cloud.google.com: create a project.
2. APIs & Services > Library: enable **YouTube Data API v3**.
3. OAuth consent screen: User type External, add your own Google account as a Test user.
4. Credentials > Create credentials > OAuth client ID > Desktop app.
5. Download the JSON, rename it `client_secret.json`, put it in `studio\config\`.
6. In the Library, click **Upload (private)**. A browser opens once to sign in.

Good to know: new projects can only upload as private, so make it public in YouTube Studio afterwards. In Testing mode the sign-in expires about every 7 days. Daily quota is about 6 uploads. Thumbnails and pinned comments are not set by the API: do them in Studio.

## 7. YouTube details for this video

**Title options (pick one)**
- I Built a Tool That Turns My OBS Streams Into YouTube Shorts
- How I Make Shorts From My Apex Streams in 2 Minutes (Free, On My PC)
- OBS to YouTube Shorts: My Simple Tool for Streamers

**Description**
```
I stream Apex Legends and built a small tool, RookieClip, that turns my OBS recordings into vertical YouTube Shorts with a thumbnail, title, description and tags. It runs only on my PC.

In this video:
0:00 Intro
0:25 The problem
0:55 What RookieClip is
1:20 Picking a recording
1:50 Finding the moment (Suggest highlights)
2:50 Trimming the clip
3:30 Formats: game fit, crop to fill, landscape
4:30 Title and Create Short
5:30 The Library
6:10 Importing from my own YouTube video
7:00 Uploading
7:50 Wrap up

Note: the highlight finder only measures audio volume. There is no AI in the tool. The YouTube link import is for your own videos only.

Subscribe to Respawn Rookie for Apex clips and streams!

#OBS #YouTubeShorts #Streaming
```
*(Adjust the chapter times to match your final cut.)*

**Tags:** obs studio, youtube shorts, make shorts from streams, apex legends, streamer tools, obs recording, vertical video, clip maker, content creation, respawn rookie

**Pinned comment:** "Want captions or a face-cam layout next? Tell me which one 👇"

**Thumbnail idea:** a split image, a wide OBS frame on the left and a vertical Short on the right with an arrow between, and big text "STREAM → SHORT".

## 8. About the YouTube import and the "own video" checkbox

The tool can technically download any public video, but the checkbox is there on purpose. The app can't verify who owns a video. YouTube's terms don't allow downloading videos you don't own, and re-uploading someone else's footage can lead to a copyright claim or strike. Tick it only for your own content.

## 9. Possible follow-up videos
- Adding captions (would use a speech model, which would be the first AI part).
- A face-cam layout, with gameplay on top and your face below.
- A watcher that picks up new OBS replay-buffer clips automatically.
- Batch-making a week of Shorts and scheduling them.
