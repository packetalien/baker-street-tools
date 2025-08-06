#!/bin/bash

# Elastic Stack Docker Installer for Baker Street Labs
# Installs Elasticsearch, Kibana, and Filebeat using Docker Compose
# Easier deployment and management compared to native installation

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
CLUSTER_NAME="baker-street-cluster"
NODE_NAME="baker-street-node"
COMPOSE_DIR="/opt/elastic-stack"

# Check system requirements
check_requirements() {
    print_header "Checking system requirements..."
    
    # Check if Docker is installed
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    # Check if Docker Compose is installed
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    # Check Docker service
    if ! sudo systemctl is-active --quiet docker; then
        print_error "Docker service is not running. Please start Docker first."
        exit 1
    fi
    
    # Check available disk space (need at least 10GB)
    AVAILABLE_SPACE=$(df / | awk 'NR==2 {print $4}')
    if [[ $AVAILABLE_SPACE -lt 10485760 ]]; then
        print_error "Insufficient disk space. Need at least 10GB, available: $((AVAILABLE_SPACE / 1024 / 1024))GB"
        exit 1
    fi
    print_success "Disk space check passed: $((AVAILABLE_SPACE / 1024 / 1024))GB available"
    
    # Check available memory (need at least 4GB)
    TOTAL_MEM=$(free -m | awk 'NR==2{print $2}')
    if [[ $TOTAL_MEM -lt 4096 ]]; then
        print_warning "Low memory detected: ${TOTAL_MEM}MB. Elasticsearch may be slow."
        read -p "Continue anyway? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    else
        print_success "Memory check passed: ${TOTAL_MEM}MB available"
    fi
    
    print_success "System requirements check passed"
}

# Create Docker Compose configuration
create_compose_config() {
    print_header "Creating Docker Compose configuration..."
    
    # Create directory structure
    sudo mkdir -p $COMPOSE_DIR
    sudo chown $USER:$USER $COMPOSE_DIR
    cd $COMPOSE_DIR
    
    # Create docker-compose.yml
    print_status "Creating docker-compose.yml..."
    cat > docker-compose.yml << EOF
version: '3.8'

services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:${ELASTIC_VERSION}
    container_name: elasticsearch
    environment:
      - discovery.type=single-node
      - cluster.name=${CLUSTER_NAME}
      - node.name=${NODE_NAME}
      - bootstrap.memory_lock=true
      - "ES_JAVA_OPTS=-Xms1g -Xmx1g"
      - ELASTIC_PASSWORD=${ELASTIC_PASSWORD}
      - xpack.security.enabled=true
      - xpack.security.transport.ssl.enabled=false
      - xpack.security.http.ssl.enabled=false
    ulimits:
      memlock:
        soft: -1
        hard: -1
      nofile:
        soft: 65536
        hard: 65536
    volumes:
      - elasticsearch-data:/usr/share/elasticsearch/data
      - elasticsearch-logs:/usr/share/elasticsearch/logs
    ports:
      - "9200:9200"
      - "9300:9300"
    networks:
      - elastic

  kibana:
    image: docker.elastic.co/kibana/kibana:${ELASTIC_VERSION}
    container_name: kibana
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
      - ELASTICSEARCH_USERNAME=elastic
      - ELASTICSEARCH_PASSWORD=${ELASTIC_PASSWORD}
    ports:
      - "5601:5601"
    depends_on:
      - elasticsearch
    networks:
      - elastic

  filebeat:
    image: docker.elastic.co/beats/filebeat:${ELASTIC_VERSION}
    container_name: filebeat
    user: root
    volumes:
      - ./filebeat.yml:/usr/share/filebeat/filebeat.yml:ro
      - /var/lib/docker/containers:/var/lib/docker/containers:ro
      - /var/log:/var/log:ro
      - /proc:/hostfs/proc:ro
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
      - ELASTICSEARCH_USERNAME=elastic
      - ELASTICSEARCH_PASSWORD=${ELASTIC_PASSWORD}
    depends_on:
      - elasticsearch
    networks:
      - elastic
    command: ["filebeat", "-e", "-strict.perms=false"]

  logstash:
    image: docker.elastic.co/logstash/logstash:${ELASTIC_VERSION}
    container_name: logstash
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
      - ELASTICSEARCH_USERNAME=elastic
      - ELASTICSEARCH_PASSWORD=${ELASTIC_PASSWORD}
    volumes:
      - ./logstash.conf:/usr/share/logstash/pipeline/logstash.conf:ro
      - ./logstash.yml:/usr/share/logstash/config/logstash.yml:ro
    ports:
      - "5044:5044"
      - "5000:5000/tcp"
      - "5000:5000/udp"
      - "9600:9600"
    depends_on:
      - elasticsearch
    networks:
      - elastic

volumes:
  elasticsearch-data:
    driver: local
  elasticsearch-logs:
    driver: local

networks:
  elastic:
    driver: bridge
EOF

    # Create Filebeat configuration
    print_status "Creating Filebeat configuration..."
    cat > filebeat.yml << EOF
filebeat.inputs:
- type: container
  paths:
    - '/var/lib/docker/containers/*/*.log'

- type: log
  enabled: true
  paths:
    - /var/log/*.log
    - /var/log/syslog
    - /var/log/auth.log
  fields:
    source: system_logs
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
- decode_json_fields:
    fields: ["message"]
    target: "json"
    overwrite_keys: true

output.elasticsearch:
  hosts: ["elasticsearch:9200"]
  username: "elastic"
  password: "${ELASTIC_PASSWORD}"
  protocol: "http"

setup.kibana:
  host: "kibana:5601"
  username: "elastic"
  password: "${ELASTIC_PASSWORD}"

setup.dashboards.enabled: true
setup.template.enabled: true
setup.template.name: "filebeat"
setup.template.pattern: "filebeat-*"
setup.template.overwrite: true
EOF

    # Create Logstash configuration
    print_status "Creating Logstash configuration..."
    cat > logstash.conf << EOF
input {
  beats {
    port => 5044
  }
  
  # Syslog input for Baker Street Irregulars
  syslog {
    port => 514
    type => "syslog"
  }
  
  # TCP input for structured logs
  tcp {
    port => 5000
    codec => json
    type => "tcp_json"
  }
}

filter {
  if [type] == "syslog" {
    grok {
      match => { "message" => "%{SYSLOGTIMESTAMP:syslog_timestamp} %{SYSLOGHOST:syslog_hostname} %{DATA:syslog_program}(?:\[%{POSINT:syslog_pid}\])?: %{GREEDYDATA:syslog_message}" }
    }
    date {
      match => [ "syslog_timestamp", "MMM  d HH:mm:ss", "MMM dd HH:mm:ss" ]
    }
  }
  
  if [fields][source] == "syslog_input" {
    mutate {
      add_tag => ["baker-street-irregulars"]
    }
  }
  
  # Parse JSON messages from Baker Street tools
  if [json] {
    mutate {
      add_field => { "vendor" => "%{[json][vendor]}" }
      add_field => { "severity" => "%{[json][severity]}" }
      add_field => { "facility" => "%{[json][facility]}" }
    }
  }
}

output {
  elasticsearch {
    hosts => ["elasticsearch:9200"]
    user => "elastic"
    password => "${ELASTIC_PASSWORD}"
    index => "baker-street-logs-%{+YYYY.MM.dd}"
  }
  
  # Also output to a specific index for Baker Street tools
  if "baker-street-irregulars" in [tags] {
    elasticsearch {
      hosts => ["elasticsearch:9200"]
      user => "elastic"
      password => "${ELASTIC_PASSWORD}"
      index => "baker-street-irregulars-%{+YYYY.MM.dd}"
    }
  }
}
EOF

    # Create Logstash settings
    cat > logstash.yml << EOF
http.host: "0.0.0.0"
xpack.monitoring.elasticsearch.hosts: [ "http://elasticsearch:9200" ]
xpack.monitoring.elasticsearch.username: elastic
xpack.monitoring.elasticsearch.password: ${ELASTIC_PASSWORD}
EOF

    print_success "Docker Compose configuration created"
}

# Start Elastic Stack
start_elastic_stack() {
    print_header "Starting Elastic Stack..."
    
    cd $COMPOSE_DIR
    
    # Pull images
    print_status "Pulling Docker images..."
    docker-compose pull
    
    # Start services
    print_status "Starting Elastic Stack services..."
    docker-compose up -d
    
    # Wait for services to start
    print_status "Waiting for services to start..."
    sleep 60
    
    # Check service status
    print_status "Checking service status..."
    docker-compose ps
    
    # Test Elasticsearch
    print_status "Testing Elasticsearch..."
    if curl -s -u elastic:${ELASTIC_PASSWORD} http://localhost:9200 > /dev/null; then
        print_success "Elasticsearch is running"
    else
        print_error "Elasticsearch failed to start"
        docker-compose logs elasticsearch
        exit 1
    fi
    
    # Test Kibana
    print_status "Testing Kibana..."
    sleep 30
    if curl -s http://localhost:5601 > /dev/null; then
        print_success "Kibana is running"
    else
        print_error "Kibana failed to start"
        docker-compose logs kibana
        exit 1
    fi
    
    print_success "Elastic Stack is running"
}

# Create indices and dashboards
setup_indices() {
    print_header "Setting up indices and dashboards..."
    
    # Wait for Elasticsearch to be ready
    print_status "Waiting for Elasticsearch to be ready..."
    until curl -s -u elastic:${ELASTIC_PASSWORD} http://localhost:9200 > /dev/null; do
        sleep 5
    done
    
    # Create indices for Baker Street tools
    print_status "Creating indices for Baker Street tools..."
    curl -X PUT "localhost:9200/baker-street-irregulars" \
         -H "Content-Type: application/json" \
         -u elastic:${ELASTIC_PASSWORD} \
         -d '{
           "mappings": {
             "properties": {
               "@timestamp": {"type": "date"},
               "message": {"type": "text"},
               "vendor": {"type": "keyword"},
               "severity": {"type": "keyword"},
               "source": {"type": "keyword"},
               "host": {"type": "keyword"},
               "facility": {"type": "keyword"},
               "syslog_message": {"type": "text"},
               "syslog_program": {"type": "keyword"}
             }
           }
         }'
    
    # Create index template for Baker Street logs
    curl -X PUT "localhost:9200/_template/baker-street-template" \
         -H "Content-Type: application/json" \
         -u elastic:${ELASTIC_PASSWORD} \
         -d '{
           "index_patterns": ["baker-street-*"],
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
    
    print_success "Indices and templates created"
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
    
    # Test TCP JSON input
    print_status "Testing TCP JSON input..."
    echo '{"message":"Test JSON message","vendor":"fortinet","severity":"info","timestamp":"'$(date -u +%Y-%m-%dT%H:%M:%S.%3NZ)'"}' | nc localhost 5000
    
    print_success "Syslog testing completed"
}

# Create management scripts
create_management_scripts() {
    print_header "Creating management scripts..."
    
    cd $COMPOSE_DIR
    
    # Create start script
    cat > start-elastic.sh << 'EOF'
#!/bin/bash
cd /opt/elastic-stack
docker-compose up -d
echo "Elastic Stack started"
EOF
    
    # Create stop script
    cat > stop-elastic.sh << 'EOF'
#!/bin/bash
cd /opt/elastic-stack
docker-compose down
echo "Elastic Stack stopped"
EOF
    
    # Create restart script
    cat > restart-elastic.sh << 'EOF'
#!/bin/bash
cd /opt/elastic-stack
docker-compose restart
echo "Elastic Stack restarted"
EOF
    
    # Create logs script
    cat > logs-elastic.sh << 'EOF'
#!/bin/bash
cd /opt/elastic-stack
docker-compose logs -f
EOF
    
    # Create status script
    cat > status-elastic.sh << 'EOF'
#!/bin/bash
cd /opt/elastic-stack
docker-compose ps
echo ""
echo "Elasticsearch: http://localhost:9200"
echo "Kibana: http://localhost:5601"
echo "Logstash: http://localhost:9600"
EOF
    
    # Make scripts executable
    chmod +x *.sh
    
    print_success "Management scripts created"
}

# Display final information
display_info() {
    print_header "Elastic Stack Docker Installation Complete!"
    echo ""
    echo "🎉 Elastic Stack has been successfully installed using Docker!"
    echo ""
    echo "📊 Access Information:"
    echo "   Elasticsearch: http://localhost:9200"
    echo "   Kibana:        http://localhost:5601"
    echo "   Logstash:      http://localhost:9600"
    echo "   Filebeat:      Running in container"
    echo ""
    echo "🔐 Credentials:"
    echo "   Username: elastic"
    echo "   Password: $ELASTIC_PASSWORD"
    echo ""
    echo "📋 Management Commands:"
    echo "   Start:   cd $COMPOSE_DIR && ./start-elastic.sh"
    echo "   Stop:    cd $COMPOSE_DIR && ./stop-elastic.sh"
    echo "   Restart: cd $COMPOSE_DIR && ./restart-elastic.sh"
    echo "   Status:  cd $COMPOSE_DIR && ./status-elastic.sh"
    echo "   Logs:    cd $COMPOSE_DIR && ./logs-elastic.sh"
    echo ""
    echo "🧪 Testing Commands:"
    echo "   Test syslog: echo 'Test message' | nc -u localhost 514"
    echo "   Test logger: logger -n localhost -P 514 -t 'test' 'Test message'"
    echo "   Test JSON:   echo '{\"message\":\"test\",\"vendor\":\"fortinet\"}' | nc localhost 5000"
    echo ""
    echo "📈 Next Steps:"
    echo "   1. Access Kibana at http://localhost:5601"
    echo "   2. Log in with elastic / $ELASTIC_PASSWORD"
    echo "   3. Create dashboards for Baker Street tools"
    echo "   4. Configure Baker Street Irregulars to send logs to localhost:514"
    echo ""
    echo "🔧 Configuration Files:"
    echo "   Docker Compose: $COMPOSE_DIR/docker-compose.yml"
    echo "   Filebeat:       $COMPOSE_DIR/filebeat.yml"
    echo "   Logstash:       $COMPOSE_DIR/logstash.conf"
    echo ""
    echo "💾 Data Storage:"
    echo "   Elasticsearch data: Docker volume elasticsearch-data"
    echo "   Logs:              Docker volume elasticsearch-logs"
    echo ""
}

# Main installation function
main() {
    print_header "Elastic Stack Docker Installer for Baker Street Labs"
    echo "=========================================================="
    echo "This script will install Elasticsearch, Kibana, Logstash, and Filebeat"
    echo "using Docker Compose for monitoring Baker Street tools and testing syslog generators."
    echo ""
    
    # Check requirements
    check_requirements
    
    # Create configuration
    create_compose_config
    
    # Start services
    start_elastic_stack
    
    # Setup indices
    setup_indices
    
    # Test functionality
    test_syslog
    
    # Create management scripts
    create_management_scripts
    
    # Display final information
    display_info
    
    print_success "Docker installation completed successfully!"
}

# Run main function
main "$@" 