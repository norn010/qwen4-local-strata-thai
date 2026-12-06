# Local Strata GGUF server for Qwen4-35B-A3B Uncensored IQ4_XS
# (--ple-io direct, --prefill 2048, --kv q4_0, --expert-cache 1920, Wisp Thai head + CPU Vision)
# Benchmarked on RTX 4060 Ti 8 GB + 32 GB RAM:
#   Code 44.6 tok/s | Prose 41.6 tok/s | 14k prefill 1,397 tok/s (10.2 s) | Real 63-step agent 39-41 tok/s
# OpenAI + Anthropic API -> http://127.0.0.1:8098/v1
#
# Usage:
#   powershell -File scripts\serve_strata.ps1 [-Port 8098] [-BaseDir D:\AI\qwen4unc] [-Config ...] [-NoSearch]
# Stop:
#   Get-Process strata, strata-vision -ErrorAction SilentlyContinue | Stop-Process -Force
#   powershell -File searxng\stop.ps1   (or: wsl --shutdown)
param(
    [int]$Port = 8098,
    [string]$BaseDir = 'D:\AI\qwen4unc',
    [string]$Config = '',
    [string]$SearxngDir = 'D:\AI\searxng',
    [switch]$NoSearch
)

if (-not $Config) { $Config = Join-Path $BaseDir 'strata_iq4xs.json' }
$strataDir = Join-Path $BaseDir 'strata'
$pyExe = Join-Path $strataDir 'python\python.exe'
$searxStart = Join-Path $SearxngDir 'start.ps1'

function Test-LocalPort([int]$P) {
    $c = New-Object System.Net.Sockets.TcpClient
    try { return ($c.ConnectAsync('127.0.0.1', $P).Wait(300) -and $c.Connected) }
    catch { return $false }
    finally { $c.Dispose() }
}

if ($NoSearch) {
    if ((Test-LocalPort 8181) -or (Test-LocalPort 8888)) {
        Write-Host '[SearXNG] -NoSearch specified -> shutting down SearXNG & WSL2 to reclaim RAM...'
        wsl --shutdown
    } else {
        Write-Host '[SearXNG] -NoSearch specified (skipped).'
    }
} elseif (Test-Path $searxStart) {
    if (-not (Test-LocalPort 8181) -or -not (Test-LocalPort 8888)) {
        Write-Host '[SearXNG] Starting SearXNG (8888) + DSH Search Adapter (8181)...'
        & $searxStart
    } else {
        Write-Host '[SearXNG] Already running on 127.0.0.1:8888 & :8181'
    }
}

$env:PYTHONPATH = $strataDir
Set-Location $strataDir
& $pyExe -m serve.server --engine strata --config $Config --host 127.0.0.1 --port $Port --no-api-key
