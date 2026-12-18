<#
.SYNOPSIS
    Helper da skill tatu-animacao para gerar vídeos (com vídeo-base R2V opcional), novas poses/expressões, TTS e trilha via gemini-api CLI.

.EXAMPLE
    .\tatu-gen.ps1 -Mode video -Angle semi-frente -Expression explicando -VideoRef motion-3s -AspectRatio 16:9 -Resolution 720p -Prompt "[0-5s] Dark sepia sky shows... [5-10s] Sky transitions to vintage blue-gray..." -Out ".\cena01.mp4" -DryRun
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("video", "image", "tts", "music")]
    [string]$Mode,

    [Parameter(Mandatory = $true)]
    [string]$Prompt,

    [Parameter(Mandatory = $true)]
    [string]$Out,

    [ValidateSet("frente", "semi-frente", "lado", "semi-costas", "costas")]
    [string]$Angle = "semi-frente",

    [ValidateSet("explicando", "curioso", "cetico", "desconfiado", "chocado", "none")]
    [string]$Expression = "explicando",

    [ValidateSet("sideview", "variation")]
    [string]$ExpressionSet = "sideview",

    [ValidateSet("motion-3s", "base-10s", "none")]
    [string]$VideoRef = "motion-3s",

    [ValidateSet("16:9", "9:16", "1:1")]
    [string]$AspectRatio = "16:9",

    [ValidateSet("360p", "720p", "1080p", "4k")]
    [string]$Resolution = "720p",

    [string]$Voice = "Puck",
    [string]$Language = "pt-BR",
    [string]$PreviousInteractionId = "",
    [switch]$Transparent,
    [switch]$RawPrompt,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$ResourcesDir = Resolve-Path (Join-Path $PSScriptRoot "..\resources")

$AngleMap = @{
    "frente"      = Join-Path $ResourcesDir "full-personagem\frente.png"
    "semi-frente" = Join-Path $ResourcesDir "full-personagem\semi frente.png"
    "lado"        = Join-Path $ResourcesDir "full-personagem\lado.png"
    "semi-costas" = Join-Path $ResourcesDir "full-personagem\semi costas.png"
    "costas"      = Join-Path $ResourcesDir "full-personagem\costas.png"
}

$VideoRefMap = @{
    "motion-3s" = Join-Path $ResourcesDir "reference-video\tatu_motion_ref_3s.mp4"
    "base-10s"  = Join-Path $ResourcesDir "reference-video\tatu_base_10s.mp4"
}

$CharacterAnchor = "2D hand-drawn cartoon explainer animation at 24fps with crisp black ink outlines, subtle grainy vintage storybook texture, and warm cel shading — strictly 2D editorial illustration style, never 3D CGI. Character: the golden-ochre armadillo narrator from the reference images wearing round black-rimmed glasses, tall pointed ears with peach inner ears, striped snout and banded back shell, red knotted neckerchief, beige t-shirt under worn brown overalls with stitched knee patches, and three cream claws per hand/foot."

$StageAnchor = "Fixed static camera, single unbroken shot, no scene cuts. Composition: the armadillo stands on a grassy olive-ochre hilltop in the right third of the frame facing 3/4 left, while the left and center two-thirds of the sky act as an animated explanatory visual stage over rolling warm sepia countryside hills, cozy little houses with glowing windows, rounded trees, and wooden utility poles."

$argsList = @()

switch ($Mode) {
    "video" {
        $argsList += @("video", "-m", "gemini-omni-1.2-flash")
        $hasVideoRef = $false

        if ($PreviousInteractionId) {
            $argsList += @("--previous-interaction-id", $PreviousInteractionId)
        } else {
            $bodyImg = $AngleMap[$Angle]
            if (-not (Test-Path $bodyImg)) { throw "Asset de corpo nao encontrado: $bodyImg" }
            $argsList += @("-i", $bodyImg)

            if ($Expression -ne "none") {
                if ($ExpressionSet -eq "sideview") {
                    $exprImg = Join-Path $ResourcesDir "expressoes-sideview\tatu_$Expression 02.png"
                } else {
                    $exprImg = Join-Path $ResourcesDir "expressoes-variation\tatu_$Expression.png"
                }
                if (-not (Test-Path $exprImg)) { throw "Asset de expressao nao encontrado: $exprImg" }
                $argsList += @("-i", $exprImg)
            }

            if ($VideoRef -ne "none") {
                $vidFile = $VideoRefMap[$VideoRef]
                if (-not (Test-Path $vidFile)) { throw "Video-referencia nao encontrado: $vidFile" }
                $argsList += @("-i", $vidFile)
                $hasVideoRef = $true
            }

            $argsList += @("--aspect-ratio", $AspectRatio, "--resolution", $Resolution)
        }

        if ($RawPrompt) {
            $finalPrompt = $Prompt
        } elseif ($hasVideoRef) {
            $finalPrompt = "Use the reference images for the armadillo character's design and expression, and the reference video for the exact 2D animation motion style, 24fps timing, warm sepia-storybook palette, hilltop framing, and narrator delivery. $CharacterAnchor $StageAnchor $Prompt"
        } else {
            $finalPrompt = "Use the provided images as character and expression references rather than literal starting frames. $CharacterAnchor $Prompt"
        }

        $argsList += @("--out", $Out, $finalPrompt)
    }

    "image" {
        $bodyImg = $AngleMap[$Angle]
        if (-not (Test-Path $bodyImg)) { throw "Asset de corpo nao encontrado: $bodyImg" }
        $argsList += @("image", "-m", "gemini-nano-banana-3", "-i", $bodyImg)

        if ($Expression -ne "none") {
            if ($ExpressionSet -eq "sideview") {
                $exprImg = Join-Path $ResourcesDir "expressoes-sideview\tatu_$Expression 02.png"
            } else {
                $exprImg = Join-Path $ResourcesDir "expressoes-variation\tatu_$Expression.png"
            }
            if (Test-Path $exprImg) { $argsList += @("-i", $exprImg) }
        }

        if ($Transparent) {
            $argsList += @("--background", "transparent", "--output-mime-type", "image/png")
        } else {
            $argsList += @("--aspect-ratio", $AspectRatio)
        }

        $finalPrompt = if ($RawPrompt) { $Prompt } else { "$CharacterAnchor $Prompt" }
        $argsList += @("--out", $Out, $finalPrompt)
    }

    "tts" {
        $argsList += @("tts", "-m", "gemini-3.8-flash-tts", "--language", $Language, "--voice", $Voice, "--out", $Out, $Prompt)
    }

    "music" {
        $argsList += @("music", "-m", "lyria-4", "--out", $Out, $Prompt)
    }
}

$cli = Get-Command "gemini-api" -ErrorAction SilentlyContinue

if ($DryRun) {
    Write-Host "[DRY-RUN] Comando montado:" -ForegroundColor Cyan
    $pretty = ($argsList | ForEach-Object { if ($_ -match '\s') { "`"$_`"" } else { $_ } }) -join " "
    Write-Host "gemini-api $pretty"
    if ($cli) {
        & gemini-api @argsList --dry-run
    } else {
        Write-Host "[AVISO] 'gemini-api' nao encontrado no PATH. Instale via skill gemini-api-cli para executar." -ForegroundColor Yellow
    }
    exit 0
}

if (-not $cli) {
    throw "O comando 'gemini-api' nao foi encontrado no PATH. Instale o gemini-api CLI ou use -DryRun para inspecionar o comando."
}

& gemini-api @argsList
