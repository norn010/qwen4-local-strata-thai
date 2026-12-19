# Build the Strata files for Abiray's GSQ-RCO Uncensored Q3_K (or another GSQ-RCO build) on Windows.
# Needs: a Strata install (python + tools), the Wisp files of this repo, and an existing IQ4_XS profile (or none).
# usage: powershell -File build_gsq_q3k.ps1 -Strata D:\AI\qwen4unc\strata -Out D:\AI\qwen4unc\gsq\aq3k `
#          -Repo D:\AI\qwen4unc\qwen4-local-strata-thai -Activations D:\AI\qwen4unc\wisp\qwen4_thai_activations.gguf [-Quant Q3_K] [-Profile D:\...\profile_qwen4.bin]
param(
    [Parameter(Mandatory)][string]$Strata,
    [Parameter(Mandatory)][string]$Out,
    [Parameter(Mandatory)][string]$Repo,
    [Parameter(Mandatory)][string]$Activations,
    [string]$Quant = 'Q3_K',
    [string]$Profile = ''
)
$ErrorActionPreference = 'Stop'
$py = "$Strata\python\python.exe"; $env:PYTHONPATH = $Strata
New-Item -ItemType Directory -Force $Out | Out-Null
$name = "Qwen4-35B-A3B-Uncensored-GSQ-RCO-$Quant-00001-of-00002.gguf"
$src = "$Out\$name"

# 1) download shard 1 (~17.4 GB for Q3_K); the n-gram table is read from your existing IQ4_XS file (--ple-gguf)
curl.exe -L -C - --retry 5 -o $src "https://huggingface.co/Abiray/Qwen4-35B-A3B-GSQ-RCO-Uncensored-abliterated-GGUF/resolve/main/$name"

# 2) trunk view (drops the MTP block and the n-gram table), then the pack; the source file is not needed afterwards
Push-Location $Strata
& $py tools\qwen4_split_gguf.py --gguf $src --out "$Out\trunk40.gguf"
& $py tools\iq_pack.py --gguf "$Out\trunk40.gguf" --out "$Out\pack" --compat-bf16
Pop-Location
Remove-Item $src

# 3) Wisp Thai head (the GSQ-RCO head is Q6_K)
& $py "$Repo\wisp\build_head_q6k.py" --strata $Strata --activations $Activations `
    --src "$Out\trunk40.gguf" --out "$Out\wisp_head.gguf"

# 4) expert profile: Strata refuses to start without one; a copy from the IQ4_XS install works (same routers)
if ($Profile) { Copy-Item $Profile "$Out\profile.bin" } else { & $py "$Repo\scripts\make_qwen4_profile.py" --out "$Out\profile.bin" }
Write-Host "done. Edit configs\strata_gsq_q3k.example.json paths and start serve.server with it."

