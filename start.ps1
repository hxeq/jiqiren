Write-Host "=== 启动 QQ Bot + torsniff ==="

$botDir = "C:\Users\A\Desktop\qq_bot"
$torsniff = Join-Path $botDir "torsniff.exe"

if (-not (Test-Path $torsniff)) {
    Write-Host "错误: 找不到 torsniff.exe" -ForegroundColor Red
    exit 1
}

Write-Host "[1/2] 启动 DHT 种子嗅探器 torsniff..."
$torsniffProc = Start-Process -FilePath $torsniff -ArgumentList "--save-to-disk", "--web-addr", ":8080" -WindowStyle Minimized -PassThru
Start-Sleep -Seconds 2

Write-Host "[2/2] 启动 QQ 机器人..."
$botProc = Start-Process -FilePath "python" -ArgumentList "src/main.py" -WorkingDirectory $botDir -WindowStyle Minimized -PassThru

Write-Host " "
Write-Host "全部启动完成！" -ForegroundColor Green
Write-Host "  torsniff: http://127.0.0.1:8080 (后台)"
Write-Host "  QQ Bot:   http://127.0.0.1:28080 (后台)"
Write-Host " "
Write-Host "按任意键关闭所有服务..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

Stop-Process -Id $torsniffProc.Id -Force -ErrorAction SilentlyContinue
Stop-Process -Id $botProc.Id -Force -ErrorAction SilentlyContinue
Write-Host "已关闭"
