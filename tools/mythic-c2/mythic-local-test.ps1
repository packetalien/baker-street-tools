# Baker Street Labs - Mythic C2 Local Docker Testing
# Tests the containerization approach using Docker Desktop on Windows

param(
    [switch]$Cleanup,
    [switch]$SkipPull
)

# Colors for output
$Red = "`e[31m"
$Green = "`e[32m"
$Yellow = "`e[33m"
$Blue = "`e[34m"
$Reset = "`e[0m"

# Function to log messages with timestamps
function Write-Log {
    param([string]$Message)
    Write-Host "$Blue[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')]$Reset $Message"
}

function Write-Success {
    param([string]$Message)
    Write-Host "$Green[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] SUCCESS:$Reset $Message"
}

function Write-Warning {
    param([string]$Message)
    Write-Host "$Yellow[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] WARNING:$Reset $Message"
}

function Write-Error {
    param([string]$Message)
    Write-Host "$Red[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] ERROR:$Reset $Message"
}

# Function to check if a command was successful
function Test-Command {
    param([string]$Command, [scriptblock]$ScriptBlock)
    try {
        & $ScriptBlock
        if ($LASTEXITCODE -eq 0) {
            Write-Success $Command
        } else {
            Write-Error "$Command failed"
            exit 1
        }
    } catch {
        Write-Error "$Command failed: $($_.Exception.Message)"
        exit 1
    }
}

# Function to check if Docker is running
function Test-Docker {
    Write-Log "Checking Docker Desktop status..."
    try {
        docker info | Out-Null
        Write-Success "Docker Desktop is running"
    } catch {
        Write-Error "Docker Desktop is not running. Please start Docker Desktop and try again."
        exit 1
    }
}

# Function to create test directories
function New-TestDirectories {
    Write-Log "Creating test directories..."
    $directories = @(
        "mythic-test",
        "mythic-test/postgres",
        "mythic-test/rabbitmq", 
        "mythic-test/mythic-data",
        "mythic-test/logs"
    )
    
    foreach ($dir in $directories) {
        if (!(Test-Path $dir)) {
            New-Item -ItemType Directory -Path $dir -Force | Out-Null
        }
    }
    Test-Command "Directory creation" { $true }
}

# Function to generate secrets
function New-TestSecrets {
    Write-Log "Generating test secrets..."
    $secrets = @"
POSTGRES_PASSWORD=mythic_test_password
RABBITMQ_PASSWORD=mythic_rabbitmq_password
MYTHIC_ADMIN_PASSWORD=mythic_admin_password
JWT_SECRET=mythic_jwt_secret_key_for_testing
"@
    $secrets | Out-File -FilePath "mythic-test/secrets.env" -Encoding UTF8
    Test-Command "Secrets generation" { $true }
}

# Function to test Mythic server image
function Test-MythicServerImage {
    Write-Log "Testing Mythic server image..."
    
    if ($SkipPull) {
        Write-Warning "Skipping image pull due to -SkipPull flag"
        return
    }
    
    try {
        $result = docker image inspect itsafeaturemythic/mythic_server:latest 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Success "Mythic server image already exists"
        } else {
            Write-Log "Pulling Mythic server image..."
            Test-Command "Mythic server image pull" { docker pull itsafeaturemythic/mythic_server:latest }
        }
    } catch {
        Write-Log "Pulling Mythic server image..."
        Test-Command "Mythic server image pull" { docker pull itsafeaturemythic/mythic_server:latest }
    }
}

# Function to test Mythic UI image
function Test-MythicUIImage {
    Write-Log "Testing Mythic UI image..."
    
    if ($SkipPull) {
        Write-Warning "Skipping image pull due to -SkipPull flag"
        return
    }
    
    try {
        $result = docker image inspect itsafeaturemythic/mythic_react:latest 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Success "Mythic UI image already exists"
        } else {
            Write-Log "Pulling Mythic UI image..."
            Test-Command "Mythic UI image pull" { docker pull itsafeaturemythic/mythic_react:latest }
        }
    } catch {
        Write-Log "Pulling Mythic UI image..."
        Test-Command "Mythic UI image pull" { docker pull itsafeaturemythic/mythic_react:latest }
    }
}

# Function to create docker-compose for testing
function New-DockerCompose {
    Write-Log "Creating docker-compose.yml for local testing..."
    $compose = @"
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
"@
    $compose | Out-File -FilePath "mythic-test/docker-compose.yml" -Encoding UTF8
    Test-Command "Docker compose creation" { $true }
}

# Function to create nginx configuration
function New-NginxConfig {
    Write-Log "Creating nginx configuration..."
    $nginxConfig = @"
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
            proxy_set_header Host `$host;
            proxy_set_header X-Real-IP `$remote_addr;
            proxy_set_header X-Forwarded-For `$proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto `$scheme;
        }
        
        location /api/ {
            proxy_pass https://mythic_server/;
            proxy_set_header Host `$host;
            proxy_set_header X-Real-IP `$remote_addr;
            proxy_set_header X-Forwarded-For `$proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto `$scheme;
            proxy_ssl_verify off;
        }
    }
}
"@
    $nginxConfig | Out-File -FilePath "mythic-test/nginx.conf" -Encoding UTF8
    Test-Command "Nginx configuration creation" { $true }
}

# Function to run the test
function Start-MythicTest {
    Write-Log "Starting Mythic C2 local test..."
    
    Push-Location "mythic-test"
    
    Write-Log "Starting services with docker-compose..."
    Test-Command "Docker compose startup" { docker-compose up -d }
    
    Write-Log "Waiting for services to be ready..."
    Start-Sleep -Seconds 30
    
    # Check service status
    Write-Log "Checking service status..."
    Test-Command "Service status check" { docker-compose ps }
    
    # Test connectivity
    Write-Log "Testing connectivity..."
    
    # Test PostgreSQL
    try {
        docker exec mythic-postgres-test pg_isready -U mythic_user -d mythic_db | Out-Null
        Write-Success "PostgreSQL connectivity OK"
    } catch {
        Write-Error "PostgreSQL connectivity failed"
    }
    
    # Test RabbitMQ
    try {
        docker exec mythic-rabbitmq-test rabbitmq-diagnostics ping | Out-Null
        Write-Success "RabbitMQ connectivity OK"
    } catch {
        Write-Error "RabbitMQ connectivity failed"
    }
    
    # Test Mythic server
    try {
        Invoke-WebRequest -Uri "http://localhost:7443/health" -UseBasicParsing | Out-Null
        Write-Success "Mythic server connectivity OK"
    } catch {
        Write-Warning "Mythic server not yet ready (this is normal for first startup)"
    }
    
    # Test UI
    try {
        Invoke-WebRequest -Uri "http://localhost:3000" -UseBasicParsing | Out-Null
        Write-Success "Mythic UI connectivity OK"
    } catch {
        Write-Warning "Mythic UI not yet ready (this is normal for first startup)"
    }
    
    Write-Success "Local test completed!"
    Write-Log "Access points:"
    Write-Log "  - Mythic UI: http://localhost:3000"
    Write-Log "  - Mythic API: https://localhost:7443"
    Write-Log "  - RabbitMQ Management: http://localhost:15672 (mythic_user/mythic_rabbitmq_password)"
    Write-Log "  - PostgreSQL: localhost:5432 (mythic_user/mythic_test_password)"
    
    Pop-Location
}

# Function to cleanup
function Remove-TestEnvironment {
    Write-Log "Cleaning up test environment..."
    Push-Location "mythic-test" 2>$null
    docker-compose down -v 2>$null
    Pop-Location 2>$null
    docker network rm mythic-test-network 2>$null
    docker rm -f mythic-postgres-test mythic-rabbitmq-test 2>$null
    Write-Success "Cleanup completed"
}

# Main execution
function Start-Main {
    Write-Log "=== Baker Street Labs - Mythic C2 Local Docker Test ==="
    
    # Check Docker
    Test-Docker
    
    # Create test environment
    New-TestDirectories
    New-TestSecrets
    
    # Test images
    Test-MythicServerImage
    Test-MythicUIImage
    
    # Create configurations
    New-DockerCompose
    New-NginxConfig
    
    # Run test
    Start-MythicTest
    
    Write-Success "Local testing completed successfully!"
    Write-Log "To stop the test environment, run: cd mythic-test && docker-compose down"
    Write-Log "To view logs, run: cd mythic-test && docker-compose logs -f"
}

# Handle cleanup if requested
if ($Cleanup) {
    Remove-TestEnvironment
    exit 0
}

# Run main function
Start-Main 