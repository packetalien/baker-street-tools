# Baker Street Tools - Deployment Plan
# Immediate Actions for Dual-Domain Cyber Range

## 🚨 Current Issues to Resolve

### 1. Kibana Configuration Fix
**Priority: Critical**
- **Issue**: Kibana failed to start due to authentication configuration
- **Error**: "value of 'elastic' is forbidden. This is a superuser account that cannot write to system indices"
- **Solution**: Configure proper service account token instead of elastic superuser

**Actions:**
```bash
# SSH to server and fix Kibana configuration
ssh packetmonk@172.16.254.103

# Check current Elastic Stack status
sudo docker-compose ps

# Fix Kibana configuration by updating docker-compose.yml
# Replace elastic superuser with service account token
```

### 2. Argyle Application Deployment
**Priority: High**
- **Issue**: Argyle application not deployed due to port conflict with Mythic
- **Solution**: Deploy on port 3001 instead of 3000

**Actions:**
```bash
# Deploy Argyle application on port 3001
ssh packetmonk@172.16.254.103

# Copy deployment package to server
scp -r baker-street-attackers/argyle-detective-agency/deploy-20250804-140214 packetmonk@172.16.254.103:/tmp/

# Update port configuration in deployment
# Modify app.js to use port 3001
# Update nginx configuration
# Deploy application
```

## 📋 Week 1 Deployment Checklist

### Day 1: Fix Existing Issues
- [ ] **Fix Kibana Configuration**
  - [ ] SSH to server
  - [ ] Check Elastic Stack status
  - [ ] Update docker-compose.yml with service account
  - [ ] Restart Kibana container
  - [ ] Test Kibana access

- [ ] **Deploy Argyle Application**
  - [ ] Copy deployment package to server
  - [ ] Update port configuration to 3001
  - [ ] Deploy application
  - [ ] Test website access
  - [ ] Verify Victorian theme

### Day 2: Certificate Authorities
- [ ] **Design CA Infrastructure**
  - [ ] Plan CA hierarchy for both domains
  - [ ] Design certificate management strategy
  - [ ] Prepare CA deployment scripts

- [ ] **Deploy Argyle CA**
  - [ ] Create CA configuration for argyle.local
  - [ ] Deploy CA service on port 8443
  - [ ] Test certificate generation
  - [ ] Configure SSL/TLS for Argyle services

- [ ] **Deploy Baker Street CA**
  - [ ] Create CA configuration for bakerstreet.local
  - [ ] Deploy CA service on port 8443
  - [ ] Test certificate generation
  - [ ] Configure SSL/TLS for Baker Street services

### Day 3: Website Deployments
- [ ] **Deploy Argyle Website**
  - [ ] Configure domain argyle.local
  - [ ] Deploy on port 3001
  - [ ] Apply Victorian newspaper theme
  - [ ] Add academic warning banner
  - [ ] Test all functionality

- [ ] **Deploy Baker Street Website**
  - [ ] Configure domain bakerstreet.local
  - [ ] Deploy on port 3002
  - [ ] Apply Sherlock Holmes theme
  - [ ] Add security consulting content
  - [ ] Test all functionality

### Day 4: Email System Planning
- [ ] **Research Email Solutions**
  - [ ] Evaluate Postfix/Dovecot/Roundcube
  - [ ] Plan webmail interfaces
  - [ ] Design SSL/TLS integration
  - [ ] Plan spam filtering

- [ ] **Design Email Architecture**
  - [ ] Plan SMTP/IMAP/POP3 configuration
  - [ ] Design webmail interfaces
  - [ ] Plan certificate integration
  - [ ] Design user management

### Day 5: Testing and Documentation
- [ ] **Comprehensive Testing**
  - [ ] Test all deployed services
  - [ ] Verify SSL/TLS certificates
  - [ ] Test domain resolution
  - [ ] Verify monitoring integration

- [ ] **Update Documentation**
  - [ ] Update service_map.yaml
  - [ ] Update deployment logs
  - [ ] Create troubleshooting guides
  - [ ] Document configuration changes

## 🛠️ Technical Implementation Details

### Port Configuration Updates
```javascript
// Update Argyle application port
const PORT = process.env.PORT || 3001;  // Changed from 3000

// Update nginx configuration
server {
    listen 80;
    server_name argyle.local;
    
    location / {
        proxy_pass http://localhost:3001;  // Changed from 3000
        # ... other configuration
    }
}
```

### CA Configuration
```yaml
# Argyle CA Configuration
argyle_ca:
  domain: argyle.local
  port: 8443
  certificate_authority:
    country: GB
    state: England
    locality: London
    organization: Argyle Detective Agency
    organizational_unit: CA
    common_name: argyle.local CA
    email: ca@argyle.local

# Baker Street CA Configuration
bakerstreet_ca:
  domain: bakerstreet.local
  port: 8443
  certificate_authority:
    country: GB
    state: England
    locality: London
    organization: Baker Street Detectives
    organizational_unit: CA
    common_name: bakerstreet.local CA
    email: ca@bakerstreet.local
```

### Email System Configuration
```yaml
# Argyle Email System
argyle_email:
  domain: argyle.local
  ports:
    smtp: 587
    imap: 993
    pop3: 995
    webmail: 8080
  features:
    - SSL/TLS encryption
    - Spam filtering
    - Virus scanning
    - Victorian-themed interface

# Baker Street Email System
bakerstreet_email:
  domain: bakerstreet.local
  ports:
    smtp: 587
    imap: 993
    pop3: 995
    webmail: 8081
  features:
    - SSL/TLS encryption
    - Advanced security features
    - Professional interface
```

## 🔧 Deployment Scripts

### Fix Kibana Configuration
```bash
#!/bin/bash
# fix_kibana.sh

echo "🔧 Fixing Kibana Configuration..."

# SSH to server
ssh packetmonk@172.16.254.103 << 'EOF'

# Stop Elastic Stack
cd /home/packetmonk
sudo docker-compose down

# Create service account for Kibana
curl -X POST -u elastic:changeme -H "Content-Type: application/json" \
  "http://localhost:9200/_security/service/elastic/kibana/credential/token/kibana-token" \
  -d '{"name": "kibana-token"}'

# Update docker-compose.yml with service account
# Replace elastic superuser with service account token

# Restart Elastic Stack
sudo docker-compose up -d

# Test Kibana
curl -s http://localhost:5601 || echo "Kibana still not responding"

EOF

echo "✅ Kibana configuration fixed"
```

### Deploy Argyle Application
```bash
#!/bin/bash
# deploy_argyle.sh

echo "🚀 Deploying Argyle Application..."

# Copy deployment package
scp -r baker-street-attackers/argyle-detective-agency/deploy-20250804-140214 packetmonk@172.16.254.103:/tmp/

# SSH to server and deploy
ssh packetmonk@172.16.254.103 << 'EOF'

# Move to deployment directory
cd /tmp/deploy-20250804-140214

# Update port configuration
sed -i 's/PORT = process.env.PORT || 3000/PORT = process.env.PORT || 3001/' app.js

# Update nginx configuration
sed -i 's/proxy_pass http:\/\/localhost:3000/proxy_pass http:\/\/localhost:3001/' nginx-argyle.conf

# Deploy application
sudo cp argyle-detective-agency.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable argyle-detective-agency
sudo systemctl start argyle-detective-agency

# Test deployment
curl -s http://localhost:3001 || echo "Argyle application not responding"

EOF

echo "✅ Argyle application deployed"
```

## 📊 Success Criteria

### Technical Success
- [ ] Kibana accessible at http://172.16.254.103:5601
- [ ] Argyle website accessible at http://172.16.254.103:3001
- [ ] Both CAs operational on port 8443
- [ ] SSL/TLS certificates working
- [ ] All services communicating properly

### Operational Success
- [ ] Zero port conflicts
- [ ] All domains resolving
- [ ] Monitoring systems working
- [ ] Documentation complete
- [ ] Victorian theme properly implemented

### Quality Success
- [ ] Academic warnings displayed
- [ ] Security tools integrated
- [ ] Email systems functional
- [ ] AI services accessible
- [ ] Monitoring dashboards functional

## 🚨 Risk Mitigation

### High-Risk Items
1. **Port Conflicts**
   - **Risk**: Services competing for ports
   - **Mitigation**: Strategic port allocation (3001, 3002, etc.)
   - **Contingency**: Dynamic port assignment

2. **SSL/TLS Certificate Management**
   - **Risk**: Certificate expiration and management
   - **Mitigation**: Automated certificate lifecycle
   - **Contingency**: Manual certificate renewal process

3. **Domain Resolution**
   - **Risk**: DNS configuration issues
   - **Mitigation**: Proper DNS setup
   - **Contingency**: IP-based access

### Medium-Risk Items
1. **Email System Complexity**
   - **Risk**: Email configuration complexity
   - **Mitigation**: Standardized email setup
   - **Contingency**: Simplified email configuration

2. **AI Service Integration**
   - **Risk**: AI service compatibility
   - **Mitigation**: Thorough testing
   - **Contingency**: Alternative AI solutions

## 📈 Monitoring and Validation

### Health Checks
```bash
# Check all services
curl -s http://172.16.254.103:3000  # Mythic C2
curl -s http://172.16.254.103:3001  # Argyle website
curl -s http://172.16.254.103:3002  # Baker Street website
curl -s http://172.16.254.103:5601  # Kibana
curl -s http://172.16.254.103:9200  # Elasticsearch
```

### Log Monitoring
```bash
# Check application logs
sudo journalctl -u argyle-detective-agency -f
sudo docker-compose logs -f kibana
sudo docker-compose logs -f elasticsearch
```

### Performance Metrics
- Response time < 2 seconds
- Uptime > 99.9%
- Zero port conflicts
- All SSL/TLS certificates valid

## 🎯 Next Steps After Week 1

### Week 2: Email Systems
- [ ] Deploy email infrastructure
- [ ] Configure webmail interfaces
- [ ] Test email functionality
- [ ] Configure spam filtering

### Week 3: Security Tools
- [ ] Deploy OpenVAS and Nmap
- [ ] Integrate with Baker Street website
- [ ] Test security tool functionality
- [ ] Create security dashboards

### Week 4: AI Services
- [ ] Deploy Ollama and Open WebUI
- [ ] Configure AI models
- [ ] Test AI integration
- [ ] Create AI-powered analysis tools

### Week 5: Monitoring
- [ ] Deploy Prometheus and Grafana
- [ ] Create monitoring dashboards
- [ ] Configure alerts
- [ ] Test comprehensive monitoring

---

*"The game is afoot, and we have two networks to build - one for the criminal mastermind, one for the great detective."*

This deployment plan provides the roadmap for building the most sophisticated dual-domain cyber range, combining Victorian detective work with modern security technology. 