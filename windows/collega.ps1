# Da lanciare UNA volta dopo aver generato il token di @corpixel.body (e di nuovo a ogni rinnovo).
# 1. salva il token nei Secrets di GitHub, senza mostrarlo
# 2. accende la pubblicazione automatica su GitHub
# 3. crea le due attività di Windows di riserva (18:05 e 18:35 pubblica, 9:45 controlla il token)
# 4. prova: token valido e prossimo reel accettato da Instagram. NON pubblica niente a mano.
$repo = 'carnedasosa/corpixel-instagram'
$gh = 'C:\Program Files\GitHub CLI\gh.exe'
$base = Split-Path $PSScriptRoot -Parent
$giro = Join-Path $PSScriptRoot 'giro.ps1'

Write-Host "`n1/4  Token" -ForegroundColor Cyan
python -X utf8 (Join-Path $base 'pubblicazione\imposta_token.py')
if ($LASTEXITCODE -ne 0) { Write-Host 'Mi fermo qui: il token non è stato salvato.' -ForegroundColor Yellow; exit 1 }

Write-Host "`n2/4  Accendo la pubblicazione su GitHub" -ForegroundColor Cyan
$stato = & $gh workflow list -R $repo --all --json name,state --jq '.[0].state'
if ($stato -ne 'active') { & $gh workflow enable pubblica.yml -R $repo }
if ($LASTEXITCODE -ne 0) { Write-Host 'GitHub non ha risposto: riprova tra poco.' -ForegroundColor Yellow; exit 1 }

Write-Host "`n3/4  Attività di Windows" -ForegroundColor Cyan
function Attivita($nome, $modo, $ore) {
    $a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$giro`" -Modo $modo"
    $t = $ore | ForEach-Object { New-ScheduledTaskTrigger -Daily -At $_ }
    $s = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 30)
    Register-ScheduledTask -TaskName $nome -Action $a -Trigger $t -Settings $s -Force -ErrorAction Stop | Out-Null
    Write-Host "  $nome"
}
try {
    Attivita 'Corpixel - pubblica reel' 'pubblica' @('18:05', '18:35')
    Attivita 'Corpixel - controlla token' 'token' @('09:45')
} catch { Write-Host "Attività non create: $($_.Exception.Message)" -ForegroundColor Yellow; exit 1 }

Write-Host "`n4/4  Prova (qualche minuto, non pubblica niente)" -ForegroundColor Cyan
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File $giro -Modo token
if ($LASTEXITCODE -ne 0) { exit 1 }
Write-Host '  token valido'
& git -C $base pull -q --rebase
$cal = Get-Content (Join-Path $base 'pubblicazione\calendario.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$fatti = (Get-Content (Join-Path $base 'pubblicazione\pubblicati.json') -Raw -Encoding UTF8 | ConvertFrom-Json).PSObject.Properties.Name
$prossimo = $cal.post | Where-Object { $fatti -notcontains $_.id } | Select-Object -First 1
if ($prossimo) {
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $giro -Modo verifica -Reel $prossimo.id
    if ($LASTEXITCODE -ne 0) { exit 1 }
    Write-Host "  $($prossimo.id): accettato da Instagram, uscirà il $($prossimo.quando.Replace('T', ' alle '))"
}
Write-Host "`nFatto: Corpixel pubblica da solo.`n" -ForegroundColor Green
