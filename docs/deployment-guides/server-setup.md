# Fresh Server Deployment Plan

## Current Server State
- **OS**: Debian 12 (fresh snapshot)
- **User**: packetmonk (sudo configured)
- **Docker**: Installed and configured
- **Available Resources**: 15GB RAM, 117GB disk space

## Port Allocation Strategy

### Core Services
- **Port 3000**: Mythic C2 (Primary C2 platform)
- **Port 3001**: Argyle Detective Agency (Fake website)
- **Port 3002**: Baker Street Detectives (Legitimate tools)
- **Port 9200**: Elasticsearch (Log aggregation)
- **Port 5601**: Kibana (Log visualization)
- **Port 9090**: Prometheus (Metrics)
- **Port 3003**: Grafana (Dashboards)

### Email Services (Future)
- **Port 25**: SMTP (Postfix)
- **Port 587**: SMTP Submission
- **Port 993**: IMAP SSL (Dovecot)
- **Port 995**: POP3 SSL
- **Port 8080**: Roundcube Webmail

### Security Tools (Future)
- **Port 9392**: OpenVAS
- **Port 3004**: Nmap Web Interface

### AI Services (Future)
- **Port 11434**: Ollama
- **Port 3005**: Open WebUI

## Deployment Order

### Phase 1: Foundation (Current)
1. **Deploy Elastic Stack**
   - Elasticsearch (9200)
   - Kibana (5601)
   - Configure indices and dashboards

2. **Deploy Mythic C2**
   - Port 3000
   - Configure agents and payloads

3. **Deploy Argyle Detective Agency**
   - Port 3001
   - Victorian-themed fake website
   - Integrate with Elastic monitoring

### Phase 2: Monitoring (Next)
1. **Deploy Prometheus + Grafana**
   - Prometheus (9090)
   - Grafana (3003)
   - Configure dashboards

### Phase 3: Additional Services (Future)
1. **Baker Street Detectives** (Port 3002)
2. **Email Systems** (Ports 25, 587, 993, 995, 8080)
3. **Security Tools** (Ports 9392, 3004)
4. **AI Services** (Ports 11434, 3005)

## Current Deployment Steps

### Step 1: Deploy Elastic Stack
```bash
# Create elastic directory
mkdir -p ~/elastic
cd ~/elastic

# Create docker-compose.yml for Elastic Stack
cat > docker-compose.yml << 'EOF'
version: '3.8'
services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.11.0
    container_name: elasticsearch
    environment:
      - discovery.type=single-node
      - xpack.security.enabled=false
      - "ES_JAVA_OPTS=-Xms512m -Xmx512m"
    ulimits:
      memlock:
        soft: -1
        hard: -1
    volumes:
      - elasticsearch-data:/usr/share/elasticsearch/data
    ports:
      - "9200:9200"
    networks:
      - elastic

  kibana:
    image: docker.elastic.co/kibana/kibana:8.11.0
    container_name: kibana
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
    ports:
      - "5601:5601"
    depends_on:
      - elasticsearch
    networks:
      - elastic

volumes:
  elasticsearch-data:

networks:
  elastic:
    driver: bridge
EOF

# Start Elastic Stack
docker-compose up -d
```

### Step 2: Deploy Mythic C2
```bash
# Clone Mythic
cd ~
git clone https://github.com/its-a-feature/Mythic.git
cd Mythic

# Create docker-compose override for port 3000
cat > docker-compose.override.yml << 'EOF'
version: '3.8'
services:
  mythic_server:
    ports:
      - "3000:7443"
EOF

# Start Mythic
docker-compose up -d
```

### Step 3: Deploy Argyle Detective Agency
```bash
# Create argyle directory
mkdir -p ~/argyle
cd ~/argyle

# Copy application files (we'll do this via SCP)
# Create docker-compose.yml for Argyle
cat > docker-compose.yml << 'EOF'
version: '3.8'
services:
  argyle-detective-agency:
    build: .
    container_name: argyle-detective-agency
    ports:
      - "3001:3000"
    environment:
      - NODE_ENV=production
      - ELASTICSEARCH_URL=http://host.docker.internal:9200
    volumes:
      - ./logs:/app/logs
    networks:
      - argyle

networks:
  argyle:
    driver: bridge
EOF

# Create Dockerfile
cat > Dockerfile << 'EOF'
FROM node:18-alpine

WORKDIR /app

COPY package*.json ./
RUN npm ci --only=production

COPY . .

EXPOSE 3000

CMD ["npm", "start"]
EOF
```

## Verification Commands

### Check Service Status
```bash
# Check Docker containers
docker ps -a

# Check ports in use
sudo ss -tlnp

# Check Elasticsearch
curl -s http://localhost:9200

# Check Kibana
curl -s http://localhost:5601

# Check Mythic
curl -s http://localhost:3000

# Check Argyle
curl -s http://localhost:3001
```

### Check Logs
```bash
# Elasticsearch logs
docker logs elasticsearch

# Kibana logs
docker logs kibana

# Mythic logs
docker logs mythic_server

# Argyle logs
docker logs argyle-detective-agency
```

## Next Steps After Deployment

1. **Configure Elasticsearch Indices**
   - Create index templates
   - Configure log shipping

2. **Set up Kibana Dashboards**
   - Import dashboard configurations
   - Configure visualizations

3. **Configure Mythic C2**
   - Set up agents
   - Configure payloads
   - Test connectivity

4. **Test Argyle Website**
   - Verify Victorian theme
   - Test Elastic monitoring integration
   - Check all functionality

## Troubleshooting

### Common Issues
1. **Port Conflicts**: Use `sudo ss -tlnp` to check
2. **Docker Permissions**: Ensure user is in docker group
3. **Memory Issues**: Monitor with `free -h`
4. **Disk Space**: Check with `df -h`

### Log Locations
- **Docker Logs**: `docker logs <container_name>`
- **System Logs**: `journalctl -u docker`
- **Application Logs**: `~/argyle/logs/`

## Success Criteria

- [ ] Elasticsearch responding on port 9200
- [ ] Kibana accessible on port 5601
- [ ] Mythic C2 running on port 3000
- [ ] Argyle website accessible on port 3001
- [ ] All services logging to Elasticsearch
- [ ] No port conflicts
- [ ] All containers healthy 