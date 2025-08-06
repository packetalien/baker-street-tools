#!/bin/bash
# Baker Street Labs - Filebeat Syslog Traffic Management Deployment Script
# This script deploys Filebeat with vendor-specific syslog processing

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
ELASTICSEARCH_URL="http://172.16.254.103:9200"
KIBANA_URL="http://172.16.254.103:5601"
FILEBEAT_VERSION="8.11.0"

# Logging function
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

error() {
    echo -e "${RED}[ERROR] $1${NC}"
    exit 1
}

warn() {
    echo -e "${YELLOW}[WARNING] $1${NC}"
}

info() {
    echo -e "${BLUE}[INFO] $1${NC}"
}

# Check if running as root or with sudo
check_permissions() {
    if [[ $EUID -eq 0 ]]; then
        log "Running as root"
    else
        warn "Not running as root - some operations may fail"
    fi
}

# Check Docker availability
check_docker() {
    log "Checking Docker availability..."
    if ! command -v docker &> /dev/null; then
        error "Docker is not installed or not in PATH"
    fi
    
    if ! docker info &> /dev/null; then
        error "Docker is not running or user not in docker group"
    fi
    
    log "Docker is available"
}

# Check Docker Compose availability
check_docker_compose() {
    log "Checking Docker Compose availability..."
    if ! command -v docker-compose &> /dev/null; then
        error "Docker Compose is not installed"
    fi
    log "Docker Compose is available"
}

# Check Elasticsearch connectivity
check_elasticsearch() {
    log "Checking Elasticsearch connectivity..."
    if ! curl -s "$ELASTICSEARCH_URL/_cluster/health" &> /dev/null; then
        error "Cannot connect to Elasticsearch at $ELASTICSEARCH_URL"
    fi
    log "Elasticsearch is accessible"
}

# Check Kibana connectivity
check_kibana() {
    log "Checking Kibana connectivity..."
    if ! curl -s "$KIBANA_URL" &> /dev/null; then
        error "Cannot connect to Kibana at $KIBANA_URL"
    fi
    log "Kibana is accessible"
}

# Create directory structure
create_directories() {
    log "Creating directory structure..."
    
    mkdir -p ~/filebeat/{config,logs,data}
    mkdir -p ~/broker/{config,logs}
    mkdir -p ~/syslog-config
    
    log "Directory structure created"
}

# Copy configuration files
copy_configs() {
    log "Copying configuration files..."
    
    # Copy Filebeat configuration
    if [ -f "config/filebeat.yml" ]; then
        cp config/filebeat.yml ~/filebeat/config/
        log "Filebeat configuration copied"
    else
        error "Filebeat configuration file not found"
    fi
    
    # Copy port mapping
    if [ -f "config/port_mapping.yaml" ]; then
        cp config/port_mapping.yaml ~/syslog-config/
        log "Port mapping configuration copied"
    else
        error "Port mapping configuration file not found"
    fi
    
    # Copy Docker Compose file
    if [ -f "docker/filebeat-compose.yml" ]; then
        cp docker/filebeat-compose.yml ~/filebeat/docker-compose.yml
        log "Docker Compose file copied"
    else
        error "Docker Compose file not found"
    fi
    
    # Copy traffic manager script
    if [ -f "scripts/syslog_traffic_manager.py" ]; then
        cp scripts/syslog_traffic_manager.py ~/syslog-config/
        chmod +x ~/syslog-config/syslog_traffic_manager.py
        log "Traffic manager script copied"
    else
        error "Traffic manager script not found"
    fi
}

# Install Python dependencies
install_dependencies() {
    log "Installing Python dependencies..."
    
    # Check if Python 3 is available
    if ! command -v python3 &> /dev/null; then
        error "Python 3 is not installed"
    fi
    
    # Install PyYAML for YAML parsing
    if ! python3 -c "import yaml" &> /dev/null; then
        log "Installing PyYAML..."
        pip3 install PyYAML
    fi
    
    log "Python dependencies installed"
}

# Deploy Filebeat container
deploy_filebeat() {
    log "Deploying Filebeat container..."
    
    cd ~/filebeat
    
    # Stop existing container if running
    if docker ps | grep -q filebeat-syslog; then
        log "Stopping existing Filebeat container..."
        docker-compose down
    fi
    
    # Start Filebeat
    log "Starting Filebeat container..."
    docker-compose up -d
    
    # Wait for container to start
    log "Waiting for Filebeat to start..."
    sleep 10
    
    # Check container status
    if docker ps | grep -q filebeat-syslog; then
        log "Filebeat container is running"
    else
        error "Filebeat container failed to start"
    fi
}

# Test syslog traffic
test_syslog_traffic() {
    log "Testing syslog traffic..."
    
    cd ~/syslog-config
    
    # Test each vendor
    vendors=("fortinet" "cisco" "crowdstrike" "okta" "snort" "suricata" "zeek" "pfsense" "ossec")
    
    for vendor in "${vendors[@]}"; do
        log "Testing $vendor syslog traffic..."
        python3 syslog_traffic_manager.py --config port_mapping.yaml --vendor "$vendor" --count 1 --sample
        sleep 1
    done
    
    log "Syslog traffic testing completed"
}

# Verify data ingestion
verify_ingestion() {
    log "Verifying data ingestion in Elasticsearch..."
    
    # Wait for data to be indexed
    sleep 5
    
    # Check indices
    indices=$(curl -s "$ELASTICSEARCH_URL/_cat/indices?v" | grep -E "(fortinet|cisco|crowdstrike|okta|snort|suricata|zeek|pfsense|ossec)" || true)
    
    if [ -n "$indices" ]; then
        log "Data ingestion verified - indices found:"
        echo "$indices"
    else
        warn "No vendor indices found - check Filebeat logs"
    fi
}

# Create Kibana dashboards
setup_kibana() {
    log "Setting up Kibana dashboards..."
    
    # Import dashboard configurations if available
    if [ -d "dashboards" ]; then
        log "Importing dashboard configurations..."
        # This would import pre-configured dashboards
        # Implementation depends on available dashboard exports
    fi
    
    log "Kibana setup completed - access at $KIBANA_URL"
}

# Show status
show_status() {
    log "=== Baker Street Labs Syslog Traffic Management Status ==="
    
    echo ""
    echo "Services:"
    echo "  - Elasticsearch: $ELASTICSEARCH_URL"
    echo "  - Kibana: $KIBANA_URL"
    echo "  - Filebeat: $(docker ps | grep filebeat-syslog | awk '{print $1}' || echo 'Not running')"
    
    echo ""
    echo "Syslog Ports:"
    echo "  - Fortinet: 5140"
    echo "  - Cisco: 5141"
    echo "  - CrowdStrike: 5142"
    echo "  - Okta: 5143"
    echo "  - Snort: 5144"
    echo "  - Suricata: 5145"
    echo "  - Zeek: 5146"
    echo "  - pfSense: 5147"
    echo "  - OSSEC: 5148"
    
    echo ""
    echo "Usage Examples:"
    echo "  # List configured vendors"
    echo "  python3 ~/syslog-config/syslog_traffic_manager.py --config ~/syslog-config/port_mapping.yaml --list"
    echo ""
    echo "  # Send sample message for Fortinet"
    echo "  python3 ~/syslog-config/syslog_traffic_manager.py --config ~/syslog-config/port_mapping.yaml --vendor fortinet --sample"
    echo ""
    echo "  # Generate traffic burst for all vendors"
    echo "  python3 ~/syslog-config/syslog_traffic_manager.py --config ~/syslog-config/port_mapping.yaml --all-samples --count 5"
    echo ""
    echo "  # Continuous traffic generation"
    echo "  python3 ~/syslog-config/syslog_traffic_manager.py --config ~/syslog-config/port_mapping.yaml --vendor cisco --continuous 60"
}

# Main deployment function
main() {
    log "Starting Baker Street Labs Filebeat deployment..."
    
    check_permissions
    check_docker
    check_docker_compose
    check_elasticsearch
    check_kibana
    create_directories
    copy_configs
    install_dependencies
    deploy_filebeat
    test_syslog_traffic
    verify_ingestion
    setup_kibana
    show_status
    
    log "Deployment completed successfully!"
}

# Handle command line arguments
case "${1:-deploy}" in
    "deploy")
        main
        ;;
    "status")
        show_status
        ;;
    "test")
        test_syslog_traffic
        ;;
    "restart")
        log "Restarting Filebeat..."
        cd ~/filebeat && docker-compose restart
        ;;
    "stop")
        log "Stopping Filebeat..."
        cd ~/filebeat && docker-compose down
        ;;
    "logs")
        log "Showing Filebeat logs..."
        cd ~/filebeat && docker-compose logs -f filebeat
        ;;
    *)
        echo "Usage: $0 {deploy|status|test|restart|stop|logs}"
        echo ""
        echo "Commands:"
        echo "  deploy  - Full deployment (default)"
        echo "  status  - Show current status"
        echo "  test    - Test syslog traffic"
        echo "  restart - Restart Filebeat container"
        echo "  stop    - Stop Filebeat container"
        echo "  logs    - Show Filebeat logs"
        exit 1
        ;;
esac 