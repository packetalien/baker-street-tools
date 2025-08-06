#!/bin/bash
# Enhanced Syslog Realism Deployment Script
# Baker Street Labs - Version 2.3.0

set -e

echo "🕵️ Enhanced Syslog Realism Deployment"
echo "======================================"

# Configuration
FILEBEAT_CONFIG="/etc/filebeat/filebeat.yml"
BACKUP_CONFIG="/etc/filebeat/filebeat.yml.backup.$(date +%Y%m%d_%H%M%S)"
REALISTIC_CONFIG="baker-street-tools/config/filebeat-realistic.yml"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   print_error "This script must be run as root (use sudo)"
   exit 1
fi

# Step 1: Backup current Filebeat configuration
print_status "Backing up current Filebeat configuration..."
if [ -f "$FILEBEAT_CONFIG" ]; then
    cp "$FILEBEAT_CONFIG" "$BACKUP_CONFIG"
    print_success "Backup created: $BACKUP_CONFIG"
else
    print_warning "No existing Filebeat configuration found"
fi

# Step 2: Deploy enhanced Filebeat configuration
print_status "Deploying enhanced Filebeat configuration..."
if [ -f "$REALISTIC_CONFIG" ]; then
    cp "$REALISTIC_CONFIG" "$FILEBEAT_CONFIG"
    print_success "Enhanced configuration deployed"
else
    print_error "Enhanced configuration not found: $REALISTIC_CONFIG"
    exit 1
fi

# Step 3: Test Filebeat configuration
print_status "Testing Filebeat configuration..."
if filebeat test config -c "$FILEBEAT_CONFIG"; then
    print_success "Filebeat configuration is valid"
else
    print_error "Filebeat configuration test failed"
    exit 1
fi

# Step 4: Restart Filebeat
print_status "Restarting Filebeat service..."
if systemctl restart filebeat; then
    print_success "Filebeat restarted successfully"
else
    print_error "Failed to restart Filebeat"
    exit 1
fi

# Step 5: Check Filebeat status
print_status "Checking Filebeat status..."
if systemctl is-active --quiet filebeat; then
    print_success "Filebeat is running"
else
    print_error "Filebeat is not running"
    exit 1
fi

# Step 6: Start enhanced traffic generator
print_status "Starting enhanced traffic generator..."
cd baker-street-tools/baker-street-irregulars
python scripts/enhanced_traffic_manager.py --config config/port-mapping.yaml --continuous --duration 60 &
TRAFFIC_PID=$!
print_success "Traffic generator started (PID: $TRAFFIC_PID)"

# Step 7: Wait and check data ingestion
print_status "Waiting for data ingestion (30 seconds)..."
sleep 30

# Step 8: Check Elasticsearch indices
print_status "Checking Elasticsearch indices..."
if curl -s "http://172.16.254.103:9200/_cat/indices/syslog-*" > /dev/null; then
    print_success "Syslog indices found"
    curl -s "http://172.16.254.103:9200/_cat/indices/syslog-*"
else
    print_warning "No syslog indices found yet"
fi

# Step 9: Check recent documents
print_status "Checking recent documents..."
curl -s "http://172.16.254.103:9200/syslog-*/_search?size=5&sort=@timestamp:desc" | jq '.hits.hits[] | {_index, _source: {vendor, host, agent, message}}' 2>/dev/null || print_warning "Could not retrieve recent documents"

print_success "Deployment completed successfully!"
echo ""
echo "🎯 Next Steps:"
echo "1. Access Kibana at http://172.16.254.103:5601"
echo "2. Create index pattern: syslog-*"
echo "3. Create visualizations for vendor-specific data"
echo "4. Verify realistic device characteristics"
echo ""
echo "📊 Traffic Generator Status:"
echo "- PID: $TRAFFIC_PID"
echo "- Duration: 60 seconds"
echo "- Vendors: All (Cisco, Fortinet, CrowdStrike, Okta, Snort, Suricata, Zeek, pfSense, OSSEC)"
echo ""
echo "🔄 To stop traffic generator: kill $TRAFFIC_PID" 