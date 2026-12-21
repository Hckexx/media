"""
My Video Saver - a small local web UI for yt-dlp.
Run it, and it opens http://127.0.0.1:8765 in your browser.
Use it only for videos you own or have permission to download.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import threading
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = 8765
OUT_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "MyVideoSaver")
os.makedirs(OUT_DIR, exist_ok=True)
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def find_ytdlp():
    local = os.path.join(HERE, "yt-dlp.exe")
    if os.path.isfile(local):
        return local
    return shutil.which("yt-dlp") or shutil.which("yt-dlp.exe")


def find_ffmpeg_dir():
    for pattern in (os.path.join(HERE, "ffmpeg*", "bin"), os.path.join(HERE, "ffmpeg*"), HERE):
        for directory in glob.glob(pattern):
            if os.path.exists(os.path.join(directory, "ffmpeg.exe")) or os.path.exists(os.path.join(directory, "ffmpeg")):
                return directory
    path = shutil.which("ffmpeg")
    return os.path.dirname(path) if path else None


YTDLP = find_ytdlp()
FFMPEG_DIR = find_ffmpeg_dir()
JOBS = {}


def cookie_args(browser):
    return ["--cookies-from-browser", browser] if browser in ("chrome", "edge", "firefox", "brave") else []


def run_info(url, browser=""):
    if not url:
        raise ValueError("Paste a video link first.")
    cmd = [YTDLP, "-J", "--no-playlist", "--no-warnings", "--color", "never"] + cookie_args(browser) + [url]
    result = subprocess.run(
        cmd, capture_output=True, text=True, encoding="utf-8",
        errors="replace", creationflags=NOWIN, timeout=90
    )
    if result.returncode != 0:
        message = (result.stderr.strip().splitlines() or ["Could not read that link."])[-1]
        raise RuntimeError(message.replace("ERROR: ", ""))
    data = json.loads(result.stdout)
    heights = sorted({
        item["height"] for item in data.get("formats", [])
        if item.get("height") and item.get("vcodec") not in (None, "none")
    }, reverse=True)
    return {
        "title": data.get("title"),
        "uploader": data.get("uploader"),
        "duration": data.get("duration"),
        "thumbnail": data.get("thumbnail"),
        "heights": heights,
        "extractor": data.get("extractor_key", ""),
    }


def build_cmd(url, kind, quality, fmt, browser=""):
    if not url:
        raise ValueError("Paste a video link first.")
    if kind not in ("video", "audio"):
        raise ValueError("Choose video or audio.")
    allowed = {"video": ("mp4", "webm", "mkv"), "audio": ("mp3", "m4a", "opus", "wav")}
    if fmt not in allowed[kind]:
        raise ValueError("That output format is not supported.")
    command = [
        YTDLP, "--no-playlist", "--newline", "--progress", "--color", "never", "--no-warnings",
        "-o", os.path.join(OUT_DIR, "%(title).150s.%(ext)s"),
        "--progress-template",
        "download:PROG|%(progress._percent_str)s|%(progress._speed_str)s|%(progress._eta_str)s",
        "--print", "after_move:FILE|%(filepath)s"
    ]
    if FFMPEG_DIR:
        command += ["--ffmpeg-location", FFMPEG_DIR]
    command += cookie_args(browser)
    if kind == "audio":
        command += ["-f", "ba/b", "-x", "--audio-format", fmt]
        if fmt in ("mp3", "m4a") and quality != "best":
            command += ["--audio-quality", quality + "K"]
        else:
            command += ["--audio-quality", "0"]
    else:
        height = "" if quality == "best" else f"[height<={int(quality)}]"
        command += ["-f", f"bv*{height}+ba/b{height}", "--merge-output-format", fmt]
        if fmt == "mp4":
            command += ["-S", "vcodec:h264,res,acodec:m4a"]
    command.append(url)
    return command


def run_job(job_id, command):
    job = JOBS[job_id]
    try:
        process = subprocess.Popen(
            command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            encoding="utf-8", errors="replace", creationflags=NOWIN
        )
        last_error = ""
        for raw_line in process.stdout:
            line = raw_line.strip()
            if line.startswith("PROG|"):
                _, percent, speed, eta = (line.split("|") + ["", "", ""])[:4]
                try:
                    job["percent"] = float(percent.strip().rstrip("%"))
                except ValueError:
                    pass
                job["speed"], job["eta"] = speed.strip(), eta.strip()
            elif line.startswith("FILE|"):
                job["file"] = line[5:]
            elif line.startswith(("[Merger]", "[ExtractAudio]", "[VideoConvertor]")):
                job["stage"] = "Converting…"
            elif line.startswith("ERROR"):
                last_error = line.replace("ERROR: ", "")
        process.wait()
        if process.returncode == 0:
            job.update(status="done", percent=100.0, stage="Done")
        else:
            job.update(status="error", error=last_error or "Download failed. Check the link and yt-dlp version.")
    except Exception as error:
        job.update(status="error", error=str(error))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/api/progress"):
            job_id = self.path.split("id=")[-1]
            return self.send_json(JOBS.get(job_id, {"status": "error", "error": "Unknown job"}))
        if self.path == "/api/status":
            return self.send_json({"ytdlp": bool(YTDLP), "ffmpeg": bool(FFMPEG_DIR), "outdir": OUT_DIR})
        if self.path not in ("/", "/index.html"):
            return self.send_json({"error": "Not found"}, 404)
        page = os.path.join(HERE, "index.html")
        with open(page, "rb") as stream:
            body = stream.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or b"{}")
            if not YTDLP:
                return self.send_json({"error": "yt-dlp.exe is missing. Run start.bat to install it."}, 500)
            if self.path == "/api/info":
                return self.send_json(run_info(str(data.get("url", "")).strip(), data.get("browser", "")))
            if self.path == "/api/download":
                command = build_cmd(
                    str(data.get("url", "")).strip(), data.get("kind", ""),
                    str(data.get("quality", "best")), data.get("format", ""),
                    data.get("browser", "")
                )
                job_id = uuid.uuid4().hex[:10]
                JOBS[job_id] = {
                    "status": "running", "percent": 0.0, "stage": "Downloading…",
                    "speed": "", "eta": "", "file": "", "error": ""
                }
                threading.Thread(target=run_job, args=(job_id, command), daemon=True).start()
                return self.send_json({"id": job_id})
            if self.path == "/api/open":
                if os.name == "nt":
                    os.startfile(OUT_DIR)
                else:
                    webbrowser.open("file://" + OUT_DIR)
                return self.send_json({"ok": True})
            return self.send_json({"error": "Not found"}, 404)
        except Exception as error:
            return self.send_json({"error": str(error)}, 400)


if __name__ == "__main__":
    print(f"My Video Saver running at http://127.0.0.1:{PORT}")
    print("yt-dlp:", YTDLP or "NOT FOUND", "| ffmpeg:", FFMPEG_DIR or "NOT FOUND")
    print("Saving to:", OUT_DIR)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        sys.exit(f"Port {PORT} is busy. Close the other copy and try again.")
    threading.Timer(0.8, lambda: webbrowser.open(f"http://127.0.0.1:{PORT}")).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
