# Local Strata GGUF server for Qwen4-35B-A3B Uncensored. Default since 2026-12-19: Abiray GSQ-RCO Q3_K
# (gsq\aq3k\strata.json from configs/strata_gsq_q3k.example.json, model name qwen4-35b-gsq-q3k).
# The older IQ4_XS setup: pass -Config <BaseDir>\strata_iq4xs.json (model name qwen4-35b-iq4xs).
# Numbers below are from the IQ4_XS setup (2026-12-08); see the README for the Q3_K numbers.
# (4-bit full, --ple-io direct, --prefill 2048, --kv q4_0, Qwen4 DFlash2 Q4_0, Wisp Thai head + CPU Vision)
# Benchmarked on RTX 4060 Ti 8 GB + 32 GB RAM:
#   CLI Code 80.0 tok/s (Live API 95.1 tok/s) | Prose 56.4 tok/s (Thai API 53.3 tok/s) |
#   14k prefill 1,393 tok/s (10.2 s) | 14k decode 53.4-60.0 tok/s |
#   Real DSH Agent (Superpowers + ui-ux-pro-max + Chrome 3 tabs): 52 tok/s, avg TTFT 3.3 s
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

if (-not $Config) { $Config = Join-Path $BaseDir 'gsq\aq3k\strata.json' }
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
# Required for Qwen4 DFlash2 + full 15.94 GiB RAM expert arena on 32 GB Windows systems:
$env:STRATA_DF2_HEAD = 'native'
$env:STRATA_RAM_KEEP_GIB = '0'
$env:STRATA_RESIDENT_HEADROOM_GIB = '1.5'
$env:STRATA_ROUTE_TAIL_SKIP = '6'   # opt-in, lossy: skip cache-missed low-rank experts (+11-15% decode); remove to turn off

Set-Location $strataDir
& $pyExe -m serve.server --engine strata --config $Config --host 127.0.0.1 --port $Port --no-api-key
