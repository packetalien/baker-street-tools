# Enhanced Syslog Realism Deployment Script (PowerShell)
# Baker Street Labs - Version 2.3.0

param(
    [switch]$TestOnly,
    [switch]$SkipTrafficGenerator
)

Write-Host "🕵️ Enhanced Syslog Realism Deployment" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan

# Configuration
$FilebeatConfig = "/etc/filebeat/filebeat.yml"
$BackupConfig = "/etc/filebeat/filebeat.yml.backup.$(Get-Date -Format 'yyyyMMdd_HHmmss')"
$RealisticConfig = "baker-street-tools/config/filebeat-realistic.yml"
$ElasticsearchUrl = "http://172.16.254.103:9200"
$KibanaUrl = "http://172.16.254.103:5601"

# Function to print colored output
function Write-Status {
    param([string]$Message)
    Write-Host "[INFO] $Message" -ForegroundColor Blue
}

function Write-Success {
    param([string]$Message)
    Write-Host "[SUCCESS] $Message" -ForegroundColor Green
}

function Write-Warning {
    param([string]$Message)
    Write-Host "[WARNING] $Message" -ForegroundColor Yellow
}

function Write-Error {
    param([string]$Message)
    Write-Host "[ERROR] $Message" -ForegroundColor Red
}

# Check if running as administrator
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Error "This script must be run as Administrator"
    exit 1
}

# Step 1: Check if Filebeat is installed
Write-Status "Checking Filebeat installation..."
try {
    $filebeatVersion = filebeat version
    Write-Success "Filebeat found: $filebeatVersion"
} catch {
    Write-Error "Filebeat not found. Please install Filebeat first."
    exit 1
}

# Step 2: Backup current Filebeat configuration
Write-Status "Backing up current Filebeat configuration..."
if (Test-Path $FilebeatConfig) {
    Copy-Item $FilebeatConfig $BackupConfig
    Write-Success "Backup created: $BackupConfig"
} else {
    Write-Warning "No existing Filebeat configuration found"
}

# Step 3: Deploy enhanced Filebeat configuration
Write-Status "Deploying enhanced Filebeat configuration..."
if (Test-Path $RealisticConfig) {
    Copy-Item $RealisticConfig $FilebeatConfig
    Write-Success "Enhanced configuration deployed"
} else {
    Write-Error "Enhanced configuration not found: $RealisticConfig"
    exit 1
}

# Step 4: Test Filebeat configuration
Write-Status "Testing Filebeat configuration..."
try {
    $testResult = filebeat test config -c $FilebeatConfig
    Write-Success "Filebeat configuration is valid"
} catch {
    Write-Error "Filebeat configuration test failed"
    exit 1
}

# Step 5: Restart Filebeat service
Write-Status "Restarting Filebeat service..."
try {
    if (Get-Service -Name "filebeat" -ErrorAction SilentlyContinue) {
        Restart-Service -Name "filebeat" -Force
        Write-Success "Filebeat restarted successfully"
    } else {
        Write-Warning "Filebeat service not found, starting filebeat process..."
        Start-Process filebeat -ArgumentList "-c", $FilebeatConfig -NoNewWindow
        Write-Success "Filebeat process started"
    }
} catch {
    Write-Error "Failed to restart Filebeat"
    exit 1
}

# Step 6: Check Filebeat status
Write-Status "Checking Filebeat status..."
Start-Sleep -Seconds 3
try {
    $filebeatStatus = Get-Service -Name "filebeat" -ErrorAction SilentlyContinue
    if ($filebeatStatus -and $filebeatStatus.Status -eq "Running") {
        Write-Success "Filebeat is running"
    } else {
        Write-Warning "Filebeat service status unclear, checking process..."
        $filebeatProcess = Get-Process -Name "filebeat" -ErrorAction SilentlyContinue
        if ($filebeatProcess) {
            Write-Success "Filebeat process is running"
        } else {
            Write-Error "Filebeat is not running"
            exit 1
        }
    }
} catch {
    Write-Error "Could not determine Filebeat status"
    exit 1
}

# Step 7: Start enhanced traffic generator (if not skipped)
if (-not $SkipTrafficGenerator) {
    Write-Status "Starting enhanced traffic generator..."
    $trafficScript = "baker-street-tools/baker-street-irregulars/scripts/enhanced_traffic_manager.py"
    $configFile = "baker-street-tools/baker-street-irregulars/config/port-mapping.yaml"
    
    if (Test-Path $trafficScript) {
        $trafficJob = Start-Job -ScriptBlock {
            param($script, $config)
            Set-Location "C:\Users\Richard\mothership"
            python $script --config $config --continuous --duration 60
        } -ArgumentList $trafficScript, $configFile
        
        Write-Success "Traffic generator started (Job ID: $($trafficJob.Id))"
    } else {
        Write-Warning "Traffic generator script not found: $trafficScript"
    }
}

# Step 8: Wait and check data ingestion
Write-Status "Waiting for data ingestion (30 seconds)..."
Start-Sleep -Seconds 30

# Step 9: Check Elasticsearch indices
Write-Status "Checking Elasticsearch indices..."
try {
    $indicesResponse = Invoke-RestMethod -Uri "$ElasticsearchUrl/_cat/indices/syslog-*" -Method Get
    Write-Success "Syslog indices found"
    $indicesResponse
} catch {
    Write-Warning "No syslog indices found yet or Elasticsearch not accessible"
}

# Step 10: Check recent documents
Write-Status "Checking recent documents..."
try {
    $searchResponse = Invoke-RestMethod -Uri "$ElasticsearchUrl/syslog-*/_search?size=5&sort=@timestamp:desc" -Method Get
    Write-Success "Recent documents found"
    $searchResponse.hits.hits | ForEach-Object {
        Write-Host "Index: $($_._index)" -ForegroundColor Gray
        Write-Host "Vendor: $($_._source.vendor)" -ForegroundColor Gray
        Write-Host "Host: $($_._source.host.hostname)" -ForegroundColor Gray
        Write-Host "Message: $($_._source.message)" -ForegroundColor Gray
        Write-Host "---" -ForegroundColor Gray
    }
} catch {
    Write-Warning "Could not retrieve recent documents"
}

Write-Success "Deployment completed successfully!"
Write-Host ""
Write-Host "🎯 Next Steps:" -ForegroundColor Cyan
Write-Host "1. Access Kibana at $KibanaUrl" -ForegroundColor White
Write-Host "2. Create index pattern: syslog-*" -ForegroundColor White
Write-Host "3. Create visualizations for vendor-specific data" -ForegroundColor White
Write-Host "4. Verify realistic device characteristics" -ForegroundColor White
Write-Host ""
Write-Host "📊 Traffic Generator Status:" -ForegroundColor Cyan
if (-not $SkipTrafficGenerator -and $trafficJob) {
    Write-Host "- Job ID: $($trafficJob.Id)" -ForegroundColor White
    Write-Host "- Duration: 60 seconds" -ForegroundColor White
    Write-Host "- Vendors: All (Cisco, Fortinet, CrowdStrike, Okta, Snort, Suricata, Zeek, pfSense, OSSEC)" -ForegroundColor White
    Write-Host ""
    Write-Host "🔄 To stop traffic generator: Stop-Job -Id $($trafficJob.Id)" -ForegroundColor White
} else {
    Write-Host "- Traffic generator skipped or not started" -ForegroundColor White
} 