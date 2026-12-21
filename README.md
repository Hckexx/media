# My Video Saver

A Windows-first local app with a neon cyberpunk browser interface for saving video or audio from URLs supported by [yt-dlp](https://github.com/yt-dlp/yt-dlp). It runs on your computer and saves downloads to **%USERPROFILE%\\Downloads\\MyVideoSaver**.

> **Use responsibly:** download only content you own, created yourself, or have permission to save. Respect copyright, privacy, platform terms, and local laws. This app does not bypass DRM, paywalls, or access controls.

## Quick start

**Windows 10/11**

1. Open the repository and choose **Code → Download ZIP**.
2. Extract the ZIP to a normal folder (not inside the ZIP preview).
3. Open the extracted `media-main` folder.
4. Double-click **`start.bat`**.
5. On first launch, the setup checks for Python 3.10+. If it is missing and `winget` is available, it offers to install Python 3.12.
6. Setup downloads the current yt-dlp Windows executable and an FFmpeg essentials build. FFmpeg is a one-time download of roughly 100 MB.
7. The browser opens the local app at **http://127.0.0.1:8765**.
8. Paste a supported URL, press **Fetch**, choose video or audio, quality and format, then press **Download**.

No pip packages are required. The app uses Python's standard library. Keep `app.py`, `index.html`, `start.bat`, and `setup.ps1` in the same folder.

## What it includes

- Video and audio-only download modes
- Available video quality selection
- MP4, WebM and MKV video output
- MP3, M4A, Opus and WAV audio output
- Metadata and thumbnail preview
- Live download progress, speed and ETA
- Optional browser-cookie support for your own authorised sessions
- Local output folder and no hosted backend

## Requirements and setup notes

- Windows 10 or 11
- Python 3.10 or newer
- Internet access on first setup to download yt-dlp and FFmpeg
- Windows Package Manager (`winget`) for automatic Python installation when Python is absent

If automatic Python installation is unavailable, install Python manually from https://www.python.org/downloads/windows/. During installation, enable **Add Python to PATH**, then run `start.bat` again. The launcher deliberately ignores the Microsoft Store's placeholder `python.exe` alias.

## Using browser login

Some supported sites require an authenticated browser session for content you are allowed to access. Choose Firefox, Edge, Chrome or Brave in **Browser Login** after signing in to that site in the selected browser.

- Close the browser completely if yt-dlp reports that its cookie database is locked.
- Cookies are sensitive session credentials. Never share browser profiles, cookie files, or logs containing private account data.
- Use this feature only with your own account and for content you are authorised to access. Do not use it to evade access restrictions.

## Troubleshooting

| Problem | What to do |
| --- | --- |
| Python was not found / Microsoft Store opens | Install Python 3.10+ from the official Python website, enable **Add Python to PATH**, reopen the terminal and run `start.bat`. |
| `winget` is unavailable | Install Python manually from https://www.python.org/downloads/windows/. |
| yt-dlp download fails | Check your connection and rerun `start.bat`. Security software may quarantine newly downloaded executables. |
| FFmpeg setup fails | Rerun `start.bat`; make sure the connection is stable and there is enough disk space. |
| Browser cookies cannot be read | Close the selected browser completely and retry. |
| A site extraction fails | Update yt-dlp by deleting `yt-dlp.exe` and rerunning `start.bat`. Site changes can temporarily break extraction. |
| Port 8765 is busy | Close the other running copy of My Video Saver and start it again. |
| Browser does not open | Start the app again and manually visit http://127.0.0.1:8765. |

## Developer run

With Python 3.10+ and yt-dlp/FFmpeg available in the project folder:

```powershell
py -3 app.py
```

Then visit http://127.0.0.1:8765.

## Project structure

```text
media/
├── app.py          # Local Python HTTP server and yt-dlp integration
├── index.html      # Cyberpunk browser interface
├── start.bat       # One-click Windows launcher
├── setup.ps1       # Python, yt-dlp and FFmpeg first-run setup
├── README.md       # Setup and troubleshooting guide
└── .gitignore      # Excludes downloaded tools and local files
```

The yt-dlp and FFmpeg executables are intentionally not committed. The setup script downloads them separately from their upstream distribution sources.

## Privacy and architecture

The Python server binds to **127.0.0.1:8765**, so it is intended to be accessed only from the same computer. Downloaded files are stored locally in the user's Downloads folder. This is not a hosted download service, and GitHub Pages cannot run its Python backend or launch yt-dlp.

## Third-party tools and licences

- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [FFmpeg](https://ffmpeg.org/)
- [FFmpeg Windows builds by gyan.dev](https://www.gyan.dev/ffmpeg/builds/)

These tools have their own licences and distribution terms. Review them before redistributing their binaries. This repository does not bundle their executables.

## Disclaimer

Provided for educational and personal use. Availability depends on the upstream yt-dlp project and the target website. The user is responsible for ensuring that each download is lawful and permitted.
