# My Video Saver

A local Windows app with a browser-based interface for saving video or audio from supported URLs using [yt-dlp](https://github.com/yt-dlp/yt-dlp). Downloads are stored in your Windows Downloads folder under **MyVideoSaver**.

> **Use responsibly:** only download content you own, created yourself, or have explicit permission to save. Respect copyright, platform terms, and local laws. This project does not bypass DRM, paywalls, or access controls.

## Quick start (Windows 10/11)

1. Download and extract the project folder. Keep the files together.
2. Double-click **`start.bat`**.
3. The first-run setup checks for Python 3.10+. If Python is missing and Windows Package Manager (`winget`) is available, it can offer to install Python 3.12.
4. The setup downloads yt-dlp and FFmpeg automatically when they are missing. FFmpeg can be a roughly 100 MB one-time download.
5. The app opens locally in your browser at **http://127.0.0.1:8765**.

No `pip install` or third-party Python packages are required. The app uses Python's standard library.

## Manual setup

If automatic setup is unavailable, install Python 3.10 or newer from https://www.python.org/downloads/windows/ and enable **Add Python to PATH**. Then run `start.bat` again.

The app uses:
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) for supported media extraction and downloads.
- [FFmpeg](https://ffmpeg.org/) for merging separate streams and audio conversion.

## Troubleshooting

- **Python was not found:** install Python 3.10+ from the official Python downloads page, enable **Add Python to PATH**, and reopen `start.bat`.
- **`winget` is unavailable:** install Python manually using the link above.
- **Downloads fail:** retry setup, check your internet connection, and check whether security software quarantined yt-dlp or FFmpeg.
- **A site changes its playback system:** update yt-dlp from its official releases page.
- **Browser cookies cannot be read:** close the selected browser completely and retry. Never share browser cookies or login data.
- **Port 8765 is busy:** close any other running copy and restart the app.

## Privacy

The local server should bind to **127.0.0.1**, making it accessible from the same computer only. Downloads are stored locally. Browser-cookie access uses the selected browser profile and should only be used on your own device for content you are authorised to access.

## Project structure

- `app.py`: local Python server and download orchestration
- `index.html`: browser interface
- `start.bat`: Windows launcher
- `setup.ps1`: first-run dependency detection and setup

## Third-party tools

yt-dlp and FFmpeg are separate third-party projects with their own licences and terms. Review those terms before redistributing their binaries.