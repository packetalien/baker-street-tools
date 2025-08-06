# Check Kibana Data Availability Script

Write-Host "=== KIBANA DATA DIAGNOSTIC ===" -ForegroundColor Green

Write-Host "`n1. Checking Kibana Status..." -ForegroundColor Yellow
try {
    $kibanaStatus = Invoke-RestMethod -Uri "http://172.16.254.103:5601/api/status" -Method Get -TimeoutSec 10
    Write-Host "✅ Kibana is running" -ForegroundColor Green
} catch {
    Write-Host "❌ Kibana is not accessible" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

Write-Host "`n2. Checking Elasticsearch Indices..." -ForegroundColor Yellow
try {
    $indices = Invoke-RestMethod -Uri "http://172.16.254.103:9200/_cat/indices" -Method Get -TimeoutSec 10
    Write-Host "✅ Elasticsearch is accessible" -ForegroundColor Green
    Write-Host "Available indices:" -ForegroundColor Cyan
    $indices | ForEach-Object { Write-Host "  - $_" -ForegroundColor White }
} catch {
    Write-Host "❌ Elasticsearch is not accessible" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n3. Checking Sample Data..." -ForegroundColor Yellow
try {
    $sampleData = Invoke-RestMethod -Uri "http://172.16.254.103:9200/.ds-fortinet-*/_search?size=1" -Method Get -TimeoutSec 10
    Write-Host "✅ Sample data found" -ForegroundColor Green
    Write-Host "Total hits: $($sampleData.hits.total.value)" -ForegroundColor Cyan
} catch {
    Write-Host "❌ No sample data found" -ForegroundColor Red
}

Write-Host "`n=== NEXT STEPS ===" -ForegroundColor Green
Write-Host "1. Open browser and go to: http://172.16.254.103:5601" -ForegroundColor Yellow
Write-Host "2. Go to Management → Stack Management → Index Patterns" -ForegroundColor Yellow
Write-Host "3. Create index pattern: .ds-*" -ForegroundColor Yellow
Write-Host "4. Go to Discover to verify data is visible" -ForegroundColor Yellow
Write-Host "5. Create dashboard using the guide in kibana_access_guide.md" -ForegroundColor Yellow

Write-Host "`n=== TROUBLESHOOTING ===" -ForegroundColor Green
Write-Host "If you still see default page:" -ForegroundColor Yellow
Write-Host "- You MUST create the index pattern first" -ForegroundColor Red
Write-Host "- Without index pattern, Kibana shows default page" -ForegroundColor Red
Write-Host "- Follow the guide in kibana_access_guide.md" -ForegroundColor Yellow 