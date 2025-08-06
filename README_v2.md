# Baker Street Tools v2.0 - Cyber Range Infrastructure

## 🕵️ Overview

*"The game is afoot, and we have two networks to build - one for the criminal mastermind, one for the great detective."*

Baker Street Tools v2.0 represents a comprehensive dual-domain cyber range infrastructure featuring:

- **Argyle.local**: Moriarty's network - fake detective agency with Victorian themes
- **Bakerstreet.local**: Sherlock's network - legitimate security services and tools

## 🏗️ Architecture

### Dual-Domain Strategy

#### Argyle.local (Moriarty's Network)
- **Purpose**: Fake detective agency for cyber range scenarios
- **Theme**: Victorian newspaper aesthetic with academic warnings
- **Services**: Website, email system, CA, fake detective services
- **Port**: 3001 (avoiding Mythic C2 on 3000)

#### Bakerstreet.local (Sherlock's Network)
- **Purpose**: Legitimate security services and tools
- **Theme**: Professional security consulting with Holmes aesthetic
- **Services**: Website, email system, CA, security tools, AI services
- **Port**: 3002

## 📊 Current State

### ✅ Running Services
1. **Mythic C2 Framework** (Port 3000)
   - Status: Running on 172.16.254.103
   - Containers: mythic_server, mythic_react, mythic_nginx, mythic_postgres, mythic_rabbitmq, mythic_graphql, mythic_jupyter, mythic_documentation

2. **Elastic Stack** (Partial)
   - Elasticsearch: Running on port 9200
   - Logstash: Running on ports 5000, 5044, 9600
   - Kibana: Failed to start (configuration issue)

### 🔧 Ready for Deployment
1. **Argyle Detective Agency** (Port 3001)
   - Status: Package created, ready for deployment
   - Features: Victorian newspaper theme, Elastic Stack monitoring
   - Action: Deploy with updated configuration

### 📋 Planned Services

#### Certificate Authorities
- **Argyle CA** (argyle.local:8443)
- **Baker Street CA** (bakerstreet.local:8443)

#### Email Systems
- **Argyle Email** (argyle.local:8080)
- **Baker Street Email** (bakerstreet.local:8081)

#### Web Applications
- **Argyle Website** (argyle.local:3001)
- **Baker Street Website** (bakerstreet.local:3002)

#### Security Tools
- **OpenVAS** (bakerstreet.local:9392)
- **Nmap Web Interface** (bakerstreet.local:3003)

#### AI Services
- **Ollama** (bakerstreet.local:11434)
- **Open WebUI** (bakerstreet.local:3004)

#### Monitoring
- **Prometheus** (bakerstreet.local:9090)
- **Grafana** (bakerstreet.local:3005)

## 🛠️ Port Allocation

```
Reserved Ports:
- 3000: Mythic C2 (existing)
- 7000-7010: Mythic server range
- 7443: Mythic nginx

New Service Ports:
- 3001: Argyle website
- 3002: Baker Street website
- 3003: Nmap web interface
- 3004: Open WebUI
- 3005: Grafana
- 8080: Argyle webmail
- 8081: Baker Street webmail
- 8443: CA services
- 9392: OpenVAS
- 11434: Ollama
```

## 📁 Repository Structure

```
baker-street-tools/
├── service_map.yaml          # Comprehensive service mapping
├── roadmap_v2.md            # Updated roadmap with dual-domain strategy
├── README_v2.md             # This file
├── argule_ca/               # Certificate Authority tools
├── baker-street-irregulars/ # Syslog simulation and analysis
├── jupyter/                 # Analysis platform
├── lestrade/                # Browser automation tools
├── mycroft/                 # Data analysis tools
├── mythic_c2/              # C2 framework deployment
└── elastic-docker-installer.sh # Elastic Stack installer
```

## 🚀 Deployment Status

### Current Issues
1. **Kibana Configuration**
   - Issue: Authentication configuration error
   - Action: Fix service account configuration
   - Priority: High

2. **Argyle Application**
   - Issue: Not deployed due to port conflict
   - Action: Deploy on port 3001
   - Priority: High

### Next Steps
1. **Week 1: Foundation**
   - Fix Kibana configuration
   - Deploy Argyle application
   - Deploy both CAs
   - Deploy both websites

2. **Week 2: Email Systems**
   - Deploy email infrastructure
   - Configure webmail interfaces
   - Test email functionality

3. **Week 3: Security Tools**
   - Deploy OpenVAS and Nmap
   - Integrate with Baker Street website
   - Test security tool functionality

## 🔧 Configuration Management

### Service Map
All services are documented in `service_map.yaml` with:
- Port allocations
- Domain configurations
- Service relationships
- Integration points
- Security considerations

### Documentation Standards
- All changes documented in YAML
- Service map updated automatically
- Configuration changes tracked
- Deployment logs maintained

### AI-Informed Changes
- All modifications logged for AI understanding
- Service relationships documented
- Integration points clearly defined
- Change impact analysis performed

## 🎭 Thematic Integration

### Argyle.local (Moriarty's Network)
- **Theme**: Victorian newspaper aesthetic
- **Content**: Fake detective services with academic warnings
- **Services**: 
  - Missing monocle investigations
  - Tea time crime prevention
  - Ghostly apparition verification
  - Corporate espionage prevention
- **Warning**: "Academic research only - this is a fake detective agency"

### Bakerstreet.local (Sherlock's Network)
- **Theme**: Professional security consulting
- **Content**: Legitimate security services
- **Services**:
  - Vulnerability scanning
  - Network analysis
  - Security consulting
  - AI-powered analysis
- **Branding**: "Baker Street Detectives - Professional Security Services"

## 🔒 Security Considerations

### SSL/TLS Strategy
- All web services use SSL/TLS
- Email services use SSL/TLS
- CA services provide certificates for both domains
- Certificate lifecycle management
- Automated certificate rotation

### Network Segmentation
- **argyle.local**: Isolated network for fake services
- **bakerstreet.local**: Secure network for legitimate tools

### Access Control
- Role-based access control
- Network policies
- Service mesh security

## 📈 Success Metrics

### Technical Metrics
- [ ] All services deployed and running
- [ ] Zero port conflicts
- [ ] SSL/TLS certificates working
- [ ] Email systems functional
- [ ] Security tools operational
- [ ] AI services accessible

### Operational Metrics
- [ ] All domains resolving properly
- [ ] Services communicating correctly
- [ ] Monitoring systems working
- [ ] Documentation complete
- [ ] User access functional

### Quality Metrics
- [ ] Victorian theme properly implemented
- [ ] Academic warnings displayed
- [ ] Security tools integrated
- [ ] AI services responsive
- [ ] Monitoring dashboards functional

## 🚨 Risk Mitigation

### High-Risk Items
1. **Port Conflicts**
   - **Risk**: Services competing for ports
   - **Mitigation**: Strategic port allocation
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

## 📋 Immediate Actions

### This Week
1. **Fix Existing Issues**
   - [ ] Resolve Kibana configuration
   - [ ] Deploy Argyle application on port 3001
   - [ ] Test Elastic Stack integration

2. **Plan CA Infrastructure**
   - [ ] Design CA hierarchy for both domains
   - [ ] Plan certificate management strategy
   - [ ] Prepare CA deployment scripts

3. **Prepare Email Systems**
   - [ ] Research email server options
   - [ ] Plan webmail interfaces
   - [ ] Design SSL/TLS integration

### Month 1 Goals
1. **Complete Foundation**
   - [ ] Deploy both CAs
   - [ ] Deploy both websites
   - [ ] Fix all existing issues

2. **Implement Email Systems**
   - [ ] Deploy email infrastructure
   - [ ] Configure webmail interfaces
   - [ ] Test email functionality

3. **Add Security Tools**
   - [ ] Deploy OpenVAS and Nmap
   - [ ] Integrate with Baker Street website
   - [ ] Test security tool functionality

## 🤖 AI Integration Guidelines

### For AI Assistants
When working with this repository:

1. **Always check `service_map.yaml`** for current service status and port allocations
2. **Update documentation** when making changes to services or configurations
3. **Follow the dual-domain strategy** - argyle.local for fake services, bakerstreet.local for legitimate tools
4. **Avoid port conflicts** by checking the port allocation strategy
5. **Maintain thematic integration** - Victorian themes for Argyle, professional themes for Baker Street
6. **Document all changes** in YAML format for AI understanding
7. **Test integrations** before marking services as complete

### Change Management
- All service changes must be documented in `service_map.yaml`
- Port changes must be approved and documented
- Domain configurations must follow the dual-domain strategy
- SSL/TLS certificates must be properly managed
- Monitoring and logging must be maintained

## 📚 Documentation

### Key Files
- `service_map.yaml`: Comprehensive service mapping
- `roadmap_v2.md`: Updated roadmap with dual-domain strategy
- `README_v2.md`: This file
- `elastic-docker-installer.sh`: Elastic Stack installer
- `argule_ca/`: Certificate Authority tools

### Legacy Files
- `roadmap.md`: Original roadmap (superseded by roadmap_v2.md)
- `README.md`: Original README (superseded by README_v2.md)

## 🎯 Conclusion

This repository represents the foundation for the most sophisticated dual-domain cyber range, combining:

- **Two distinct networks** with unique purposes and themes
- **Complete email systems** with SSL/TLS encryption
- **Certificate authorities** for proper security
- **AI-powered security tools** for advanced analysis
- **Comprehensive monitoring** for operational excellence

The Baker Street Tools ecosystem will provide the ultimate cyber range experience, combining the artistry of Victorian detective work with the precision of modern security technology.

---

*"The tools of our trade are as important as the mind that wields them. In Baker Street Labs, we provide both."*

**Baker Street Tools v2.0** - Where every investigation becomes a masterpiece of digital forensics and threat hunting across two distinct networks. 