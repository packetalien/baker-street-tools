<#
.SYNOPSIS
    Enhanced web browsing traffic generator with user agent selection for cybersecurity training and demo environments.

.DESCRIPTION
    This script simulates realistic user browsing patterns with configurable user agents, browser types,
    and operating systems. It loads user agent strings from a JSON file and allows selection of
    different browser types and operating systems for more realistic traffic simulation.

.PARAMETER RequestCount
    Number of requests to make per category. Default is 10.

.PARAMETER MinSleepInterval
    Minimum sleep interval between requests in seconds. Default is 3.

.PARAMETER MaxSleepInterval
    Maximum sleep interval between requests in seconds. Default is 10.

.PARAMETER Categories
    Array of categories to process. Default is all categories.

.PARAMETER BrowserType
    Type of browser to simulate. Options: chrome, firefox, safari, edge, opera, brave, chrome_mobile, firefox_mobile, safari_mobile.

.PARAMETER OperatingSystem
    Operating system to simulate. Options: windows, macos, linux, android, ios.

.PARAMETER UserAgentFile
    Path to the user agents JSON file. Default is "user_agents.json".

.PARAMETER RandomUserAgent
    Switch to use random user agents for each request instead of consistent ones.

.PARAMETER ShowUserAgent
    Switch to display the user agent string being used for each request.

.EXAMPLE
    .\Enhanced_Browsing.ps1
    Runs the script with default settings and random user agent selection.

.EXAMPLE
    .\Enhanced_Browsing.ps1 -BrowserType chrome -OperatingSystem windows -ShowUserAgent
    Runs the script with Chrome on Windows and displays user agent strings.

.EXAMPLE
    .\Enhanced_Browsing.ps1 -RequestCount 20 -Categories "work","entertainment" -RandomUserAgent
    Runs the script with 20 requests per category, random user agents, for work and entertainment categories.

.NOTES
    Author: User Traffic Generator Team
    Version: 2.0.0
    Requires: PowerShell 5.1+, Internet connection, user_agents.json file
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [ValidateRange(1, 100)]
    [int]$RequestCount = 10,
    
    [Parameter(Mandatory = $false)]
    [ValidateRange(1, 60)]
    [int]$MinSleepInterval = 3,
    
    [Parameter(Mandatory = $false)]
    [ValidateRange(1, 300)]
    [int]$MaxSleepInterval = 10,
    
    [Parameter(Mandatory = $false)]
    [ValidateSet("work", "entertainment", "sports", "news", "finance")]
    [string[]]$Categories = @("work", "entertainment", "sports", "news", "finance"),
    
    [Parameter(Mandatory = $false)]
    [ValidateSet("chrome", "firefox", "safari", "edge", "opera", "brave", "chrome_mobile", "firefox_mobile", "safari_mobile")]
    [string]$BrowserType = "chrome",
    
    [Parameter(Mandatory = $false)]
    [ValidateSet("windows", "macos", "linux", "android", "ios")]
    [string]$OperatingSystem = "windows",
    
    [Parameter(Mandatory = $false)]
    [ValidateNotNullOrEmpty()]
    [string]$UserAgentFile = "user_agents.json",
    
    [Parameter(Mandatory = $false)]
    [switch]$RandomUserAgent,
    
    [Parameter(Mandatory = $false)]
    [switch]$ShowUserAgent
)

# Global variables
$script:UserAgents = $null
$script:CurrentUserAgent = $null
$script:Websites = $null

# Define the websites for each category
$script:Websites = @{
    "work" = @(
        "https://mail.google.com",
        "https://www.lucidchart.com",
        "https://asana.com",
        "https://www.slack.com",
        "https://www.trello.com",
        "https://www.zoom.us",
        "https://www.dropbox.com",
        "https://www.microsoft.com/en-us/microsoft-365",
        "https://www.salesforce.com",
        "https://www.office.com"
    )
    "entertainment" = @(
        "https://www.spotify.com",
        "https://www.youtube.com",
        "https://www.netflix.com",
        "https://www.hulu.com",
        "https://www.disneyplus.com",
        "https://www.twitch.tv",
        "https://www.amazon.com/Prime-Video",
        "https://www.pandora.com",
        "https://www.apple.com/apple-tv-plus/",
        "https://www.hbo.com"
    )
    "sports" = @(
        "https://www.nba.com",
        "https://www.mmafighting.com",
        "https://www.espn.com/soccer/",
        "https://www.nfl.com",
        "https://www.mlb.com",
        "https://www.espncricinfo.com",
        "https://www.formula1.com",
        "https://www.nhl.com",
        "https://www.cbssports.com",
        "https://www.foxsports.com"
    )
    "news" = @(
        "https://www.bbc.com/news",
        "https://www.cnn.com",
        "https://www.reuters.com",
        "https://www.nytimes.com",
        "https://www.theguardian.com",
        "https://www.washingtonpost.com",
        "https://www.aljazeera.com",
        "https://www.bloomberg.com",
        "https://www.nbcnews.com",
        "https://www.foxnews.com"
    )
    "finance" = @(
        "https://www.marketwatch.com",
        "https://www.forex.com",
        "https://www.investopedia.com",
        "https://www.bloomberg.com/markets",
        "https://www.cnbc.com/finance",
        "https://www.ft.com/markets",
        "https://www.wsj.com/market-data",
        "https://www.tradingview.com",
        "https://www.fidelity.com",
        "https://www.robinhood.com"
    )
}

<#
.SYNOPSIS
    Loads user agent strings from the JSON file.

.DESCRIPTION
    Reads and parses the user agents JSON file to populate the global user agents object.

.PARAMETER UserAgentFile
    Path to the user agents JSON file.

.EXAMPLE
    Load-UserAgents -UserAgentFile "user_agents.json"
    Loads user agents from the specified JSON file.
#>
function Load-UserAgents {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$UserAgentFile
    )
    
    try {
        if (-not (Test-Path $UserAgentFile)) {
            throw "User agent file not found: $UserAgentFile"
        }
        
        $jsonContent = Get-Content -Path $UserAgentFile -Raw -Encoding UTF8
        $script:UserAgents = $jsonContent | ConvertFrom-Json
        
        Write-Output "Successfully loaded user agents from: $UserAgentFile"
        Write-Verbose "Available browsers: $($script:UserAgents.browsers.PSObject.Properties.Name -join ', ')"
        Write-Verbose "Available mobile browsers: $($script:UserAgents.mobile_browsers.PSObject.Properties.Name -join ', ')"
    }
    catch {
        throw "Failed to load user agents: $($_.Exception.Message)"
    }
}

<#
.SYNOPSIS
    Gets a user agent string based on browser type and operating system.

.DESCRIPTION
    Selects an appropriate user agent string from the loaded user agents based on
    the specified browser type and operating system.

.PARAMETER BrowserType
    Type of browser to simulate.

.PARAMETER OperatingSystem
    Operating system to simulate.

.EXAMPLE
    $userAgent = Get-UserAgent -BrowserType chrome -OperatingSystem windows
    Gets a Chrome user agent string for Windows.
#>
function Get-UserAgent {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$BrowserType,
        
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$OperatingSystem
    )
    
    try {
        # Determine if it's a mobile browser
        $isMobile = $BrowserType -like "*_mobile"
        
        if ($isMobile) {
            $browserKey = $BrowserType
            $browserData = $script:UserAgents.mobile_browsers.$browserKey
        }
        else {
            $browserKey = $BrowserType
            $browserData = $script:UserAgents.browsers.$browserKey
        }
        
        if ($null -eq $browserData) {
            throw "Browser type '$BrowserType' not found in user agents"
        }
        
        # Check if the operating system is supported for this browser
        if (-not $browserData.versions.$OperatingSystem) {
            throw "Operating system '$OperatingSystem' not supported for browser '$BrowserType'"
        }
        
        # Get a random user agent string for this browser/OS combination
        $userAgents = $browserData.versions.$OperatingSystem
        $selectedUserAgent = Get-Random -InputObject $userAgents
        
        Write-Verbose "Selected user agent for $($browserData.name) on $OperatingSystem"
        return $selectedUserAgent
    }
    catch {
        throw "Failed to get user agent: $($_.Exception.Message)"
    }
}

<#
.SYNOPSIS
    Gets a random user agent string from all available options.

.DESCRIPTION
    Selects a random user agent string from all available browser and operating system combinations.

.EXAMPLE
    $userAgent = Get-RandomUserAgent
    Gets a random user agent string.
#>
function Get-RandomUserAgent {
    [CmdletBinding()]
    param()
    
    try {
        $allUserAgents = @()
        
        # Collect all desktop browser user agents
        foreach ($browser in $script:UserAgents.browsers.PSObject.Properties) {
            $browserData = $browser.Value
            foreach ($os in $browserData.versions.PSObject.Properties) {
                $allUserAgents += $os.Value
            }
        }
        
        # Collect all mobile browser user agents
        foreach ($browser in $script:UserAgents.mobile_browsers.PSObject.Properties) {
            $browserData = $browser.Value
            foreach ($os in $browserData.versions.PSObject.Properties) {
                $allUserAgents += $os.Value
            }
        }
        
        $selectedUserAgent = Get-Random -InputObject $allUserAgents
        Write-Verbose "Selected random user agent"
        return $selectedUserAgent
    }
    catch {
        throw "Failed to get random user agent: $($_.Exception.Message)"
    }
}

<#
.SYNOPSIS
    Makes web requests with sleep intervals and user agent selection for realistic traffic simulation.

.DESCRIPTION
    Performs web requests to randomly selected URLs from the provided array,
    with random sleep intervals between requests and configurable user agent strings
    to simulate realistic user behavior.

.PARAMETER Urls
    Array of URLs to randomly select from for requests.

.PARAMETER RequestCount
    Number of requests to make. Default is 10.

.PARAMETER MinSleepInterval
    Minimum sleep interval between requests in seconds. Default is 3.

.PARAMETER MaxSleepInterval
    Maximum sleep interval between requests in seconds. Default is 10.

.PARAMETER BrowserType
    Type of browser to simulate.

.PARAMETER OperatingSystem
    Operating system to simulate.

.PARAMETER RandomUserAgent
    Switch to use random user agents for each request.

.PARAMETER ShowUserAgent
    Switch to display the user agent string being used.

.EXAMPLE
    Invoke-WebRequestWithUserAgent -Urls $websites["work"] -RequestCount 5 -BrowserType chrome -OperatingSystem windows
    Makes 5 requests to work-related websites with Chrome on Windows user agent.
#>
function Invoke-WebRequestWithUserAgent {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string[]]$Urls,
        
        [Parameter(Mandatory = $false)]
        [ValidateRange(1, 100)]
        [int]$RequestCount = 10,
        
        [Parameter(Mandatory = $false)]
        [ValidateRange(1, 60)]
        [int]$MinSleepInterval = 3,
        
        [Parameter(Mandatory = $false)]
        [ValidateRange(1, 300)]
        [int]$MaxSleepInterval = 10,
        
        [Parameter(Mandatory = $false)]
        [ValidateNotNullOrEmpty()]
        [string]$BrowserType = "chrome",
        
        [Parameter(Mandatory = $false)]
        [ValidateNotNullOrEmpty()]
        [string]$OperatingSystem = "windows",
        
        [Parameter(Mandatory = $false)]
        [switch]$RandomUserAgent,
        
        [Parameter(Mandatory = $false)]
        [switch]$ShowUserAgent
    )

    Write-Verbose "Starting web requests with $RequestCount requests per category"
    
    for ($i = 0; $i -lt $RequestCount; $i++) {
        $url = Get-Random -InputObject $Urls
        $requestNumber = $i + 1
        
        # Select user agent for this request
        if ($RandomUserAgent) {
            $userAgent = Get-RandomUserAgent
        }
        else {
            $userAgent = Get-UserAgent -BrowserType $BrowserType -OperatingSystem $OperatingSystem
        }
        
        if ($ShowUserAgent) {
            Write-Output "Request $requestNumber/$RequestCount: Using User-Agent: $userAgent"
        }
        
        try {
            Write-Output "Request $requestNumber/$RequestCount: Requesting $url"
            
            # Create headers with user agent
            $headers = @{
                "User-Agent" = $userAgent
                "Accept" = "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8"
                "Accept-Language" = "en-US,en;q=0.5"
                "Accept-Encoding" = "gzip, deflate"
                "Connection" = "keep-alive"
                "Upgrade-Insecure-Requests" = "1"
            }
            
            $response = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 30 -Headers $headers
            Write-Output "Response status code: $($response.StatusCode)"
        }
        catch {
            Write-Warning "Failed to request $url - Error: $($_.Exception.Message)"
        }
        
        # Sleep for a random interval between MinSleepInterval and MaxSleepInterval seconds
        if ($i -lt ($RequestCount - 1)) {  # Don't sleep after the last request
            $sleepInterval = Get-Random -Minimum $MinSleepInterval -Maximum $MaxSleepInterval
            Write-Output "Sleeping for $sleepInterval seconds"
            Start-Sleep -Seconds $sleepInterval
        }
    }
}

<#
.SYNOPSIS
    Main function to process enhanced web traffic generation for all categories.

.DESCRIPTION
    Iterates through specified categories and generates web traffic for each,
    with configurable parameters for request count, timing, and user agent selection.

.PARAMETER Categories
    Array of categories to process.

.PARAMETER RequestCount
    Number of requests per category.

.PARAMETER MinSleepInterval
    Minimum sleep interval between requests.

.PARAMETER MaxSleepInterval
    Maximum sleep interval between requests.

.PARAMETER BrowserType
    Type of browser to simulate.

.PARAMETER OperatingSystem
    Operating system to simulate.

.PARAMETER RandomUserAgent
    Switch to use random user agents for each request.

.PARAMETER ShowUserAgent
    Switch to display the user agent string being used.

.EXAMPLE
    Start-EnhancedWebTrafficGeneration -Categories @("work","entertainment") -BrowserType chrome -OperatingSystem windows
    Starts enhanced web traffic generation for work and entertainment categories with Chrome on Windows.
#>
function Start-EnhancedWebTrafficGeneration {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string[]]$Categories,
        
        [Parameter(Mandatory = $false)]
        [ValidateRange(1, 100)]
        [int]$RequestCount = 10,
        
        [Parameter(Mandatory = $false)]
        [ValidateRange(1, 60)]
        [int]$MinSleepInterval = 3,
        
        [Parameter(Mandatory = $false)]
        [ValidateRange(1, 300)]
        [int]$MaxSleepInterval = 10,
        
        [Parameter(Mandatory = $false)]
        [ValidateNotNullOrEmpty()]
        [string]$BrowserType = "chrome",
        
        [Parameter(Mandatory = $false)]
        [ValidateNotNullOrEmpty()]
        [string]$OperatingSystem = "windows",
        
        [Parameter(Mandatory = $false)]
        [switch]$RandomUserAgent,
        
        [Parameter(Mandatory = $false)]
        [switch]$ShowUserAgent
    )

    $categoryList = $Categories -join ', '
    Write-Output "Starting enhanced web traffic generation for categories: $categoryList"
    Write-Output "Requests per category: $RequestCount"
    Write-Output "Sleep interval range: $MinSleepInterval-$MaxSleepInterval seconds"
    Write-Output "Browser type: $BrowserType"
    Write-Output "Operating system: $OperatingSystem"
    Write-Output "Random user agent: $RandomUserAgent"
    Write-Output "---"

    foreach ($category in $Categories) {
        if ($script:Websites.ContainsKey($category)) {
            Write-Output "Starting requests for category: $category"
            Invoke-WebRequestWithUserAgent -Urls $script:Websites[$category] -RequestCount $RequestCount -MinSleepInterval $MinSleepInterval -MaxSleepInterval $MaxSleepInterval -BrowserType $BrowserType -OperatingSystem $OperatingSystem -RandomUserAgent:$RandomUserAgent -ShowUserAgent:$ShowUserAgent
            Write-Output "Completed requests for category: $category"
            
            if ($category -ne $Categories[-1]) {  # Don't sleep after the last category
                Write-Output "Sleeping for 5 seconds before next category"
                Start-Sleep -Seconds 5
            }
        }
        else {
            Write-Warning "Category '$category' not found in website definitions"
        }
    }
    
    Write-Output "---"
    Write-Output "Enhanced web traffic generation completed"
}

# Main script execution
try {
    Write-Output "Enhanced User Traffic Generator - Web Browsing Simulation"
    Write-Output "========================================================"
    
    # Load user agents
    Load-UserAgents -UserAgentFile $UserAgentFile
    
    # Start enhanced web traffic generation
    Start-EnhancedWebTrafficGeneration -Categories $Categories -RequestCount $RequestCount -MinSleepInterval $MinSleepInterval -MaxSleepInterval $MaxSleepInterval -BrowserType $BrowserType -OperatingSystem $OperatingSystem -RandomUserAgent:$RandomUserAgent -ShowUserAgent:$ShowUserAgent
}
catch {
    Write-Error "An error occurred during enhanced web traffic generation: $($_.Exception.Message)"
    exit 1
} 