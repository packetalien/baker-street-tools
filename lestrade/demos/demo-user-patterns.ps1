<#
.SYNOPSIS
    Demonstration script for the User Pattern Generator.

.DESCRIPTION
    This script demonstrates various usage scenarios for the Get-UserPattern.ps1 script,
    showing different user profiles, time of day patterns, and realistic browsing behaviors.

.EXAMPLE
    .\Demo_User_Patterns.ps1
    Runs all demonstration scenarios.

.NOTES
    Author: User Traffic Generator Team
    Version: 1.0.0
    Requires: Get-UserPattern.ps1, user_patterns.json
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [ValidateRange(1, 5)]
    [int]$SessionCount = 2,
    
    [Parameter(Mandatory = $false)]
    [switch]$ShowDetails
)

Write-Output "User Pattern Generator - Demonstration"
Write-Output "====================================="
Write-Output ""

# Demo 1: Business Professional - Morning Pattern
Write-Output "Demo 1: Business Professional - Morning Pattern"
Write-Output "-----------------------------------------------"
try {
    & ".\Get-UserPattern.ps1" -UserProfile business_professional -TimeOfDay morning -SessionCount $SessionCount -ShowDetails:$ShowDetails
}
catch {
    Write-Warning "Demo 1 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 2: Tech Enthusiast - Evening Pattern
Write-Output "Demo 2: Tech Enthusiast - Evening Pattern"
Write-Output "------------------------------------------"
try {
    & ".\Get-UserPattern.ps1" -UserProfile tech_enthusiast -TimeOfDay evening -SessionCount $SessionCount -ShowDetails:$ShowDetails
}
catch {
    Write-Warning "Demo 2 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 3: Student - Afternoon Pattern
Write-Output "Demo 3: Student - Afternoon Pattern"
Write-Output "-----------------------------------"
try {
    & ".\Get-UserPattern.ps1" -UserProfile student -TimeOfDay afternoon -SessionCount $SessionCount -ShowDetails:$ShowDetails
}
catch {
    Write-Warning "Demo 3 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 4: Retail Shopper - Weekend Pattern
Write-Output "Demo 4: Retail Shopper - Weekend Pattern"
Write-Output "-----------------------------------------"
try {
    & ".\Get-UserPattern.ps1" -UserProfile retail_shopper -TimeOfDay weekend -SessionCount $SessionCount -ShowDetails:$ShowDetails
}
catch {
    Write-Warning "Demo 4 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 5: News Reader - Morning Pattern
Write-Output "Demo 5: News Reader - Morning Pattern"
Write-Output "--------------------------------------"
try {
    & ".\Get-UserPattern.ps1" -UserProfile news_reader -TimeOfDay morning -SessionCount $SessionCount -ShowDetails:$ShowDetails
}
catch {
    Write-Warning "Demo 5 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 6: Random Profiles - Random Times
Write-Output "Demo 6: Random Profiles - Random Times"
Write-Output "----------------------------------------"
try {
    & ".\Get-UserPattern.ps1" -UserProfile random -TimeOfDay random -SessionCount $SessionCount -ShowDetails:$ShowDetails
}
catch {
    Write-Warning "Demo 6 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 7: Business Professional - All Times of Day
Write-Output "Demo 7: Business Professional - All Times of Day"
Write-Output "------------------------------------------------"
$timeOfDayOptions = @("morning", "afternoon", "evening", "weekend")
foreach ($timeOfDay in $timeOfDayOptions) {
    Write-Output "`n  $timeOfDay`:"
    try {
        & ".\Get-UserPattern.ps1" -UserProfile business_professional -TimeOfDay $timeOfDay -SessionCount 1 -ShowDetails:$false
    }
    catch {
        Write-Warning "  Failed for $timeOfDay`: $($_.Exception.Message)"
    }
}
Write-Output ""

# Demo 8: All Profiles - Morning Comparison
Write-Output "Demo 8: All Profiles - Morning Comparison"
Write-Output "------------------------------------------"
$profileOptions = @("business_professional", "tech_enthusiast", "student", "retail_shopper", "news_reader")
foreach ($profile in $profileOptions) {
    Write-Output "`n  $profile`:"
    try {
        & ".\Get-UserPattern.ps1" -UserProfile $profile -TimeOfDay morning -SessionCount 1 -ShowDetails:$false
    }
    catch {
        Write-Warning "  Failed for $profile`: $($_.Exception.Message)"
    }
}
Write-Output ""

Write-Output "User Pattern Demonstration Completed"
Write-Output "==================================="
Write-Output ""
Write-Output "Summary of demonstrated features:"
Write-Output "- Different user profiles (Business Professional, Tech Enthusiast, Student, Retail Shopper, News Reader)"
Write-Output "- Time-based browsing patterns (Morning, Afternoon, Evening, Weekend)"
Write-Output "- Weighted site selection based on user preferences"
Write-Output "- Realistic session durations and site counts"
Write-Output "- Category-based browsing patterns"
Write-Output "- Random profile and time selection"
Write-Output ""
Write-Output "For more options, run: Get-Help .\Get-UserPattern.ps1 -Full"
Write-Output ""
Write-Output "Example usage scenarios:"
Write-Output "  .\Get-UserPattern.ps1 -UserProfile business_professional -TimeOfDay morning -ShowDetails"
Write-Output "  .\Get-UserPattern.ps1 -UserProfile random -SessionCount 5 -ShowDetails"
Write-Output "  .\Get-UserPattern.ps1 -UserProfile tech_enthusiast -TimeOfDay evening -SitesPerSession 8" 