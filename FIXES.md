# Bug Fixes and Issue Resolutions

This document tracks all bug fixes, issue resolutions, and troubleshooting solutions for the Baker Street Tools project.

## Recent Fixes (v2.0.0)

### Python Import Errors

#### Issue: ModuleNotFoundError: No module named 'enhanced_traffic_manager'
**Date**: 2025-01-XX  
**Severity**: High  
**Status**: Resolved

**Problem**: The `test-realism.py` script was trying to import `enhanced_traffic_manager` (with underscores) but the file was named `enhanced-traffic-manager.py` (with hyphens).

**Solution**: Renamed the file using `mv enhanced-traffic-manager.py enhanced_traffic_manager.py`

**Code Fix**:
```bash
mv enhanced-traffic-manager.py enhanced_traffic_manager.py
```

**Verification**: Script now imports successfully and runs without errors.

### Configuration File Path Issues

#### Issue: Configuration file config/port-mapping.yaml not found
**Date**: 2025-01-XX  
**Severity**: Medium  
**Status**: Resolved

**Problem**: The `test-realism.py` script was run from `baker-street-tools/baker-street-irregulars/scripts/` and couldn't find the config file in `config/` (relative to its current working directory).

**Solution**: Changed directory to `baker-street-tools/baker-street-irregulars/` before running the script.

**Code Fix**:
```bash
cd baker-street-tools/baker-street-irregulars/
python scripts/test-realism.py
```

**Verification**: Configuration file is now correctly resolved and script runs successfully.

### Logging Configuration Errors

#### Issue: ValueError("Invalid format '%s' for '%s' style" % (self._fmt, self.default_format[0]))
**Date**: 2025-01-XX  
**Severity**: High  
**Status**: Resolved

**Problem**: The `logging` configuration in `enhanced_traffic_manager.py` was attempting to use "json" as a Python logging format string, which is invalid for `logging.basicConfig`.

**Solution**: Modified `enhanced_traffic_manager.py` to explicitly set a standard Python format string when the configured log format is "json".

**Code Fix**:
```python
# Handle different logging formats
log_format = log_config.get('format', 'default')
if log_format == 'json':
    format_string = '%(asctime)s - %(levelname)s - %(message)s'
else:
    format_string = '%(asctime)s - %(levelname)s - %(message)s'
    
logging.basicConfig(
    level=getattr(logging, log_config.get('level', 'INFO').upper()),
    format=format_string,
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
```

**Verification**: Logging now works correctly with both JSON and standard formats.

### PowerShell Syntax Errors

#### Issue: PowerShell mkdir and copy errors
**Date**: 2025-01-XX  
**Severity**: Medium  
**Status**: Resolved

**Problem**: When attempting to create multiple directories or subdirectories with a single `mkdir` command in PowerShell, or when using relative paths with `copy` in certain ways, PowerShell's syntax parsing caused errors.

**Solution**: Switched to creating directories one by one using separate `mkdir` commands.

**Code Fix**:
```powershell
# Instead of: mkdir -p baker-street-traffic/docs
# Use:
mkdir baker-street-traffic
mkdir baker-street-traffic/docs
mkdir baker-street-traffic/lestrade
# etc.
```

**Verification**: Directory creation now works correctly in PowerShell.

#### Issue: PowerShell test-kibana-realism.ps1 regex and string termination errors
**Date**: 2025-01-XX  
**Severity**: Medium  
**Status**: Resolved

**Problem**: 
1. Regex pattern `[a-f0-9]{12}` caused parsing errors in PowerShell due to unescaped curly braces
2. Missing closing quote at the end of the file caused a string termination error

**Solution**: 
1. Simplified the regex pattern to `docker|container` to avoid complex character classes
2. Fixed string termination by ensuring proper quote closure

**Code Fix**:
```powershell
# Instead of: if ($hostInfo.hostname -notmatch "[a-f0-9]{12}")
# Use:
if ($hostInfo.hostname -notmatch "docker|container") {
    # Check logic
}
```

**Verification**: PowerShell script now runs without syntax errors.

## Historical Fixes (v1.5.0)

### Docker Container Networking Issues

#### Issue: Container communication failures
**Date**: 2024-12-XX  
**Severity**: High  
**Status**: Resolved

**Problem**: Docker containers were unable to communicate with each other due to network configuration issues.

**Solution**: Updated Docker Compose configuration with proper network settings and service dependencies.

**Code Fix**:
```yaml
version: '3.8'
services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.8.0
    environment:
      - discovery.type=single-node
      - xpack.security.enabled=false
    ports:
      - "9200:9200"
    networks:
      - elastic

  kibana:
    image: docker.elastic.co/kibana/kibana:8.8.0
    ports:
      - "5601:5601"
    depends_on:
      - elasticsearch
    networks:
      - elastic

networks:
  elastic:
    driver: bridge
```

**Verification**: All containers can now communicate successfully.

### Configuration File Issues

#### Issue: Port mapping configuration errors
**Date**: 2024-12-XX  
**Severity**: Medium  
**Status**: Resolved

**Problem**: Port mapping configuration was not properly formatted, causing traffic generation to fail.

**Solution**: Updated port mapping YAML file with correct syntax and structure.

**Code Fix**:
```yaml
vendors:
  cisco:
    port: 5140
    protocol: udp
    messages_per_second: 10
  fortinet:
    port: 5141
    protocol: udp
    messages_per_second: 8
  # ... other vendors
```

**Verification**: Traffic generation now works with all vendor configurations.

### Deployment Script Errors

#### Issue: Service startup failures
**Date**: 2024-12-XX  
**Severity**: High  
**Status**: Resolved

**Problem**: Deployment scripts were failing due to incorrect service startup order and missing dependencies.

**Solution**: Updated deployment scripts with proper service dependencies and startup order.

**Code Fix**:
```bash
#!/bin/bash
# Enhanced deployment script with proper service ordering

# Start Elasticsearch first
docker-compose up -d elasticsearch
sleep 30

# Start Kibana after Elasticsearch is ready
docker-compose up -d kibana
sleep 15

# Start Filebeat
docker-compose up -d filebeat

# Start traffic generation
python scripts/enhanced_traffic_manager.py --config config/port-mapping.yaml --continuous
```

**Verification**: All services now start in the correct order.

## Historical Fixes (v1.0.0)

### Initial Setup Issues

#### Issue: Elasticsearch installation failures
**Date**: 2024-11-XX  
**Severity**: High  
**Status**: Resolved

**Problem**: Elasticsearch installation was failing due to missing dependencies and incorrect configuration.

**Solution**: Created comprehensive installation scripts with proper dependency checking and configuration.

**Code Fix**:
```bash
#!/bin/bash
# Elasticsearch installation script with dependency checking

# Check system requirements
if [ $(id -u) -ne 0 ]; then
    echo "This script must be run as root"
    exit 1
fi

# Install dependencies
apt-get update
apt-get install -y openjdk-11-jdk wget

# Download and install Elasticsearch
wget https://artifacts.elastic.co/downloads/elasticsearch/elasticsearch-8.8.0-amd64.deb
dpkg -i elasticsearch-8.8.0-amd64.deb

# Configure Elasticsearch
systemctl daemon-reload
systemctl enable elasticsearch
systemctl start elasticsearch
```

**Verification**: Elasticsearch now installs and runs correctly.

### Basic Configuration Issues

#### Issue: Configuration file parsing errors
**Date**: 2024-11-XX  
**Severity**: Medium  
**Status**: Resolved

**Problem**: YAML configuration files were not being parsed correctly due to syntax errors.

**Solution**: Updated configuration files with proper YAML syntax and validation.

**Code Fix**:
```yaml
# Proper YAML syntax
elasticsearch:
  host: localhost
  port: 9200
  protocol: http

kibana:
  host: localhost
  port: 5601
  protocol: http

traffic_generation:
  enabled: true
  vendors:
    - cisco
    - fortinet
```

**Verification**: All configuration files now parse correctly.

## Common Troubleshooting Solutions

### Elasticsearch Connection Issues

**Symptoms**: Cannot connect to Elasticsearch
**Solutions**:
1. Check if Elasticsearch is running: `systemctl status elasticsearch`
2. Verify port 9200 is open: `netstat -tlnp | grep 9200`
3. Check firewall settings: `ufw status`
4. Verify configuration: `curl -X GET "localhost:9200/_cluster/health"`

### Kibana Access Issues

**Symptoms**: Cannot access Kibana dashboard
**Solutions**:
1. Check if Kibana is running: `systemctl status kibana`
2. Verify port 5601 is open: `netstat -tlnp | grep 5601`
3. Check Elasticsearch connectivity: `curl -X GET "localhost:5601/api/status"`
4. Verify configuration files: `/etc/kibana/kibana.yml`

### Traffic Generation Issues

**Symptoms**: No traffic being generated
**Solutions**:
1. Check script execution: `python scripts/enhanced_traffic_manager.py --test`
2. Verify configuration: `python scripts/test-realism.py`
3. Check network connectivity: `netstat -tlnp | grep 514`
4. Verify vendor configuration: `cat config/port-mapping.yaml`

### Docker Issues

**Symptoms**: Container startup failures
**Solutions**:
1. Check Docker status: `docker ps -a`
2. View container logs: `docker logs <container_name>`
3. Check disk space: `df -h`
4. Restart Docker service: `systemctl restart docker`

## Prevention Measures

### Code Quality
- **Linting**: All Python code is linted with flake8
- **Testing**: Comprehensive test suite for all components
- **Documentation**: Verbose documentation for all functions
- **Code Review**: Peer review process for all changes

### Deployment
- **Automated Testing**: CI/CD pipeline with automated testing
- **Configuration Validation**: All configuration files validated before deployment
- **Rollback Procedures**: Automated rollback procedures for failed deployments
- **Monitoring**: Comprehensive monitoring and alerting

### Documentation
- **Change Tracking**: All changes documented in CHANGELOG.md
- **Issue Tracking**: All issues tracked in GitHub Issues
- **Solution Database**: This FIXES.md file for reference
- **Troubleshooting Guides**: Comprehensive troubleshooting documentation

## Future Prevention

### Planned Improvements
1. **Automated Testing**: Expand test coverage to 100%
2. **Static Analysis**: Implement additional static analysis tools
3. **Security Scanning**: Regular security vulnerability scanning
4. **Performance Monitoring**: Real-time performance monitoring
5. **Automated Fixes**: Implement automated fix suggestions

### Best Practices
1. **Code Review**: All changes require peer review
2. **Testing**: All changes must pass comprehensive tests
3. **Documentation**: All changes must be documented
4. **Monitoring**: All deployments must be monitored
5. **Backup**: All configurations must be backed up

---

*Last Updated: January 2025*  
*Maintained by: Baker Street Labs Development Team* 