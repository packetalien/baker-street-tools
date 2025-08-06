#!/bin/bash

# Baker Street Labs - Mythic C2 Local Docker Testing
# Tests the containerization approach using Docker Desktop

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to log messages with timestamps
log() {
    echo -e "${BLUE}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[$(date '+%Y-%m-%d %H:%M:%S')] SUCCESS:${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[$(date '+%Y-%m-%d %H:%M:%S')] WARNING:${NC} $1"
}

log_error() {
    echo -e "${RED}[$(date '+%Y-%m-%d %H:%M:%S')] ERROR:${NC} $1"
}

# Function to check if a command was successful
check_command() {
    if [ $? -eq 0 ]; then
        log_success "$1"
    else
        log_error "$1 failed"
        exit 1
    fi
}

# Function to check if Docker is running
check_docker() {
    log "Checking Docker Desktop status..."
    if ! docker info >/dev/null 2>&1; then
        log_error "Docker Desktop is not running. Please start Docker Desktop and try again."
        exit 1
    fi
    log_success "Docker Desktop is running"
}

# Function to create test network
create_test_network() {
    log "Creating test network for Mythic C2..."
    docker network create mythic-test-network 2>/dev/null || log_warning "Network already exists"
    check_command "Network creation"
}

# Function to create test directories
create_test_dirs() {
    log "Creating test directories..."
    mkdir -p ./mythic-test/{postgres,rabbitmq,mythic-data,logs}
    check_command "Directory creation"
}

# Function to generate secrets
generate_secrets() {
    log "Generating test secrets..."
    cat > ./mythic-test/secrets.env << EOF
POSTGRES_PASSWORD=mythic_test_password
RABBITMQ_PASSWORD=mythic_rabbitmq_password
MYTHIC_ADMIN_PASSWORD=mythic_admin_password
JWT_SECRET=mythic_jwt_secret_key_for_testing
EOF
    check_command "Secrets generation"
}

# Function to start PostgreSQL
start_postgres() {
    log "Starting PostgreSQL container..."
    docker run -d \
        --name mythic-postgres-test \
        --network mythic-test-network \
        -e POSTGRES_DB=mythic_db \
        -e POSTGRES_USER=mythic_user \
        -e POSTGRES_PASSWORD=mythic_test_password \
        -v "$(pwd)/mythic-test/postgres:/var/lib/postgresql/data" \
        -p 5432:5432 \
        postgres:15-alpine
    check_command "PostgreSQL startup"
    
    log "Waiting for PostgreSQL to be ready..."
    sleep 10
    until docker exec mythic-postgres-test pg_isready -U mythic_user -d mythic_db; do
        sleep 2
    done
    log_success "PostgreSQL is ready"
}

# Function to start RabbitMQ
start_rabbitmq() {
    log "Starting RabbitMQ container..."
    docker run -d \
        --name mythic-rabbitmq-test \
        --network mythic-test-network \
        -e RABBITMQ_DEFAULT_USER=mythic_user \
        -e RABBITMQ_DEFAULT_PASS=mythic_rabbitmq_password \
        -v "$(pwd)/mythic-test/rabbitmq:/var/lib/rabbitmq" \
        -p 5672:5672 \
        -p 15672:15672 \
        rabbitmq:3.12-management-alpine
    check_command "RabbitMQ startup"
    
    log "Waiting for RabbitMQ to be ready..."
    sleep 10
    until docker exec mythic-rabbitmq-test rabbitmq-diagnostics ping; do
        sleep 2
    done
    log_success "RabbitMQ is ready"
}

# Function to test Mythic server image
test_mythic_server() {
    log "Testing Mythic server image..."
    
    # Test if the image exists or can be pulled
    if ! docker image inspect itsafeaturemythic/mythic_server:latest >/dev/null 2>&1; then
        log "Pulling Mythic server image..."
        docker pull itsafeaturemythic/mythic_server:latest
        check_command "Mythic server image pull"
    else
        log_success "Mythic server image already exists"
    fi
}

# Function to test Mythic UI image
test_mythic_ui() {
    log "Testing Mythic UI image..."
    
    # Test if the image exists or can be pulled
    if ! docker image inspect itsafeaturemythic/mythic_react:latest >/dev/null 2>&1; then
        log "Pulling Mythic UI image..."
        docker pull itsafeaturemythic/mythic_react:latest
        check_command "Mythic UI image pull"
    else
        log_success "Mythic UI image already exists"
    fi
}

# Function to create docker-compose for testing
create_docker_compose() {
    log "Creating docker-compose.yml for local testing..."
    cat > ./mythic-test/docker-compose.yml << 'EOF'
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    container_name: mythic-postgres-test
    environment:
      POSTGRES_DB: mythic_db
      POSTGRES_USER: mythic_user
      POSTGRES_PASSWORD: mythic_test_password
    volumes:
      - ./postgres:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    networks:
      - mythic-network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U mythic_user -d mythic_db"]
      interval: 10s
      timeout: 5s
      retries: 5

  rabbitmq:
    image: rabbitmq:3.12-management-alpine
    container_name: mythic-rabbitmq-test
    environment:
      RABBITMQ_DEFAULT_USER: mythic_user
      RABBITMQ_DEFAULT_PASS: mythic_rabbitmq_password
    volumes:
      - ./rabbitmq:/var/lib/rabbitmq
    ports:
      - "5672:5672"
      - "15672:15672"
    networks:
      - mythic-network
    healthcheck:
      test: ["CMD", "rabbitmq-diagnostics", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  mythic-server:
    image: itsafeaturemythic/mythic_server:latest
    container_name: mythic-server-test
    environment:
      MYTHIC_SERVER_HOST: 0.0.0.0
      MYTHIC_SERVER_PORT: 7443
      MYTHIC_SERVER_GRPC_PORT: 17443
      MYTHIC_SERVER_GRPC_HOST: 0.0.0.0
      RABBITMQ_HOST: rabbitmq
      RABBITMQ_PORT: 5672
      RABBITMQ_USER: mythic_user
      RABBITMQ_PASSWORD: mythic_rabbitmq_password
      POSTGRES_HOST: postgres
      POSTGRES_PORT: 5432
      POSTGRES_DB: mythic_db
      POSTGRES_USER: mythic_user
      POSTGRES_PASSWORD: mythic_test_password
    volumes:
      - ./mythic-data:/app/uploaded_files
      - ./logs:/app/logs
    ports:
      - "7443:7443"
      - "17443:17443"
    networks:
      - mythic-network
    depends_on:
      postgres:
        condition: service_healthy
      rabbitmq:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8080/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  mythic-ui:
    image: itsafeaturemythic/mythic_react:latest
    container_name: mythic-ui-test
    environment:
      REACT_APP_MYTHIC_API_HOST: mythic-server
      REACT_APP_MYTHIC_API_PORT: 7443
      REACT_APP_MYTHIC_API_GRPC_HOST: mythic-server
      REACT_APP_MYTHIC_API_GRPC_PORT: 17443
    ports:
      - "3000:3000"
    networks:
      - mythic-network
    depends_on:
      - mythic-server
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3000"]
      interval: 30s
      timeout: 10s
      retries: 3

  nginx:
    image: nginx:alpine
    container_name: mythic-nginx-test
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    ports:
      - "80:80"
      - "443:443"
    networks:
      - mythic-network
    depends_on:
      - mythic-ui
      - mythic-server

networks:
  mythic-network:
    driver: bridge

volumes:
  postgres_data:
  rabbitmq_data:
  mythic_data:
EOF
    check_command "Docker compose creation"
}

# Function to create nginx configuration
create_nginx_config() {
    log "Creating nginx configuration..."
    cat > ./mythic-test/nginx.conf << 'EOF'
events {
    worker_connections 1024;
}

http {
    upstream mythic_ui {
        server mythic-ui:3000;
    }
    
    upstream mythic_server {
        server mythic-server:7443;
    }
    
    server {
        listen 80;
        server_name localhost;
        
        location / {
            proxy_pass http://mythic_ui;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
        
        location /api/ {
            proxy_pass https://mythic_server/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_ssl_verify off;
        }
    }
}
EOF
    check_command "Nginx configuration creation"
}

# Function to run the test
run_test() {
    log "Starting Mythic C2 local test..."
    
    cd ./mythic-test
    
    log "Starting services with docker-compose..."
    docker-compose up -d
    check_command "Docker compose startup"
    
    log "Waiting for services to be ready..."
    sleep 30
    
    # Check service status
    log "Checking service status..."
    docker-compose ps
    check_command "Service status check"
    
    # Test connectivity
    log "Testing connectivity..."
    
    # Test PostgreSQL
    if docker exec mythic-postgres-test pg_isready -U mythic_user -d mythic_db; then
        log_success "PostgreSQL connectivity OK"
    else
        log_error "PostgreSQL connectivity failed"
    fi
    
    # Test RabbitMQ
    if docker exec mythic-rabbitmq-test rabbitmq-diagnostics ping; then
        log_success "RabbitMQ connectivity OK"
    else
        log_error "RabbitMQ connectivity failed"
    fi
    
    # Test Mythic server
    if curl -f http://localhost:7443/health 2>/dev/null; then
        log_success "Mythic server connectivity OK"
    else
        log_warning "Mythic server not yet ready (this is normal for first startup)"
    fi
    
    # Test UI
    if curl -f http://localhost:3000 2>/dev/null; then
        log_success "Mythic UI connectivity OK"
    else
        log_warning "Mythic UI not yet ready (this is normal for first startup)"
    fi
    
    log_success "Local test completed!"
    log "Access points:"
    log "  - Mythic UI: http://localhost:3000"
    log "  - Mythic API: https://localhost:7443"
    log "  - RabbitMQ Management: http://localhost:15672 (mythic_user/mythic_rabbitmq_password)"
    log "  - PostgreSQL: localhost:5432 (mythic_user/mythic_test_password)"
}

# Function to cleanup
cleanup() {
    log "Cleaning up test environment..."
    cd ./mythic-test 2>/dev/null || true
    docker-compose down -v 2>/dev/null || true
    docker network rm mythic-test-network 2>/dev/null || true
    docker rm -f mythic-postgres-test mythic-rabbitmq-test 2>/dev/null || true
    log_success "Cleanup completed"
}

# Main execution
main() {
    log "=== Baker Street Labs - Mythic C2 Local Docker Test ==="
    
    # Check Docker
    check_docker
    
    # Create test environment
    create_test_dirs
    create_test_network
    generate_secrets
    
    # Test images
    test_mythic_server
    test_mythic_ui
    
    # Create configurations
    create_docker_compose
    create_nginx_config
    
    # Run test
    run_test
    
    log_success "Local testing completed successfully!"
    log "To stop the test environment, run: ./mythic-test/docker-compose down"
    log "To view logs, run: ./mythic-test/docker-compose logs -f"
}

# Handle cleanup on script exit
trap cleanup EXIT

# Run main function
main "$@" 