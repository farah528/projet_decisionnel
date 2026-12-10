$root = Resolve-Path "$PSScriptRoot\.."
$envFile = Join-Path $root '.env'
$vars = @{}
Get-Content $envFile | Where-Object { $_ -match '^[A-Za-z_][A-Za-z0-9_]*=' } | ForEach-Object { $key,$value = $_ -split '=',2; $vars[$key] = $value }
$body = Get-Content -Raw (Join-Path $root 'config\debezium\connector.json')
$body = $body.Replace('__POSTGRES_USER__', $vars['POSTGRES_USER']).Replace('__POSTGRES_PASSWORD__', $vars['POSTGRES_PASSWORD'])
Invoke-RestMethod -Method Post -Uri "http://localhost:8083/connectors" -ContentType "application/json" -Body $body

