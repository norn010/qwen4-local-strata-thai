# Stops SearXNG (8888) + DSH Search Adapter (8181) and shuts down WSL2 to reclaim RAM immediately.
param([string]$Distro = 'Ubuntu')

$wslDir = (wsl -d $Distro -- wslpath -a ($PSScriptRoot -replace '\\', '/')).Trim() 2>$null
if ($wslDir) {
    wsl -d $Distro -u root -- bash "$wslDir/stop.sh" 2>$null
}
wsl --shutdown
Write-Host '[SearXNG] Stopped and WSL2 shut down (RAM reclaimed).'
