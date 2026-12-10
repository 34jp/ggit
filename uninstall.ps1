# ggit uninstaller fuer Windows
$dest = "$env:LOCALAPPDATA\ggit"
Remove-Item -Recurse -Force $dest -ErrorAction SilentlyContinue
$path = [Environment]::GetEnvironmentVariable("Path", "User")
$new = ($path -split ";" | Where-Object { $_ -ne $dest -and $_ -ne "" }) -join ";"
[Environment]::SetEnvironmentVariable("Path", $new, "User")
Write-Host "g entfernt."
