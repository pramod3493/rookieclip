"""RookieClip: local web app that turns OBS recordings into YouTube Shorts.

Run: python app.py  ->  http://127.0.0.1:5055
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from flask import Flask, abort, jsonify, request, send_file, send_from_directory
from PIL import Image, ImageDraw, ImageFont

FROZEN = getattr(sys, "frozen", False)  # running as the packaged RookieClip.exe
# APP: the program's own files (static/). DATA: settings, cache and downloads.
# From source both are this folder, as before. The .exe keeps its data in %LOCALAPPDATA%\RookieClip.
APP = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
BASE = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "RookieClip" if FROZEN else APP
BASE.mkdir(parents=True, exist_ok=True)
CONFIG_DIR = BASE / "config"
WORK = BASE / "work"
DEFAULT_OUTPUT = Path.home() / "Videos" / "RookieClip Shorts" if FROZEN else BASE.parent / "shorts"
PORT = int(os.environ.get("ROOKIECLIP_PORT", 5055))
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
VIDEO_EXT = {".mp4", ".mkv", ".mov", ".flv", ".ts", ".webm", ".m4v"}
BROWSER_OK = {".mp4", ".webm", ".m4v"}
FONT = "C:/Windows/Fonts/ariblk.ttf"
POPEN_FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)

app = Flask(__name__, static_folder=None)


# ------------------------------------------------------------------ config
def detect_obs_folders():
    found = set()
    profiles = Path(os.environ.get("APPDATA", "")) / "obs-studio" / "basic" / "profiles"
    for ini in profiles.glob("*/basic.ini"):
        text = ini.read_text(errors="ignore")
        for m in re.finditer(r"^(?:RecFilePath|FilePath)=(.+)$", text, re.M):
            p = Path(m.group(1).strip())
            if p.is_dir():
                found.add(str(p))
    return sorted(found)


def load_config():
    CONFIG_DIR.mkdir(exist_ok=True)
    f = CONFIG_DIR / "config.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    folders = detect_obs_folders() or [str(Path.home() / "Videos")]
    cfg = {
        "source_folders": folders,
        "output_root": str(DEFAULT_OUTPUT),
        "description_footer": "#Shorts #Gaming",
        "default_tags": "gaming shorts, gameplay",
        "made_for_kids": False,
    }
    save_config(cfg)
    return cfg


def save_config(cfg):
    (CONFIG_DIR / "config.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")


CFG = load_config()
WORK.mkdir(exist_ok=True)
IMPORTS = BASE / "imports"
IMPORTS.mkdir(exist_ok=True)
BIN = BASE / "bin"


def ffmpeg_dir():
    # yt-dlp looks for a binary literally named ffmpeg.exe
    BIN.mkdir(exist_ok=True)
    target = BIN / "ffmpeg.exe"
    if not target.exists():
        import shutil
        shutil.copy2(FFMPEG, target)
    if str(BIN) not in os.environ["PATH"]:
        os.environ["PATH"] = str(BIN) + os.pathsep + os.environ["PATH"]
    return str(BIN)


ffmpeg_dir()


def source_dirs():
    return CFG["source_folders"] + [str(IMPORTS)]


def roots():
    return [Path(p).resolve() for p in source_dirs() + [CFG["output_root"], str(WORK)] if p]


def allowed(path):
    try:
        p = Path(path).resolve()
    except OSError:
        return False
    return any(p == r or r in p.parents for r in roots())


def need_allowed(path):
    if not path or not allowed(path):
        abort(403, "Path is outside the configured folders")
    return Path(path).resolve()


@app.before_request
def guard():
    # Local-only app: reject DNS-rebinding and cross-site writes.
    host = request.host.split(":")[0]
    if host not in ("127.0.0.1", "localhost"):
        abort(403)
    if request.method == "POST" and not request.is_json:
        abort(415)


# -------------------------------------------------------------------- jobs
JOBS = {}
EXPORT_LOCK = threading.Semaphore(1)


def start_job(fn, *args, lock=None):
    jid = uuid.uuid4().hex[:8]
    job = {"status": "running", "progress": 0.0, "message": "", "result": None}
    JOBS[jid] = job

    def run():
        try:
            if lock:
                job["message"] = "Waiting for another export..."
                lock.acquire()
                job["message"] = ""
            try:
                job["result"] = fn(job, *args)
            finally:
                if lock:
                    lock.release()
            job["progress"] = 1.0
            job["status"] = "done"
        except Exception as e:  # surfaced to the UI
            job["status"] = "error"
            job["message"] = re.sub(r"\x1b\[[0-9;]*m", "", str(e))

    threading.Thread(target=run, daemon=True).start()
    return jid


@app.get("/api/job/<jid>")
def job_status(jid):
    return jsonify(JOBS.get(jid) or abort(404))


# ------------------------------------------------------------------ ffmpeg
def run_ffmpeg(args, job=None, total=None):
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-progress", "pipe:1", "-nostats"] + args
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                         encoding="utf-8", errors="replace", creationflags=POPEN_FLAGS)
    err = []
    t = threading.Thread(target=lambda: err.append(p.stderr.read()), daemon=True)
    t.start()
    for line in p.stdout:
        if job is not None and total and line.startswith("out_time_ms="):
            try:
                job["progress"] = min(0.98, int(line.split("=")[1]) / 1e6 / total)
            except ValueError:
                pass
    p.wait()
    t.join()
    if p.returncode:
        raise RuntimeError("ffmpeg failed: " + "".join(err)[-500:])


_probe_cache = {}


def probe(path):
    key = (str(path), Path(path).stat().st_mtime)
    if key in _probe_cache:
        return _probe_cache[key]
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", creationflags=POPEN_FLAGS)
    s = r.stderr
    d = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", s)
    dur = int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]) if d else 0.0
    wh = re.search(r"Video:.*?, (\d{2,5})x(\d{2,5})[ ,\[]", s)
    info = {
        "duration": dur,
        "width": int(wh[1]) if wh else 0,
        "height": int(wh[2]) if wh else 0,
        "audio_tracks": len(re.findall(r"Stream #\d+:\d+.*?: Audio:", s)),
    }
    _probe_cache[key] = info
    return info


# ----------------------------------------------------------------- sources
@app.get("/")
def index():
    return send_from_directory(APP / "static", "index.html")


@app.get("/logo.png")
def logo():
    return send_from_directory(APP / "static", "logo.png")


@app.get("/favicon.png")
def favicon():
    return send_from_directory(APP / "static", "favicon.png")


@app.get("/api/config")
def get_config():
    return jsonify(
        source_folders=CFG["source_folders"], output_root=CFG["output_root"],
        description_footer=CFG["description_footer"], default_tags=CFG["default_tags"],
        youtube_ready=(CONFIG_DIR / "client_secret.json").exists(),
        youtube_signed_in=(CONFIG_DIR / "token.json").exists(),
    )


@app.post("/api/youtube/connect")
def youtube_connect():
    """Save the client_secret.json the user picked (their own Google Cloud 'Desktop app' OAuth client)."""
    text = (request.json or {}).get("json", "")
    try:
        data = json.loads(text)
    except (TypeError, ValueError):
        return jsonify(error="That file isn't valid JSON."), 400
    client = data.get("installed") if isinstance(data, dict) else None
    if not isinstance(client, dict) or not client.get("client_id") or not client.get("client_secret"):
        kind = "a Web application" if isinstance(data, dict) and "web" in data else "an OAuth client"
        return jsonify(error=f"This isn't a Desktop app client file (looks like {kind}). "
                             "In Google Cloud, create an OAuth client ID of type 'Desktop app' and download its JSON."), 400
    CONFIG_DIR.mkdir(exist_ok=True)
    (CONFIG_DIR / "client_secret.json").write_text(json.dumps(data), encoding="utf-8")
    (CONFIG_DIR / "token.json").unlink(missing_ok=True)   # a new client needs a fresh sign-in
    return jsonify(ok=True)


@app.post("/api/youtube/disconnect")
def youtube_disconnect():
    for f in ("token.json", "client_secret.json"):
        (CONFIG_DIR / f).unlink(missing_ok=True)
    return jsonify(ok=True)


@app.post("/api/config/open")
def open_config_folder():
    CONFIG_DIR.mkdir(exist_ok=True)
    os.startfile(CONFIG_DIR)
    return jsonify(ok=True)


@app.post("/api/config/add_folder")
def add_folder():
    p = (request.json or {}).get("path", "").strip().strip('"')
    if not p or not Path(p).is_dir():
        return jsonify(error="That folder doesn't exist"), 400
    if p not in CFG["source_folders"]:
        CFG["source_folders"].append(p)
        save_config(CFG)
    return jsonify(ok=True)


def scan_sources():
    items = []
    for folder in source_dirs():
        try:
            for e in os.scandir(folder):
                if e.is_file() and Path(e.name).suffix.lower() in VIDEO_EXT:
                    st = e.stat()
                    items.append({"path": str(Path(e.path).resolve()), "name": e.name, "size": st.st_size,
                                  "mtime": st.st_mtime})
        except OSError:
            pass
    return items


def is_import(path):
    return Path(path).resolve().parent == IMPORTS.resolve()


def used_sources():
    """Recording file names that already have a Short made from them."""
    out, names = Path(CFG["output_root"]), set()
    for d in out.iterdir() if out.exists() else []:
        src = parse_meta(d).get("SOURCE", "") if d.is_dir() else ""
        if " @ " in src:
            names.add(src.rsplit(" @ ", 1)[0])
    return names


def hidden_set():
    return set(CFG.setdefault("hidden", []))


@app.get("/api/sources")
def sources():
    items, hidden, used = scan_sources(), hidden_set(), used_sources()
    # forget hidden entries whose files are gone
    present = {i["path"] for i in items}
    if hidden - present:
        CFG["hidden"] = sorted(hidden & present)
        save_config(CFG)
        hidden &= present
    visible = [dict(i, imported=is_import(i["path"]), used=i["name"] in used)
               for i in items if i["path"] not in hidden]
    visible.sort(key=lambda x: -x["mtime"])
    return jsonify(items=visible[:200], hidden=len(hidden))


def delete_file(p):
    try:
        Path(p).unlink(missing_ok=True)
        return True
    except OSError:  # e.g. still open in the player
        return False


@app.post("/api/sources/remove")
def source_remove():
    """Downloaded YouTube clips are deleted; OBS recordings are only hidden (never deleted)."""
    p = need_allowed((request.json or {}).get("path"))
    if is_import(p):
        if not delete_file(p):
            return jsonify(error="Couldn't delete it (file in use). Try again in a moment."), 409
        return jsonify(deleted=True)
    CFG["hidden"] = sorted(hidden_set() | {str(p)})
    save_config(CFG)
    return jsonify(hidden=True)


def clear_cache():
    import shutil
    for sub in ("proxy", "highlights"):
        shutil.rmtree(WORK / sub, ignore_errors=True)


@app.post("/api/sources/clear")
def source_clear():
    what = (request.json or {}).get("what")
    items = scan_sources()
    failed = sum(not delete_file(i["path"]) for i in items if is_import(i["path"]))
    hidden = 0
    if what == "all":
        obs = {i["path"] for i in items if not is_import(i["path"])}
        hidden = len(obs - hidden_set())
        CFG["hidden"] = sorted(hidden_set() | obs)
        save_config(CFG)
        clear_cache()
    return jsonify(ok=True, failed=failed, hidden=hidden)


@app.post("/api/sources/unhide")
def source_unhide():
    CFG["hidden"] = []
    save_config(CFG)
    return jsonify(ok=True)


@app.get("/api/file")
def serve_file():
    p = need_allowed(request.args.get("path"))
    if not p.is_file():
        abort(404)
    return send_file(p, conditional=True)


@app.get("/api/probe")
def api_probe():
    return jsonify(probe(need_allowed(request.args.get("path"))))


def do_prepare(job, src):
    src = Path(src)
    key = hashlib.md5(f"{src}{src.stat().st_mtime}{src.stat().st_size}".encode()).hexdigest()[:12]
    out = WORK / "proxy" / f"{key}.mp4"
    out.parent.mkdir(exist_ok=True)
    if out.exists():
        return str(out)
    tmp = out.with_suffix(".part.mp4")
    run_ffmpeg(["-i", str(src), "-map", "0:v:0", "-map", "0:a:0?", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                "-movflags", "+faststart", str(tmp)], job, probe(src)["duration"])
    tmp.replace(out)
    return str(out)


@app.post("/api/prepare")
def prepare():
    src = need_allowed((request.json or {}).get("path"))
    if src.suffix.lower() in BROWSER_OK:
        return jsonify(ready=True, play_path=str(src))
    return jsonify(job=start_job(do_prepare, str(src)))


# ------------------------------------------------------- YouTube import
def parse_time(t):
    parts = t.strip().split(":")
    if not parts or len(parts) > 3 or not all(re.fullmatch(r"\d+(\.\d+)?", p) for p in parts):
        raise ValueError(f"Bad time '{t}'. Use e.g. 12:34 or 1:02:03")
    return sum(float(p) * 60 ** i for i, p in enumerate(reversed(parts)))


def parse_ranges(text):
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        m = re.fullmatch(r"([\d:.]+)\s*(?:-|–|to)\s*([\d:.]+)", line)
        if not m:
            raise ValueError(f"Can't read '{line}'. Use start-end, e.g. 12:34-13:10")
        s, e = parse_time(m[1]), parse_time(m[2])
        if e - s < 1 or e - s > 600:
            raise ValueError(f"'{line}': a range must be 1 s to 10 min")
        out.append((s, e))
    if not out or len(out) > 10:
        raise ValueError("Add 1 to 10 time ranges, one per line")
    return out


def media_start(path):
    """Time of the first frame in a file, in seconds."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True, creationflags=POPEN_FLAGS)
    m = re.search(rb"Duration: .*?start: (-?[\d.]+)", r.stderr)
    return float(m[1]) if m else 0.0


def import_post_live(job, meta, ranges):
    """Cut ranges out of a stream that ended but is still processing on YouTube.

    Such a stream is only offered as a long list of short pieces (about 5 s each) that keep their time in the stream.
    So fetch just the pieces around each range and cut them exactly.
    """
    import tempfile
    from concurrent.futures import ThreadPoolExecutor, as_completed
    import yt_dlp
    from yt_dlp.networking import Request
    from yt_dlp.utils import sanitize_filename

    formats = [f for f in meta.get("formats") or [] if f.get("fragments")]
    # short side, so a vertical 1080x1920 stream counts as 1080p too
    size = lambda f: min(f.get("height") or 0, f.get("width") or 0)
    videos = [f for f in formats if f.get("vcodec") not in (None, "none") and size(f) <= 1080]
    audios = [f for f in formats if f.get("vcodec") == "none" and f.get("ext") == "m4a"]
    if not videos or not audios:
        raise RuntimeError("This stream just ended and YouTube isn't offering its video yet. Try again in a few minutes, "
                           "or use your local OBS recording.")
    video = max(videos, key=lambda f: (size(f), f["vcodec"].startswith("avc1"), f.get("tbr") or 0))
    audio = max(audios, key=lambda f: f.get("tbr") or 0)
    total = meta.get("duration")
    for s, e in ranges:
        if total and e > total + 1:
            raise RuntimeError(f"The stream is only {int(total // 3600)}:{int(total % 3600 // 60):02}:{int(total % 60):02} "
                               "long. Check your time ranges.")

    saved = []
    with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True}) as ydl, \
            tempfile.TemporaryDirectory(dir=WORK, prefix="live-") as tmp:

        def fetch(fmt, n):
            path = Path(tmp) / f"{fmt['format_id']}-{n}"
            if not path.exists():
                for attempt in range(4):
                    try:
                        data = ydl.urlopen(Request(fmt["fragments"][n]["url"], headers=fmt.get("http_headers") or {})).read()
                        break
                    except Exception:
                        if attempt == 3:
                            raise
                        time.sleep(1 + attempt)
                part = path.with_suffix(".part")
                part.write_bytes(data)
                part.replace(path)
            return path

        def pieces(fmt, s, e):
            """Numbers of the pieces that cover s to e."""
            step, last = fmt.get("target_duration") or 5, len(fmt["fragments"]) - 1
            first = min(max(int(s / step), 0), last)
            for _ in range(8):      # pieces aren't all the same length, so check the real time and step back if needed
                late = media_start(fetch(fmt, first)) - s
                if late <= 0 or first == 0:
                    break
                first = max(0, first - max(1, int(late / step)))
            end = min(first + int((e - s) / step) + 2, last)
            while end < last and media_start(fetch(fmt, end)) < e:
                end += 1
            return range(first, end + 1)

        for i, (s, e) in enumerate(ranges):
            job["message"] = f"Downloading clip {i + 1}/{len(ranges)} (stream still processing on YouTube)..."
            plan = [(fmt, pieces(fmt, s, e)) for fmt in (video, audio)]
            with ThreadPoolExecutor(6) as pool:
                todo = [pool.submit(fetch, fmt, n) for fmt, numbers in plan for n in numbers]
                for k, f in enumerate(as_completed(todo), 1):
                    f.result()
                    job["progress"] = min(0.98, (i + 0.8 * k / len(todo)) / len(ranges))
            inputs = []
            for fmt, numbers in plan:
                joined = Path(tmp) / f"clip{i}-{fmt['format_id']}.mp4"
                with open(joined, "wb") as out:
                    for n in numbers:
                        out.write(fetch(fmt, n).read_bytes())
                # seek_timestamp: -ss means the time in the stream, not in this file
                inputs += ["-seek_timestamp", "1", "-ss", f"{s:.3f}", "-t", f"{e - s:.3f}", "-i", str(joined)]
            job["message"] = f"Cutting clip {i + 1}/{len(ranges)}..."
            name = sanitize_filename(meta.get("title") or "stream")[:50].strip()
            target = IMPORTS / f"{name} [{meta['id']}] {int(s)}-{int(e)}.mp4"
            r = subprocess.run([FFMPEG, "-y", "-v", "error", *inputs, "-map", "0:v:0", "-map", "1:a:0",
                                "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
                                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(target)],
                               capture_output=True, creationflags=POPEN_FLAGS)
            if r.returncode:
                target.unlink(missing_ok=True)
                raise RuntimeError("Couldn't cut the clip: " + r.stderr.decode(errors="replace")[-300:])
            saved.append(str(target))
            for f in Path(tmp).iterdir():
                f.unlink()
    return saved


def do_import(job, url, ranges):
    import yt_dlp
    from yt_dlp.utils import download_range_func

    saved = []
    with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "noplaylist": True}) as probe_ydl:
        meta = probe_ydl.extract_info(url, download=False)
    status = meta.get("live_status")
    if status in ("is_live", "is_upcoming"):
        raise RuntimeError("This stream is still live (or hasn't started). Clip it after it ends, or use your OBS recording.")
    if status == "post_live":
        # Just ended: YouTube can take hours to make the normal video, but the stream's own pieces are already there.
        return import_post_live(job, meta, ranges)
    for i, (s, e) in enumerate(ranges):
        tag = f"{int(s)}-{int(e)}"

        def hook(d, i=i):
            if d.get("total_bytes") or d.get("total_bytes_estimate"):
                frac = d["downloaded_bytes"] / (d.get("total_bytes") or d["total_bytes_estimate"])
                job["progress"] = min(0.98, (i + frac) / len(ranges))

        opts = {
            "outtmpl": str(IMPORTS / f"%(title).50B [%(id)s] {tag}.%(ext)s"),
            "download_ranges": download_range_func(None, [(s, e)]),
            "force_keyframes_at_cuts": True,
            "format": "bv*[height<=1080][vcodec^=avc1]+ba[ext=m4a]/bv*[height<=1080]+ba/b[height<=1080]/b",
            "merge_output_format": "mp4",
            "ffmpeg_location": ffmpeg_dir(),
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
            "restrictfilenames": False,
            "progress_hooks": [hook],
        }
        job["message"] = f"Downloading clip {i + 1}/{len(ranges)}..."
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            saved.append(ydl.prepare_filename(info))
    return saved


@app.post("/api/import_url")
def import_url():
    d = request.json or {}
    url = (d.get("url") or "").strip()
    if not d.get("own"):
        return jsonify(error="Please confirm this is your own video."), 400
    if not re.match(r"^https?://((www|m)\.)?(youtube\.com|youtu\.be)/", url):
        return jsonify(error="Paste a youtube.com or youtu.be link"), 400
    try:
        ranges = parse_ranges(d.get("ranges", ""))
    except ValueError as e:
        return jsonify(error=str(e)), 400
    return jsonify(job=start_job(do_import, url, ranges))


# -------------------------------------------------------------- highlights
def track_rms(path, track):
    """Loudness of one audio track, one value per second (8 kHz mono is plenty for this)."""
    r = subprocess.run([FFMPEG, "-v", "error", "-i", str(path), "-map", f"0:a:{track}", "-vn", "-ac", "1", "-ar", "8000",
                        "-f", "s16le", "-"], capture_output=True, creationflags=POPEN_FLAGS)
    a = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768
    n = len(a) // 8000
    return np.sqrt((a[:n * 8000].reshape(n, 8000) ** 2).mean(axis=1)) if n else np.zeros(0)


def quiet_mask(rms):
    """Seconds that are (near) silent: a mic track is mostly this, game audio almost never is."""
    return rms < max(0.003, 0.15 * float(np.percentile(rms, 95)))


def find_mic(levels):
    """Index of the mic-only track, or None. config.json "mic_track" (1 = OBS track 1) overrides; 0 turns it off."""
    want = CFG.get("mic_track")
    if want is not None:
        i = int(want) - 1
        return i if 0 <= i < len(levels) and len(levels[i]) else None
    if len(levels) < 2:
        return None
    quiet = [quiet_mask(r).mean() if len(r) and np.percentile(r, 95) > 0.002 else -1 for r in levels]
    best = int(np.argmax(quiet))
    others = max((q for i, q in enumerate(quiet) if i != best), default=-1)
    return best if quiet[best] >= 0.25 and quiet[best] - others >= 0.15 else None


def do_highlights(path):
    key = f"v2|{path}|{Path(path).stat().st_mtime}|{CFG.get('mic_track')}"
    cache = WORK / "highlights" / (hashlib.md5(key.encode()).hexdigest()[:12] + ".json")
    if cache.exists():
        return json.loads(cache.read_text())
    tracks = max(1, probe(path)["audio_tracks"])
    levels = [track_rms(path, t) for t in range(tracks)]
    mic = find_mic(levels)
    game = 0
    if mic is not None:
        # game loudness: of the other tracks, the one that follows your voice least (a game-only track beats the
        # full mix, which also contains your mic)
        def voice_overlap(t):
            a, b = levels[t], levels[mic]
            k = min(len(a), len(b))
            return np.corrcoef(a[:k], b[:k])[0, 1] if k > 2 and a[:k].std() > 0 else 1.0
        game = min((t for t in range(tracks) if t != mic and len(levels[t])), key=voice_overlap, default=0)
    rms = levels[game]
    if len(rms) < 10:
        return []
    n = len(rms)
    smooth = np.convolve(rms, np.ones(3) / 3, mode="same")
    game_score = smooth / (np.median(smooth) + 1e-6)

    mic_score = None
    if mic is not None and len(levels[mic]) >= 10:
        m = levels[mic][:n]
        voiced = m[~quiet_mask(m)]
        if len(voiced) >= 10:   # need some normal talking to compare against
            ms = np.convolve(m, np.ones(3) / 3, mode="same")
            mic_score = np.zeros(n)
            mic_score[:len(ms)] = ms / (np.median(voiced) + 1e-6)

    if mic_score is None:       # single track or no clear mic: loudness only, as before
        score, lead = game_score, np.zeros(n, dtype=bool)
    else:
        # your reactions (yelling, laughing louder than normal talk) count fully, game noise alone counts less,
        # and a reaction right on top of a loud game moment is the best clip of all
        score = np.maximum(mic_score, 0.6 * game_score) + 0.5 * ((mic_score >= 1.5) & (game_score >= 1.5))
        lead = mic_score >= 0.6 * game_score

    picks = []
    for i in np.argsort(-score):
        if score[i] < 1.8:
            break
        t = max(0, int(i) - 2) if lead[i] else int(i)   # a reaction comes just after the play
        if all(abs(t - p["time"]) > 45 for p in picks):
            picks.append({"time": t, "score": round(float(score[i]), 1)})
        if len(picks) >= 12:
            break
    picks.sort(key=lambda p: p["time"])
    cache.parent.mkdir(exist_ok=True)
    cache.write_text(json.dumps(picks))
    return picks


@app.get("/api/highlights")
def highlights():
    return jsonify(do_highlights(need_allowed(request.args.get("path"))))


# ------------------------------------------------------------ metadata io
META_KEYS = ["TITLE", "DESCRIPTION", "TAGS", "PINNED COMMENT", "FACT CHECK BEFORE POSTING", "VIDEO", "THUMBNAILS", "SOURCE"]


def parse_meta(folder):
    f = Path(folder) / "metadata.txt"
    sections, cur = {}, None
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^([A-Z][A-Z ]+):\s*(.*)$", line)
            if m and m[1] in META_KEYS:
                cur = m[1]
                sections[cur] = [m[2]] if m[2] else []
            elif cur:
                sections[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in sections.items()}


def write_meta(folder, sections):
    order = [k for k in META_KEYS if k in sections]
    text = "\n\n".join(f"{k}:\n{sections[k]}" for k in order if sections[k] != "") + "\n"
    (Path(folder) / "metadata.txt").write_text(text, encoding="utf-8")


def next_folder(title):
    out = Path(CFG["output_root"])
    out.mkdir(parents=True, exist_ok=True)
    nums = [int(m[1]) for d in out.iterdir() if (m := re.match(r"^(\d+)-", d.name))]
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:40] or "clip"
    folder = out / f"{max(nums, default=0) + 1:02d}-{slug}"
    folder.mkdir()
    return folder


# --------------------------------------------------------------- thumbnail
def wrap(draw, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and draw.textlength(t, font=font) > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + [cur]


def stamp_title(img, title, top_frac=0.12):
    W, H = img.size
    d = ImageDraw.Draw(img)
    size = int(H * (0.075 if H > W else 0.14))
    while True:
        font = ImageFont.truetype(FONT, size)
        lines = wrap(d, title.upper(), font, W * 0.92)
        if len(lines) <= 3 or size < 30:
            break
        size = int(size * 0.9)
    y = H * top_frac
    for i, line in enumerate(lines):
        d.text((W / 2, y + i * size * 1.15), line, font=font, anchor="mt",
               fill=(255, 214, 0) if i == 0 else "white", stroke_width=max(4, size // 9), stroke_fill=(22, 20, 40))
    return img


def frame_to_png(src, t, out, vf):
    run_ffmpeg(["-ss", f"{max(t, 0):.3f}", "-i", str(src), "-frames:v", "1", "-vf", vf, str(out)])


# ------------------------------------------------------------------ export
def build_filter(mode, pan, tracks):
    if mode == "fill":
        v = (f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,"
             f"crop=1080:1920:x=(iw-1080)*{pan:.3f}:y=(ih-1920)/2,setsar=1[v]")
    elif mode == "blur":
        v = ("[0:v]split=2[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
             "boxblur=30:5,eq=brightness=-0.1[bg];[b]scale=1080:1920:force_original_aspect_ratio=decrease[fg];"
             "[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[v]")
    else:
        v = "[0:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1[v]"
    if tracks == 0:
        return v, False
    if tracks > 1:
        ins = "".join(f"[0:a:{i}]" for i in range(tracks))
        a = f"{ins}amix=inputs={tracks}:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    else:
        a = "[0:a:0]loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    return v + ";" + a, True


def do_export(job, d):
    src = Path(d["path"])
    start, end = float(d["start"]), float(d["end"])
    dur = end - start
    if dur < 1:
        raise ValueError("Clip must be at least 1 second")
    title = (d.get("title") or "Untitled clip").strip()
    info = probe(src)
    mode = d.get("mode", "blur")
    graph, has_audio = build_filter(mode, float(d.get("pan", 0.5)), info["audio_tracks"])
    folder = next_folder(title)
    video = folder / "video.mp4"
    args = ["-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(src), "-filter_complex", graph, "-map", "[v]"]
    if has_audio:
        args += ["-map", "[a]", "-c:a", "aac", "-b:a", "160k"]
    args += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(video)]
    job["message"] = "Rendering video..."
    run_ffmpeg(args, job, dur)

    job["message"] = "Making thumbnails..."
    tt = float(d.get("thumb_time") or (start + dur / 2)) - start
    tt = min(max(tt, 0), dur - 0.1)
    tmp = folder / "_t.png"
    if mode != "landscape":
        frame_to_png(video, tt, tmp, "scale=1080:1920")
        stamp_title(Image.open(tmp).convert("RGB"), title).save(folder / "thumbnail_vertical.png")
    frame_to_png(src, start + tt, tmp, "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720")
    stamp_title(Image.open(tmp).convert("RGB"), title, top_frac=0.08).save(folder / "thumbnail_landscape.png")
    tmp.unlink()

    footer = CFG.get("description_footer", "")
    desc = (d.get("description") or "").strip()
    write_meta(folder, {
        "VIDEO": f"video.mp4 ({dur:.0f} s)",
        "TITLE": title,
        "DESCRIPTION": desc if footer in desc else (desc + "\n\n" + footer).strip(),
        "TAGS": d.get("tags") or CFG.get("default_tags", ""),
        "SOURCE": f"{src.name} @ {start:.1f}s - {end:.1f}s",
    })
    return str(folder)


@app.post("/api/export")
def export():
    d = request.json or {}
    need_allowed(d.get("path"))
    return jsonify(job=start_job(do_export, d, lock=EXPORT_LOCK))


# ----------------------------------------------------------------- library
def read_published(folder):
    f = Path(folder) / "published.json"
    return json.loads(f.read_text()) if f.exists() else None


@app.get("/api/library")
def library():
    out = Path(CFG["output_root"])
    items = []
    for d in sorted(out.iterdir()) if out.exists() else []:
        if not d.is_dir():
            continue
        m = parse_meta(d)
        thumb = next((d / n for n in ("thumbnail_vertical.png", "thumbnail_landscape.png") if (d / n).exists()), None)
        items.append({
            "folder": str(d), "name": d.name, "title": m.get("TITLE", ""), "description": m.get("DESCRIPTION", ""),
            "tags": m.get("TAGS", ""), "has_video": (d / "video.mp4").exists(),
            "video": str(d / "video.mp4"), "thumb": str(thumb) if thumb else None, "published": read_published(d),
        })
    return jsonify(items)


@app.post("/api/library/save")
def library_save():
    d = request.json or {}
    folder = need_allowed(d.get("folder"))
    sections = parse_meta(folder)
    sections.update(TITLE=d.get("title", ""), DESCRIPTION=d.get("description", ""), TAGS=d.get("tags", ""))
    write_meta(folder, sections)
    return jsonify(ok=True)


@app.post("/api/library/delete")
def library_delete():
    import shutil
    folder = need_allowed((request.json or {}).get("folder"))
    if folder.parent != Path(CFG["output_root"]).resolve() or not folder.is_dir():
        abort(403)
    try:
        shutil.rmtree(folder)
    except OSError:
        return jsonify(error="Couldn't delete it (a file is open somewhere). Close it and try again."), 409
    return jsonify(ok=True)


@app.post("/api/library/open")
def library_open():
    os.startfile(need_allowed((request.json or {}).get("folder")))
    return jsonify(ok=True)


def do_upload(job, folder, privacy):
    import yt
    folder = Path(folder)
    m = parse_meta(folder)
    tags = [t.strip() for t in m.get("TAGS", "").split(",") if t.strip()]
    job["message"] = "Signing in / uploading..."
    vid = yt.upload(CONFIG_DIR, folder / "video.mp4", m.get("TITLE", folder.name), m.get("DESCRIPTION", ""), tags,
                    privacy, CFG.get("made_for_kids", False), lambda p: job.update(progress=min(0.98, p)))
    info = {"id": vid, "privacy": privacy, "url": f"https://youtu.be/{vid}", "time": time.strftime("%Y-%m-%d %H:%M")}
    (folder / "published.json").write_text(json.dumps(info))
    return info


@app.post("/api/library/upload")
def library_upload():
    d = request.json or {}
    folder = need_allowed(d.get("folder"))
    if read_published(folder):
        return jsonify(error="Already uploaded"), 400
    if not (CONFIG_DIR / "client_secret.json").exists():
        return jsonify(error="YouTube isn't connected yet. Click 'YouTube' at the top right to set it up."), 400
    privacy = d.get("privacy") if d.get("privacy") in ("private", "unlisted", "public") else "private"
    return jsonify(job=start_job(do_upload, str(folder), privacy))


def already_running():
    import socket
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", PORT)) == 0


if __name__ == "__main__":
    url = f"http://127.0.0.1:{PORT}"
    if FROZEN:
        import webbrowser
        if already_running():   # double-clicked again: just show the open app
            webbrowser.open(url)
            sys.exit(0)
        print(f"RookieClip is running at {url}\nYour browser opens by itself. Close this window to quit RookieClip.\n")
        print(f"Settings and cache: {BASE}\nShorts are saved in: {CFG['output_root']}\n")
        import logging
        import flask.cli
        logging.getLogger("werkzeug").setLevel(logging.ERROR)   # hide request logs and the dev-server warning
        flask.cli.show_server_banner = lambda *a, **k: None
        if not os.environ.get("ROOKIECLIP_NO_BROWSER"):
            threading.Timer(1.0, webbrowser.open, (url,)).start()
    else:
        print(f"RookieClip -> {url}")
    app.run(host="127.0.0.1", port=PORT, threaded=True)
