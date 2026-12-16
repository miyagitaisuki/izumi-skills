param([string]$OutCsv = (Join-Path $env:TEMP 'startup_scan.csv'))

$ErrorActionPreference = 'Continue'
$results = New-Object System.Collections.Generic.List[object]

function Get-CmdExe([string]$cmd) {
    if ([string]::IsNullOrWhiteSpace($cmd)) { return $null }
    $c = $cmd.Trim()
    if ($c.StartsWith('"')) {
        $i = $c.IndexOf('"', 1)
        if ($i -gt 1) { return $c.Substring(1, $i - 1) }
        return $c.Substring(1)
    }
    $parts = $c -split '\s+'
    return $parts[0]
}

function Get-ExecInfo([string]$raw) {
    $out = [pscustomobject]@{ Exists = $null; Company=''; Product=''; Desc=''; Version=''; Signature=''; Signer='' }
    if ([string]::IsNullOrWhiteSpace($raw)) { return $out }
    $p = $raw
    try { $p = [Environment]::ExpandEnvironmentVariables($p) } catch {}
    if (-not (Test-Path -LiteralPath $p -PathType Leaf)) { $out.Exists = $false; return $out }
    $out.Exists = $true
    try {
        $vi = (Get-Item -LiteralPath $p -ErrorAction Stop).VersionInfo
        $out.Company = $vi.CompanyName
        $out.Product = $vi.ProductName
        $out.Desc = $vi.FileDescription
        $out.Version = $vi.FileVersion
    } catch {}
    if ($p -match '\.exe$' -or $p -match '\.com$') {
        try {
            $sig = Get-AuthenticodeSignature -LiteralPath $p -ErrorAction Stop
            $out.Signature = [string]$sig.Status
            if ($sig.SignerCertificate) {
                $cn = ($sig.SignerCertificate.Subject -split ',') | Where-Object { $_ -match '^CN=' } | Select-Object -First 1
                if ($cn) { $out.Signer = ($cn -replace '^CN=', '') }
            }
        } catch {}
    }
    return $out
}

function Get-ApprovedState([string]$name) {
    # 02/06 = enabled, 03 = disabled; khong co record = mac dinh enabled
    $keys = @(
        'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run',
        'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\StartupFolder',
        'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run',
        'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\StartupFolder',
        'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer\StartupApproved',
        'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer\StartupApproved'
    )
    foreach ($k in $keys) {
        if (Test-Path $k) {
            $v = Get-ItemProperty -Path $k -Name $name -ErrorAction SilentlyContinue
            if ($null -ne $v) {
                $raw = $v.PSObject.Properties[$name].Value
                if ($raw -is [byte[]] -and $raw.Length -ge 2) {
                    if ($raw[0] -in 2, 6) { return 'Enabled' }
                    if ($raw[0] -eq 3) { return 'Disabled' }
                }
            }
        }
    }
    return $null
}

function Add-Run([string]$user, [string]$key, [string]$source) {
    if (-not (Test-Path $key)) { return }
    foreach ($prop in (Get-Item -Path $key -ErrorAction SilentlyContinue).GetValueNames()) {
        if ($prop -like '*\\*') { continue }
        $cmd = (Get-ItemProperty -Path $key -Name $prop -ErrorAction SilentlyContinue).($prop)
        if ([string]::IsNullOrWhiteSpace($cmd)) { continue }
        $exe = Get-CmdExe $cmd
        $info = Get-ExecInfo $exe
        $state = Get-ApprovedState $prop
        $results.Add([pscustomobject]@{
            Name = $prop; Source = $source; User = $user; Enabled = $state; Command = $cmd
            Exe = $exe; Exists = $info.Exists; Company = $info.Company; Product = $info.Product
            Desc = $info.Desc; Version = $info.Version; Signature = $info.Signature; Signer = $info.Signer
        })
    }
}

# 1. Registry Run / RunOnce (HKCU, HKLM 64-bit, HKLM WOW6432Node, Policies)
Add-Run $env:USERNAME 'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run' 'Run (HKCU)'
Add-Run $env:USERNAME 'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce' 'RunOnce (HKCU)'
Add-Run 'Public' 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run' 'Run (HKLM)'
Add-Run 'Public' 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce' 'RunOnce (HKLM)'
Add-Run 'Public' 'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Run' 'Run (HKLM 32-bit)'
Add-Run 'Public' 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer\Run' 'Run (Policies)'

# 2. Startup folder (per-user + common), giai .lnk bang COM
$startupDirs = @(
    @{ p = [Environment]::GetFolderPath('Startup'); u = $env:USERNAME },
    @{ p = 'C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup'; u = 'Public' }
)
$ws = New-Object -ComObject WScript.Shell
foreach ($d in $startupDirs) {
    if (-not (Test-Path -LiteralPath $d.p)) { continue }
    foreach ($f in (Get-ChildItem -LiteralPath $d.p -Force -ErrorAction SilentlyContinue)) {
        $target = ''; $argLine = ''
        try {
            if ($f.Extension -in '.lnk', '.url') {
                $s = $ws.CreateShortcut($f.FullName)
                $target = $s.TargetPath; $argLine = $s.Arguments
            } else { $target = $f.FullName }
        } catch { $target = $f.FullName }
        $cmdLine = if ($target) { '"' + $target + '"' + $(if ($argLine) { ' ' + $argLine } else { '' }) } else { '' }
        $exe = Get-CmdExe $cmdLine
        $info = Get-ExecInfo $exe
        $state = Get-ApprovedState $f.Name
        if (-not $state) { $state = 'Enabled' }
        $results.Add([pscustomobject]@{
            Name = $f.Name; Source = "StartupFolder ($($d.u))"; User = $d.u; Enabled = $state
            Command = $target + $(if ($argLine) { " $argLine" } else { '' })
            Exe = $exe; Exists = $info.Exists; Company = $info.Company; Product = $info.Product
            Desc = $info.Desc; Version = $info.Version; Signature = $info.Signature; Signer = $info.Signer
        })
    }
}

# 3. Scheduled Task: trigger Logon/Boot, chi task dang bat
try {
    $tasks = Get-ScheduledTask -ErrorAction Stop | Where-Object {
        $_.State -ne 'Disabled' -and $_.Triggers -and ($_.Triggers | Where-Object { $_.CimClass.CimClassName -in @('MSFT_TaskLogonTrigger','MSFT_TaskBootTrigger') })
    }
    foreach ($t in $tasks) {
        $acts = ($t.Actions | ForEach-Object { $_.Execute + $(if ($_.Arguments) { ' ' + $_.Arguments } else { '' }) }) -join ' | '
        $exe = $null
        if ($t.Actions -and $t.Actions[0].Execute) { $exe = $t.Actions[0].Execute }
        $info = Get-ExecInfo $exe
        $triggers = ($t.Triggers | ForEach-Object { $_.CimClass.CimClassName -replace 'MSFT_Task', '' }) -join ','
        $results.Add([pscustomobject]@{
            Name = $t.TaskName; Source = "Task: $triggers"; User = $t.Principal.UserId; Enabled = 'Enabled'; Command = $acts
            Exe = $exe; Exists = $info.Exists; Company = $info.Company; Product = $info.Product
            Desc = $info.Desc; Version = $info.Version; Signature = $info.Signature; Signer = $info.Signer
        })
    }
} catch { Write-Host "task scan error: $_" }

$results | Export-Csv -LiteralPath $OutCsv -NoTypeInformation -Encoding UTF8

$results | Select-Object @{n='Name';e={$_.Name}}, @{n='Src';e={$_.Source}}, @{n='On';e={$_.Enabled}}, @{n='Co';e={$_.Company}}, @{n='Sig';e={$_.Signature}}, @{n='Exe';e={ if ($_.Exe) { $_.Exe.Substring([Math]::Max(0,$_.Exe.Length-60)) } else { '' } }} |
  Format-Table -AutoSize -Wrap | Out-String -Width 400
Write-Host "TOTAL: $($results.Count) -> $OutCsv"
