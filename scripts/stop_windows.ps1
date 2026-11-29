$ErrorActionPreference = "Stop"

$ContainerName = "finally-app"

$running = docker ps -q -f "name=$ContainerName" 2>$null
if ($running) {
    Write-Host "Stopping FinAlly..."
    docker stop $ContainerName 2>$null | Out-Null
    docker rm $ContainerName 2>$null | Out-Null
    Write-Host "Stopped."
} else {
    $exists = docker ps -aq -f "name=$ContainerName" 2>$null
    if ($exists) {
        Write-Host "Removing stopped container..."
        docker rm $ContainerName 2>$null | Out-Null
        Write-Host "Removed."
    } else {
        Write-Host "FinAlly is not running."
    }
}
