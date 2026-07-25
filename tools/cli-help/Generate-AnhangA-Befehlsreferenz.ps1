#Requires -Version 5.1
<#
.SYNOPSIS
  Generates Appendix A complete English command reference from CLI help dump .txt files.
#>
[CmdletBinding()]
param(
  [string]$InputDir = (Join-Path $PSScriptRoot "."),
  [string]$OutputFile = (Join-Path $PSScriptRoot "..\..\.cursor\skills\datasphere-cli\appendices\A-command-reference.md"),
  [string]$CliVersion = "2026.14.0"
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$TopLevelOrder = @(
  "catalog", "config", "configuration", "dbusers", "global-roles", "job-status",
  "login", "logout", "marketplace", "objects", "scoped-roles", "spaces", "tasks",
  "users", "workload"
)

function Get-CommandKeyFromFileName {
  param([string]$BaseName)
  if ($BaseName.StartsWith("leaf__")) { return $BaseName.Substring(6) }
  return $BaseName
}

function Test-IsDumpAliasKey {
  param([string]$Key, [hashtable]$KeySet)
  # Skip CLI dump aliases that duplicate the parent command help
  if ($Key -match "^(.+)__(manage|log|configure)$") {
    $parent = $Matches[1]
    if ($KeySet.ContainsKey($parent)) { return $true }
  }
  if ($Key -match "^(.+)__\1$") {
    $parent = $Matches[1]
    if ($KeySet.ContainsKey($parent)) { return $true }
  }
  return $false
}

function Strip-GenericOptionsFooter {
  param([string]$Text)
  $pattern = '(?ms)\r?\n\s*Only command-specific options are listed here\..*$'
  return ([regex]::Replace($Text.TrimEnd(), $pattern, "")).TrimEnd() + "`n"
}

function Convert-HelpBodyToMarkdown {
  param([string]$Body)
  $lines = @($Body -split '\r?\n')
  $outSb = New-Object System.Text.StringBuilder
  $i = 0
  $n = $lines.Count

  if ($i -lt $n -and $lines[$i] -match '^Usage:\s*(.+)$') {
    [void]$outSb.AppendLine('```')
    [void]$outSb.AppendLine($lines[$i].TrimEnd())
    [void]$outSb.AppendLine('```')
    [void]$outSb.AppendLine("")
    $i++
  }

  while ($i -lt $n -and [string]::IsNullOrWhiteSpace($lines[$i])) { $i++ }

  $descLines = New-Object System.Collections.Generic.List[string]
  while ($i -lt $n -and $lines[$i] -notmatch '^(Options|Commands|Arguments):\s*$') {
    if (-not [string]::IsNullOrWhiteSpace($lines[$i])) { $descLines.Add($lines[$i].Trim()) }
    $i++
  }
  if ($descLines.Count -gt 0) {
    [void]$outSb.AppendLine(($descLines -join " "))
    [void]$outSb.AppendLine("")
  }

  while ($i -lt $n) {
    if ($lines[$i] -match '^(Options|Commands|Arguments):\s*$') {
      $sectionName = $Matches[1]
      $i++
      $sectionLines = New-Object System.Collections.Generic.List[string]
      while ($i -lt $n -and $lines[$i] -notmatch '^(Options|Commands|Arguments):\s*$') {
        $sectionLines.Add($lines[$i])
        $i++
      }
      while ($sectionLines.Count -gt 0 -and [string]::IsNullOrWhiteSpace($sectionLines[$sectionLines.Count - 1])) {
        $sectionLines.RemoveAt($sectionLines.Count - 1)
      }

      $rows = New-Object System.Collections.Generic.List[object]
      $currentName = $null
      $currentDescParts = New-Object System.Collections.Generic.List[string]

      foreach ($line in $sectionLines) {
        if ([string]::IsNullOrWhiteSpace($line)) { continue }

        # Continuation: heavily indented, or does not start a new flag/token column
        $isContinuation = $false
        if ($null -ne $currentName) {
          if ($line -match '^\s{16,}\S') { $isContinuation = $true }
          elseif ($sectionName -eq 'Options' -and $line -notmatch '^\s{2}-\S' -and $line -match '^\s{8,}\S') { $isContinuation = $true }
        }
        if ($isContinuation) {
          $currentDescParts.Add(($line.Trim()))
          continue
        }

        # New row: indent + non-space name + 2+ spaces + description
        if ($line -match '^\s{2}(\S.*?)\s{2,}(\S.*)$') {
          if ($null -ne $currentName) {
            $rows.Add([pscustomobject]@{ Name = $currentName; Desc = (($currentDescParts -join " ").Trim()) })
          }
          $currentName = $Matches[1].Trim()
          $currentDescParts = New-Object System.Collections.Generic.List[string]
          $currentDescParts.Add($Matches[2].Trim())
        }
        elseif ($line -match '^\s{2}(\S.+)$') {
          if ($null -ne $currentName) {
            $rows.Add([pscustomobject]@{ Name = $currentName; Desc = (($currentDescParts -join " ").Trim()) })
          }
          $currentName = $Matches[1].Trim()
          $currentDescParts = New-Object System.Collections.Generic.List[string]
        }
      }
      if ($null -ne $currentName) {
        $rows.Add([pscustomobject]@{ Name = $currentName; Desc = (($currentDescParts -join " ").Trim()) })
      }

      if ($rows.Count -gt 0) {
        $col1 = switch ($sectionName) { "Commands" { "Command" } "Arguments" { "Argument" } default { "Option" } }
        [void]$outSb.AppendLine("**${sectionName}:**")
        [void]$outSb.AppendLine("")
        [void]$outSb.AppendLine("| $col1 | Description |")
        [void]$outSb.AppendLine("| --- | --- |")
        $tick = [char]96
        foreach ($r in $rows) {
          $nameEsc = ($r.Name -replace '\|', '\|')
          $descEsc = ($r.Desc -replace '\|', '\|')
          [void]$outSb.AppendLine("| $($tick)$nameEsc$($tick) | $descEsc |")
        }
        [void]$outSb.AppendLine("")
      }
      else {
        [void]$outSb.AppendLine("**${sectionName}:**")
        [void]$outSb.AppendLine("")
        [void]$outSb.AppendLine('```')
        foreach ($line in $sectionLines) { [void]$outSb.AppendLine($line.TrimEnd()) }
        [void]$outSb.AppendLine('```')
        [void]$outSb.AppendLine("")
      }
    }
    else { $i++ }
  }
  return $outSb.ToString().TrimEnd() + "`n"
}

# --- Collect files, prefer leaf ---
$files = Get-ChildItem -Path $InputDir -Filter "*.txt" -File
$byKey = @{}
foreach ($f in $files) {
  $key = Get-CommandKeyFromFileName -BaseName $f.BaseName
  $isLeaf = $f.BaseName.StartsWith("leaf__")
  $entry = [pscustomobject]@{ Key = $key; File = $f; IsLeaf = $isLeaf; Parts = @($key -split "__") }
  if (-not $byKey.ContainsKey($key)) { $byKey[$key] = $entry }
  elseif ($isLeaf -and -not $byKey[$key].IsLeaf) { $byKey[$key] = $entry }
}

# Drop dump aliases that duplicate parent help
$keysSnapshot = @{}; foreach ($k in $byKey.Keys) { $keysSnapshot[$k] = $true }
$toRemove = @($byKey.Keys | Where-Object { Test-IsDumpAliasKey -Key $_ -KeySet $keysSnapshot })
foreach ($k in $toRemove) { $byKey.Remove($k) | Out-Null }

$entries = @($byKey.Values)
$grouped = $entries | Group-Object { $_.Parts[0] }

$orderedGroups = @()
foreach ($tl in $TopLevelOrder) {
  $g = @($grouped | Where-Object { $_.Name -eq $tl })
  if ($g.Count -gt 0) { $orderedGroups += $g[0] }
}
foreach ($g in ($grouped | Sort-Object Name)) {
  if ($TopLevelOrder -notcontains $g.Name) { $orderedGroups += $g }
}

# English title/intro
$enDash = [char]0x2013
$ellipsis = [char]0x2026
$title = "# Appendix A $enDash Complete Command Reference (@sap/datasphere-cli $CliVersion)"

$out = New-Object System.Text.StringBuilder
[void]$out.AppendLine($title)
[void]$out.AppendLine("")
[void]$out.AppendLine("This reference was generated from ``datasphere $ellipsis --help`` output for **@sap/datasphere-cli $CliVersion**.")
[void]$out.AppendLine("")
[void]$out.AppendLine("For many commands the CLI lists only command-specific options; generic options are often omitted from help. Details: [https://tinyurl.com/yck8vv4w](https://tinyurl.com/yck8vv4w).")
[void]$out.AppendLine("")
[void]$out.AppendLine("**Note:** Content may change with the CLI version $enDash always verify with ``datasphere <command> --help``.")
[void]$out.AppendLine("")

$commandCount = 0
foreach ($group in $orderedGroups) {
  $top = $group.Name
  [void]$out.AppendLine("## $top")
  [void]$out.AppendLine("")
  $sorted = @($group.Group | Sort-Object {
      $p = $_.Parts
      if ($p.Count -eq 1) { "0|" + ($p -join " ") } else { "1|" + ($p -join " ") }
    }, { $_.Parts.Count }, { ($_.Parts -join " ") })
  foreach ($entry in $sorted) {
    $parts = $entry.Parts
    $cmdDisplay = $parts -join " "
    $raw = Get-Content -LiteralPath $entry.File.FullName -Raw -Encoding UTF8
    if ($null -eq $raw) { $raw = "" }
    $cleaned = Strip-GenericOptionsFooter -Text $raw
    $bodyMd = Convert-HelpBodyToMarkdown -Body $cleaned
    if ($parts.Count -eq 1) { [void]$out.AppendLine($bodyMd) }
    else {
      [void]$out.AppendLine("### $cmdDisplay")
      [void]$out.AppendLine("")
      [void]$out.AppendLine($bodyMd)
    }
    [void]$out.AppendLine("")
    $commandCount++
  }
}

[void]$out.AppendLine("---")
[void]$out.AppendLine("")
$jsonNote = "**Note on JSON payloads:** Schemas and examples for JSON inputs (spaces, objects, connections, etc.) are in the other appendices and topic chapters of this handbook $enDash not in this command-only reference."
[void]$out.AppendLine($jsonNote)
[void]$out.AppendLine("")

$outDir = Split-Path -Parent $OutputFile
if (-not (Test-Path -LiteralPath $outDir)) { New-Item -ItemType Directory -Path $outDir -Force | Out-Null }

$utf8NoBom = New-Object System.Text.UTF8Encoding $false
[System.IO.File]::WriteAllText($OutputFile, $out.ToString(), $utf8NoBom)

$sizeKB = [math]::Round((Get-Item -LiteralPath $OutputFile).Length / 1KB, 1)
Write-Output "PATH=$OutputFile"
Write-Output "SIZE_KB=$sizeKB"
Write-Output "COMMANDS=$commandCount"
Write-Output "REMOVED_ALIASES=$($toRemove.Count)"
