$ErrorActionPreference = 'Stop'
$target = Join-Path $PSScriptRoot '..\data\raw\ai4i2020.zip'
$url = 'https://archive.ics.uci.edu/static/public/601/ai4i+2020+predictive+maintenance+dataset.zip'
New-Item -ItemType Directory -Force (Split-Path $target) | Out-Null
Invoke-WebRequest -Uri $url -OutFile $target
Expand-Archive -LiteralPath $target -DestinationPath (Split-Path $target) -Force
Write-Output "Dataset téléchargé dans data/raw. Renommer le CSV métier en data/raw/ai4i2020.csv si nécessaire."

