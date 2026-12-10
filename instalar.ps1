param(
    [switch]$Teste,
    [switch]$PularSkills,
    [switch]$Drivers
)

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
function Find-Python {
    $launcher = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($launcher) {
        & $launcher.Source -3 -c "import sys; assert sys.version_info >= (3, 10)" 2>$null
        if ($LASTEXITCODE -eq 0) { return @{ Command = $launcher.Source; Arguments = @("-3") } }
    }
    $python = Get-Command python.exe -ErrorAction SilentlyContinue
    if ($python -and $python.Source -notlike "*\WindowsApps\*") {
        & $python.Source -c "import sys; assert sys.version_info >= (3, 10)" 2>$null
        if ($LASTEXITCODE -eq 0) { return @{ Command = $python.Source; Arguments = @() } }
    }
    return $null
}
$python = Find-Python
if (-not $python) {
    if (-not (Get-Command winget.exe -ErrorAction SilentlyContinue)) {
        throw "Install Python 3.10+ from python.org with PATH enabled and retry."
    }
    & winget install --id Python.Python.3.12 --exact --scope user --silent --accept-package-agreements --accept-source-agreements
    if ($LASTEXITCODE -ne 0) { throw "Python installation failed. Install it from python.org and retry." }
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "User") + ";" + [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + $env:Path
    $python = Find-Python
    if (-not $python) { throw "Python was installed but is unavailable in this shell. Restart PowerShell and retry." }
}

$envPath = Join-Path $root ".venv"
if (-not (Test-Path (Join-Path $envPath "Scripts\python.exe"))) {
    & $python.Command @($python.Arguments) -m venv $envPath
    if ($LASTEXITCODE -ne 0) { throw "Could not create the Python virtual environment." }
}
$venvPython = Join-Path $envPath "Scripts\python.exe"
& $venvPython -m pip install -r (Join-Path $root "requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "Python dependency installation failed." }
& $venvPython (Join-Path $root "tools\npu.py") --setup
if ($LASTEXITCODE -ne 0) { Write-Warning "NPU setup failed; the kit can still run on CPU." }

if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue) -or -not (Get-Command ffprobe -ErrorAction SilentlyContinue)) {
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) { throw "FFmpeg and FFprobe are required. Install FFmpeg and add its bin directory to PATH." }
    & winget install --id Gyan.FFmpeg --exact --source winget --accept-package-agreements --accept-source-agreements --disable-interactivity
    if ($LASTEXITCODE -ne 0) { throw "FFmpeg installation failed. Install it manually and retry." }
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "User") + ";" + [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + $env:Path
    $links = Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Links"
    if (Test-Path $links) { $env:Path = "$links;$env:Path" }
    if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue) -or -not (Get-Command ffprobe -ErrorAction SilentlyContinue)) {
        throw "FFmpeg was installed but is not on PATH in this session. Restart PowerShell and retry."
    }
}

$hardwareArgs = @()
if ($Drivers) { $hardwareArgs += "--drivers" }
& $venvPython (Join-Path $root "ferramentas\hardware.py") @hardwareArgs
if ($LASTEXITCODE -ne 0) { Write-Warning "Hardware check or driver settings could not be opened." }

if (-not $PularSkills) {
    $skillsInstaller = Join-Path $root "tools\install_skills.py"
    if (-not (Test-Path $skillsInstaller)) { throw "Missing tools/install_skills.py. Restore the complete repository and retry." }
    & $venvPython $skillsInstaller
    if ($LASTEXITCODE -ne 0) { throw "Skills setup failed. Review the output and retry." }
}

$project = Join-Path $root "projeto-inicial"
foreach ($folder in @("originais", "edicoes", "exportacoes")) {
    New-Item -ItemType Directory -Force -Path (Join-Path $project $folder) | Out-Null
}
$handoff = Join-Path $project "CONTINUAR.md"
if (-not (Test-Path $handoff)) {
    [IO.File]::Copy((Join-Path $root "docs/handoff-template.md"), $handoff, $false)
}
Write-Host "Installed. Project folder: $project"
Write-Host "Follow docs/tutorial.pt-BR.md or docs/tutorial.en.md. Use .venv\Scripts\python.exe for the kit scripts."
Write-Host "Open this folder in Codex, Claude Code, VS Code (Copilot) or Antigravity. Ask: Guide me through my first edit."
Write-Host "Abra esta pasta na sua IA e diga: Me guie na primeira edicao. Guias: README.md / README.pt-BR.md."
if ($Teste) {
    New-Item -ItemType Directory -Force -Path (Join-Path $root "saidas") | Out-Null
    $sample = Join-Path $root ("saidas\teste-" + [Guid]::NewGuid().ToString("N").Substring(0, 8))
    New-Item -ItemType Directory -Path $sample | Out-Null
    $clip = Join-Path $sample "exemplo.mp4"
    & ffmpeg -loglevel error -f lavfi -i "testsrc2=size=360x640:rate=24:duration=4" -f lavfi -i "sine=frequency=440:sample_rate=48000:duration=4" -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest $clip
    if ($LASTEXITCODE -ne 0) { throw "Synthetic media creation failed." }
    & $venvPython (Join-Path $root "ferramentas\preparar_midia.py") $clip (Join-Path $sample "preparado.mp4")
    if ($LASTEXITCODE -ne 0) { throw "Media preparation test failed." }
    & $venvPython (Join-Path $root "ferramentas\validar_srt.py") (Join-Path $root "exemplos\legenda.srt")
    if ($LASTEXITCODE -ne 0) { throw "Subtitle validation test failed." }
    Write-Host "Synthetic test completed in $sample"
}
