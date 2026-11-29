# Mantenimiento de Windows 10/11. Ejecutar como administrador.
#Requires -RunAsAdministrator
Clear-Host
Write-Host 'OPTIMIZACION DE WINDOWS' -ForegroundColor Cyan
Write-Host '[1/6] Limpiando archivos temporales antiguos...' -ForegroundColor Yellow
$paths = @($env:TEMP, "$env:windir\Temp")
$limite = (Get-Date).AddDays(-7)
foreach ($path in $paths) {
    Get-ChildItem -LiteralPath $path -Recurse -File -Force -ErrorAction SilentlyContinue |
        Where-Object { $_.LastWriteTime -lt $limite } |
        Remove-Item -Force -ErrorAction SilentlyContinue
}
Write-Host '[2/6] Reparando imagen de Windows...' -ForegroundColor Yellow
DISM.exe /Online /Cleanup-Image /RestoreHealth
if ($LASTEXITCODE -ne 0) { Write-Warning "DISM: codigo $LASTEXITCODE" }
Write-Host '[3/6] Verificando archivos del sistema...' -ForegroundColor Yellow
sfc.exe /scannow
if ($LASTEXITCODE -ne 0) { Write-Warning "SFC: codigo $LASTEXITCODE" }
Write-Host '[4/6] Limpiando componentes...' -ForegroundColor Yellow
DISM.exe /Online /Cleanup-Image /StartComponentCleanup
if ($LASTEXITCODE -ne 0) { Write-Warning "DISM: codigo $LASTEXITCODE" }
Write-Host '[5/6] Optimizando unidad del sistema...' -ForegroundColor Yellow
defrag.exe $env:SystemDrive /O /U /V
if ($LASTEXITCODE -ne 0) { Write-Warning "Defrag: codigo $LASTEXITCODE" }
Write-Host '[6/6] Programas de inicio...' -ForegroundColor Yellow
Get-CimInstance Win32_StartupCommand | Select-Object Name, Location, User | Format-Table -AutoSize
Write-Host 'Proceso terminado. Revisa los resultados y reinicia el equipo.' -ForegroundColor Green
