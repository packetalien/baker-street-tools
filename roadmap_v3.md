# Baker Street Cyber Range - Roadmap v3.0

## 🎯 **Current Status (August 4, 2025)**

### ✅ **Successfully Deployed**
- **Elastic Stack**: Running on ports 9200/5601
- **Argyle Detective Agency**: Running on port 3001 (Victorian theme)
- **Infrastructure**: Docker containers, proper networking

### ❌ **Pending Deployment**
- **Mythic C2**: Docker-compose version compatibility issues
- **Prometheus + Grafana**: Monitoring stack
- **Additional Services**: Email, security tools, AI services

## 🚀 **Kubernetes Migration Strategy**

### **Phase 1: Foundation (Current - Docker)**
**Timeline**: August 2025
**Goal**: Complete current Docker deployment

#### Immediate Tasks
1. **Fix Mythic C2 Deployment**
   - Resolve docker-compose version conflict
   - Deploy on port 3000
   - Configure agents and payloads

2. **Deploy Monitoring Stack**
   - Prometheus (port 9090)
   - Grafana (port 3003)
   - Configure dashboards

3. **Configure Elastic Stack**
   - Set up index templates
   - Import Kibana dashboards
   - Configure log shipping

### **Phase 2: Kubernetes Preparation (September 2025)**
**Goal**: Prepare for Kubernetes migration

#### Infrastructure Setup
1. **Install MicroK8s**
   ```bash
   sudo snap install microk8s --classic
   sudo usermod -a -G microk8s packetmonk
   sudo chown -f -R packetmonk ~/.kube
   ```

2. **Configure Kubernetes**
   - Enable required add-ons
   - Set up storage classes
   - Configure networking

3. **Create Namespaces**
   ```yaml
   # argyle.local namespace (Moriarty's network)
   apiVersion: v1
   kind: Namespace
   metadata:
     name: argyle-local
     labels:
       domain: argyle.local
       purpose: fake-services
   
   # bakerstreet.local namespace (Sherlock's network)
   apiVersion: v1
   kind: Namespace
   metadata:
     name: bakerstreet-local
     labels:
       domain: bakerstreet.local
       purpose: legitimate-tools
   ```

### **Phase 3: Kubernetes Migration (October 2025)**
**Goal**: Migrate all services to Kubernetes

#### Service Migration Order
1. **Elastic Stack** (Priority 1)
   - Elasticsearch StatefulSet
   - Kibana Deployment
   - Persistent volumes for data

2. **Argyle Detective Agency** (Priority 2)
   - Deployment with replicas
   - Service and Ingress
   - ConfigMaps for environment

3. **Mythic C2** (Priority 3)
   - Deployment with persistent storage
   - Service configuration
   - Agent management

4. **Monitoring Stack** (Priority 4)
   - Prometheus with persistent storage
   - Grafana with dashboards
   - AlertManager configuration

### **Phase 4: Advanced Services (November 2025)**
**Goal**: Deploy additional cyber range services

#### Email Systems
```yaml
# argyle.local email services
- Postfix SMTP (port 25)
- Dovecot IMAP/POP3 (ports 993/995)
- Roundcube Webmail (port 8080)
- SSL/TLS certificates

# bakerstreet.local email services
- Separate email infrastructure
- Cross-domain communication
```

#### Security Tools (bakerstreet.local)
```yaml
# Vulnerability scanning
- OpenVAS (port 9392)
- Nmap web interface (port 3004)
- Security dashboards

# Certificate Authorities
- argyle.local CA
- bakerstreet.local CA
- SSL/TLS certificate management
```

#### AI Services (bakerstreet.local)
```yaml
# AI and ML tools
- Ollama (port 11434)
- Open WebUI (port 3005)
- AI-powered security analysis
```

### **Phase 5: Production Readiness (December 2025)**
**Goal**: Production-grade cyber range

#### Security Enhancements
1. **Authentication & Authorization**
   - OAuth2/OpenID Connect
   - Role-based access control
   - Multi-factor authentication

2. **Network Security**
   - Network policies
   - Service mesh (Istio)
   - TLS everywhere

3. **Monitoring & Alerting**
   - Comprehensive monitoring
   - Automated alerting
   - Performance optimization

## 🏗️ **Kubernetes Architecture**

### **Cluster Design**
```yaml
# Single-node cluster (MicroK8s)
apiVersion: v1
kind: Node
metadata:
  name: baker-street-node
  labels:
    node-role.kubernetes.io/master: ""
    node-role.kubernetes.io/worker: ""
spec:
  taints: []
```

### **Storage Strategy**
```yaml
# Local storage for development
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: local-storage
provisioner: kubernetes.io/no-provisioner
volumeBindingMode: WaitForFirstConsumer
```

### **Networking**
```yaml
# Ingress configuration
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: argyle-ingress
  namespace: argyle-local
  annotations:
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
spec:
  rules:
  - host: argyle.local
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: argyle-detective-agency
            port:
              number: 80
```

## 📊 **Port Allocation Strategy**

### **Current Docker Ports**
| Service | Port | Status | URL |
|---------|------|--------|-----|
| Elasticsearch | 9200 | ✅ Running | http://172.16.254.103:9200 |
| Kibana | 5601 | ✅ Running | http://172.16.254.103:5601 |
| Argyle Detective Agency | 3001 | ✅ Running | http://172.16.254.103:3001 |
| Mythic C2 | 3000 | ❌ Pending | - |

### **Planned Kubernetes Ports**
| Service | Port | Namespace | Domain |
|---------|------|-----------|--------|
| Elasticsearch | 9200 | monitoring | internal |
| Kibana | 5601 | monitoring | internal |
| Prometheus | 9090 | monitoring | internal |
| Grafana | 3003 | monitoring | internal |
| Argyle Detective Agency | 80 | argyle-local | argyle.local |
| Mythic C2 | 80 | argyle-local | argyle.local |
| Baker Street Detectives | 80 | bakerstreet-local | bakerstreet.local |
| Email Services | 25,587,993,995,8080 | both | both domains |
| Security Tools | 9392,3004 | bakerstreet-local | bakerstreet.local |
| AI Services | 11434,3005 | bakerstreet-local | bakerstreet.local |

## 🔧 **Migration Tools & Scripts**

### **Docker to Kubernetes Migration**
```bash
# Migration script template
#!/bin/bash
# migrate-to-k8s.sh

echo "Starting migration to Kubernetes..."

# 1. Export Docker configurations
docker-compose config > docker-config.yaml

# 2. Generate Kubernetes manifests
kompose convert -f docker-config.yaml

# 3. Apply to Kubernetes
kubectl apply -f k8s/

# 4. Verify migration
kubectl get pods -A
```

### **Service Map Generation**
```yaml
# service_map.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: service-map
  namespace: default
data:
  services.yaml: |
    # Service mapping for AI tools
    services:
      argyle-local:
        - name: argyle-detective-agency
          port: 80
          domain: argyle.local
        - name: mythic-c2
          port: 80
          domain: argyle.local
      bakerstreet-local:
        - name: baker-street-detectives
          port: 80
          domain: bakerstreet.local
        - name: openvas
          port: 9392
          domain: bakerstreet.local
```

## 📈 **Success Metrics**

### **Phase 1 Success Criteria**
- [x] All Docker services running
- [x] No port conflicts
- [x] CSS loading correctly
- [x] Elasticsearch connection working
- [ ] Mythic C2 deployed
- [ ] Monitoring stack deployed

### **Phase 2 Success Criteria**
- [ ] MicroK8s installed and configured
- [ ] Namespaces created
- [ ] Storage classes configured
- [ ] Network policies defined

### **Phase 3 Success Criteria**
- [ ] All services migrated to Kubernetes
- [ ] Persistent storage working
- [ ] Ingress routing configured
- [ ] SSL/TLS certificates deployed

### **Phase 4 Success Criteria**
- [ ] Email systems operational
- [ ] Security tools deployed
- [ ] AI services running
- [ ] Cross-domain communication working

### **Phase 5 Success Criteria**
- [ ] Authentication system deployed
- [ ] Security policies enforced
- [ ] Monitoring and alerting active
- [ ] Performance optimized

## 🚨 **Risk Mitigation**

### **Technical Risks**
1. **Data Loss During Migration**
   - **Mitigation**: Backup all data before migration
   - **Strategy**: Use persistent volumes

2. **Service Downtime**
   - **Mitigation**: Blue-green deployment
   - **Strategy**: Gradual migration with rollback capability

3. **Performance Issues**
   - **Mitigation**: Resource limits and requests
   - **Strategy**: Horizontal pod autoscaling

### **Operational Risks**
1. **Complexity Increase**
   - **Mitigation**: Comprehensive documentation
   - **Strategy**: Training and automation

2. **Security Vulnerabilities**
   - **Mitigation**: Security scanning and policies
   - **Strategy**: Regular security audits

## 📝 **Documentation Requirements**

### **Required Documentation**
1. **Deployment Guides**
   - Docker deployment (current)
   - Kubernetes deployment (future)
   - Service configuration

2. **Troubleshooting Guides**
   - Common issues and solutions
   - Debug procedures
   - Recovery procedures

3. **API Documentation**
   - Service endpoints
   - Authentication methods
   - Data formats

4. **Security Documentation**
   - Access controls
   - Network policies
   - Incident response

## 🎯 **Next Immediate Actions**

### **This Week (August 4-10, 2025)**
1. **Fix Mythic C2 Deployment**
   - Resolve docker-compose version issues
   - Deploy and test functionality

2. **Deploy Monitoring Stack**
   - Install Prometheus and Grafana
   - Configure dashboards

3. **Update Documentation**
   - Complete changelog
   - Update deployment status
   - Prepare for repository push

### **Next Month (September 2025)**
1. **Begin Kubernetes Preparation**
   - Install MicroK8s
   - Configure basic cluster
   - Create namespaces

2. **Plan Migration Strategy**
   - Design migration approach
   - Create migration scripts
   - Test migration process

## 🏆 **Long-term Vision**

### **Cyber Range Goals**
1. **Educational Platform**
   - Realistic cyber attack scenarios
   - Hands-on training environment
   - Assessment and evaluation tools

2. **Research Platform**
   - Security tool testing
   - Attack technique analysis
   - Defensive strategy development

3. **Production Environment**
   - Scalable architecture
   - High availability
   - Security compliance

### **AI Integration**
1. **Automated Analysis**
   - AI-powered threat detection
   - Automated response systems
   - Predictive analytics

2. **Intelligent Tools**
   - AI-assisted investigation
   - Automated reporting
   - Smart alerting

This roadmap provides a comprehensive plan for evolving the Baker Street Cyber Range from a simple Docker deployment to a sophisticated Kubernetes-based cyber range platform. 