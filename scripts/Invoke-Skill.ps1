<#
.SYNOPSIS
PowerShell runner for standalone skill repository tst-load-stress-soak-k6.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/tst-load-stress-soak-k6'
)

$ErrorActionPreference = 'Stop'
$SkillId = '108'
$SkillSlug = 'tst-load-stress-soak-k6'
$RepoUrl = 'https://github.com/vbc-official/tst-load-stress-soak-k6.git'

$RequiredInputs = @(
    @{ Field = 'Target Environment'; Detail = 'Dedicated staging base URL, auth tokens/pool, and confirmation it is safe to load.' },
    @{ Field = 'SLOs and Thresholds'; Detail = 'Target RPS, p95/p99 latency limits (ms), and maximum allowed error rate (%).' },
    @{ Field = 'Traffic Profile'; Detail = 'Test type (smoke, load, stress, spike, or soak), stages, and endpoint distribution.' },
    @{ Field = 'Test Data'; Detail = 'CSV/JSON pool of valid user IDs, SKUs, or queries to avoid unrealistically hitting a single cached row.' }
)
$Checklist = @(
    'Versioned k6 script with `thresholds`, `check()` assertions, and `SharedArray` test data.',
    'Clean 1-VU smoke run before full load execution.',
    'Summary report with p50/p95/p99 latency, RPS, error rate, and server resource observations.',
    'Identified bottleneck and concrete tuning or scaling recommendation.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Performance, Load, Stress, and Soak Testing with k6'
            Category = 'Testing, Debugging & Quality'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
