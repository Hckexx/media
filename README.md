# My Video Saver

A lightweight, Windows-first desktop utility with a local browser interface for saving video or audio from supported URLs using [yt-dlp](https://github.com/yt-dlp/yt-dlp).

Paste a link, inspect the available media, choose video or audio, select quality and format, then download it to a dedicated folder in your Windows Downloads directory.

> **Use responsibly:** only download content you own, created yourself, or have explicit permission to save. Respect copyright, platform terms, and local laws. This project does not bypass DRM, paywalls, or access controls.

## Preview

The interface uses a neon cyberpunk-inspired design with:
- Animated terminal-style startup text and background effects
- Link metadata and thumbnail preview
- Video and audio-only modes
- Quality and output-format selection
- Live download progress, speed, and ETA
- Optional browser-cookie support for content you are authorised to access

## Requirements

- Windows 10 or Windows 11
- Python 3.9 or newer
- [yt-dlp](https://github.com/yt-dlp/yt-dlp/releases/latest) (standalone Windows executable)
- [FFmpeg](https://www.gyan.dev/ffmpeg/builds/) (recommended; required for merging separate video/audio streams and audio conversion)

No Python packages are required. The application uses Python's standard library.

## Quick start

1. Download or clone this repository.
2. Download the latest **yt-dlp.exe** release and place it beside `app.py`.
3. Download an FFmpeg Windows build. Extract it and place its `bin` folder (containing `ffmpeg.exe` and `ffprobe.exe`) in the project folder. The included app also detects common `ffmpeg-*` folder layouts.
4. Make sure Python is installed and available on PATH.
5. Double-click `start.bat`, or run:

   ```powershell
   python app.py
   ```

6. Your browser should open automatically at:

   ```
   http://127.0.0.1:8765
   ```

7. Paste a supported URL, select **Fetch**, choose the output options, and start the download.

Downloaded files are saved to:

```
%USERPROFILE%\Downloads\MyVideoSaver
```

## Browser login / cookies

Some sites require an authenticated browser session for content you are allowed to access. Select the browser in the **Browser Login** field.

- Sign in to the relevant website in that browser first.
- Close the browser completely if yt-dlp reports that its cookie database is locked.
- Firefox may be more reliable on some Windows setups.
- Cookies are sensitive session credentials. Do not share browser profiles, cookie files, logs, or screenshots containing private account information.

Only use this feature for your own account and content you are authorised to access. Do not use it to evade restrictions.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| `yt-dlp.exe not found` | Place `yt-dlp.exe` in the same folder as `app.py`, or install yt-dlp so it is available on PATH. |
| FFmpeg warning | Place FFmpeg's `bin` folder beside the app, or add FFmpeg to PATH. |
| Browser does not open | Open `http://127.0.0.1:8765` manually after starting the app. |
| Port 8765 is busy | Close the other running copy of the app, then restart it. |
| Site extraction fails | Update yt-dlp to its latest release. Site changes can temporarily break extraction. |
| Browser cookies cannot be read | Close the selected browser completely and retry, or use a public URL that does not require login. |
| Audio conversion / video merging fails | Confirm FFmpeg and ffprobe are installed and detected. |

## Project structure

```text
my-video-saver/
├── app.py          # Local Python HTTP server and yt-dlp integration
├── index.html      # Frontend interface
├── start.bat       # Windows launcher
├── .gitignore
└── README.md
```

The yt-dlp and FFmpeg executables are intentionally not committed to this repository. Install them separately from their official distribution sources.

## How it works

1. The Python server listens only on `127.0.0.1:8765`.
2. The frontend sends a URL to the local `/api/info` endpoint.
3. The server invokes yt-dlp to retrieve metadata and available video heights.
4. The selected options are passed to yt-dlp for a download job.
5. The frontend polls the local progress endpoint and displays progress.
6. Files are written to the user's `Downloads/MyVideoSaver` directory.

This is a local application, not a hosted download service. GitHub Pages cannot run its Python backend or launch yt-dlp.

## Updating dependencies

- Update yt-dlp by replacing `yt-dlp.exe` with the latest release from the official [yt-dlp releases page](https://github.com/yt-dlp/yt-dlp/releases).
- Update FFmpeg using a trusted Windows build provider such as [gyan.dev](https://www.gyan.dev/ffmpeg/builds/).

Review the licences and distribution terms of third-party tools before redistributing them.

## Disclaimer

This project is provided for educational and personal use. The author is not responsible for misuse, copyright infringement, account restrictions, or violations of third-party platform terms. Availability and extraction support depend on the upstream yt-dlp project and the target website.

## Credits

- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [FFmpeg](https://ffmpeg.org/)
