<#
  V9.1 supplementary arm - machine snapshot before the local model runs.

  Records what the numbers were produced on: total RAM, GPU name and memory, the Ollama version,
  and every installed model with its size, digest and quantization. Writes
  paper\eval\review\results\v9_1_supp_models\pc_env.json so the manuscript can state the hardware
  instead of guessing it.

  Run:  powershell -NoProfile -ExecutionPolicy Bypass -File paper\eval\review\supp\pc_preflight.ps1
#>

$ErrorActionPreference = 'Continue'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Resolve-Path (Join-Path $here '..\..\..\..')
$outDir = Join-Path $root 'paper\eval\review\results\v9_1_supp_models'
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

$env_info = [ordered]@{
  captured_at = (Get-Date).ToString('o')
  hostname    = $env:COMPUTERNAME
  powershell  = $PSVersionTable.PSVersion.ToString()
  notes       = 'Captured by paper/eval/review/supp/pc_preflight.ps1'
}

# CPU / RAM
try {
  $cs = Get-CimInstance Win32_ComputerSystem
  $cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
  $env_info | Add-Member total_ram_gb ([math]::Round($cs.TotalPhysicalMemory / 1GB, 1))
  $env_info | Add-Member cpu ($cpu.Name.Trim())
} catch { $env_info | Add-Member ram_error $_.Exception.Message }

# GPU
try {
  $env_info | Add-Member gpu @(Get-CimInstance Win32_VideoController | ForEach-Object {
    [ordered]@{ name = $_.Name; driver = $_.DriverVersion;
                adapter_ram_gb = if ($_.AdapterRAM) { [math]::Round($_.AdapterRAM / 1GB, 1) } else { $null } }
  })
} catch { $env_info | Add-Member gpu_error $_.Exception.Message }

# NVIDIA detail (VRAM actually usable by Ollama)
$smi = Get-Command nvidia-smi -ErrorAction SilentlyContinue
if ($smi) {
  try {
    $query = & nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
    $env_info | Add-Member nvidia_smi ($query -join '; ')
  } catch { $env_info | Add-Member nvidia_smi_error $_.Exception.Message }
} else {
  $env_info | Add-Member nvidia_smi 'nvidia-smi not found'
}

# Ollama
try {
  $env_info | Add-Member ollama_version ((& ollama --version) -join ' ')
} catch { $env_info | Add-Member ollama_version_error $_.Exception.Message }
try {
  $env_info | Add-Member ollama_ps ((& ollama ps) -join "`n")
} catch { $env_info | Add-Member ollama_ps_error $_.Exception.Message }
try {
  $tags = Invoke-RestMethod -Uri 'http://127.0.0.1:11434/api/tags' -TimeoutSec 30
  $env_info | Add-Member models @($tags.models | ForEach-Object {
    [ordered]@{ name = $_.name; size_gb = [math]::Round($_.size / 1GB, 1); digest = $_.digest;
                parameter_size = $_.details.parameter_size
                quantization = $_.details.quantization_level }
  })
  $ver = Invoke-RestMethod -Uri 'http://127.0.0.1:11434/api/version' -TimeoutSec 30
  $env_info | Add-Member api_version $ver.version
} catch { $env_info | Add-Member api_error $_.Exception.Message }

$path = Join-Path $outDir 'pc_env.json'
$env_info | ConvertTo-Json -Depth 5 | Set-Content -Path $path -Encoding UTF8
Write-Host "wrote $path"
Write-Host ("RAM {0} GB | GPU {1} | Ollama {2}" -f $env_info.total_ram_gb,
  (($env_info.gpu | ForEach-Object { $_.name }) -join ', '), $env_info.ollama_version)
Write-Host 'If a 20 GB model is expected to run, check free disk space and that the page file can grow.'
