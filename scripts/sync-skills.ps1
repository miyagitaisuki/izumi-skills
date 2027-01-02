<#
.SYNOPSIS
    Kiem tra do lech (diff) va dong bo skill giua GitHub SSOT (miyagitaisuki/izumi-skills)
    voi Aoi (Hermes Agent) va Izumi (Antigravity) tren Windows (kouhaku-0706).

.DESCRIPTION
    - Mac dinh chay o che do -Mode Check (chi doc, an toan tuyet doi, khong ghi de file).
    - Tu dong nhan dien vi tri that cua skill tren may:
        * Aoi (Hermes):
            - Chinh: %LOCALAPPDATA%\hermes\skills
            - Phu (cap nhat in-place neu da ton tai): %LOCALAPPDATA%\hermes\skills\software-development
        * Izumi (Antigravity):
            - Chinh: %USERPROFILE%\.gemini\config\skills
            - Phu (cap nhat in-place neu da ton tai): %USERPROFILE%\.agents\skills
    - Phan tach dung pham vi 57 skill chuan SSOT:
        * 38 Core skills  -> dong bo cho ca Aoi va Izumi
        * 11 Aoi skills   -> chi dong bo cho Aoi (tong 49)
        * 8 Izumi skills  -> chi dong bo cho Izumi (tong 46)
    - So sanh bang SHA-256 (chuan hoa LF cho file text, bo qua __pycache__/*.pyc).
    - Bao ve du lieu local: khi -Mode Pull, neu file local moi hon SSOT se BO QUA va canh bao
      tru khi co co -Force. Khong tu y xoa file EXTRA_LOCAL.

.EXAMPLE
    .\scripts\sync-skills.ps1
    Kiem tra do lech ca Aoi & Izumi (fetch origin/main + so sanh SHA-256).

.EXAMPLE
    .\scripts\sync-skills.ps1 -Mode Pull -Target Aoi -DryRun
    Xem truoc cac file se duoc cap nhat cho Aoi ma chua ghi dia.

.EXAMPLE
    .\scripts\sync-skills.ps1 -Mode Pull -Target Izumi
    Dong bo skill tu SSOT ve Izumi (an toan, khong ghi de file local moi hon).

.EXAMPLE
    .\scripts\sync-skills.ps1 -Mode PushCheck
    Liet ke cac file local moi hon SSOT de copy nguoc vao repo va commit len GitHub.
#>

[CmdletBinding()]
param(
    [ValidateSet("Check", "Pull", "PushCheck")]
    [string]$Mode = "Check",

    [ValidateSet("All", "Aoi", "Izumi")]
    [string]$Target = "All",

    [string]$RepoUrl = "https://github.com/miyagitaisuki/izumi-skills.git",
    [string]$RepoPath = "D:\AI\izumi-skills",

    # Duong dan da xac minh thuc te tren may kouhaku-0706
    [string]$AoiSkillsPath = (Join-Path $env:LOCALAPPDATA "hermes\skills"),
    [string]$AoiSubCategoryPath = (Join-Path $env:LOCALAPPDATA "hermes\skills\software-development"),
    [string]$IzumiSkillsPath = (Join-Path $env:USERPROFILE ".gemini\config\skills"),
    [string]$IzumiAgentsPath = (Join-Path $env:USERPROFILE ".agents\skills"),

    [switch]$DryRun,
    [switch]$Force,
    [switch]$NoFetch
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# --- Danh sach 57 skill chuan SSOT (miyagitaisuki/izumi-skills main) ---
$CoreSkills = @(
    "plan-care",
    "dau-gau",
    "con-do",
    "can-than",
    "cmp",
    "combo-repo-debt",
    "combo-gate-fix",
    "combo-repo-refactor",
    "visual-render-qc",
    "director",
    "coder",
    "canh-dien-anh",
    "rigger",
    "builder",
    "kich-ban",
    "worldbuilder",
    "remotion-best-practices",
    "threejs",
    "izumi-layered-sprite",
    "izumi-sprite-generator",
    "brainstorm-phan-mem",
    "code-implementer",
    "repo-auditor",
    "rust-skills",
    "lung-suc",
    "qbank-ra-de",
    "len-video",
    "character-3d",
    "3d-bieu-cam",
    "3d-kiem",
    "3d-model",
    "3d-npr",
    "3d-toc",
    "chibi",
    "kho-asset",
    "live2d-podcast",
    "nagi-3d",
    "san-khau-25d",
    "shot-card"
)

$AoiLocalSkills = @(
    "agent-persona",
    "ci-red-triage",
    "composio",
    "izumi-book",
    "izumi-lesson-drive-import",
    "izumi-lesson-runner",
    "izumi-studio-rust-pr",
    "izumi-talk-rules",
    "local-gate-audit",
    "repo-asset-diagnostic",
    "tailnet-ops"
)

$IzumiLocalSkills = @(
    "composio-cli",
    "dep-loan",
    "find-skills",
    "grill-me",
    "plll",
    "supabase",
    "supabase-postgres-best-practices",
    "update-all"
)

$TextExtensions = @(
    ".md", ".txt", ".json", ".yaml", ".yml", ".toml",
    ".ps1", ".py", ".sh", ".ts", ".tsx", ".js", ".jsx", ".rs"
)

function Get-NormalizedFileHash {
    param([Parameter(Mandatory)][string]$FilePath)

    $ext = [System.IO.Path]::GetExtension($FilePath).ToLowerInvariant()
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        if ($TextExtensions -contains $ext) {
            $raw = [System.IO.File]::ReadAllText($FilePath, [System.Text.Encoding]::UTF8)
            $normalized = $raw -replace "`r`n", "`n"
            $bytes = [System.Text.Encoding]::UTF8.GetBytes($normalized)
            $hashBytes = $sha.ComputeHash($bytes)
        } else {
            $stream = [System.IO.File]::OpenRead($FilePath)
            try {
                $hashBytes = $sha.ComputeHash($stream)
            } finally {
                $stream.Dispose()
            }
        }
        return ([System.BitConverter]::ToString($hashBytes) -replace "-", "").ToLowerInvariant()
    } finally {
        $sha.Dispose()
    }
}

function Get-RelativeFiles {
    param([Parameter(Mandatory)][string]$RootDir)

    if (-not (Test-Path -LiteralPath $RootDir)) {
        return @{}
    }
    $map = @{}
    $rootFull = (Resolve-Path -LiteralPath $RootDir).Path.TrimEnd('\', '/')
    Get-ChildItem -LiteralPath $rootFull -Recurse -File | ForEach-Object {
        $rel = $_.FullName.Substring($rootFull.Length).TrimStart('\', '/')
        if ($rel -match '(^|[\\/])__pycache__([\\/]|$)' -or
            $_.Extension -eq '.pyc' -or
            $_.Name -in @('.DS_Store', 'Thumbs.db')) {
            return
        }
        $map[$rel] = $_
    }
    return $map
}

function Resolve-LocalSkillDir {
    param(
        [Parameter(Mandatory)][string]$SkillName,
        [Parameter(Mandatory)][string]$PrimaryRoot,
        [string[]]$SecondaryRoots = @()
    )

    $primaryCandidate = Join-Path $PrimaryRoot $SkillName
    if (Test-Path -LiteralPath $primaryCandidate) {
        return [pscustomobject]@{ Path = $primaryCandidate; Exists = $true; Root = $PrimaryRoot }
    }

    foreach ($sec in $SecondaryRoots) {
        if ($sec -and (Test-Path -LiteralPath $sec)) {
            $secCandidate = Join-Path $sec $SkillName
            if (Test-Path -LiteralPath $secCandidate) {
                return [pscustomobject]@{ Path = $secCandidate; Exists = $true; Root = $sec }
            }
        }
    }

    return [pscustomobject]@{ Path = $primaryCandidate; Exists = $false; Root = $PrimaryRoot }
}

function Ensure-SsotRepo {
    if (-not (Test-Path -LiteralPath $RepoPath)) {
        if ($Mode -eq "Pull" -and -not $DryRun) {
            Write-Host "[GIT] Cloning $RepoUrl -> $RepoPath ..." -ForegroundColor Cyan
            git clone $RepoUrl $RepoPath
            if ($LASTEXITCODE -ne 0) { throw "git clone failed (exit $LASTEXITCODE)" }
        } else {
            Write-Host "[WARN] Chua tim thay repo SSOT tai: $RepoPath" -ForegroundColor Yellow
            Write-Host "       Chay lai voi -Mode Pull de tu dong clone." -ForegroundColor Yellow
            exit 1
        }
    }

    if ($NoFetch) {
        Write-Host "[GIT] Bo qua fetch (-NoFetch). Dang so sanh voi ban local: $RepoPath" -ForegroundColor DarkGray
        return
    }

    Write-Host "[GIT] Fetching origin/main tai $RepoPath ..." -ForegroundColor Cyan
    git -C $RepoPath fetch origin --quiet
    if ($LASTEXITCODE -ne 0) { throw "git fetch failed (exit $LASTEXITCODE)" }

    $behind = (git -C $RepoPath rev-list --count "HEAD..origin/main" 2>$null).Trim()
    $ahead  = (git -C $RepoPath rev-list --count "origin/main..HEAD" 2>$null).Trim()
    $dirty  = (git -C $RepoPath status --porcelain 2>$null)

    if ($Mode -eq "Pull") {
        if ($dirty) {
            Write-Host "[GIT] Luu y: $RepoPath dang co thay doi chua commit (bo qua git pull de giu an toan)." -ForegroundColor Yellow
        } elseif (-not $DryRun) {
            git -C $RepoPath checkout main --quiet
            git -C $RepoPath pull --ff-only origin main
            if ($LASTEXITCODE -ne 0) { throw "git pull --ff-only failed (exit $LASTEXITCODE)" }
        } else {
            Write-Host "[DRY-RUN] Se pull origin/main (behind=$behind, ahead=$ahead)" -ForegroundColor Yellow
        }
    } else {
        if ($behind -and [int]$behind -gt 0) {
            Write-Host "[GIT] Luu y: $RepoPath dang cham $behind commit so voi origin/main." -ForegroundColor Yellow
        }
        if ($ahead -and [int]$ahead -gt 0) {
            Write-Host "[GIT] Luu y: $RepoPath dang di truoc $ahead commit so voi origin/main (chua push)." -ForegroundColor Yellow
        }
        if ($dirty) {
            Write-Host "[GIT] Luu y: $RepoPath dang co file sua chua commit." -ForegroundColor Yellow
        }
    }
}

function Compare-Target {
    param(
        [Parameter(Mandatory)][string]$Name,
        [Parameter(Mandatory)][string]$PrimaryRoot,
        [string[]]$SecondaryRoots = @(),
        [Parameter(Mandatory)][string[]]$ExpectedSkills
    )

    Write-Host ""
    Write-Host "=== [$Name] Primary: $PrimaryRoot ($($ExpectedSkills.Count) skills chuan) ===" -ForegroundColor Cyan
    foreach ($sec in $SecondaryRoots) {
        if ($sec) {
            Write-Host "    Secondary (in-place): $sec" -ForegroundColor DarkCyan
        }
    }

    $ssotSkillsRoot = Join-Path $RepoPath "skills"
    if (-not (Test-Path -LiteralPath $ssotSkillsRoot)) {
        throw "Khong tim thay thu muc skills/ trong $RepoPath"
    }

    if (-not (Test-Path -LiteralPath $PrimaryRoot)) {
        Write-Host "  [WARN] Thu muc dich chua ton tai: $PrimaryRoot" -ForegroundColor Yellow
        if ($Mode -eq "Pull" -and -not $DryRun) {
            New-Item -ItemType Directory -Path $PrimaryRoot -Force | Out-Null
            Write-Host "  [INFO] Da tao thu muc: $PrimaryRoot" -ForegroundColor Green
        } else {
            return [pscustomobject]@{ Name = $Name; Ok = 0; Missing = $ExpectedSkills.Count; Drift = 0; ExtraFiles = 0; LocalNewer = 0 }
        }
    }

    $okCount = 0
    $missingCount = 0
    $driftCount = 0
    $extraFileCount = 0
    $localNewerCount = 0

    foreach ($skill in $ExpectedSkills) {
        $srcDir = Join-Path $ssotSkillsRoot $skill
        if (-not (Test-Path -LiteralPath $srcDir)) {
            Write-Host "  [ERR ] Khong thay skill '$skill' trong SSOT ($srcDir)" -ForegroundColor Red
            continue
        }

        $resolved = Resolve-LocalSkillDir -SkillName $skill -PrimaryRoot $PrimaryRoot -SecondaryRoots $SecondaryRoots
        $dstDir = $resolved.Path
        $srcFiles = Get-RelativeFiles -RootDir $srcDir

        if (-not $resolved.Exists) {
            $missingCount++
            Write-Host "  [MISS] $skill -> $dstDir ($($srcFiles.Count) file)" -ForegroundColor Yellow
            if ($Mode -eq "Pull") {
                if ($DryRun) {
                    Write-Host "         [DRY-RUN] Se copy toan bo '$skill' -> $dstDir" -ForegroundColor DarkYellow
                } else {
                    Copy-Item -LiteralPath $srcDir -Destination $dstDir -Recurse -Force
                    Write-Host "         [SYNC] Da copy '$skill'" -ForegroundColor Green
                }
            }
            continue
        }

        $dstFiles = Get-RelativeFiles -RootDir $dstDir
        $syncDiffs = @()
        $extraLocal = @()
        $hasLocalNewer = $false

        foreach ($rel in ($srcFiles.Keys | Sort-Object)) {
            $sFile = $srcFiles[$rel]
            if (-not $dstFiles.ContainsKey($rel)) {
                $syncDiffs += [pscustomobject]@{ Rel = $rel; Status = "MISSING_LOCAL"; Src = $sFile; Dst = $null }
                continue
            }
            $dFile = $dstFiles[$rel]
            $sHash = Get-NormalizedFileHash -FilePath $sFile.FullName
            $dHash = Get-NormalizedFileHash -FilePath $dFile.FullName
            if ($sHash -ne $dHash) {
                $newer = if ($dFile.LastWriteTimeUtc -gt $sFile.LastWriteTimeUtc.AddSeconds(2)) { "LOCAL_NEWER" } else { "SSOT_NEWER" }
                if ($newer -eq "LOCAL_NEWER") { $hasLocalNewer = $true }
                $syncDiffs += [pscustomobject]@{ Rel = $rel; Status = $newer; Src = $sFile; Dst = $dFile }
            }
        }

        foreach ($rel in ($dstFiles.Keys | Sort-Object)) {
            if (-not $srcFiles.ContainsKey($rel)) {
                $extraLocal += [pscustomobject]@{ Rel = $rel; Status = "EXTRA_LOCAL"; Src = $null; Dst = $dstFiles[$rel] }
            }
        }

        $extraFileCount += $extraLocal.Count

        if ($syncDiffs.Count -eq 0) {
            $okCount++
            if ($extraLocal.Count -gt 0 -and $Mode -eq "PushCheck") {
                Write-Host "  [PUSH] $skill ($dstDir) - $($extraLocal.Count) file them o local" -ForegroundColor Magenta
                foreach ($item in $extraLocal) {
                    Write-Host "         - $($item.Rel) [EXTRA_LOCAL]" -ForegroundColor Gray
                }
            }
            continue
        }

        $driftCount++
        if ($hasLocalNewer) { $localNewerCount++ }

        if ($Mode -eq "PushCheck") {
            $newerItems = ($syncDiffs | Where-Object { $_.Status -eq "LOCAL_NEWER" }) + $extraLocal
            if ($newerItems) {
                Write-Host "  [PUSH] $skill ($dstDir)" -ForegroundColor Magenta
                foreach ($item in $newerItems) {
                    Write-Host "         - $($item.Rel) [$($item.Status)]" -ForegroundColor Gray
                }
            }
            continue
        }

        Write-Host "  [DRIFT] $skill ($dstDir) - $($syncDiffs.Count) file lech" -ForegroundColor Red
        foreach ($item in $syncDiffs) {
            $color = switch ($item.Status) {
                "LOCAL_NEWER"   { "Magenta" }
                "SSOT_NEWER"    { "Yellow" }
                "MISSING_LOCAL" { "Yellow" }
            }
            Write-Host "         - $($item.Rel) [$($item.Status)]" -ForegroundColor $color

            if ($Mode -eq "Pull" -and $item.Src) {
                $targetPath = Join-Path $dstDir $item.Rel
                if ($item.Status -eq "LOCAL_NEWER" -and -not $Force) {
                    Write-Host "           [SKIP] File local moi hon SSOT (dung -Force neu muon ghi de)" -ForegroundColor Magenta
                    continue
                }
                if ($DryRun) {
                    Write-Host "           [DRY-RUN] Se ghi de -> $targetPath" -ForegroundColor DarkYellow
                } else {
                    $parentDir = Split-Path -Parent $targetPath
                    if (-not (Test-Path -LiteralPath $parentDir)) {
                        New-Item -ItemType Directory -Path $parentDir -Force | Out-Null
                    }
                    Copy-Item -LiteralPath $item.Src.FullName -Destination $targetPath -Force
                    Write-Host "           [SYNC] Da cap nhat $($item.Rel)" -ForegroundColor Green
                }
            }
        }
    }

    Write-Host "  --> Tong ket $Name : OK=$okCount | MISS=$missingCount | DRIFT=$driftCount (LocalNewer=$localNewerCount, ExtraLocalFiles=$extraFileCount)" -ForegroundColor White

    return [pscustomobject]@{
        Name       = $Name
        Ok         = $okCount
        Missing    = $missingCount
        Drift      = $driftCount
        ExtraFiles = $extraFileCount
        LocalNewer = $localNewerCount
    }
}

# --- Main ---
Ensure-SsotRepo

$results = @()
if ($Target -in @("All", "Aoi")) {
    $results += Compare-Target -Name "Aoi" -PrimaryRoot $AoiSkillsPath -SecondaryRoots @($AoiSubCategoryPath) -ExpectedSkills ($CoreSkills + $AoiLocalSkills)
}
if ($Target -in @("All", "Izumi")) {
    $results += Compare-Target -Name "Izumi" -PrimaryRoot $IzumiSkillsPath -SecondaryRoots @($IzumiAgentsPath) -ExpectedSkills ($CoreSkills + $IzumiLocalSkills)
}

Write-Host ""
$issueCount = ($results | ForEach-Object { $_.Missing + $_.Drift } | Measure-Object -Sum).Sum

if ($Mode -eq "Check") {
    if ($issueCount -eq 0) {
        Write-Host "[PASS] Tat ca skill da khop 100% voi SSOT." -ForegroundColor Green
        exit 0
    } else {
        Write-Host "[DIFF] Phat hien $issueCount skill thieu hoac lech. Chay '.\scripts\sync-skills.ps1 -Mode Pull -DryRun' de xem truoc ban dong bo." -ForegroundColor Yellow
        exit 2
    }
}
