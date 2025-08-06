<#
.SYNOPSIS
    Demonstration script for the Enhanced Browsing traffic generator.

.DESCRIPTION
    This script demonstrates various usage scenarios for the enhanced-browsing.ps1 script,
    showing different browser types, operating systems, and user agent configurations.

.EXAMPLE
    .\Demo_enhanced-browsing.ps1
    Runs all demonstration scenarios.

.NOTES
    Author: User Traffic Generator Team
    Version: 1.0.0
    Requires: enhanced-browsing.ps1, user_agents.json
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [ValidateRange(1, 10)]
    [int]$RequestCount = 3,
    
    [Parameter(Mandatory = $false)]
    [ValidateSet("work", "entertainment", "sports", "news", "finance")]
    [string[]]$Categories = @("work", "entertainment")
)

Write-Output "Enhanced Browsing Traffic Generator - Demonstration"
Write-Output "=================================================="
Write-Output ""

# Demo 1: Chrome on Windows
Write-Output "Demo 1: Chrome on Windows"
Write-Output "-------------------------"
try {
    & ".\enhanced-browsing.ps1" -RequestCount $RequestCount -Categories $Categories -BrowserType chrome -OperatingSystem windows -ShowUserAgent
}
catch {
    Write-Warning "Demo 1 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 2: Firefox on macOS
Write-Output "Demo 2: Firefox on macOS"
Write-Output "------------------------"
try {
    & ".\enhanced-browsing.ps1" -RequestCount $RequestCount -Categories $Categories -BrowserType firefox -OperatingSystem macos -ShowUserAgent
}
catch {
    Write-Warning "Demo 2 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 3: Safari on iOS (Mobile)
Write-Output "Demo 3: Safari Mobile on iOS"
Write-Output "-----------------------------"
try {
    & ".\enhanced-browsing.ps1" -RequestCount $RequestCount -Categories $Categories -BrowserType safari_mobile -OperatingSystem ios -ShowUserAgent
}
catch {
    Write-Warning "Demo 3 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 4: Chrome Mobile on Android
Write-Output "Demo 4: Chrome Mobile on Android"
Write-Output "--------------------------------"
try {
    & ".\enhanced-browsing.ps1" -RequestCount $RequestCount -Categories $Categories -BrowserType chrome_mobile -OperatingSystem android -ShowUserAgent
}
catch {
    Write-Warning "Demo 4 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 5: Edge on Windows
Write-Output "Demo 5: Edge on Windows"
Write-Output "-----------------------"
try {
    & ".\enhanced-browsing.ps1" -RequestCount $RequestCount -Categories $Categories -BrowserType edge -OperatingSystem windows -ShowUserAgent
}
catch {
    Write-Warning "Demo 5 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 6: Random User Agents
Write-Output "Demo 6: Random User Agents"
Write-Output "--------------------------"
try {
    & ".\enhanced-browsing.ps1" -RequestCount $RequestCount -Categories $Categories -RandomUserAgent -ShowUserAgent
}
catch {
    Write-Warning "Demo 6 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 7: Opera on Linux
Write-Output "Demo 7: Opera on Linux"
Write-Output "----------------------"
try {
    & ".\enhanced-browsing.ps1" -RequestCount $RequestCount -Categories $Categories -BrowserType opera -OperatingSystem linux -ShowUserAgent
}
catch {
    Write-Warning "Demo 7 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 8: Brave on macOS
Write-Output "Demo 8: Brave on macOS"
Write-Output "----------------------"
try {
    & ".\enhanced-browsing.ps1" -RequestCount $RequestCount -Categories $Categories -BrowserType brave -OperatingSystem macos -ShowUserAgent
}
catch {
    Write-Warning "Demo 8 failed: $($_.Exception.Message)"
}
Write-Output ""

Write-Output "Enhanced Browsing Demonstration Completed"
Write-Output "========================================="
Write-Output ""
Write-Output "Summary of demonstrated features:"
Write-Output "- Different browser types (Chrome, Firefox, Safari, Edge, Opera, Brave)"
Write-Output "- Different operating systems (Windows, macOS, Linux, iOS, Android)"
Write-Output "- Mobile browser simulation"
Write-Output "- Random user agent selection"
Write-Output "- User agent string display"
Write-Output ""
Write-Output "For more options, run: Get-Help .\enhanced-browsing.ps1 -Full" 
