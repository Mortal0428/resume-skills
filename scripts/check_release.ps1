param(
  [string]$Root = (Split-Path -Parent $PSScriptRoot),
  [string]$ResumeJson = "examples\demo_resume.json",
  [string]$BaseName = "demo",
  [switch]$SkipBuild,
  [switch]$SkipNode
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$utf8 = [System.Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = $utf8
$OutputEncoding = $utf8
$PSDefaultParameterValues["Out-File:Encoding"] = "utf8"

function Join-Chars {
  param([int[]]$Codes)
  return -join ($Codes | ForEach-Object { [char]$_ })
}

function Invoke-Checked {
  param(
    [string]$Label,
    [string]$FilePath,
    [string[]]$Arguments
  )
  Write-Host ""
  Write-Host "==> $Label" -ForegroundColor Cyan
  & $FilePath @Arguments
  if ($LASTEXITCODE -ne 0) {
    throw "$Label failed with exit code $LASTEXITCODE"
  }
}

$Root = (Resolve-Path -LiteralPath $Root).Path
Push-Location $Root
try {
  Invoke-Checked "Compile Python scripts" "python" @(
    "-m", "py_compile",
    "scripts\generate_resume.py",
    "scripts\build_preview.py",
    "scripts\verify_skill.py"
  )

  Invoke-Checked "Validate demo JSON" "python" @(
    "scripts\generate_resume.py",
    "validate",
    $ResumeJson
  )

  if (-not $SkipBuild) {
    Invoke-Checked "Build preview pages" "python" @(
      "scripts\build_preview.py",
      $ResumeJson,
      "skills\landing\resume.html",
      "skills\landing",
      "--base-name",
      $BaseName
    )
  }

  $verifyArgs = @(
    "scripts\verify_skill.py",
    "--resume-json",
    $ResumeJson,
    "--base-name",
    $BaseName
  )
  if ($SkipNode) {
    $verifyArgs += "--skip-node"
  }
  Invoke-Checked "Verify skill contract" "python" $verifyArgs

  $oldPhone = "181" + "7083" + "3770"
  $oldName = Join-Chars @(0x8521, 0x6b22, 0x6b22)
  $templateName = Join-Chars @(0x9648, 0x6c38, 0x5174)
  $oldTemplateFilePrefix = (Join-Chars @(0xff08, 0x5b8c, 0x6574, 0x7248, 0xff09)) + $templateName

  $tokens = @(
    $oldPhone,
    ($oldPhone + "@163.com"),
    $oldName,
    ("caihh" + ".top"),
    ("demo_" + "photo" + ".b64"),
    $oldTemplateFilePrefix,
    ("Chen " + "Yong" + "xing"),
    $templateName
  )

  Write-Host ""
  Write-Host "==> Scan release-sensitive tokens" -ForegroundColor Cyan
  $rgArgs = @("-n", "-F")
  foreach ($token in $tokens) {
    $rgArgs += @("-e", $token)
  }
  $rgArgs += "."
  & rg @rgArgs
  $rgExit = $LASTEXITCODE
  if ($rgExit -eq 0) {
    throw "Release-sensitive token scan found matches."
  }
  if ($rgExit -gt 1) {
    throw "rg failed with exit code $rgExit"
  }

  Write-Host ""
  Write-Host "Release check passed." -ForegroundColor Green
}
finally {
  Pop-Location
}
