# Baker Street Tools - Cyber Range Roadmap v2.0
# Comprehensive Plan for Dual-Domain Cyber Range Architecture

## 🕵️ Executive Summary

*"The game is afoot, and we have two networks to build - one for the criminal mastermind, one for the great detective."*

This roadmap outlines the strategic development of a comprehensive dual-domain cyber range featuring:
- **Argyle.local**: Moriarty's network - fake detective agency with Victorian themes
- **Bakerstreet.local**: Sherlock's network - legitimate security services and tools

### 🎯 Mission Statement
To create the most sophisticated dual-domain cyber range for security testing, featuring complete email systems, certificate authorities, AI services, and comprehensive security tools while maintaining the highest standards of operational excellence and thematic integration.

---

## 🏗️ Architecture Overview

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

---

## 📊 Current State Analysis

### ✅ Existing Infrastructure
1. **Mythic C2 Framework** (Port 3000)
   - Status: Running on 172.16.254.103
   - Integration: Will remain as primary C2 platform

2. **Elastic Stack** (Partial)
   - Elasticsearch: Running on port 9200
   - Logstash: Running on ports 5000, 5044, 9600
   - Kibana: Failed to start (configuration issue)
   - Action: Fix Kibana configuration

3. **Argyle Detective Agency** (Not Deployed)
   - Status: Package created, ready for deployment
   - Port: 3001 (avoiding Mythic conflict)
   - Action: Deploy with updated configuration

### 🔍 Gap Analysis
**Missing Critical Components:**
- Certificate Authorities for both domains
- Email systems (SMTP/IMAP/POP3/Webmail)
- Baker Street Detectives website
- Security tools (OpenVAS, Nmap)
- AI services (Ollama, Open WebUI)
- Comprehensive monitoring and logging

---

## 🚀 Implementation Roadmap

### Phase 1: Foundation (Week 1)
*"Setting up the detective agencies"*

#### 1.1 Certificate Authorities
**Priority: Critical**
- [ ] **Argyle CA** (argyle.local:8443)
  - Multi-tier CA hierarchy
  - Certificate lifecycle management
  - CRL and OCSP responder
  - Certificate transparency logging

- [ ] **Baker Street CA** (bakerstreet.local:8443)
  - Multi-tier CA hierarchy
  - Certificate lifecycle management
  - CRL and OCSP responder
  - Certificate transparency logging

#### 1.2 Website Deployments
**Priority: High**
- [ ] **Argyle Website** (argyle.local:3001)
  - Victorian newspaper theme
  - Academic research warning banner
  - Fake detective services
  - Contact forms and monitoring

- [ ] **Baker Street Website** (bakerstreet.local:3002)
  - Sherlock Holmes theme
  - Professional security consulting
  - Vulnerability scanning services
  - Integration with security tools

#### 1.3 Infrastructure Fixes
**Priority: High**
- [ ] **Fix Kibana Configuration**
  - Resolve authentication issues
  - Configure proper service accounts
  - Test Elastic Stack integration

- [ ] **Deploy Argyle Application**
  - Use port 3001 (avoiding Mythic)
  - Configure Elastic Stack monitoring
  - Test Victorian newspaper theme

### Phase 2: Email Systems (Week 2)
*"Establishing communication networks"*

#### 2.1 Argyle Email System (argyle.local)
**Priority: High**
- [ ] **Webmail Interface** (port 8080)
  - Victorian-themed interface
  - SMTP/IMAP/POP3 support
  - SSL/TLS encryption
  - Spam filtering and virus scanning

#### 2.2 Baker Street Email System (bakerstreet.local)
**Priority: High**
- [ ] **Webmail Interface** (port 8081)
  - Professional security theme
  - SMTP/IMAP/POP3 support
  - SSL/TLS encryption
  - Advanced security features

#### 2.3 Email Infrastructure
**Priority: Medium**
- [ ] **Mail Server Configuration**
  - Postfix for SMTP
  - Dovecot for IMAP/POP3
  - Roundcube for webmail
  - SSL/TLS certificate integration

### Phase 3: Security Tools (Week 3)
*"Adding the tools of the trade"*

#### 3.1 Vulnerability Assessment
**Priority: High**
- [ ] **OpenVAS** (bakerstreet.local:9392)
  - Vulnerability scanning
  - Web interface
  - Report generation
  - Integration with Baker Street website

- [ ] **Nmap Web Interface** (bakerstreet.local:3003)
  - Network scanning
  - Port discovery
  - Service enumeration
  - Integration with security tools

#### 3.2 Security Integration
**Priority: Medium**
- [ ] **Tool Integration**
  - OpenVAS API integration
  - Nmap automation
  - Report generation
  - Dashboard creation

### Phase 4: AI Services (Week 4)
*"Adding artificial intelligence to the investigation"*

#### 4.1 Ollama AI Server
**Priority: Medium**
- [ ] **Ollama Deployment** (bakerstreet.local:11434)
  - Local AI model hosting
  - Multiple model support
  - API access
  - Integration with security tools

#### 4.2 Open WebUI
**Priority: Medium**
- [ ] **Open WebUI** (bakerstreet.local:3004)
  - Web interface for Ollama
  - Chat interface
  - Model management
  - Integration with cyber range

### Phase 5: Monitoring & Analytics (Week 5)
*"Watching the networks"*

#### 5.1 Enhanced Monitoring
**Priority: Medium**
- [ ] **Prometheus** (bakerstreet.local:9090)
  - Metrics collection
  - Service monitoring
  - Alert management

- [ ] **Grafana** (bakerstreet.local:3005)
  - Dashboard creation
  - Data visualization
  - Custom dashboards for each domain

#### 5.2 Logging & Analytics
**Priority: Low**
- [ ] **Enhanced Elastic Stack**
  - Centralized logging
  - Security analytics
  - Performance monitoring
  - Custom dashboards

---

## 🛠️ Technical Implementation

### Port Allocation Strategy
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

### Domain Configuration
```
Argyle.local:
- Purpose: Moriarty's fake detective agency
- Services: CA, website, email, fake services
- Theme: Victorian newspaper with academic warnings

Bakerstreet.local:
- Purpose: Sherlock's legitimate security services
- Services: CA, website, email, security tools, AI
- Theme: Professional security consulting
```

### SSL/TLS Strategy
- All web services use SSL/TLS
- Email services use SSL/TLS
- CA services provide certificates for both domains
- Certificate lifecycle management
- Automated certificate rotation

---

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

---

## 📋 Deployment Checklist

### Week 1: Foundation
- [ ] Deploy Argyle CA (argyle.local:8443)
- [ ] Deploy Baker Street CA (bakerstreet.local:8443)
- [ ] Deploy Argyle website (argyle.local:3001)
- [ ] Deploy Baker Street website (bakerstreet.local:3002)
- [ ] Fix Kibana configuration
- [ ] Test SSL/TLS certificates

### Week 2: Email Systems
- [ ] Deploy Argyle email system (argyle.local:8080)
- [ ] Deploy Baker Street email system (bakerstreet.local:8081)
- [ ] Configure SMTP/IMAP/POP3
- [ ] Test email functionality
- [ ] Configure spam filtering

### Week 3: Security Tools
- [ ] Deploy OpenVAS (bakerstreet.local:9392)
- [ ] Deploy Nmap web interface (bakerstreet.local:3003)
- [ ] Integrate tools with Baker Street website
- [ ] Test vulnerability scanning
- [ ] Create security dashboards

### Week 4: AI Services
- [ ] Deploy Ollama (bakerstreet.local:11434)
- [ ] Deploy Open WebUI (bakerstreet.local:3004)
- [ ] Configure AI models
- [ ] Test AI integration
- [ ] Create AI-powered analysis tools

### Week 5: Monitoring
- [ ] Deploy Prometheus (bakerstreet.local:9090)
- [ ] Deploy Grafana (bakerstreet.local:3005)
- [ ] Create monitoring dashboards
- [ ] Configure alerts
- [ ] Test comprehensive monitoring

---

## 🔧 Configuration Management

### Service Map Integration
- All services documented in `service_map.yaml`
- Port conflicts avoided through strategic allocation
- Domain separation maintained
- SSL/TLS certificates managed by CAs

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

---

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

---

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

---

## 🎯 Next Steps

### Immediate Actions (This Week)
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

### Short-term Goals (Month 1)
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

### Medium-term Goals (Month 2)
1. **Deploy AI Services**
   - [ ] Deploy Ollama and Open WebUI
   - [ ] Integrate with security tools
   - [ ] Test AI-powered analysis

2. **Implement Monitoring**
   - [ ] Deploy Prometheus and Grafana
   - [ ] Create comprehensive dashboards
   - [ ] Configure alerting

3. **Optimize and Scale**
   - [ ] Performance optimization
   - [ ] Security hardening
   - [ ] Documentation completion

---

## 🎭 Thematic Conclusion

*"When you have eliminated the impossible, whatever remains, however improbable, must be the truth."*

This roadmap represents the comprehensive plan for building the most sophisticated dual-domain cyber range, featuring:

- **Two distinct networks** with unique purposes and themes
- **Complete email systems** with SSL/TLS encryption
- **Certificate authorities** for proper security
- **AI-powered security tools** for advanced analysis
- **Comprehensive monitoring** for operational excellence

The Baker Street Tools ecosystem will provide the ultimate cyber range experience, combining the artistry of Victorian detective work with the precision of modern security technology.

---

*"The tools of our trade are as important as the mind that wields them. In Baker Street Labs, we provide both."*

**Baker Street Tools v2.0** - Where every investigation becomes a masterpiece of digital forensics and threat hunting across two distinct networks. 