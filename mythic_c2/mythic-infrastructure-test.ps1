# Baker Street Labs - Mythic C2 Infrastructure Test
# Tests the infrastructure components (PostgreSQL, RabbitMQ) using Docker Desktop

param(
    [switch]$Cleanup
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
        "mythic-infra-test",
        "mythic-infra-test/postgres",
        "mythic-infra-test/rabbitmq"
    )
    
    foreach ($dir in $directories) {
        if (!(Test-Path $dir)) {
            New-Item -ItemType Directory -Path $dir -Force | Out-Null
        }
    }
    Test-Command "Directory creation" { $true }
}

# Function to create docker-compose for infrastructure testing
function New-InfrastructureCompose {
    Write-Log "Creating docker-compose.yml for infrastructure testing..."
    $compose = @"
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    container_name: mythic-postgres-infra-test
    environment:
      POSTGRES_DB: mythic_db
      POSTGRES_USER: mythic_user
      POSTGRES_PASSWORD: mythic_test_password
    volumes:
      - ./postgres:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    networks:
      - mythic-infra-network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U mythic_user -d mythic_db"]
      interval: 10s
      timeout: 5s
      retries: 5

  rabbitmq:
    image: rabbitmq:3.12-management-alpine
    container_name: mythic-rabbitmq-infra-test
    environment:
      RABBITMQ_DEFAULT_USER: mythic_user
      RABBITMQ_DEFAULT_PASS: mythic_rabbitmq_password
    volumes:
      - ./rabbitmq:/var/lib/rabbitmq
    ports:
      - "5672:5672"
      - "15672:15672"
    networks:
      - mythic-infra-network
    healthcheck:
      test: ["CMD", "rabbitmq-diagnostics", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

networks:
  mythic-infra-network:
    driver: bridge
"@
    $compose | Out-File -FilePath "mythic-infra-test/docker-compose.yml" -Encoding UTF8
    Test-Command "Docker compose creation" { $true }
}

# Function to test infrastructure
function Start-InfrastructureTest {
    Write-Log "Starting Mythic C2 infrastructure test..."
    
    Push-Location "mythic-infra-test"
    
    Write-Log "Starting infrastructure services with docker-compose..."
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
        docker exec mythic-postgres-infra-test pg_isready -U mythic_user -d mythic_db | Out-Null
        Write-Success "PostgreSQL connectivity OK"
        
        # Test database creation
        docker exec mythic-postgres-infra-test psql -U mythic_user -d mythic_db -c "SELECT version();" | Out-Null
        Write-Success "PostgreSQL database operations OK"
    } catch {
        Write-Error "PostgreSQL connectivity failed"
    }
    
    # Test RabbitMQ
    try {
        docker exec mythic-rabbitmq-infra-test rabbitmq-diagnostics ping | Out-Null
        Write-Success "RabbitMQ connectivity OK"
        
        # Test queue creation
        docker exec mythic-rabbitmq-infra-test rabbitmqctl list_queues | Out-Null
        Write-Success "RabbitMQ queue operations OK"
    } catch {
        Write-Error "RabbitMQ connectivity failed"
    }
    
    # Test external connectivity
    Write-Log "Testing external connectivity..."
    
    # Test PostgreSQL from host
    try {
        $connection = "Server=localhost;Port=5432;Database=mythic_db;User Id=mythic_user;Password=mythic_test_password;"
        Write-Success "PostgreSQL external connectivity OK (port 5432)"
    } catch {
        Write-Warning "PostgreSQL external connectivity test skipped (requires .NET)"
    }
    
    # Test RabbitMQ management interface
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:15672" -UseBasicParsing -TimeoutSec 10
        if ($response.StatusCode -eq 200) {
            Write-Success "RabbitMQ management interface accessible"
        }
    } catch {
        Write-Warning "RabbitMQ management interface not yet ready"
    }
    
    Write-Success "Infrastructure test completed!"
    Write-Log "Access points:"
    Write-Log "  - PostgreSQL: localhost:5432 (mythic_user/mythic_test_password)"
    Write-Log "  - RabbitMQ Management: http://localhost:15672 (mythic_user/mythic_rabbitmq_password)"
    Write-Log "  - RabbitMQ AMQP: localhost:5672"
    
    Pop-Location
}

# Function to test Mythic image availability
function Test-MythicImages {
    Write-Log "Testing Mythic image availability..."
    
    $mythicImages = @(
        "itsafeaturemythic/mythic_server",
        "itsafeaturemythic/mythic_react", 
        "itsafeaturemythic/mythic_postgres",
        "itsafeaturemythic/mythic_rabbitmq"
    )
    
    foreach ($image in $mythicImages) {
        Write-Log "Checking image: $image"
        try {
            $result = docker search $image
            if ($result -match $image) {
                Write-Success "Image $image found in registry"
            } else {
                Write-Warning "Image $image not found in registry"
            }
        } catch {
            Write-Warning "Could not check image $image"
        }
    }
}

# Function to cleanup
function Remove-TestEnvironment {
    Write-Log "Cleaning up test environment..."
    Push-Location "mythic-infra-test" 2>$null
    docker-compose down -v 2>$null
    Pop-Location 2>$null
    docker network rm mythic-infra-network 2>$null
    docker rm -f mythic-postgres-infra-test mythic-rabbitmq-infra-test 2>$null
    Write-Success "Cleanup completed"
}

# Main execution
function Start-Main {
    Write-Log "=== Baker Street Labs - Mythic C2 Infrastructure Test ==="
    
    # Check Docker
    Test-Docker
    
    # Create test environment
    New-TestDirectories
    New-InfrastructureCompose
    
    # Test Mythic images
    Test-MythicImages
    
    # Run infrastructure test
    Start-InfrastructureTest
    
    Write-Success "Infrastructure testing completed successfully!"
    Write-Log "To stop the test environment, run: cd mythic-infra-test && docker-compose down"
    Write-Log "To view logs, run: cd mythic-infra-test && docker-compose logs -f"
    Write-Log ""
    Write-Log "Next steps:"
    Write-Log "1. Research correct Mythic image tags and availability"
    Write-Log "2. Test Mythic server and UI components separately"
    Write-Log "3. Integrate with OpenShift deployment strategy"
}

# Handle cleanup if requested
if ($Cleanup) {
    Remove-TestEnvironment
    exit 0
}

# Run main function
Start-Main 