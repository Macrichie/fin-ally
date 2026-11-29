$ErrorActionPreference = "Stop"

$ImageName = "finally"
$ContainerName = "finally-app"
$VolumeName = "finally-data"
$Port = 8000

$ProjectDir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)

# Parse flags
$Build = $false
foreach ($arg in $args) {
    if ($arg -eq "--build") { $Build = $true }
}

# Build if image doesn't exist or --build flag passed
$imageExists = docker image inspect $ImageName 2>$null
if ($Build -or -not $imageExists) {
    Write-Host "Building Docker image..."
    docker build -t $ImageName $ProjectDir
    if ($LASTEXITCODE -ne 0) { exit 1 }
}

# Stop existing container if running
$running = docker ps -q -f "name=$ContainerName" 2>$null
if ($running) {
    Write-Host "Stopping existing container..."
    docker stop $ContainerName 2>$null | Out-Null
    docker rm $ContainerName 2>$null | Out-Null
} else {
    $exists = docker ps -aq -f "name=$ContainerName" 2>$null
    if ($exists) {
        docker rm $ContainerName 2>$null | Out-Null
    }
}

# Run container
Write-Host "Starting FinAlly..."
docker run -d `
    --name $ContainerName `
    -p "${Port}:${Port}" `
    -v "${VolumeName}:/app/db" `
    --env-file "$ProjectDir\.env" `
    $ImageName

if ($LASTEXITCODE -ne 0) { exit 1 }

Write-Host ""
Write-Host "FinAlly is running at http://localhost:$Port"
Write-Host "To stop: .\scripts\stop_windows.ps1"

# Open browser
Start-Process "http://localhost:$Port" -ErrorAction SilentlyContinue
