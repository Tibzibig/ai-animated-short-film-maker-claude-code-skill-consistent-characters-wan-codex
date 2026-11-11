# Starts a local ComfyUI server (headless) if it is not already answering on 127.0.0.1:<Port>, then waits until it is ready.
# Windows / PowerShell. On Linux or macOS start ComfyUI yourself:  python main.py --listen 127.0.0.1 --port 8188 --cache-none
#
#   powershell -ExecutionPolicy Bypass -File start_comfy.ps1                 (prints READY when the API answers)
#   powershell -ExecutionPolicy Bypass -File start_comfy.ps1 -Stop           (stops it, frees VRAM; refuses while a job runs)
#   ... -ComfyDir C:\path\to\ComfyUI_windows_portable\ComfyUI                (default: the COMFYUI_DIR environment variable)
#   ... -ReserveVram 5                                                       (leave 5 GB of VRAM for other GPU apps)
#   ... -Stop -Force                                                         (stop even if a job is running)
#
# ComfyDir is the folder that holds main.py, comfy/ and models/ (for the portable build: <portable>\ComfyUI).
# Python is COMFYUI_PYTHON, else <ComfyDir>\..\python_embeded\python.exe (portable build), else the python on PATH.
param([switch]$Stop, [switch]$Force, [int]$Port = 8188, [string]$ComfyDir = $env:COMFYUI_DIR, [double]$ReserveVram = 0)
$url = "http://127.0.0.1:$Port/system_stats"
function Up { try { Invoke-RestMethod $url -TimeoutSec 3 | Out-Null; $true } catch { $false } }

if ($Stop) {
  # ComfyUI can be shared by several programs: refuse to stop it while anything is running or queued, unless -Force.
  if (-not $Force -and (Up)) {
    try { $q = Invoke-RestMethod "http://127.0.0.1:$Port/queue" -TimeoutSec 5
          $busy = @($q.queue_running).Count + @($q.queue_pending).Count } catch { $busy = 0 }
    if ($busy -gt 0) { "NOT stopped: ComfyUI has $busy job(s) running/queued. Wait, or use -Stop -Force."; exit 2 }
  }
  Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object { $_.CommandLine -match 'main\.py' -and $_.CommandLine -match "--port $Port" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force; "stopped $($_.ProcessId)" }
  exit 0
}
if (Up) { "READY (already running) http://127.0.0.1:$Port"; exit 0 }
if (-not $ComfyDir -or -not (Test-Path (Join-Path $ComfyDir "main.py"))) { "ComfyUI not found: set COMFYUI_DIR (or pass -ComfyDir) to the folder that holds main.py"; exit 1 }
$ComfyDir = (Resolve-Path $ComfyDir).Path
$portable = Join-Path (Split-Path $ComfyDir -Parent) "python_embeded\python.exe"
if ($env:COMFYUI_PYTHON) { $py = $env:COMFYUI_PYTHON } elseif (Test-Path $portable) { $py = $portable } else { $py = (Get-Command python).Source }
$log = Join-Path $env:TEMP "comfy_server.log"
# --disable-auto-launch: no browser tab. Open http://127.0.0.1:<Port> yourself to use the graph UI.
$cargs = @('-s', (Join-Path $ComfyDir 'main.py'), '--disable-auto-launch', '--listen', '127.0.0.1', '--port', "$Port")
if (Test-Path $portable) { $cargs += '--windows-standalone-build' }
# --cache-none: ComfyUI-GGUF keeps a full RAM copy of each loaded 14B expert (about 11 GB each). With the default cache the
# previous job's models stay in RAM, and the SECOND 14B job in a row reached 33.5 GB commit on our 32 GB PC and crashed three times
# (access violation in c10.dll after a Windows low-virtual-memory event). No cache = every clip starts clean and reloads the
# models from disk (about 20-30 s on NVMe). Whether you need it depends on your RAM.
$cargs += '--cache-none'
if ($ReserveVram -gt 0) { $cargs += @('--reserve-vram', "$ReserveVram") }
# Launch through WMI so ComfyUI inherits no handles from this script: with Start-Process -Redirect*, the server kept the caller's
# stdout pipe open and any caller that captured this script's output (a Python subprocess, a bash pipe) hung forever.
$cmdline = 'cmd.exe /c ""' + $py + '" ' + ($cargs -join ' ') + ' > "' + $log + '" 2> "' + $log + '.err""'
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmdline; CurrentDirectory = (Split-Path $ComfyDir -Parent) }
if ($r.ReturnValue -ne 0) { "could not start ComfyUI (WMI code $($r.ReturnValue))"; exit 1 }
for ($i = 0; $i -lt 120; $i++) { if (Up) { "READY http://127.0.0.1:$Port (log: $log)"; exit 0 }; Start-Sleep 2 }
"ComfyUI did not come up in 4 minutes. Last log lines:"; Get-Content "$log.err" -Tail 30
exit 1
