# Starts SearXNG (127.0.0.1:8888) and the DeepSeek-Search-API adapter (127.0.0.1:8181) inside WSL, and keeps WSL alive.
# Requires token.txt in this folder (never commit token.txt!) matching User env var SEARXNG_ADAPTER_KEY.
param([string]$Distro = 'Ubuntu')

$tokFile = Join-Path $PSScriptRoot 'token.txt'
if (-not (Test-Path $tokFile)) {
    throw "Missing $tokFile. Create a random token and set matching User env var SEARXNG_ADAPTER_KEY."
}
$tok = (Get-Content $tokFile -Raw).Trim()
$wslDir = (wsl -d $Distro -- wslpath -a ($PSScriptRoot -replace '\\', '/')).Trim()

wsl -d $Distro -u root -- bash "$wslDir/stop.sh"
Start-Process wsl -WindowStyle Hidden -ArgumentList "-d $Distro -u root -- bash -c `"cd /opt/searxng && SEARXNG_SETTINGS_PATH=/etc/searxng/settings.yml exec /opt/searxng-venv/bin/python -m searx.webapp > /tmp/searxng.log 2>&1`""
Start-Process wsl -WindowStyle Hidden -ArgumentList "-d $Distro -u root -- bash -c `"exec python3 '$wslDir/adapter.py' $tok > /tmp/adapter.log 2>&1`""
Start-Process wsl -WindowStyle Hidden -ArgumentList "-d $Distro -u root -- sleep infinity"
