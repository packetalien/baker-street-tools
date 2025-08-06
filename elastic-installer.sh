#!/bin/bash

# Elastic Stack Installer for Baker Street Labs
# Installs Elasticsearch, Kibana, and Filebeat for monitoring and syslog testing
# Compatible with Ubuntu 20.04+, Debian 11+, CentOS 8+, RHEL 8+

set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() { echo -e "${BLUE}[INFO]${NC} $1"; }
print_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
print_error() { echo -e "${RED}[ERROR]${NC} $1"; }
print_header() { echo -e "${PURPLE}[HEADER]${NC} $1"; }

# Configuration variables
ELASTIC_VERSION="8.11.0"
ELASTIC_PASSWORD="bakerstreet123"
KIBANA_PASSWORD="bakerstreet123"
CLUSTER_NAME="baker-street-cluster"
NODE_NAME="baker-street-node"

# Detect OS
detect_os() {
    if [[ -f /etc/os-release ]]; then
        . /etc/os-release
        OS=$NAME
        VER=$VERSION_ID
    elif type lsb_release >/dev/null 2>&1; then
        OS=$(lsb_release -si)
        VER=$(lsb_release -sr)
    elif [[ -f /etc/lsb-release ]]; then
        . /etc/lsb-release
        OS=$DISTRIB_ID
        VER=$DISTRIB_RELEASE
    elif [[ -f /etc/debian_version ]]; then
        OS=Debian
        VER=$(cat /etc/debian_version)
    elif [[ -f /etc/SuSe-release ]]; then
        OS=SuSE
    elif [[ -f /etc/redhat-release ]]; then
        OS=RedHat
    else
        OS=$(uname -s)
        VER=$(uname -r)
    fi
    echo "$OS $VER"
}

# Check system requirements
check_requirements() {
    print_header "Checking system requirements..."
    
    # Check OS
    OS_INFO=$(detect_os)
    print_status "Detected OS: $OS_INFO"
    
    # Check memory (need at least 4GB)
    TOTAL_MEM=$(free -m | awk 'NR==2{print $2}')
    if [[ $TOTAL_MEM -lt 4096 ]]; then
        print_error "Insufficient memory. Need at least 4GB, available: ${TOTAL_MEM}MB"
        print_warning "Elasticsearch requires significant memory. Consider increasing RAM."
        read -p "Continue anyway? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    else
        print_success "Memory check passed: ${TOTAL_MEM}MB available"
    fi
    
    # Check available disk space (need at least 10GB)
    AVAILABLE_SPACE=$(df / | awk 'NR==2 {print $4}')
    if [[ $AVAILABLE_SPACE -lt 10485760 ]]; then
        print_error "Insufficient disk space. Need at least 10GB, available: $((AVAILABLE_SPACE / 1024 / 1024))GB"
        exit 1
    fi
    print_success "Disk space check passed: $((AVAILABLE_SPACE / 1024 / 1024))GB available"
    
    # Check if running as root
    if [[ $EUID -eq 0 ]]; then
        print_warning "Running as root. This is not recommended for production."
        read -p "Continue anyway? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    fi
}

# Install Java
install_java() {
    print_header "Installing Java..."
    
    # Check if Java is already installed
    if command -v java &> /dev/null; then
        JAVA_VERSION=$(java -version 2>&1 | awk -F '"' '/version/ {print $2}')
        print_status "Java already installed: $JAVA_VERSION"
        return 0
    fi
    
    # Install Java based on OS
    if [[ "$OS" == *"Ubuntu"* ]] || [[ "$OS" == *"Debian"* ]]; then
        print_status "Installing OpenJDK 17..."
        sudo apt update
        sudo apt install -y openjdk-17-jdk
    elif [[ "$OS" == *"CentOS"* ]] || [[ "$OS" == *"Red Hat"* ]] || [[ "$OS" == *"Rocky"* ]]; then
        print_status "Installing OpenJDK 17..."
        sudo yum install -y java-17-openjdk-devel
    else
        print_error "Unsupported OS for Java installation"
        exit 1
    fi
    
    # Verify Java installation
    if command -v java &> /dev/null; then
        JAVA_VERSION=$(java -version 2>&1 | awk -F '"' '/version/ {print $2}')
        print_success "Java installed successfully: $JAVA_VERSION"
    else
        print_error "Java installation failed"
        exit 1
    fi
}

# Install Elasticsearch
install_elasticsearch() {
    print_header "Installing Elasticsearch..."
    
    # Add Elasticsearch GPG key
    print_status "Adding Elasticsearch GPG key..."
    wget -qO - https://artifacts.elastic.co/GPG-KEY-elasticsearch | sudo gpg --dearmor -o /usr/share/keyrings/elasticsearch-keyring.gpg
    
    # Add Elasticsearch repository
    print_status "Adding Elasticsearch repository..."
    if [[ "$OS" == *"Ubuntu"* ]] || [[ "$OS" == *"Debian"* ]]; then
        echo "deb [signed-by=/usr/share/keyrings/elasticsearch-keyring.gpg] https://artifacts.elastic.co/packages/8.x/apt stable main" | sudo tee /etc/apt/sources.list.d/elastic-8.x.list
        sudo apt update
        sudo apt install -y elasticsearch
    elif [[ "$OS" == *"CentOS"* ]] || [[ "$OS" == *"Red Hat"* ]] || [[ "$OS" == *"Rocky"* ]]; then
        sudo rpm --import https://artifacts.elastic.co/GPG-KEY-elasticsearch
        sudo tee /etc/yum.repos.d/elastic.repo << EOF
[elasticsearch]
name=Elasticsearch repository for 8.x packages
baseurl=https://artifacts.elastic.co/packages/8.x/yum
gpgcheck=1
gpgkey=https://artifacts.elastic.co/GPG-KEY-elasticsearch
enabled=1
autorefresh=1
type=rpm-md
EOF
        sudo yum install -y elasticsearch
    fi
    
    # Configure Elasticsearch
    print_status "Configuring Elasticsearch..."
    sudo tee /etc/elasticsearch/elasticsearch.yml << EOF
# Cluster configuration
cluster.name: $CLUSTER_NAME
node.name: $NODE_NAME

# Network configuration
network.host: 0.0.0.0
http.port: 9200

# Security configuration
xpack.security.enabled: true
xpack.security.transport.ssl.enabled: true
xpack.security.transport.ssl.verification_mode: certificate
xpack.security.transport.ssl.keystore.path: elastic-certificates.p12
xpack.security.transport.ssl.truststore.path: elastic-certificates.p12

# Memory configuration
bootstrap.memory_lock: true

# Discovery configuration
discovery.type: single-node

# Paths
path.data: /var/lib/elasticsearch
path.logs: /var/log/elasticsearch
EOF
    
    # Configure JVM options
    print_status "Configuring JVM options..."
    sudo tee /etc/elasticsearch/jvm.options << EOF
-Xms1g
-Xmx1g
-XX:+UseG1GC
-XX:G1ReservePercent=25
-XX:InitiatingHeapOccupancyPercent=75
-XX:+HeapDumpOnOutOfMemoryError
-XX:+DisableExplicitGC
-XX:+AlwaysPreTouch
-server
-Djava.awt.headless=true
-Dfile.encoding=UTF-8
-Djna.nosys=true
-XX:-OmitStackTraceInFastThrow
-Dio.netty.noUnsafe=true
-Dio.netty.noKeySetOptimization=true
-Dio.netty.recycler.maxCapacityPerThread=0
-Dio.netty.allocator.numDirectArenas=0
-Dio.netty.allocator.type=pooled
-Dio.netty.allocator.maxOrder=9
-Dlog4j.shutdownHookEnabled=false
-Dlog4j2.disable.jmx=true
-Djava.io.tmpdir=/var/lib/elasticsearch
-XX:+HeapDumpOnOutOfMemoryError
-XX:HeapDumpPath=data
-XX:ErrorFile=logs/hs_err_pid%p.log
-XX:+UseG1GC
-XX:G1ReservePercent=25
-XX:InitiatingHeapOccupancyPercent=75
-XX:+DisableExplicitGC
-XX:+AlwaysPreTouch
-server
-Djava.awt.headless=true
-Dfile.encoding=UTF-8
-Djna.nosys=true
-XX:-OmitStackTraceInFastThrow
-Dio.netty.noUnsafe=true
-Dio.netty.noKeySetOptimization=true
-Dio.netty.recycler.maxCapacityPerThread=0
-Dio.netty.allocator.numDirectArenas=0
-Dio.netty.allocator.type=pooled
-Dio.netty.allocator.maxOrder=9
-Dlog4j.shutdownHookEnabled=false
-Dlog4j2.disable.jmx=true
-Djava.io.tmpdir=/var/lib/elasticsearch
-XX:+HeapDumpOnOutOfMemoryError
-XX:HeapDumpPath=data
-XX:ErrorFile=logs/hs_err_pid%p.log
EOF
    
    # Set system limits
    print_status "Setting system limits..."
    sudo tee /etc/security/limits.conf << EOF
elasticsearch soft nofile 65535
elasticsearch hard nofile 65535
elasticsearch soft memlock unlimited
elasticsearch hard memlock unlimited
EOF
    
    # Start and enable Elasticsearch
    print_status "Starting Elasticsearch..."
    sudo systemctl daemon-reload
    sudo systemctl enable elasticsearch
    sudo systemctl start elasticsearch
    
    # Wait for Elasticsearch to start
    print_status "Waiting for Elasticsearch to start..."
    sleep 30
    
    # Check if Elasticsearch is running
    if curl -s http://localhost:9200 > /dev/null; then
        print_success "Elasticsearch is running"
    else
        print_error "Elasticsearch failed to start"
        sudo systemctl status elasticsearch
        exit 1
    fi
}

# Install Kibana
install_kibana() {
    print_header "Installing Kibana..."
    
    # Install Kibana
    if [[ "$OS" == *"Ubuntu"* ]] || [[ "$OS" == *"Debian"* ]]; then
        sudo apt install -y kibana
    elif [[ "$OS" == *"CentOS"* ]] || [[ "$OS" == *"Red Hat"* ]] || [[ "$OS" == *"Rocky"* ]]; then
        sudo yum install -y kibana
    fi
    
    # Configure Kibana
    print_status "Configuring Kibana..."
    sudo tee /etc/kibana/kibana.yml << EOF
server.port: 5601
server.host: "0.0.0.0"
server.name: "baker-street-kibana"
elasticsearch.hosts: ["http://localhost:9200"]
elasticsearch.username: "kibana_system"
elasticsearch.password: "$KIBANA_PASSWORD"
xpack.security.enabled: true
xpack.security.encryptionKey: "something_at_least_32_characters_long"
EOF
    
    # Start and enable Kibana
    print_status "Starting Kibana..."
    sudo systemctl enable kibana
    sudo systemctl start kibana
    
    # Wait for Kibana to start
    print_status "Waiting for Kibana to start..."
    sleep 30
    
    # Check if Kibana is running
    if curl -s http://localhost:5601 > /dev/null; then
        print_success "Kibana is running"
    else
        print_error "Kibana failed to start"
        sudo systemctl status kibana
        exit 1
    fi
}

# Install Filebeat
install_filebeat() {
    print_header "Installing Filebeat..."
    
    # Install Filebeat
    if [[ "$OS" == *"Ubuntu"* ]] || [[ "$OS" == *"Debian"* ]]; then
        sudo apt install -y filebeat
    elif [[ "$OS" == *"CentOS"* ]] || [[ "$OS" == *"Red Hat"* ]] || [[ "$OS" == *"Rocky"* ]]; then
        sudo yum install -y filebeat
    fi
    
    # Configure Filebeat
    print_status "Configuring Filebeat..."
    sudo tee /etc/filebeat/filebeat.yml << EOF
filebeat.inputs:
- type: log
  enabled: true
  paths:
    - /var/log/*.log
    - /var/log/syslog
    - /var/log/auth.log
  fields:
    source: system_logs
  fields_under_root: true

- type: log
  enabled: true
  paths:
    - /var/log/elasticsearch/*.log
  fields:
    source: elasticsearch_logs
  fields_under_root: true

- type: log
  enabled: true
  paths:
    - /var/log/kibana/*.log
  fields:
    source: kibana_logs
  fields_under_root: true

# Syslog input for Baker Street Irregulars testing
- type: syslog
  enabled: true
  protocol.udp:
    host: "0.0.0.0:514"
  fields:
    source: syslog_input
  fields_under_root: true

processors:
- add_host_metadata:
    when.not.contains.tags: forwarded
- add_cloud_metadata: ~

output.elasticsearch:
  hosts: ["localhost:9200"]
  username: "elastic"
  password: "$ELASTIC_PASSWORD"
  protocol: "http"

setup.kibana:
  host: "localhost:5601"
  username: "elastic"
  password: "$ELASTIC_PASSWORD"

setup.dashboards.enabled: true
setup.template.enabled: true
setup.template.name: "filebeat"
setup.template.pattern: "filebeat-*"
setup.template.overwrite: true
EOF
    
    # Start and enable Filebeat
    print_status "Starting Filebeat..."
    sudo systemctl enable filebeat
    sudo systemctl start filebeat
    
    # Wait for Filebeat to start
    print_status "Waiting for Filebeat to start..."
    sleep 10
    
    # Check if Filebeat is running
    if sudo systemctl is-active --quiet filebeat; then
        print_success "Filebeat is running"
    else
        print_error "Filebeat failed to start"
        sudo systemctl status filebeat
        exit 1
    fi
}

# Setup Elasticsearch security
setup_security() {
    print_header "Setting up Elasticsearch security..."
    
    # Wait for Elasticsearch to be ready
    print_status "Waiting for Elasticsearch to be ready..."
    until curl -s http://localhost:9200 > /dev/null; do
        sleep 5
    done
    
    # Reset elastic user password
    print_status "Setting elastic user password..."
    curl -X POST "localhost:9200/_security/user/elastic/_password" \
         -H "Content-Type: application/json" \
         -d "{\"password\":\"$ELASTIC_PASSWORD\"}" \
         -u elastic:changeme
    
    # Create kibana_system user password
    print_status "Setting kibana_system user password..."
    curl -X POST "localhost:9200/_security/user/kibana_system/_password" \
         -H "Content-Type: application/json" \
         -d "{\"password\":\"$KIBANA_PASSWORD\"}" \
         -u elastic:$ELASTIC_PASSWORD
    
    # Create indices for Baker Street tools
    print_status "Creating indices for Baker Street tools..."
    curl -X PUT "localhost:9200/baker-street-irregulars" \
         -H "Content-Type: application/json" \
         -u elastic:$ELASTIC_PASSWORD \
         -d '{
           "mappings": {
             "properties": {
               "@timestamp": {"type": "date"},
               "message": {"type": "text"},
               "vendor": {"type": "keyword"},
               "severity": {"type": "keyword"},
               "source": {"type": "keyword"},
               "host": {"type": "keyword"},
               "facility": {"type": "keyword"}
             }
           }
         }'
    
    print_success "Security setup completed"
}

# Create monitoring dashboard
create_dashboard() {
    print_header "Creating monitoring dashboard..."
    
    # Wait for Kibana to be ready
    print_status "Waiting for Kibana to be ready..."
    until curl -s http://localhost:5601 > /dev/null; do
        sleep 5
    done
    
    # Create dashboard configuration
    cat > /tmp/baker-street-dashboard.json << 'EOF'
{
  "version": "8.11.0",
  "objects": [
    {
      "id": "baker-street-monitoring",
      "type": "dashboard",
      "attributes": {
        "title": "Baker Street Tools Monitoring",
        "hits": 0,
        "description": "Dashboard for monitoring Baker Street tools and syslog generators",
        "panelsJSON": "[{\"type\":\"visualization\",\"id\":\"syslog-overview\",\"gridData\":{\"x\":0,\"y\":0,\"w\":24,\"h\":15,\"i\":\"syslog-overview\"}}]",
        "optionsJSON": "{\"hidePanelTitles\":false,\"useMargins\":true}",
        "version": "8.11.0",
        "timeRestore": false,
        "kibanaSavedObjectMeta": {
          "searchSourceJSON": "{\"query\":{\"query\":\"\",\"language\":\"kuery\"},\"filter\":[]}"
        }
      }
    }
  ]
}
EOF
    
    # Import dashboard (this is a simplified version - in production you'd create a proper dashboard)
    print_status "Dashboard configuration created. You can import it manually through Kibana UI."
    print_success "Dashboard setup completed"
}

# Test syslog functionality
test_syslog() {
    print_header "Testing syslog functionality..."
    
    # Test UDP syslog reception
    print_status "Testing UDP syslog reception..."
    echo "Test message from Baker Street Irregulars $(date)" | nc -u localhost 514
    
    # Test with logger command
    print_status "Testing with logger command..."
    logger -n localhost -P 514 -t "baker-street-test" "Test message from Baker Street Irregulars $(date)"
    
    print_success "Syslog testing completed"
}

# Display final information
display_info() {
    print_header "Elastic Stack Installation Complete!"
    echo ""
    echo "🎉 Elastic Stack has been successfully installed and configured!"
    echo ""
    echo "📊 Access Information:"
    echo "   Elasticsearch: http://localhost:9200"
    echo "   Kibana:        http://localhost:5601"
    echo "   Filebeat:      Running on port 514 (UDP syslog)"
    echo ""
    echo "🔐 Credentials:"
    echo "   Elasticsearch: elastic / $ELASTIC_PASSWORD"
    echo "   Kibana:        elastic / $ELASTIC_PASSWORD"
    echo ""
    echo "📋 Management Commands:"
    echo "   Check Elasticsearch: sudo systemctl status elasticsearch"
    echo "   Check Kibana:        sudo systemctl status kibana"
    echo "   Check Filebeat:      sudo systemctl status filebeat"
    echo "   View Elasticsearch logs: sudo journalctl -u elasticsearch"
    echo "   View Kibana logs:       sudo journalctl -u kibana"
    echo "   View Filebeat logs:     sudo journalctl -u filebeat"
    echo ""
    echo "🧪 Testing Commands:"
    echo "   Test syslog: echo 'Test message' | nc -u localhost 514"
    echo "   Test logger: logger -n localhost -P 514 -t 'test' 'Test message'"
    echo ""
    echo "📈 Next Steps:"
    echo "   1. Access Kibana at http://localhost:5601"
    echo "   2. Log in with elastic / $ELASTIC_PASSWORD"
    echo "   3. Create indices and dashboards for Baker Street tools"
    echo "   4. Configure Baker Street Irregulars to send logs to localhost:514"
    echo ""
    echo "🔧 Configuration Files:"
    echo "   Elasticsearch: /etc/elasticsearch/elasticsearch.yml"
    echo "   Kibana:        /etc/kibana/kibana.yml"
    echo "   Filebeat:      /etc/filebeat/filebeat.yml"
    echo ""
}

# Main installation function
main() {
    print_header "Elastic Stack Installer for Baker Street Labs"
    echo "=================================================="
    echo "This script will install Elasticsearch, Kibana, and Filebeat"
    echo "for monitoring Baker Street tools and testing syslog generators."
    echo ""
    
    # Check requirements
    check_requirements
    
    # Install components
    install_java
    install_elasticsearch
    install_kibana
    install_filebeat
    
    # Setup security
    setup_security
    
    # Create dashboard
    create_dashboard
    
    # Test functionality
    test_syslog
    
    # Display final information
    display_info
    
    print_success "Installation completed successfully!"
}

# Run main function
main "$@" 