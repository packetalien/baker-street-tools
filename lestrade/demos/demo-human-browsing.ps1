<#
.SYNOPSIS
    Demonstration script for the Human Browsing Simulator.

.DESCRIPTION
    This script demonstrates various usage scenarios for the Human_Browsing.ps1 script,
    showing different browsing modes, personas, and realistic human-like behavior.

.EXAMPLE
    .\Demo_Human_Browsing.ps1
    Runs all demonstration scenarios.

.NOTES
    Author: User Traffic Generator Team
    Version: 1.0.0
    Requires: Human_Browsing.ps1, user_patterns.json, user_agents.json
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [ValidateRange(1, 3)]
    [int]$DemoCount = 2,
    
    [Parameter(Mandatory = $false)]
    [switch]$ShowDetails
)

Write-Output "🤖 Human Browsing Simulator - Demonstration"
Write-Output "=========================================="
Write-Output "Mantra: 'Slow is smooth, smooth is fast'"
Write-Output ""

# Demo 1: Browse All Mode
Write-Output "Demo 1: Browse All Mode - Complete Site Coverage"
Write-Output "================================================"
Write-Output "This mode browses ALL sites in the user_patterns.json file in random order."
Write-Output "Perfect for comprehensive traffic generation across all categories."
Write-Output ""
try {
    & ".\Human_Browsing.ps1" -BrowseMode browse_all -SessionDuration "10-20" -LinksPerSession "1-2" -ShowDetails:$ShowDetails
}
catch {
    Write-Warning "Demo 1 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 2: Persona Browse - Business Professional
Write-Output "Demo 2: Persona Browse - Business Professional (Morning)"
Write-Output "======================================================="
Write-Output "This mode simulates a business professional browsing during morning hours."
Write-Output "Focuses on business, news, and finance sites with realistic timing."
Write-Output ""
try {
    & ".\Human_Browsing.ps1" -BrowseMode persona_browse -UserProfile business_professional -TimeOfDay morning -SessionDuration "15-30" -LinksPerSession "2-3" -ShowDetails:$ShowDetails
}
catch {
    Write-Warning "Demo 2 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 3: Persona Browse - Tech Enthusiast
Write-Output "Demo 3: Persona Browse - Tech Enthusiast (Evening)"
Write-Output "=================================================="
Write-Output "This mode simulates a tech enthusiast browsing during evening hours."
Write-Output "Focuses on technology, gaming, and social media with longer sessions."
Write-Output ""
try {
    & ".\Human_Browsing.ps1" -BrowseMode persona_browse -UserProfile tech_enthusiast -TimeOfDay evening -SessionDuration "20-40" -LinksPerSession "2-4" -ShowDetails:$ShowDetails
}
catch {
    Write-Warning "Demo 3 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 4: Persona Browse - Student
Write-Output "Demo 4: Persona Browse - Student (Afternoon)"
Write-Output "============================================"
Write-Output "This mode simulates a student browsing during afternoon hours."
Write-Output "Focuses on education, social media, and entertainment with shorter sessions."
Write-Output ""
try {
    & ".\Human_Browsing.ps1" -BrowseMode persona_browse -UserProfile student -TimeOfDay afternoon -SessionDuration "10-25" -LinksPerSession "1-3" -ShowDetails:$ShowDetails
}
catch {
    Write-Warning "Demo 4 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 5: Persona Browse - Retail Shopper
Write-Output "Demo 5: Persona Browse - Retail Shopper (Weekend)"
Write-Output "================================================="
Write-Output "This mode simulates a retail shopper browsing during weekend hours."
Write-Output "Focuses on shopping, entertainment, and social media with moderate sessions."
Write-Output ""
try {
    & ".\Human_Browsing.ps1" -BrowseMode persona_browse -UserProfile retail_shopper -TimeOfDay weekend -SessionDuration "15-35" -LinksPerSession "2-4" -ShowDetails:$ShowDetails
}
catch {
    Write-Warning "Demo 5 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 6: Human Browse Mode
Write-Output "Demo 6: Human Browse Mode - Random Persona Selection"
Write-Output "===================================================="
Write-Output "This mode randomly selects a persona and time of day for browsing."
Write-Output "Perfect for unpredictable, realistic human-like traffic patterns."
Write-Output ""
try {
    & ".\Human_Browsing.ps1" -BrowseMode human_browse -SessionDuration "15-45" -LinksPerSession "1-3" -ShowDetails:$ShowDetails
}
catch {
    Write-Warning "Demo 6 failed: $($_.Exception.Message)"
}
Write-Output ""

# Demo 7: All Personas - Morning Comparison
Write-Output "Demo 7: All Personas - Morning Comparison"
Write-Output "========================================="
Write-Output "This demo shows how different personas behave during morning hours."
Write-Output "Demonstrates the variety in browsing patterns across user types."
Write-Output ""
$personas = @("business_professional", "tech_enthusiast", "student", "retail_shopper", "news_reader")
foreach ($persona in $personas) {
    Write-Output "`n  👤 $persona (morning):"
    try {
        & ".\Human_Browsing.ps1" -BrowseMode persona_browse -UserProfile $persona -TimeOfDay morning -SessionDuration "10-20" -LinksPerSession "1-2" -ShowDetails:$false
    }
    catch {
        Write-Warning "  Failed for $persona`: $($_.Exception.Message)"
    }
}
Write-Output ""

# Demo 8: All Times - Business Professional
Write-Output "Demo 8: All Times - Business Professional"
Write-Output "======================================="
Write-Output "This demo shows how a business professional behaves at different times."
Write-Output "Demonstrates time-based browsing pattern variations."
Write-Output ""
$times = @("morning", "afternoon", "evening", "weekend")
foreach ($time in $times) {
    Write-Output "`n  ⏰ $time`:"
    try {
        & ".\Human_Browsing.ps1" -BrowseMode persona_browse -UserProfile business_professional -TimeOfDay $time -SessionDuration "10-20" -LinksPerSession "1-2" -ShowDetails:$false
    }
    catch {
        Write-Warning "  Failed for $time`: $($_.Exception.Message)"
    }
}
Write-Output ""

Write-Output "🎉 Human Browsing Demonstration Completed"
Write-Output "======================================="
Write-Output ""
Write-Output "Summary of demonstrated features:"
Write-Output "- Browse All Mode: Complete site coverage in random order"
Write-Output "- Persona Browse Mode: Realistic user-specific browsing patterns"
Write-Output "- Human Browse Mode: Random persona selection for unpredictability"
Write-Output "- Link Prediction: Intelligent link selection based on site type"
Write-Output "- Realistic Timing: Natural reading, clicking, and pause intervals"
Write-Output "- Site Type Detection: Automatic categorization for link prediction"
Write-Output "- Persona-Specific Behavior: Different patterns for different user types"
Write-Output "- Time-Based Patterns: Morning, afternoon, evening, and weekend variations"
Write-Output ""
Write-Output "Key Human-Like Features:"
Write-Output "- Reading time before clicking links"
Write-Output "- Natural pause intervals between actions"
Write-Output "- Realistic session durations (15-45 seconds)"
Write-Output "- 1-3 link clicks per session"
Write-Output "- Site type-based link prediction"
Write-Output "- Persona-specific browsing preferences"
Write-Output ""
Write-Output "For more options, run: Get-Help .\Human_Browsing.ps1 -Full"
Write-Output ""
Write-Output "Example usage scenarios:"
Write-Output "  .\Human_Browsing.ps1 -BrowseMode browse_all -ShowDetails"
Write-Output "  .\Human_Browsing.ps1 -BrowseMode persona_browse -UserProfile business_professional -TimeOfDay morning"
Write-Output "  .\Human_Browsing.ps1 -BrowseMode human_browse -SessionDuration '20-60' -LinksPerSession '2-5'"
Write-Output ""
Write-Output "Remember: 'Slow is smooth, smooth is fast' - Realistic human browsing takes time!" 