<#
.SYNOPSIS
    Intelligent user pattern generator for realistic browsing simulation.

.DESCRIPTION
    This script loads user behavior profiles from data/user-patterns.json and generates
    realistic browsing patterns based on user types, time of day, and weighted
    site selection to create more human-like traffic in security logs.

.PARAMETER UserProfile
    Type of user profile to simulate. Options: business_professional, tech_enthusiast, 
    student, retail_shopper, news_reader, or random.

.PARAMETER TimeOfDay
    Time of day for browsing pattern. Options: morning, afternoon, evening, weekend, or random.

.PARAMETER SessionCount
    Number of browsing sessions to generate. Default is 1.

.PARAMETER SitesPerSession
    Number of sites to visit per session. If not specified, uses profile defaults.

.PARAMETER PatternFile
    Path to the user patterns JSON file. Default is "data/user-patterns.json".

.PARAMETER ShowDetails
    Switch to display detailed information about the generated pattern.

.EXAMPLE
    .\get-userpattern.ps1 -UserProfile business_professional -TimeOfDay morning
    Generates a morning browsing pattern for a business professional.

.EXAMPLE
    .\get-userpattern.ps1 -UserProfile random -SessionCount 3 -ShowDetails
    Generates 3 random browsing sessions with detailed output.

.NOTES
    Author: User Traffic Generator Team
    Version: 1.0.0
    Requires: PowerShell 5.1+, data/user-patterns.json file
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [ValidateSet("business_professional", "tech_enthusiast", "student", "retail_shopper", "news_reader", "random")]
    [string]$UserProfile = "random",
    
    [Parameter(Mandatory = $false)]
    [ValidateSet("morning", "afternoon", "evening", "weekend", "random")]
    [string]$TimeOfDay = "random",
    
    [Parameter(Mandatory = $false)]
    [ValidateRange(1, 10)]
    [int]$SessionCount = 1,
    
    [Parameter(Mandatory = $false)]
    [ValidateRange(1, 20)]
    [int]$SitesPerSession = 0,
    
    [Parameter(Mandatory = $false)]
    [ValidateNotNullOrEmpty()]
    [string]$PatternFile = "data/user-patterns.json",
    
    [Parameter(Mandatory = $false)]
    [switch]$ShowDetails
)

# Global variables
$script:UserPatterns = $null
$script:SelectedProfile = $null

<#
.SYNOPSIS
    Loads user patterns from the JSON file.

.DESCRIPTION
    Reads and parses the user patterns JSON file to populate the global patterns object.

.PARAMETER PatternFile
    Path to the user patterns JSON file.

.EXAMPLE
    Load-UserPatterns -PatternFile "data/user-patterns.json"
    Loads user patterns from the specified JSON file.
#>
function Load-UserPatterns {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$PatternFile
    )
    
    try {
        if (-not (Test-Path $PatternFile)) {
            throw "User patterns file not found: $PatternFile"
        }
        
        $jsonContent = Get-Content -Path $PatternFile -Raw -Encoding UTF8
        $script:UserPatterns = $jsonContent | ConvertFrom-Json
        
        Write-Output "Successfully loaded user patterns from $PatternFile"
        Write-Verbose "Available profiles: $($script:UserPatterns.user_profiles.PSObject.Properties.Name -join ', ')"
        Write-Verbose "Available categories: $($script:UserPatterns.categories.PSObject.Properties.Name -join ', ')"
    }
    catch {
        throw "Failed to load user patterns: $($_.Exception.Message)"
    }
}

<#
.SYNOPSIS
    Selects a user profile based on input parameters.

.DESCRIPTION
    Determines which user profile to use, either from the specified parameter
    or by random selection if "random" is specified.

.PARAMETER UserProfile
    The user profile to select or "random" for random selection.

.EXAMPLE
    $profile = Select-UserProfile -UserProfile "business_professional"
    Returns the business professional profile.
#>
function Select-UserProfile {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$UserProfile
    )
    
    try {
        if ($UserProfile -eq "random") {
            $availableProfiles = $script:UserPatterns.user_profiles.PSObject.Properties.Name
            $selectedProfile = Get-Random -InputObject $availableProfiles
            Write-Verbose "Randomly selected profile: $selectedProfile"
        }
        else {
            $selectedProfile = $UserProfile
        }
        
        $profile = $script:UserPatterns.user_profiles.$selectedProfile
        if ($null -eq $profile) {
            throw "Profile '$selectedProfile' not found in user patterns"
        }
        
        $script:SelectedProfile = $profile
        return $profile
    }
    catch {
        throw "Failed to select user profile: $($_.Exception.Message)"
    }
}

<#
.SYNOPSIS
    Determines the time of day for browsing patterns.

.DESCRIPTION
    Either uses the specified time of day or randomly selects one
    if "random" is specified.

.PARAMETER TimeOfDay
    The time of day to use or "random" for random selection.

.EXAMPLE
    $timeOfDay = Get-TimeOfDay -TimeOfDay "morning"
    Returns "morning" for browsing patterns.
#>
function Get-TimeOfDay {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$TimeOfDay
    )
    
    try {
        if ($TimeOfDay -eq "random") {
            $times = @("morning", "afternoon", "evening", "weekend")
            $selectedTime = Get-Random -InputObject $times
            Write-Verbose "Randomly selected time of day: $selectedTime"
            return $selectedTime
        }
        else {
            return $TimeOfDay
        }
    }
    catch {
        throw "Failed to determine time of day: $($_.Exception.Message)"
    }
}

<#
.SYNOPSIS
    Generates a browsing session based on user profile and time of day.

.DESCRIPTION
    Creates a realistic browsing session by selecting sites from the user's
    preferred categories based on their profile and the time of day.

.PARAMETER UserProfile
    The user profile object containing browsing preferences.

.PARAMETER TimeOfDay
    The time of day for browsing patterns.

.PARAMETER SitesPerSession
    Number of sites to include in the session. If 0, uses profile defaults.

.PARAMETER ShowDetails
    Switch to display detailed session information.

.EXAMPLE
    $session = Generate-BrowsingSession -UserProfile $profile -TimeOfDay "morning" -SitesPerSession 5
    Generates a morning browsing session with 5 sites.
#>
function Generate-BrowsingSession {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNull()]
        [object]$UserProfile,
        
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$TimeOfDay,
        
        [Parameter(Mandatory = $false)]
        [ValidateRange(1, 20)]
        [int]$SitesPerSession = 0,
        
        [Parameter(Mandatory = $false)]
        [switch]$ShowDetails
    )
    
    try {
        # Get browsing patterns for this time of day
        $browsingPatterns = $UserProfile.browsing_patterns.$TimeOfDay
        if ($null -eq $browsingPatterns) {
            throw "No browsing patterns found for $($UserProfile.name) at $TimeOfDay"
        }
        
        # Determine number of sites for this session
        if ($SitesPerSession -eq 0) {
            $sessionRange = $UserProfile.session_duration.$TimeOfDay
            $minSites = $sessionRange.min_sites
            $maxSites = $sessionRange.max_sites
            $actualSites = Get-Random -Minimum $minSites -Maximum ($maxSites + 1)
        }
        else {
            $actualSites = $SitesPerSession
        }
        
        # Select categories for this session
        $selectedCategories = $browsingPatterns | Sort-Object { Get-Random } | Select-Object -First (Get-Random -Minimum 2 -Maximum 5)
        
        $sessionSites = @()
        $sitesAdded = 0
        
        # Add sites from each selected category
        foreach ($category in $selectedCategories) {
            if ($sitesAdded -ge $actualSites) { break }
            
            $categoryData = $script:UserPatterns.categories.$category
            if ($categoryData) {
                # Select sites from this category based on weights
                $categorySites = $categoryData.sites
                $sitesToAdd = [math]::Min((Get-Random -Minimum 1 -Maximum 4), ($actualSites - $sitesAdded))
                
                for ($i = 0; $i -lt $sitesToAdd; $i++) {
                    if ($sitesAdded -ge $actualSites) { break }
                    
                    # Weighted selection based on site weights
                    $totalWeight = ($categorySites | Measure-Object -Property weight -Sum).Sum
                    $randomWeight = Get-Random -Minimum 0 -Maximum $totalWeight
                    $currentWeight = 0
                    
                    foreach ($site in $categorySites) {
                        $currentWeight += $site.weight
                        if ($currentWeight -gt $randomWeight) {
                            $sessionSites += @{
                                url = $site.url
                                category = $category
                                weight = $site.weight
                                tags = $site.tags
                            }
                            $sitesAdded++
                            break
                        }
                    }
                }
            }
        }
        
        # Shuffle the sites for realistic order
        $sessionSites = $sessionSites | Sort-Object { Get-Random }
        
        if ($ShowDetails) {
            Write-Output "📊 Generated browsing session:"
            Write-Output "   👤 Profile: $($UserProfile.name)"
            Write-Output "   ⏰ Time: $TimeOfDay"
            Write-Output "   📂 Categories: $($selectedCategories -join ', ')"
            Write-Output "   🌐 Sites: $($sessionSites.Count)"
            Write-Output "   📍 Sites:"
            foreach ($site in $sessionSites) {
                Write-Output "      - $($site.url) ($($site.category))"
            }
        }
        
        return @{
            Profile = $UserProfile.name
            TimeOfDay = $TimeOfDay
            Categories = $selectedCategories
            Sites = $sessionSites
            SiteCount = $sessionSites.Count
        }
    }
    catch {
        throw "Failed to generate browsing session: $($_.Exception.Message)"
    }
}

<#
.SYNOPSIS
    Generates multiple browsing sessions for a user.

.DESCRIPTION
    Creates multiple realistic browsing sessions based on the user profile
    and time of day patterns.

.PARAMETER UserProfile
    The user profile object.

.PARAMETER TimeOfDay
    The time of day for browsing patterns.

.PARAMETER SessionCount
    Number of sessions to generate.

.PARAMETER SitesPerSession
    Number of sites per session. If 0, uses profile defaults.

.PARAMETER ShowDetails
    Switch to display detailed information.

.EXAMPLE
    $sessions = Generate-UserPattern -UserProfile $profile -TimeOfDay "morning" -SessionCount 3
    Generates 3 morning browsing sessions for the user profile.
#>
function Generate-UserPattern {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNull()]
        [object]$UserProfile,
        
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$TimeOfDay,
        
        [Parameter(Mandatory = $false)]
        [ValidateRange(1, 10)]
        [int]$SessionCount = 1,
        
        [Parameter(Mandatory = $false)]
        [ValidateRange(1, 20)]
        [int]$SitesPerSession = 0,
        
        [Parameter(Mandatory = $false)]
        [switch]$ShowDetails
    )
    
    try {
        $sessions = @()
        
        for ($i = 0; $i -lt $SessionCount; $i++) {
            if ($ShowDetails) {
                Write-Output "`n🔄 Generating session $($i + 1)/$SessionCount..."
            }
            
            $session = Generate-BrowsingSession -UserProfile $UserProfile -TimeOfDay $TimeOfDay -SitesPerSession $SitesPerSession -ShowDetails:$ShowDetails
            $sessions += $session
        }
        
        return @{
            UserProfile = $UserProfile.name
            TimeOfDay = $TimeOfDay
            SessionCount = $SessionCount
            Sessions = $sessions
            TotalSites = ($sessions | Measure-Object -Property SiteCount -Sum).Sum
        }
    }
    catch {
        throw "Failed to generate user pattern: $($_.Exception.Message)"
    }
}

<#
.SYNOPSIS
    Main function to orchestrate user pattern generation.

.DESCRIPTION
    Coordinates the loading of patterns, profile selection, and session generation.

.PARAMETER UserProfile
    The user profile to simulate.

.PARAMETER TimeOfDay
    The time of day for browsing patterns.

.PARAMETER SessionCount
    Number of sessions to generate.

.PARAMETER SitesPerSession
    Number of sites per session.

.PARAMETER PatternFile
    Path to the patterns file.

.PARAMETER ShowDetails
    Switch for detailed output.

.EXAMPLE
    Start-UserPatternGeneration -UserProfile "business_professional" -TimeOfDay "morning" -ShowDetails
    Generates morning browsing patterns for a business professional.
#>
function Start-UserPatternGeneration {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $false)]
        [string]$UserProfile = "random",
        
        [Parameter(Mandatory = $false)]
        [string]$TimeOfDay = "random",
        
        [Parameter(Mandatory = $false)]
        [int]$SessionCount = 1,
        
        [Parameter(Mandatory = $false)]
        [int]$SitesPerSession = 0,
        
        [Parameter(Mandatory = $false)]
        [string]$PatternFile = "data/user-patterns.json",
        
        [Parameter(Mandatory = $false)]
        [switch]$ShowDetails
    )
    
    try {
        Write-Output "🎯 User Pattern Generator"
        Write-Output "========================"
        
        # Load user patterns
        Load-UserPatterns -PatternFile $PatternFile
        
        # Select user profile
        $profile = Select-UserProfile -UserProfile $UserProfile
        
        # Determine time of day
        $actualTimeOfDay = Get-TimeOfDay -TimeOfDay $TimeOfDay
        
        if ($ShowDetails) {
            Write-Output "👤 Selected Profile: $($profile.name)"
            Write-Output "⏰ Time of Day: $actualTimeOfDay"
            Write-Output "📊 Sessions to Generate: $SessionCount"
            Write-Output ""
        }
        
        # Generate user pattern
        $result = Generate-UserPattern -UserProfile $profile -TimeOfDay $actualTimeOfDay -SessionCount $SessionCount -SitesPerSession $SitesPerSession -ShowDetails:$ShowDetails
        
        if ($ShowDetails) {
            Write-Output "`n🎉 Pattern Generation Complete!"
            Write-Output "📈 Total Sessions: $($result.SessionCount)"
            Write-Output "🌐 Total Sites: $($result.TotalSites)"
            Write-Output "👤 Profile: $($result.UserProfile)"
            Write-Output "⏰ Time: $($result.TimeOfDay)"
        }
        
        return $result
    }
    catch {
        Write-Error "An error occurred during user pattern generation: $($_.Exception.Message)"
        return $null
    }
}

# Main script execution
try {
    Start-UserPatternGeneration -UserProfile $UserProfile -TimeOfDay $TimeOfDay -SessionCount $SessionCount -SitesPerSession $SitesPerSession -PatternFile $PatternFile -ShowDetails:$ShowDetails
}
catch {
    Write-Error "An error occurred: $($_.Exception.Message)"
    exit 1
} 
