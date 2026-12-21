$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path

function Find-Python {
    if (Get-Command py.exe -ErrorAction SilentlyContinue) {
        try {
            & py.exe -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)" 2>$null
            if ($LASTEXITCODE -eq 0) { return 'py.exe' }
        } catch {}
    }
    $wherePython = & where.exe python.exe 2>$null
    foreach ($candidate in $wherePython) {
        if ($candidate -notmatch '\\WindowsApps\\' -and (Test-Path $candidate)) {
            try {
                & $candidate -c "import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)" 2>$null
                if ($LASTEXITCODE -eq 0) { return $candidate }
            } catch {}
        }
    }
    $base = Join-Path $env:LOCALAPPDATA 'Programs\Python'
    if (Test-Path $base) {
        $candidate = Get-ChildItem $base -Directory -Filter 'Python3*' |
            Sort-Object Name -Descending |
            ForEach-Object { Join-Path $_.FullName 'python.exe' } |
            Where-Object { Test-Path $_ } |
            Select-Object -First 1
        if ($candidate) { return $candidate }
    }
    return $null
}

Write-Host ''
Write-Host '  MY VIDEO SAVER | First-run setup' -ForegroundColor Cyan
Write-Host '  --------------------------------' -ForegroundColor DarkCyan

$Python = Find-Python
if (-not $Python) {
    Write-Host 'Python 3.10+ was not found. It is required to run the local app.' -ForegroundColor Yellow
    if (Get-Command winget.exe -ErrorAction SilentlyContinue) {
        $Answer = Read-Host 'Install Python 3.12 automatically with Windows Package Manager? (Y/n)'
        if ($Answer -and $Answer -notmatch '^(y|yes)$') {
            Write-Host 'Install Python from https://www.python.org/downloads/windows/ and run start.bat again.' -ForegroundColor Yellow
            Start-Process 'https://www.python.org/downloads/windows/'
            exit 1
        }
        Write-Host 'Installing Python 3.12. This may take a few minutes...' -ForegroundColor Cyan
        & winget.exe install --id Python.Python.3.12 --exact --scope user --accept-package-agreements --accept-source-agreements
        if ($LASTEXITCODE -ne 0) {
            Write-Host 'Automatic Python installation did not complete. Install it manually and retry.' -ForegroundColor Red
            Start-Process 'https://www.python.org/downloads/windows/'
            exit 1
        }
        $env:Path = "$env:LOCALAPPDATA\Programs\Python\Python312;$env:LOCALAPPDATA\Programs\Python\Python312\Scripts;$env:LOCALAPPDATA\Programs\Python\Launcher;$env:Path"
        $Python = Find-Python
    } else {
        Write-Host 'winget is unavailable. Install Python 3.10+ from https://www.python.org/downloads/windows/ and enable Add Python to PATH.' -ForegroundColor Red
        Start-Process 'https://www.python.org/downloads/windows/'
        exit 1
    }
}
if (-not $Python) {
    Write-Host 'Python was installed but Windows cannot see it yet. Restart Windows, then run start.bat again.' -ForegroundColor Red
    exit 1
}
Write-Host "Python ready: $Python" -ForegroundColor Green

$YtDlp = Join-Path $Root 'yt-dlp.exe'
if (-not (Test-Path $YtDlp)) {
    Write-Host 'Downloading yt-dlp...' -ForegroundColor Cyan
    Invoke-WebRequest -Uri 'https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe' -OutFile $YtDlp
}

$FfmpegDir = Get-ChildItem $Root -Directory -Filter 'ffmpeg*' |
    Where-Object { Test-Path (Join-Path $_.FullName 'bin\ffmpeg.exe') } |
    Select-Object -First 1
if (-not $FfmpegDir) {
    Write-Host 'Downloading FFmpeg (one-time download, around 100 MB)...' -ForegroundColor Cyan
    $TempZip = Join-Path $env:TEMP 'mvs-ffmpeg-essentials.zip'
    $TempDir = Join-Path $env:TEMP ('mvs-ffmpeg-' + [guid]::NewGuid().ToString('N'))
    try {
        Invoke-WebRequest -Uri 'https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip' -OutFile $TempZip
        Expand-Archive -LiteralPath $TempZip -DestinationPath $TempDir -Force
        $Extracted = Get-ChildItem $TempDir -Directory |
            Where-Object { Test-Path (Join-Path $_.FullName 'bin\ffmpeg.exe') } |
            Select-Object -First 1
        if (-not $Extracted) { throw 'The downloaded FFmpeg archive did not contain ffmpeg.exe.' }
        $Destination = Join-Path $Root $Extracted.Name
        Move-Item -LiteralPath $Extracted.FullName -Destination $Destination
    } finally {
        if (Test-Path $TempZip) { Remove-Item $TempZip -Force -ErrorAction SilentlyContinue }
        if (Test-Path $TempDir) { Remove-Item $TempDir -Recurse -Force -ErrorAction SilentlyContinue }
    }
}

if (-not (Test-Path $YtDlp)) { throw 'yt-dlp download did not complete.' }
$FfmpegDir = Get-ChildItem $Root -Directory -Filter 'ffmpeg*' |
    Where-Object { Test-Path (Join-Path $_.FullName 'bin\ffmpeg.exe') } |
    Select-Object -First 1
if (-not $FfmpegDir) { throw 'FFmpeg setup did not complete.' }
Write-Host 'All required tools are ready. Starting My Video Saver...' -ForegroundColor Green
