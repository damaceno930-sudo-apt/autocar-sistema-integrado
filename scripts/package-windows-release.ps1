param(
  [ValidateSet('x64', 'x86')]
  [string]$Architecture = 'x64'
)
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { throw 'Node.js não encontrado.' }
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) { throw 'npm não encontrado.' }
if (-not (Test-Path 'node_modules')) { npm ci }
& (Join-Path $Root 'scripts\build-backend.ps1') -TargetArch $Architecture
if ($LASTEXITCODE -ne 0) { throw 'Falha ao compilar o backend Windows.' }
$BackendBinary = Join-Path $Root 'backend\bin\autocar-backend.exe'
if (-not (Test-Path $BackendBinary)) { throw "Backend nativo ausente após a compilação: $BackendBinary" }
if (Test-Path 'release') { Remove-Item 'release' -Recurse -Force }
if ($Architecture -eq 'x86') { npm run package:windows:x86 } else { npm run package:windows }
if ($LASTEXITCODE -ne 0) { throw 'Falha ao gerar o instalador cliente Windows.' }
$Version = node -p "require('./package.json').version"
$ServerDir = Join-Path $Root "release\AutoCar-Server-Windows-$Architecture-$Version"
New-Item -ItemType Directory -Force $ServerDir | Out-Null
Copy-Item 'backend\bin\autocar-backend.exe' (Join-Path $ServerDir 'autocar-backend.exe') -Force
Copy-Item 'deploy\autocar.env.example' (Join-Path $ServerDir 'autocar.env.example') -Force
Copy-Item 'deploy\backup-sqlite.sh' (Join-Path $ServerDir 'backup-sqlite.sh') -Force
Copy-Item 'MANUAL-INSTALACAO.md' (Join-Path $ServerDir 'MANUAL-INSTALACAO.md') -Force
Copy-Item 'MANUAL-USO.md' (Join-Path $ServerDir 'MANUAL-USO.md') -Force
@"
AutoCar Server Windows $Architecture

Execute autocar-backend.exe com AUTOCAR_ENV=production, AUTOCAR_DATA_DIR configurado e uma senha exclusiva em AUTOCAR_ADMIN_PASSWORD.
Para execução como serviço, use NSSM ou o Agendador de Tarefas do Windows conforme o manual.
"@ | Set-Content (Join-Path $ServerDir 'LEIA-ME.txt') -Encoding UTF8
$artifacts = Get-ChildItem 'release' -File -Recurse
if (-not $artifacts) { throw 'A pasta release ficou vazia.' }
$zip = $artifacts | Where-Object { $_.Extension -eq '.zip' }
$installer = $artifacts | Where-Object { $_.Name -like '*setup.exe' }
if (-not $zip) { throw 'O ZIP Windows não foi gerado.' }
if (-not $installer) { throw 'O instalador NSIS Windows não foi gerado.' }
$packagedBackend = $artifacts | Where-Object { $_.Name -eq 'autocar-backend.exe' }
if (-not $packagedBackend) { throw 'O backend nativo não foi encontrado no conteúdo do release.' }
Write-Host "Pacotes Windows cliente e servidor gerados em $Root\release"
$artifacts | Where-Object { $_.Extension -in '.exe', '.zip' } | Select-Object -ExpandProperty FullName
