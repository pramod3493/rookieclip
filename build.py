"""Build RookieClip.exe (Windows) into dist/RookieClip-win64.zip.

Run:  python build.py
Uses its own virtual environment (.build-venv), so your normal Python packages are not touched.
"""
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STUDIO = ROOT / "studio"
VENV = ROOT / ".build-venv"
PY = VENV / "Scripts" / "python.exe"
DIST = ROOT / "dist"
BUILD = ROOT / "build"


def run(*args):
    print(">", " ".join(str(a) for a in args), flush=True)
    subprocess.run([str(a) for a in args], check=True)


def main():
    if not PY.exists():
        venv.create(VENV, with_pip=True)
    run(PY, "-m", "pip", "install", "-q", "--upgrade", "pip")
    run(PY, "-m", "pip", "install", "-q", "-r", STUDIO / "requirements.txt", "pyinstaller")
    run(PY, "-m", "pip", "install", "-q", "--upgrade", "yt-dlp")   # YouTube changes often, so ship the newest one

    # Windows icon from the app logo
    BUILD.mkdir(exist_ok=True)
    ico = BUILD / "rookieclip.ico"
    run(PY, "-c", "import sys; from PIL import Image; Image.open(sys.argv[1]).convert('RGBA')"
        ".save(sys.argv[2], sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])",
        STUDIO / "static" / "logo.png", ico)

    run(PY, "-m", "PyInstaller", "--noconfirm", "--clean", "--onedir", "--console",
        "--name", "RookieClip", "--icon", ico,
        "--distpath", DIST, "--workpath", BUILD / "pyinstaller", "--specpath", BUILD,
        "--paths", STUDIO,
        "--add-data", f"{STUDIO / 'static'};static",
        "--hidden-import", "yt",
        "--collect-all", "imageio_ffmpeg",      # the bundled ffmpeg.exe
        "--collect-data", "googleapiclient",    # YouTube API description used for uploads
        STUDIO / "app.py")

    app_dir = DIST / "RookieClip"
    # googleapiclient ships ~600 API descriptions (over 100 MB); uploads only need YouTube's
    docs = app_dir / "_internal" / "googleapiclient" / "discovery_cache" / "documents"
    for f in docs.glob("*.json"):
        if f.name != "youtube.v3.json":
            f.unlink()
    for f in ("LICENSE", "THIRD-PARTY-NOTICES.txt"):
        shutil.copy2(ROOT / f, app_dir / f)
    (app_dir / "START HERE.txt").write_text(
        "RookieClip\r\n==========\r\n\r\n"
        "Double-click RookieClip.exe. Your browser opens RookieClip by itself.\r\n"
        "Keep the black RookieClip window open while you use it. Close it to quit.\r\n\r\n"
        "Windows may say \"Windows protected your PC\" the first time, because the app is not code-signed.\r\n"
        "Click \"More info\" and then \"Run anyway\".\r\n\r\n"
        "Your Shorts are saved in:   Videos\\RookieClip Shorts\r\n"
        "Settings and cache are in:  %LOCALAPPDATA%\\RookieClip  (\"Open settings folder\" in the YouTube panel)\r\n\r\n"
        "Upload to YouTube (optional): click \"Connect YouTube\" at the top right of the app and follow the steps.\r\n",
        encoding="utf-8")

    zip_base = DIST / "RookieClip-win64"
    shutil.make_archive(str(zip_base), "zip", DIST, "RookieClip")
    print(f"\nDone: {zip_base}.zip")


if __name__ == "__main__":
    sys.exit(main())
