# Fallback local server using Unsloth llama.cpp (b12966) for Qwen4-35B-A3B Uncensored IQ4_XS
# Tuned for RTX 4060 Ti 8 GB + 32 GB RAM:
#   -Ncm 37, -t 6 -tb 14, MTP Q4_K_M n=1 (+18% decode over default -t 14 / MTP Q8_0)
#   Code 34.5 tok/s (warm 42-46), Prose 29.6 tok/s (warm 37-39), 14k prefill 57.5 s (249 tok/s)
#   Note: requires cublas64_13.dll + cublasLt64_13.dll inside engine\
#
# Usage:
#   powershell -File scripts\serve_llamacpp.ps1 [-Mtp] [-Vision] [-NoSearch] [-Port 8097]
param(
    [string]$BaseDir = 'D:\AI\qwen4unc',
    [string]$SearxngDir = 'D:\AI\searxng',
    [string]$Model = 'OpenUncensored_Qwen4-35B-A3B-Uncensored-IQ4_XS.gguf',
    [string]$MtpModel = 'mtp-Qwen4-35B-A3B-Uncensored-Q4_K_M.gguf',
    [int]$Ncm = 37,
    [int]$Ctx = 131072,
    [int]$Threads = 6,
    [int]$ThreadsBatch = 14,
    [int]$Port = 8097,
    [switch]$Mtp,
    [switch]$Vision,
    [switch]$NoSearch
)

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

$a = @(
    '-m', (Join-Path $BaseDir "models\$Model"),
    '--alias', 'qwen4-35b-uncensored-local',
    '-ngl', '99',
    '--n-cpu-moe', "$Ncm",
    '-t', "$Threads",
    '-tb', "$ThreadsBatch",
    '-fa', 'on',
    '-c', "$Ctx",
    '-np', '1',
    '-ctk', 'q8_0',
    '-ctv', 'q8_0',
    '--load-mode', 'mmap',
    '--lazy-mode', 'on',
    '-ot', 'per_layer_token_embd=CPU',
    '--jinja',
    '--host', '127.0.0.1',
    '--port', "$Port"
)
if ($Mtp) {
    $a += @('--spec-draft-model', (Join-Path $BaseDir "models\$MtpModel"), '--spec-type', 'draft-mtp', '--spec-draft-n-max', '1')
}
if ($Vision) {
    $a += @('--mmproj', (Join-Path $BaseDir 'models\mmproj-Qwen4-35B-A3B-Uncensored-BF16.gguf'))
}
& (Join-Path $BaseDir 'engine\llama-server.exe') @a
