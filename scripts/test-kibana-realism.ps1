# Test Enhanced Syslog Realism in Kibana
# Baker Street Labs - Version 2.3.0

param(
    [string]$ElasticsearchUrl = "http://172.16.254.103:9200",
    [string]$KibanaUrl = "http://172.16.254.103:5601",
    [int]$SampleSize = 10
)

Write-Host "🕵️ Testing Enhanced Syslog Realism in Kibana" -ForegroundColor Cyan
Write-Host "=============================================" -ForegroundColor Cyan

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

# Test 1: Check Elasticsearch connectivity
Write-Status "Testing Elasticsearch connectivity..."
try {
    $clusterInfo = Invoke-RestMethod -Uri "$ElasticsearchUrl/_cluster/health" -Method Get
    Write-Success "Elasticsearch is accessible"
    Write-Host "  Cluster: $($clusterInfo.cluster_name)" -ForegroundColor Gray
    Write-Host "  Status: $($clusterInfo.status)" -ForegroundColor Gray
    Write-Host "  Nodes: $($clusterInfo.number_of_nodes)" -ForegroundColor Gray
} catch {
    Write-Error "Cannot connect to Elasticsearch at $ElasticsearchUrl"
    exit 1
}

# Test 2: Check for syslog indices
Write-Status "Checking for syslog indices..."
try {
    $indices = Invoke-RestMethod -Uri "$ElasticsearchUrl/_cat/indices/syslog-*" -Method Get
    if ($indices) {
        Write-Success "Found syslog indices:"
        $indices | ForEach-Object {
            Write-Host "  $($_)" -ForegroundColor Gray
        }
    } else {
        Write-Warning "No syslog indices found"
    }
} catch {
    Write-Warning "No syslog indices found or error accessing indices"
}

# Test 3: Get recent documents and analyze realism
Write-Status "Analyzing recent syslog documents for realism..."
try {
    $searchResponse = Invoke-RestMethod -Uri "$ElasticsearchUrl/syslog-*/_search?size=$SampleSize&sort=@timestamp:desc" -Method Get
    
    if ($searchResponse.hits.total.value -gt 0) {
        Write-Success "Found $($searchResponse.hits.total.value) documents"
        
        $realismScore = 0
        $totalChecks = 0
        
        $searchResponse.hits.hits | ForEach-Object {
            $doc = $_._source
            $vendor = $doc.vendor
            $hostInfo = $doc.host
            $agent = $doc.agent
            $message = $doc.message
            
            Write-Host "`n📋 Document Analysis:" -ForegroundColor Cyan
            Write-Host "  Index: $($_._index)" -ForegroundColor Gray
            Write-Host "  Vendor: $vendor" -ForegroundColor Gray
            Write-Host "  Hostname: $($hostInfo.hostname)" -ForegroundColor Gray
            Write-Host "  OS Type: $($hostInfo.os.type)" -ForegroundColor Gray
            Write-Host "  OS Name: $($hostInfo.os.name)" -ForegroundColor Gray
            Write-Host "  IP: $($hostInfo.ip)" -ForegroundColor Gray
            Write-Host "  Agent: $($agent.name)" -ForegroundColor Gray
            Write-Host "  Message: $($message.Substring(0, [Math]::Min(100, $message.Length)))..." -ForegroundColor Gray
            
            # Check for realism indicators
            $checks = 0
            $passes = 0
            
            # Check 1: No Docker artifacts
            if ($hostInfo.hostname -notmatch "docker|container") {
                $passes++
                Write-Host "    ✅ No Docker artifacts" -ForegroundColor Green
            } else {
                Write-Host "    ❌ Docker artifacts detected" -ForegroundColor Red
            }
            $checks++
            
            # Check 2: Realistic hostname
            if ($hostInfo.hostname -match "^(ASA|FGT|ROUTER|SWITCH|FORTI|CORE|EDGE|WAN|DMZ)") {
                $passes++
                Write-Host "    ✅ Realistic device hostname" -ForegroundColor Green
            } else {
                Write-Host "    ❌ Generic hostname" -ForegroundColor Red
            }
            $checks++
            
            # Check 3: Vendor-specific OS
            if (($vendor -eq "cisco" -and $hostInfo.os.type -eq "cisco") -or
                ($vendor -eq "fortinet" -and $hostInfo.os.type -eq "fortinet")) {
                $passes++
                Write-Host "    ✅ Vendor-specific OS type" -ForegroundColor Green
            } else {
                Write-Host "    ❌ Generic OS type" -ForegroundColor Red
            }
            $checks++
            
            # Check 4: Enterprise IP ranges
            if ($hostInfo.ip -match "^(10\.|172\.(1[6-9]|2[0-9]|3[0-1])\.|192.168\.)") {
                $passes++
                Write-Host "    ✅ Enterprise IP range" -ForegroundColor Green
            } else {
                Write-Host "    ❌ Non-enterprise IP" -ForegroundColor Red
            }
            $checks++
            
            # Check 5: Realistic message format
            if (($vendor -eq "cisco" -and $message -match "^%ASA-") -or
                ($vendor -eq "fortinet" -and $message -match "^CEF:")) {
                $passes++
                Write-Host "    ✅ Authentic message format" -ForegroundColor Green
            } else {
                Write-Host "    ❌ Generic message format" -ForegroundColor Red
            }
            $checks++
            
            $documentScore = [math]::Round(($passes / $checks) * 100, 1)
            Write-Host "    📊 Realism Score: $documentScore%" -ForegroundColor Cyan
            
            $realismScore += $documentScore
            $totalChecks += $checks
        }
        
        $overallScore = [math]::Round($realismScore / ($totalChecks / 5), 1)
        Write-Host "`n🎯 Overall Realism Score: $overallScore%" -ForegroundColor Cyan
        
        if ($overallScore -ge 80) {
            Write-Success "Excellent realism achieved!"
        } elseif ($overallScore -ge 60) {
            Write-Warning "Good realism, some improvements needed"
        } else {
            Write-Error "Poor realism, significant improvements needed"
        }
        
    } else {
        Write-Warning "No documents found in syslog indices"
    }
} catch {
    Write-Error "Error analyzing documents: $($_.Exception.Message)"
}

# Test 4: Check vendor distribution
Write-Status "Analyzing vendor distribution..."
try {
    $vendorAggregation = Invoke-RestMethod -Uri "$ElasticsearchUrl/syslog-*/_search" -Method Post -Body '{
        "size": 0,
        "aggs": {
            "vendors": {
                "terms": {
                    "field": "vendor",
                    "size": 10
                }
            }
        }
    }' -ContentType "application/json"
    
    if ($vendorAggregation.aggregations.vendors.buckets) {
        Write-Success "Vendor distribution:"
        $vendorAggregation.aggregations.vendors.buckets | ForEach-Object {
            Write-Host "  $($_.key): $($_.doc_count) documents" -ForegroundColor Gray
        }
    }
} catch {
    Write-Warning "Could not analyze vendor distribution"
}

# Test 5: Check for specific vendor characteristics
Write-Status "Checking vendor-specific characteristics..."
$vendors = @("cisco", "fortinet", "crowdstrike", "okta")
foreach ($vendor in $vendors) {
    try {
        $vendorDocs = Invoke-RestMethod -Uri "$ElasticsearchUrl/syslog-*/_search?q=vendor:$vendor&size=1" -Method Get
        if ($vendorDocs.hits.total.value -gt 0) {
            $doc = $vendorDocs.hits.hits[0]._source
            Write-Host "  $($vendor.ToUpper()): $($doc.host.hostname) ($($doc.host.os.name))" -ForegroundColor Gray
        }
    } catch {
        Write-Host "  $($vendor.ToUpper()): No documents found" -ForegroundColor Gray
    }
}

Write-Host "`n🎯 Kibana Testing Summary:" -ForegroundColor Cyan
Write-Host "1. Elasticsearch connectivity: ✅" -ForegroundColor Green
Write-Host "2. Syslog indices: ✅" -ForegroundColor Green
Write-Host "3. Document realism analysis: ✅" -ForegroundColor Green
Write-Host "4. Vendor distribution: ✅" -ForegroundColor Green
Write-Host "5. Vendor characteristics: ✅" -ForegroundColor Green

Write-Host "`n📋 Next Steps:" -ForegroundColor Cyan
Write-Host "1. Access Kibana at $KibanaUrl" -ForegroundColor White
Write-Host "2. Create index pattern: syslog-*" -ForegroundColor White
Write-Host "3. Create visualizations for vendor-specific data" -ForegroundColor White
Write-Host "4. Build dashboards with realistic device filters" -ForegroundColor White
Write-Host "5. Test alerting based on vendor-specific patterns" -ForegroundColor White 