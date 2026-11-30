$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root

$log = Join-Path $root 'feedback\sync.log'
$lock = Join-Path $root 'feedback\.sync.lock'
$locked = $false

function Write-SyncLog {
    param([string]$Message)
    $ts = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
    Add-Content -LiteralPath $log -Value ($ts + ' ' + $Message) -Encoding ascii
}

New-Item -ItemType Directory -Path (Split-Path -Parent $log) -Force | Out-Null

try {
    $queue = Invoke-RestMethod -Uri 'http://127.0.0.1:8188/queue' -TimeoutSec 10
    $running = [int]$queue.queue_running.Count
    $pending = [int]$queue.queue_pending.Count
    if ($running -ne 0 -or $pending -ne 0) {
        Write-SyncLog "SKIP queue running=$running pending=$pending"
        exit 0
    }
} catch {
    Write-SyncLog 'SKIP queue unavailable'
    exit 0
}

$deadline = (Get-Date).AddSeconds(20)
while (-not $locked) {
    try {
        $handle = [System.IO.File]::Open(
            $lock,
            [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write,
            [System.IO.FileShare]::None
        )
        $bytes = [System.Text.Encoding]::ASCII.GetBytes([string]$PID)
        $handle.Write($bytes, 0, $bytes.Length)
        $handle.Close()
        $locked = $true
    } catch [System.IO.IOException] {
        if ((Get-Date) -ge $deadline) {
            Write-SyncLog 'SKIP sync lock busy'
            exit 0
        }
        Start-Sleep -Milliseconds 250
    }
}

try {
    $py = Join-Path $root '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $py)) {
        $py = 'python'
    }

    & $py (Join-Path $root 'scripts\distill_feedback.py')
    if ($LASTEXITCODE -ne 0) { throw 'distill_feedback.py failed' }

    & $py (Join-Path $root 'scripts\build_playbook.py')
    if ($LASTEXITCODE -ne 0) { throw 'build_playbook.py failed' }

    $paths = @(
        'feedback/events.jsonl',
        'feedback/lessons.json',
        'docs/lessons_learned.md',
        'docs/workflow_playbook.md',
        'docs/style_weight_policy.md'
    )

    foreach ($rel in $paths) {
        $bytes = [System.IO.File]::ReadAllBytes((Join-Path $root $rel))
        if (@($bytes | Where-Object { $_ -gt 127 }).Count -gt 0) {
            throw "non-ascii content in $rel"
        }
    }

    git add -- $paths
    $staged = @(git diff --cached --name-only)
    if ($staged.Count -eq 0) {
        Write-SyncLog 'NOOP no changes'
    } else {
        git commit -m 'chore: auto-sync feedback and workflow playbook'
        git -c http.sslVerify=false push origin main
        Write-SyncLog ("SYNC staged=" + $staged.Count)
    }
} catch {
    Write-SyncLog ("ERROR " + $_.Exception.Message)
    exit 1
} finally {
    if ($locked) {
        Remove-Item -LiteralPath $lock -Force -ErrorAction SilentlyContinue
    }
}
