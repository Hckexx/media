"""
My Video Saver - a small local web UI for yt-dlp.
Run it, and it opens http://127.0.0.1:8765 in your browser.
Put this file in the same folder as yt-dlp.exe (and the ffmpeg folder).
Use it for videos you own or have permission to download.
"""
import glob, json, os, shutil, subprocess, sys, threading, uuid, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = 8765
OUT_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "MyVideoSaver")
os.makedirs(OUT_DIR, exist_ok=True)
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def find_ytdlp():
    local = os.path.join(HERE, "yt-dlp.exe")
    if os.path.exists(local):
        return local
    return shutil.which("yt-dlp") or shutil.which("yt-dlp.exe")


def find_ffmpeg_dir():
    for pattern in (os.path.join(HERE, "ffmpeg*", "bin"), os.path.join(HERE, "ffmpeg*"), HERE):
        for d in glob.glob(pattern):
            if os.path.exists(os.path.join(d, "ffmpeg.exe")) or os.path.exists(os.path.join(d, "ffmpeg")):
                return d
    p = shutil.which("ffmpeg")
    return os.path.dirname(p) if p else None


YTDLP = find_ytdlp()
FFMPEG_DIR = find_ffmpeg_dir()
JOBS = {}


def cookie_args(browser):
    return ["--cookies-from-browser", browser] if browser in ("chrome", "edge", "firefox", "brave") else []


def run_info(url, browser=""):
    cmd = [YTDLP, "-J", "--no-playlist", "--no-warnings", "--color", "never"] + cookie_args(browser) + [url]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", creationflags=NOWIN, timeout=60)
    if p.returncode != 0:
        msg = (p.stderr.strip().splitlines() or ["Could not read that link."])[-1]
        raise RuntimeError(msg.replace("ERROR: ", ""))
    d = json.loads(p.stdout)
    heights = sorted({f["height"] for f in d.get("formats", [])
                      if f.get("height") and f.get("vcodec") not in (None, "none")}, reverse=True)
    return {
        "title": d.get("title"), "uploader": d.get("uploader"),
        "duration": d.get("duration"), "thumbnail": d.get("thumbnail"),
        "heights": heights,
        "extractor": d.get("extractor_key", ""),
    }


def build_cmd(url, kind, quality, fmt, browser=""):
    cmd = [YTDLP, "--no-playlist", "--newline", "--progress", "--color", "never", "--no-warnings",
           "-o", os.path.join(OUT_DIR, "%(title).150s.%(ext)s"),
           "--progress-template", "download:PROG|%(progress._percent_str)s|%(progress._speed_str)s|%(progress._eta_str)s",
           "--print", "after_move:FILE|%(filepath)s"]
    if FFMPEG_DIR:
        cmd += ["--ffmpeg-location", FFMPEG_DIR]
    cmd += cookie_args(browser)
    if kind == "audio":
        cmd += ["-f", "ba/b", "-x", "--audio-format", fmt]
        if fmt in ("mp3", "m4a") and quality != "best":
            cmd += ["--audio-quality", quality + "K"]
        else:
            cmd += ["--audio-quality", "0"]
    else:
        h = "" if quality == "best" else f"[height<={int(quality)}]"
        cmd += ["-f", f"bv*{h}+ba/b{h}", "--merge-output-format", fmt]
        if fmt == "mp4":
            cmd += ["-S", "vcodec:h264,res,acodec:m4a"]
    cmd.append(url)
    return cmd


def run_job(job_id, cmd):
    job = JOBS[job_id]
    try:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             encoding="utf-8", errors="replace", creationflags=NOWIN)
        last_err = ""
        for line in p.stdout:
            line = line.strip()
            if line.startswith("PROG|"):
                _, pct, speed, eta = (line.split("|") + ["", "", ""])[:4]
                try:
                    job["percent"] = float(pct.strip().rstrip("%"))
                except ValueError:
                    pass
                job["speed"], job["eta"] = speed.strip(), eta.strip()
            elif line.startswith("FILE|"):
                job["file"] = line[5:]
            elif line.startswith("[Merger]") or line.startswith("[ExtractAudio]") or line.startswith("[VideoConvertor]"):
                job["stage"] = "Converting…"
            elif line.startswith("ERROR"):
                last_err = line.replace("ERROR: ", "")
        p.wait()
        if p.returncode == 0:
            job.update(status="done", percent=100.0, stage="Done")
        else:
            job.update(status="error", error=last_err or "Download failed.")
    except Exception as e:  # noqa
        job.update(status="error", error=str(e))


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_json(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path.startswith("/api/progress"):
            jid = self.path.split("id=")[-1]
            return self.send_json(JOBS.get(jid, {"status": "error", "error": "Unknown job"}))
        if self.path == "/api/status":
            return self.send_json({"ytdlp": bool(YTDLP), "ffmpeg": bool(FFMPEG_DIR), "outdir": OUT_DIR})
        page = os.path.join(HERE, "index.html")
        with open(page, "rb") as f:
            b = f.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(n) or b"{}")
        if not YTDLP:
            return self.send_json({"error": "yt-dlp.exe not found. Put it next to app.py."}, 500)
        try:
            if self.path == "/api/info":
                return self.send_json(run_info(data["url"].strip(), data.get("browser", "")))
            if self.path == "/api/download":
                jid = uuid.uuid4().hex[:10]
                JOBS[jid] = {"status": "running", "percent": 0.0, "stage": "Downloading…",
                             "speed": "", "eta": "", "file": "", "error": ""}
                cmd = build_cmd(data["url"].strip(), data["kind"], str(data["quality"]), data["format"], data.get("browser", ""))
                threading.Thread(target=run_job, args=(jid, cmd), daemon=True).start()
                return self.send_json({"id": jid})
            if self.path == "/api/open":
                if os.name == "nt":
                    os.startfile(OUT_DIR)
                return self.send_json({"ok": True})
        except Exception as e:  # noqa
            return self.send_json({"error": str(e)}, 400)
        self.send_json({"error": "Not found"}, 404)


if __name__ == "__main__":
    print(f"My Video Saver running at http://127.0.0.1:{PORT}")
    print("yt-dlp:", YTDLP or "NOT FOUND", "| ffmpeg:", FFMPEG_DIR or "NOT FOUND")
    print("Saving to:", OUT_DIR)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    except OSError:
        sys.exit(f"Port {PORT} is busy. Close the other copy and try again.")
    threading.Timer(0.8, lambda: webbrowser.open(f"http://127.0.0.1:{PORT}")).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
