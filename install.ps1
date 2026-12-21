$ErrorActionPreference = 'Stop'

$RepoZip = 'https://github.com/Hckexx/media/archive/refs/heads/main.zip'
$InstallDir = Join-Path $env:LOCALAPPDATA 'Programs\MyVideoSaver'
$TempRoot = Join-Path $env:TEMP ('MyVideoSaver-' + [guid]::NewGuid().ToString('N'))
$ZipPath = Join-Path $TempRoot 'media.zip'

function Find-MyVideoSaverPython {
    if (Get-Command py.exe -ErrorAction SilentlyContinue) {
        & py.exe -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)" 2>$null
        if ($LASTEXITCODE -eq 0) { return 'py.exe' }
    }
    $whereResults = & where.exe python.exe 2>$null
    foreach ($candidate in $whereResults) {
        if ($candidate -notmatch '\\WindowsApps\\' -and (Test-Path $candidate)) {
            & $candidate -c "import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)" 2>$null
            if ($LASTEXITCODE -eq 0) { return $candidate }
        }
    }
    $pythonBase = Join-Path $env:LOCALAPPDATA 'Programs\Python'
    if (Test-Path $pythonBase) {
        $candidate = Get-ChildItem $pythonBase -Directory -Filter 'Python3*' |
            Sort-Object Name -Descending |
            ForEach-Object { Join-Path $_.FullName 'python.exe' } |
            Where-Object { Test-Path $_ } |
            Select-Object -First 1
        if ($candidate) { return $candidate }
    }
    return $null
}

try {
    Write-Host ''
    Write-Host '  MY VIDEO SAVER' -ForegroundColor Cyan
    Write-Host '  Downloading and preparing the latest version...' -ForegroundColor DarkCyan

    New-Item -ItemType Directory -Path $TempRoot -Force | Out-Null
    Invoke-WebRequest -Uri $RepoZip -OutFile $ZipPath
    Expand-Archive -LiteralPath $ZipPath -DestinationPath $TempRoot -Force
    $SourceDir = Join-Path $TempRoot 'media-main'
    if (-not (Test-Path (Join-Path $SourceDir 'app.py'))) {
        throw 'The downloaded project archive is missing app.py.'
    }

    New-Item -ItemType Directory -Path $InstallDir -Force | Out-Null
    foreach ($file in @('app.py','index.html','start.bat','setup.ps1','README.md','.gitignore')) {
        Copy-Item -LiteralPath (Join-Path $SourceDir $file) -Destination (Join-Path $InstallDir $file) -Force
    }

    Write-Host 'Project files installed.' -ForegroundColor Green
    Write-Host 'Checking Python, yt-dlp and FFmpeg...' -ForegroundColor Cyan
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $InstallDir 'setup.ps1')
    if ($LASTEXITCODE -ne 0) { throw 'The dependency setup did not finish successfully.' }

    # Create shortcuts so the user can launch the app again without reinstalling.
    $WshShell = New-Object -ComObject WScript.Shell
    $DesktopShortcut = Join-Path ([Environment]::GetFolderPath('Desktop')) 'My Video Saver.lnk'
    $StartMenuDir = Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs\My Video Saver'
    New-Item -ItemType Directory -Path $StartMenuDir -Force | Out-Null

    foreach ($ShortcutPath in @($DesktopShortcut, (Join-Path $StartMenuDir 'My Video Saver.lnk'))) {
        $Shortcut = $WshShell.CreateShortcut($ShortcutPath)
        $Shortcut.TargetPath = Join-Path $InstallDir 'start.bat'
        $Shortcut.WorkingDirectory = $InstallDir
        $Shortcut.Description = 'Launch My Video Saver'
        $Shortcut.IconLocation = "$env:SystemRoot\System32\shell32.dll,165"
        $Shortcut.Save()
    }
    Write-Host 'Desktop and Start Menu shortcuts created.' -ForegroundColor Green

    $Python = Find-MyVideoSaverPython
    if (-not $Python) { throw 'Python 3.10+ is still unavailable. Install it from https://www.python.org/downloads/windows/ and rerun the command.' }

    Write-Host ''
    Write-Host 'Setup complete. Launching My Video Saver...' -ForegroundColor Green
    Write-Host 'Keep this PowerShell window open while using the app.' -ForegroundColor Yellow
    Set-Location $InstallDir
    if ($Python -eq 'py.exe') {
        & py.exe -3 (Join-Path $InstallDir 'app.py')
    } else {
        & $Python (Join-Path $InstallDir 'app.py')
    }
}
catch {
    Write-Host ''
    Write-Host ('My Video Saver could not start: ' + $_.Exception.Message) -ForegroundColor Red
    Write-Host 'Fix the issue shown above, then paste the install command again.' -ForegroundColor Yellow
}
finally {
    if (Test-Path $TempRoot) {
        Remove-Item -LiteralPath $TempRoot -Recurse -Force -ErrorAction SilentlyContinue
    }
}
