# Diagnostic script for SSH automation issues
Write-Host "=== CHECKING ENVIRONMENT ==="
Write-Host "Current Directory: $(Get-Location)"
Write-Host "PowerShell Version: $($PSVersionTable.PSVersion)"
Write-Host "Execution Policy: $(Get-ExecutionPolicy)"

Write-Host "=== CHECKING SSH CONFIG ==="
if (Test-Path "$env:USERPROFILE\.ssh\config") {
    Write-Host "SSH config exists"
    $sshConfig = Get-Content "$env:USERPROFILE\.ssh\config" -ErrorAction SilentlyContinue
    $sshConfig | Select-String -Pattern "ansible|lint" -ErrorAction SilentlyContinue
} else {
    Write-Host "No SSH config found"
}

Write-Host "=== CHECKING FOR ANSIBLE-LINT ==="
$ansiblePaths = @("$env:USERPROFILE\.local\bin", "$env:APPDATA\Python\Scripts")
foreach ($path in $ansiblePaths) {
    if (Test-Path $path) {
        Write-Host "Checking: $path"
        Get-ChildItem $path -Name -ErrorAction SilentlyContinue | Where-Object { $_ -like "*ansible*" -or $_ -like "*lint*" }
    }
}

Write-Host "=== TESTING SIMPLE SSH ==="
ssh -o ConnectTimeout=5 packetmonk@172.16.254.103 "echo 'SSH test successful'"
