<#
.SYNOPSIS
    Human-like browsing simulation with link prediction and realistic timing.

.DESCRIPTION
    This script simulates realistic human browsing behavior by analyzing websites,
    predicting next links based on common user patterns, and implementing natural
    timing intervals that mimic human behavior. Features include link prediction,
    realistic click patterns, and persona-based browsing.

.PARAMETER BrowseMode
    Browsing mode to use. Options: browse_all, persona_browse, or human_browse.

.PARAMETER UserProfile
    User profile for persona-based browsing. Required when BrowseMode is persona_browse.

.PARAMETER TimeOfDay
    Time of day for browsing patterns. Required when BrowseMode is persona_browse.

.PARAMETER SessionDuration
    Duration range for each browsing session in seconds. Default is 15-45 seconds.

.PARAMETER LinksPerSession
    Number of links to click per session. Default is 1-3 links.

.PARAMETER PatternFile
    Path to the user patterns JSON file. Default is "user_patterns.json".

.PARAMETER UserAgentFile
    Path to the user agents JSON file. Default is "user_agents.json".

.PARAMETER BrowserType
    Type of browser to simulate for user agent selection.

.PARAMETER OperatingSystem
    Operating system to simulate for user agent selection.

.PARAMETER ShowDetails
    Switch to display detailed browsing information.

.EXAMPLE
    .\Human_Browsing.ps1 -BrowseMode browse_all
    Browses all sites in random order with human-like behavior.

.EXAMPLE
    .\Human_Browsing.ps1 -BrowseMode persona_browse -UserProfile business_professional -TimeOfDay morning
    Browses using business professional persona with morning patterns.

.EXAMPLE
    .\Human_Browsing.ps1 -BrowseMode human_browse -SessionDuration "20-60" -LinksPerSession "2-5"
    Browses with custom human-like parameters.

.NOTES
    Author: User Traffic Generator Team
    Version: 1.0.0
    Requires: PowerShell 5.1+, user_patterns.json, user_agents.json
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("browse_all", "persona_browse", "human_browse")]
    [string]$BrowseMode,
    
    [Parameter(Mandatory = $false)]
    [ValidateSet("business_professional", "tech_enthusiast", "student", "retail_shopper", "news_reader", "random")]
    [string]$UserProfile = "random",
    
    [Parameter(Mandatory = $false)]
    [ValidateSet("morning", "afternoon", "evening", "weekend", "random")]
    [string]$TimeOfDay = "random",
    
    [Parameter(Mandatory = $false)]
    [ValidatePattern("^\d+-\d+$")]
    [string]$SessionDuration = "15-45",
    
    [Parameter(Mandatory = $false)]
    [ValidatePattern("^\d+-\d+$")]
    [string]$LinksPerSession = "1-3",
    
    [Parameter(Mandatory = $false)]
    [ValidateNotNullOrEmpty()]
    [string]$PatternFile = "data/user-patterns.json",
    
    [Parameter(Mandatory = $false)]
    [ValidateNotNullOrEmpty()]
    [string]$UserAgentFile = "data/user-agents.json",
    
    [Parameter(Mandatory = $false)]
    [ValidateSet("chrome", "firefox", "safari", "edge", "opera", "brave", "chrome_mobile", "firefox_mobile", "safari_mobile")]
    [string]$BrowserType = "chrome",
    
    [Parameter(Mandatory = $false)]
    [ValidateSet("windows", "macos", "linux", "android", "ios")]
    [string]$OperatingSystem = "windows",
    
    [Parameter(Mandatory = $false)]
    [switch]$ShowDetails
)

# Global variables
$script:UserPatterns = $null
$script:UserAgents = $null
$script:CurrentUserAgent = $null

# Common link patterns for different site types
$script:LinkPatterns = @{
    "news" = @(
        "article", "story", "news", "latest", "breaking", "politics", "business", "technology", "sports", "entertainment",
        "world", "national", "local", "opinion", "editorial", "analysis", "feature", "investigation", "exclusive"
    )
    "shopping" = @(
        "product", "item", "buy", "purchase", "cart", "checkout", "sale", "deal", "offer", "discount",
        "category", "brand", "new", "featured", "popular", "trending", "reviews", "ratings", "specifications"
    )
    "social" = @(
        "profile", "post", "share", "like", "comment", "follow", "trending", "explore", "discover", "feed",
        "stories", "reels", "videos", "photos", "messages", "notifications", "settings", "help", "about"
    )
    "business" = @(
        "dashboard", "projects", "tasks", "calendar", "meetings", "reports", "analytics", "settings", "profile",
        "team", "collaboration", "documents", "files", "integrations", "help", "support", "pricing", "features"
    )
    "entertainment" = @(
        "watch", "play", "stream", "listen", "music", "video", "movie", "show", "episode", "season",
        "artist", "album", "playlist", "genre", "trending", "recommendations", "search", "browse", "favorites"
    )
    "technology" = @(
        "download", "install", "update", "version", "release", "documentation", "tutorial", "guide", "api",
        "developer", "community", "forum", "blog", "news", "reviews", "comparison", "benchmarks", "specs"
    )
    "finance" = @(
        "portfolio", "watchlist", "trading", "markets", "stocks", "bonds", "funds", "analysis", "charts",
        "news", "research", "earnings", "dividends", "sectors", "indices", "currencies", "commodities"
    )
    "sports" = @(
        "scores", "schedule", "standings", "stats", "players", "teams", "games", "highlights", "news",
        "tickets", "shop", "fantasy", "picks", "odds", "live", "recap", "analysis", "photos", "videos"
    )
}

# Site type detection patterns
$script:SiteTypePatterns = @{
    "news" = @("news", "bbc", "cnn", "reuters", "nytimes", "guardian", "washingtonpost", "bloomberg", "wsj", "ft")
    "shopping" = @("amazon", "ebay", "walmart", "target", "bestbuy", "apple", "microsoft", "etsy", "wayfair", "nike")
    "social" = @("facebook", "instagram", "twitter", "linkedin", "tiktok", "reddit", "discord", "snapchat", "pinterest")
    "business" = @("slack", "zoom", "asana", "trello", "salesforce", "office", "notion", "figma", "canva", "hubspot")
    "entertainment" = @("youtube", "netflix", "spotify", "hulu", "disneyplus", "twitch", "hbo", "pandora", "audible")
    "technology" = @("github", "stackoverflow", "techcrunch", "theverge", "wired", "cnet", "ars-technica", "engadget")
    "finance" = @("marketwatch", "robinhood", "fidelity", "etrade", "bloomberg", "cnbc", "yahoo", "tradingview")
    "sports" = @("nba", "nfl", "mlb", "nhl", "espn", "bleacherreport", "si", "cbssports", "foxsports")
}

<#
.SYNOPSIS
    Loads user patterns and user agents from JSON files.

.DESCRIPTION
    Loads both user patterns and user agents data for the browsing simulation.

.EXAMPLE
    Load-BrowsingData -PatternFile "user_patterns.json" -UserAgentFile "user_agents.json"
    Loads both pattern and user agent data.
#>
function Load-BrowsingData {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$PatternFile,
        
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$UserAgentFile
    )
    
    try {
        # Load user patterns
        if (-not (Test-Path $PatternFile)) {
            throw "User patterns file not found: $PatternFile"
        }
        $jsonContent = Get-Content -Path $PatternFile -Raw -Encoding UTF8
        $script:UserPatterns = $jsonContent | ConvertFrom-Json
        
        # Load user agents
        if (-not (Test-Path $UserAgentFile)) {
            throw "User agents file not found: $UserAgentFile"
        }
        $jsonContent = Get-Content -Path $UserAgentFile -Raw -Encoding UTF8
        $script:UserAgents = $jsonContent | ConvertFrom-Json
        
        Write-Output "Successfully loaded browsing data"
        Write-Verbose "Available profiles: $($script:UserPatterns.user_profiles.PSObject.Properties.Name -join ', ')"
        Write-Verbose "Available categories: $($script:UserPatterns.categories.PSObject.Properties.Name -join ', ')"
    }
    catch {
        throw "Failed to load browsing data: $($_.Exception.Message)"
    }
}

<#
.SYNOPSIS
    Detects the type of website based on URL patterns.

.DESCRIPTION
    Analyzes a URL to determine the most likely site type for link prediction.

.PARAMETER Url
    The URL to analyze.

.EXAMPLE
    $siteType = Get-SiteType -Url "https://www.bbc.com/news"
    Returns "news" for BBC news site.
#>
function Get-SiteType {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Url
    )
    
    try {
        $domain = ([System.Uri]$Url).Host.ToLower()
        
        foreach ($type in $script:SiteTypePatterns.Keys) {
            foreach ($pattern in $script:SiteTypePatterns[$type]) {
                if ($domain -like "*$pattern*") {
                    return $type
                }
            }
        }
        
        # Default to "general" if no specific pattern matches
        return "general"
    }
    catch {
        Write-Warning "Failed to analyze URL: $($_.Exception.Message)"
        return "general"
    }
}

<#
.SYNOPSIS
    Predicts likely next links based on site type and user behavior.

.DESCRIPTION
    Generates realistic link predictions based on site type, common user patterns,
    and persona-specific behavior.

.PARAMETER SiteType
    The type of website being browsed.

.PARAMETER UserProfile
    The user profile for persona-specific predictions.

.PARAMETER LinkCount
    Number of links to predict.

.EXAMPLE
    $predictedLinks = Get-PredictedLinks -SiteType "news" -UserProfile "business_professional" -LinkCount 3
    Returns 3 predicted links for a news site based on business professional behavior.
#>
function Get-PredictedLinks {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$SiteType,
        
        [Parameter(Mandatory = $false)]
        [ValidateNotNullOrEmpty()]
        [string]$UserProfile = "random",
        
        [Parameter(Mandatory = $true)]
        [ValidateRange(1, 10)]
        [int]$LinkCount
    )
    
    try {
        $predictedLinks = @()
        
        # Get link patterns for the site type
        $linkPatterns = $script:LinkPatterns[$SiteType]
        if ($null -eq $linkPatterns) {
            $linkPatterns = $script:LinkPatterns["general"]
        }
        
        # Generate predicted links based on site type and user profile
        for ($i = 0; $i -lt $LinkCount; $i++) {
            $linkType = Get-Random -InputObject $linkPatterns
            
            # Add persona-specific variations
            if ($UserProfile -eq "business_professional" -and $SiteType -eq "news") {
                $businessPatterns = @("business", "markets", "economy", "finance", "technology")
                $linkType = Get-Random -InputObject $businessPatterns
            }
            elseif ($UserProfile -eq "tech_enthusiast" -and $SiteType -eq "technology") {
                $techPatterns = @("download", "install", "api", "developer", "documentation")
                $linkType = Get-Random -InputObject $techPatterns
            }
            elseif ($UserProfile -eq "student" -and $SiteType -eq "entertainment") {
                $studentPatterns = @("trending", "viral", "popular", "recommendations", "discover")
                $linkType = Get-Random -InputObject $studentPatterns
            }
            
            $predictedLinks += $linkType
        }
        
        Write-Verbose "Predicted $LinkCount links for $SiteType site: $($predictedLinks -join ', ')"
        return $predictedLinks
    }
    catch {
        throw "Failed to predict links: $($_.Exception.Message)"
    }
}

<#
.SYNOPSIS
    Simulates realistic human browsing behavior for a single site.

.DESCRIPTION
    Browses a single site with human-like behavior including link prediction,
    realistic timing, and natural click patterns.

.PARAMETER Url
    The URL to browse.

.PARAMETER SessionDuration
    Duration range for the browsing session.

.PARAMETER LinksPerSession
    Number of links to click during the session.

.PARAMETER UserProfile
    User profile for persona-specific behavior.

.PARAMETER ShowDetails
    Switch to display detailed browsing information.

.EXAMPLE
    Start-SiteBrowsing -Url "https://www.bbc.com/news" -SessionDuration "20-40" -LinksPerSession "2-4"
    Browses BBC news with human-like behavior for 20-40 seconds, clicking 2-4 links.
#>
function Start-SiteBrowsing {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Url,
        
        [Parameter(Mandatory = $false)]
        [ValidatePattern("^\d+-\d+$")]
        [string]$SessionDuration = "15-45",
        
        [Parameter(Mandatory = $false)]
        [ValidatePattern("^\d+-\d+$")]
        [string]$LinksPerSession = "1-3",
        
        [Parameter(Mandatory = $false)]
        [ValidateNotNullOrEmpty()]
        [string]$UserProfile = "random",
        
        [Parameter(Mandatory = $false)]
        [switch]$ShowDetails
    )
    
    try {
        # Parse duration and link count ranges
        $durationRange = $SessionDuration -split "-"
        $minDuration = [int]$durationRange[0]
        $maxDuration = [int]$durationRange[1]
        
        $linkRange = $LinksPerSession -split "-"
        $minLinks = [int]$linkRange[0]
        $maxLinks = [int]$linkRange[1]
        
        # Determine actual session parameters
        $actualDuration = Get-Random -Minimum $minDuration -Maximum ($maxDuration + 1)
        $actualLinks = Get-Random -Minimum $minLinks -Maximum ($maxLinks + 1)
        
        # Detect site type for link prediction
        $siteType = Get-SiteType -Url $Url
        
        # Get predicted links
        $predictedLinks = Get-PredictedLinks -SiteType $siteType -UserProfile $UserProfile -LinkCount $actualLinks
        
        if ($ShowDetails) {
            Write-Output "`n🌐 Browsing: $Url"
            Write-Output "   Site Type: $siteType"
            Write-Output "   Session Duration: $actualDuration seconds"
            Write-Output "   Links to Click: $actualLinks"
            Write-Output "   Predicted Links: $($predictedLinks -join ', ')"
        }
        else {
            Write-Output "🌐 Browsing $Url ($siteType) for $actualDuration seconds..."
        }
        
        # Simulate initial page load
        $initialLoadTime = Get-Random -Minimum 2 -Maximum 6
        Start-Sleep -Seconds $initialLoadTime
        
        if ($ShowDetails) {
            Write-Output "   ⏱️  Initial load time: $initialLoadTime seconds"
        }
        
        # Simulate link clicking behavior
        $remainingTime = $actualDuration - $initialLoadTime
        $timePerLink = [math]::Round($remainingTime / $actualLinks)
        
        for ($i = 0; $i -lt $actualLinks; $i++) {
            $currentLink = $predictedLinks[$i]
            
            # Simulate reading/thinking time before clicking
            $readingTime = Get-Random -Minimum 3 -Maximum 8
            Start-Sleep -Seconds $readingTime
            
            if ($ShowDetails) {
                Write-Output "   📖 Reading time before link $($i + 1): $readingTime seconds"
                Write-Output "   🔗 Clicking: $currentLink"
            }
            
            # Simulate link click and page load
            $clickTime = Get-Random -Minimum 1 -Maximum 4
            Start-Sleep -Seconds $clickTime
            
            if ($ShowDetails) {
                Write-Output "   ⚡ Link load time: $clickTime seconds"
            }
            
            # Add some randomness to make it more human-like
            $pauseTime = Get-Random -Minimum 1 -Maximum 5
            Start-Sleep -Seconds $pauseTime
            
            if ($ShowDetails) {
                Write-Output "   ⏸️  Pause time: $pauseTime seconds"
            }
        }
        
        # Final pause before leaving the site
        $finalPause = Get-Random -Minimum 2 -Maximum 6
        Start-Sleep -Seconds $finalPause
        
        if ($ShowDetails) {
            Write-Output "   🏁 Final pause: $finalPause seconds"
            Write-Output "   ✅ Completed browsing session for $Url"
        }
        else {
            Write-Output "   ✅ Completed browsing session"
        }
        
        return @{
            Url = $Url
            SiteType = $siteType
            Duration = $actualDuration
            LinksClicked = $actualLinks
            PredictedLinks = $predictedLinks
            UserProfile = $UserProfile
        }
    }
    catch {
        Write-Warning "Failed to browse $Url`: $($_.Exception.Message)"
        return $null
    }
}

<#
.SYNOPSIS
    Browses all sites in random order with human-like behavior.

.DESCRIPTION
    Selects all available sites from user patterns and browses them in random order
    with realistic human timing and behavior.

.PARAMETER SessionDuration
    Duration range for each browsing session.

.PARAMETER LinksPerSession
    Number of links to click per session.

.PARAMETER ShowDetails
    Switch to display detailed browsing information.

.EXAMPLE
    Start-BrowseAll -SessionDuration "20-50" -LinksPerSession "2-4" -ShowDetails
    Browses all sites with custom parameters and detailed output.
#>
function Start-BrowseAll {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $false)]
        [ValidatePattern("^\d+-\d+$")]
        [string]$SessionDuration = "15-45",
        
        [Parameter(Mandatory = $false)]
        [ValidatePattern("^\d+-\d+$")]
        [string]$LinksPerSession = "1-3",
        
        [Parameter(Mandatory = $false)]
        [switch]$ShowDetails
    )
    
    try {
        Write-Output "🌍 Browse All Mode - Human-like Browsing Simulation"
        Write-Output "=================================================="
        
        # Collect all sites from all categories
        $allSites = @()
        foreach ($category in $script:UserPatterns.categories.PSObject.Properties) {
            $categoryData = $category.Value
            foreach ($site in $categoryData.sites) {
                $allSites += $site.url
            }
        }
        
        # Shuffle the sites for random order
        $shuffledSites = $allSites | Sort-Object { Get-Random }
        
        Write-Output "📊 Total sites to browse: $($shuffledSites.Count)"
        Write-Output "🎯 Browsing all sites in random order..."
        Write-Output ""
        
        $sessionCount = 0
        $totalDuration = 0
        
        foreach ($site in $shuffledSites) {
            $sessionCount++
            Write-Output "Session $sessionCount/$($shuffledSites.Count):"
            
            $sessionResult = Start-SiteBrowsing -Url $site -SessionDuration $SessionDuration -LinksPerSession $LinksPerSession -ShowDetails:$ShowDetails
            
            if ($sessionResult) {
                $totalDuration += $sessionResult.Duration
            }
            
            # Add realistic pause between sessions
            $pauseTime = Get-Random -Minimum 5 -Maximum 15
            Write-Output "   ⏸️  Pausing for $pauseTime seconds before next site..."
            Start-Sleep -Seconds $pauseTime
            Write-Output ""
        }
        
        Write-Output "🎉 Browse All completed!"
        Write-Output "📈 Total sessions: $sessionCount"
        Write-Output "⏱️  Total browsing time: $totalDuration seconds"
        
        return @{
            TotalSessions = $sessionCount
            TotalDuration = $totalDuration
            SitesBrowsed = $shuffledSites
        }
    }
    catch {
        Write-Error "An error occurred during browse all: $($_.Exception.Message)"
        return $null
    }
}

<#
.SYNOPSIS
    Browses sites using a specific user persona with realistic patterns.

.DESCRIPTION
    Uses the user pattern system to generate realistic browsing sessions based on
    a specific user persona and time of day.

.PARAMETER UserProfile
    User profile to simulate.

.PARAMETER TimeOfDay
    Time of day for browsing patterns.

.PARAMETER SessionDuration
    Duration range for each browsing session.

.PARAMETER LinksPerSession
    Number of links to click per session.

.PARAMETER ShowDetails
    Switch to display detailed browsing information.

.EXAMPLE
    Start-PersonaBrowse -UserProfile "business_professional" -TimeOfDay "morning" -ShowDetails
    Browses using business professional persona with morning patterns.
#>
function Start-PersonaBrowse {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateSet("business_professional", "tech_enthusiast", "student", "retail_shopper", "news_reader", "random")]
        [string]$UserProfile,
        
        [Parameter(Mandatory = $true)]
        [ValidateSet("morning", "afternoon", "evening", "weekend", "random")]
        [string]$TimeOfDay,
        
        [Parameter(Mandatory = $false)]
        [ValidatePattern("^\d+-\d+$")]
        [string]$SessionDuration = "15-45",
        
        [Parameter(Mandatory = $false)]
        [ValidatePattern("^\d+-\d+$")]
        [string]$LinksPerSession = "1-3",
        
        [Parameter(Mandatory = $false)]
        [switch]$ShowDetails
    )
    
    try {
        Write-Output "👤 Persona Browse Mode - $UserProfile ($TimeOfDay)"
        Write-Output "================================================"
        
        # Get user profile data
        $profile = $script:UserPatterns.user_profiles.$UserProfile
        if ($null -eq $profile) {
            throw "Profile '$UserProfile' not found"
        }
        
        # Get categories for this persona and time
        $categories = $profile.browsing_patterns.$TimeOfDay
        if ($null -eq $categories) {
            throw "No browsing patterns found for $UserProfile at $TimeOfDay"
        }
        
        Write-Output "🎯 Profile: $($profile.name)"
        Write-Output "⏰ Time of Day: $TimeOfDay"
        Write-Output "📂 Categories: $($categories -join ', ')"
        Write-Output ""
        
        $sessionCount = 0
        $totalDuration = 0
        $browsedSites = @()
        
        # Browse sites from each category
        foreach ($category in $categories) {
            $categoryData = $script:UserPatterns.categories.$category
            if ($categoryData) {
                # Select 2-4 sites from this category
                $sitesToBrowse = Get-Random -Minimum 2 -Maximum 5
                $categorySites = $categoryData.sites | Sort-Object { Get-Random } | Select-Object -First $sitesToBrowse
                
                Write-Output "📂 Browsing $category category ($sitesToBrowse sites):"
                
                foreach ($site in $categorySites) {
                    $sessionCount++
                    Write-Output "  Session $sessionCount:"
                    
                    $sessionResult = Start-SiteBrowsing -Url $site.url -SessionDuration $SessionDuration -LinksPerSession $LinksPerSession -UserProfile $UserProfile -ShowDetails:$ShowDetails
                    
                    if ($sessionResult) {
                        $totalDuration += $sessionResult.Duration
                        $browsedSites += $sessionResult
                    }
                    
                    # Add realistic pause between sessions
                    $pauseTime = Get-Random -Minimum 3 -Maximum 10
                    Write-Output "    ⏸️  Pausing for $pauseTime seconds..."
                    Start-Sleep -Seconds $pauseTime
                }
                
                Write-Output ""
            }
        }
        
        Write-Output "🎉 Persona Browse completed!"
        Write-Output "📈 Total sessions: $sessionCount"
        Write-Output "⏱️  Total browsing time: $totalDuration seconds"
        Write-Output "👤 Persona: $($profile.name)"
        
        return @{
            Profile = $profile.name
            TimeOfDay = $TimeOfDay
            TotalSessions = $sessionCount
            TotalDuration = $totalDuration
            BrowsedSites = $browsedSites
        }
    }
    catch {
        Write-Error "An error occurred during persona browse: $($_.Exception.Message)"
        return $null
    }
}

<#
.SYNOPSIS
    Main function to orchestrate human browsing simulation.

.DESCRIPTION
    Coordinates the different browsing modes and manages the overall simulation.

.PARAMETER BrowseMode
    The browsing mode to use.

.PARAMETER UserProfile
    User profile for persona-based browsing.

.PARAMETER TimeOfDay
    Time of day for browsing patterns.

.PARAMETER SessionDuration
    Duration range for browsing sessions.

.PARAMETER LinksPerSession
    Number of links per session.

.PARAMETER ShowDetails
    Switch for detailed output.

.EXAMPLE
    Start-HumanBrowsing -BrowseMode "browse_all" -ShowDetails
    Starts browse all mode with detailed output.
#>
function Start-HumanBrowsing {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateSet("browse_all", "persona_browse", "human_browse")]
        [string]$BrowseMode,
        
        [Parameter(Mandatory = $false)]
        [string]$UserProfile = "random",
        
        [Parameter(Mandatory = $false)]
        [string]$TimeOfDay = "random",
        
        [Parameter(Mandatory = $false)]
        [string]$SessionDuration = "15-45",
        
        [Parameter(Mandatory = $false)]
        [string]$LinksPerSession = "1-3",
        
        [Parameter(Mandatory = $false)]
        [switch]$ShowDetails
    )
    
    try {
        Write-Output "🤖 Human Browsing Simulator"
        Write-Output "==========================="
        Write-Output "Mode: $BrowseMode"
        Write-Output "Mantra: 'Slow is smooth, smooth is fast'"
        Write-Output ""
        
        # Load browsing data
        Load-BrowsingData -PatternFile $PatternFile -UserAgentFile $UserAgentFile
        
        $result = $null
        
        switch ($BrowseMode) {
            "browse_all" {
                $result = Start-BrowseAll -SessionDuration $SessionDuration -LinksPerSession $LinksPerSession -ShowDetails:$ShowDetails
            }
            "persona_browse" {
                $result = Start-PersonaBrowse -UserProfile $UserProfile -TimeOfDay $TimeOfDay -SessionDuration $SessionDuration -LinksPerSession $LinksPerSession -ShowDetails:$ShowDetails
            }
            "human_browse" {
                # For human_browse, we'll do a combination of persona and random browsing
                $personas = @("business_professional", "tech_enthusiast", "student", "retail_shopper", "news_reader")
                $selectedPersona = Get-Random -InputObject $personas
                $times = @("morning", "afternoon", "evening", "weekend")
                $selectedTime = Get-Random -InputObject $times
                
                Write-Output "🎲 Human Browse Mode - Random Persona Selection"
                Write-Output "Selected Persona: $selectedPersona"
                Write-Output "Selected Time: $selectedTime"
                Write-Output ""
                
                $result = Start-PersonaBrowse -UserProfile $selectedPersona -TimeOfDay $selectedTime -SessionDuration $SessionDuration -LinksPerSession $LinksPerSession -ShowDetails:$ShowDetails
            }
        }
        
        Write-Output ""
        Write-Output "🎯 Human browsing simulation completed!"
        return $result
    }
    catch {
        Write-Error "An error occurred during human browsing: $($_.Exception.Message)"
        return $null
    }
}

# Main script execution
try {
    Start-HumanBrowsing -BrowseMode $BrowseMode -UserProfile $UserProfile -TimeOfDay $TimeOfDay -SessionDuration $SessionDuration -LinksPerSession $LinksPerSession -ShowDetails:$ShowDetails
}
catch {
    Write-Error "An error occurred: $($_.Exception.Message)"
    exit 1
} 
